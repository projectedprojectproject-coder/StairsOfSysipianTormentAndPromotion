"""에이전트 파이프라인을 LangGraph 꼴의 상태 그래프로 (n8n 워크플로 tools/n8n/stairs_design_loop.json의 원본).
이 맨 위 그래프는 n8n이 노드 하나씩 부르므로(POST /node/<이름>) 같은 생각(상태 · 노드 · 간선 · 끼어들기)을 파이썬으로 짰다.
노드 안의 그래프는 LangGraph(langgraph 1.2.25)다: Planner(planner.PlannerAgent.graph — 영역 4개를 Send로 동시에 → 합치기 → 순서)와
Designer 설계표 사슬(designer.DesignerAgent.plan_graph — 지시 → 설계표 → 코드 관문 → 고쳐 쓰기).

LangGraph처럼:
  - 상태(state): 노드 사이를 오가는 JSON 하나. 노드는 state를 받아 새 state를 돌려준다 (node(ctx, state) -> state).
  - 간선(EDGES): 다음 노드. 조건 간선(CONDITIONAL): 라우터 함수가 고른 이름으로 간다 (QA 판정·사람의 결정).
  - 끼어들기(INTERRUPTS): 사람이 검토할 때까지 멈추는 노드 — Planner QA 뒤의 plan_review, Designer QA 뒤의 human_review (Human in the loop).
  - 갈래(fan-out)와 합류(JOIN): mechanics 뒤에 디자인 갈래와 개발 갈래가 동시에, 둘 다 끝나면 publisher.

계획 루프 (사람이 들어감):
  plan(Planner: 계획 → plan.json · docs/PLAN.md · Figma '에이전트 계획') → plan_qa(Planner QA) → plan_review(사람)
    ├ 승인 (뺄 일은 바로 뺌) → mechanics
    ├ 고쳐서 다시 짜기 → plan (사람의 고칠 점 + Planner QA 고칠 점, 규칙이 사람의 요청보다 앞섬)
    └ 중단 → finish

디자인 루프 (사람이 들어감):
  design(Sprite ∥ Sounds → Animation) → design_qa(Designer QA + Sprite·Animation·Sounds QA) → human_review(사람)
    ├ 승인            → join
    ├ 고쳐서 다시 만들기 → design (QA 고칠 점 + 사람의 고칠 점, [스프라이트]·[애니메이션]·[사운드] 표시로 하위 에이전트에게)
    └ 중단            → finish
개발 루프 (자동): developer → developer_qa → pass면 join, 아니면 developer (최대 max_rounds)

n8n에서는 노드마다 에이전트 서버(python -m stairs_agents serve)의 POST /node/<이름>을 부르고(state를 본문으로),
human_review는 n8n Wait 노드(양식 제출로 다시 시작)가 맡는다. 이 파일의 run()은 n8n 없이 같은 그래프를 돈다 (시험·명령줄).
"""
from __future__ import annotations

import copy
import time
import uuid

from .util import log, write_json

START, END, JOIN = "__start__", "__end__", "join"
MAX_ROUNDS = 11
TAGS = {"sprite": "[스프라이트]", "animation": "[애니메이션]", "sound": "[사운드]"}
# 사람 검토 양식의 칸 이름 (n8n Wait 노드 양식과 같다)
FORM = {"decision": "결정", "sprite": "스프라이트 고칠 점", "animation": "애니메이션 고칠 점", "sound": "사운드 고칠 점", "use_qa": "QA 고칠 점도 함께 보내기"}
DECISIONS = {"승인": "approve", "고쳐서 다시 만들기": "revise", "중단": "stop"}
# 계획 사람 검토 양식 (Planner QA 뒤, n8n Wait 노드 양식과 같다)
PLAN_FORM = {"decision": "계획 결정", "notes": "계획 고칠 점", "drop": "뺄 일 (id, 쉼표로)", "use_qa": "Planner QA 고칠 점도 함께 보내기"}
PLAN_DECISIONS = {"승인": "approve", "고쳐서 다시 짜기": "revise", "중단": "stop"}


class Context:
    """노드가 쓰는 것: llm, paths, Designer 만들기, Publisher 동작 확인 여부"""

    def __init__(self, llm, paths, make_designer, base_url: str = "http://127.0.0.1:8765"):
        self.llm, self.paths, self.make_designer, self.base_url = llm, paths, make_designer, base_url


# ---------------------------------------------------------------- 노드 (state -> state)
def node_init(ctx, s):
    s = copy.deepcopy(s or {})
    s.setdefault("run_id", time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4])
    s["max_rounds"] = max(1, min(MAX_ROUNDS, int(s.get("max_rounds") or 3)))
    s.setdefault("publisher_test", True)
    s["agent_url"] = s.get("agent_url") or ctx.base_url
    s.setdefault("log", []).append({"node": "init", "t": time.strftime("%H:%M:%S")})
    return s


def node_plan(ctx, s):
    """Planner: 이번 계획 (얼린 영역 — 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드 — 을 바꾸는 일은 거절)"""
    from .planner import PlannerAgent
    pl = s.setdefault("planning", {}); pl.setdefault("round", 1)
    p = PlannerAgent(ctx.llm, ctx.paths).run(s.get("request", ""), feedback=pl.get("next_feedback") or None,
                                             round_no=pl["round"], drop=pl.get("drop") or None)
    s["plan"] = {"tasks": len(p["tasks"]), "rejected": [r.get("title") for r in p["rejected"]], "figma": p["figma"],
                 "list": [f"{t['id']} [{t['agent']}] {t['title']}" for t in p["tasks"]]}
    return _log(s, "plan", round=pl["round"], tasks=len(p["tasks"]), rejected=len(p["rejected"]))


def node_plan_qa(ctx, s):
    """Planner QA: 규칙(얼린 영역) · 짜임 · 순서 · 끝나는 조건 · 지난 QA 문제가 들어갔는지. 판정 뒤에 사람 검토"""
    from .qa import feedback_text
    from .qa_planner import PlannerQAAgent
    pl = s.setdefault("planning", {}); pl.setdefault("round", 1)
    rep = PlannerQAAgent(ctx.llm, ctx.paths).run(round_no=pl["round"])
    pl["verdict"] = rep["verdict"]
    pl["issues"] = [{k: i.get(k, "") for k in ("severity", "asset", "problem", "fix")} for i in rep.get("issues", [])][:40]
    pl["qa_feedback"] = feedback_text(rep, pl["round"] + 1)
    pl["review_html"] = plan_form_html(ctx.paths, pl)
    return _log(s, "plan_qa", verdict=pl["verdict"], issues=len(pl["issues"]))


def plan_form_html(paths, pl: dict) -> str:
    """n8n 계획 검토 양식에 넣을 요약 (할 일 표 + Planner QA 문제)"""
    import html, json as _j
    f = paths.out / "plan" / "plan.json"
    plan = _j.loads(f.read_text(encoding="utf-8")) if f.exists() else {"tasks": []}
    rows = "".join(f"<tr><td>{html.escape(t['id'])}</td><td>{html.escape(t['agent'])}</td><td>{html.escape(t['title'])}</td>"
                   f"<td>{html.escape(t.get('done_when', ''))}</td><td>{html.escape(', '.join(t.get('depends_on', [])) or '-')}</td></tr>" for t in plan["tasks"])
    iss = "".join(f"<li>[{html.escape(i['severity'])}] {html.escape(str(i['asset']))}: {html.escape(str(i['problem']))}</li>" for i in pl.get("issues", [])[:12])
    return (f"<p><b>목표</b>: {html.escape(plan.get('goal', ''))}</p><p style='color:#A13D3D'><b>규칙</b>: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다 "
            f"(사람의 고칠 점도 이 규칙으로 다시 검사한다)</p><table border=1 cellpadding=4><tr><th>ID</th><th>에이전트</th><th>할 일</th><th>끝</th><th>먼저</th></tr>{rows}</table>"
            f"<p><b>Planner QA {html.escape(pl.get('verdict', ''))}</b></p><ul>{iss or '<li>문제 없음</li>'}</ul>")


def plan_feedback(pl: dict, form: dict) -> tuple[str, str, list]:
    """계획 검토 양식 → (route, Planner에게 줄 고칠 점, 뺄 일 id)"""
    raw = str(form.get(PLAN_FORM["decision"]) or form.get("decision") or "").strip()
    dec = PLAN_DECISIONS.get(raw) or (raw if raw in PLAN_DECISIONS.values() else None)
    if dec is None:   # 읽지 못한 결정을 승인으로 치지 않는다
        raise ValueError(f"계획 검토의 결정을 읽지 못함: {raw!r} (승인 / 고쳐서 다시 짜기 / 중단)")
    notes = str(form.get(PLAN_FORM["notes"]) or form.get("notes") or "").strip()
    drop = [x.strip() for x in str(form.get(PLAN_FORM["drop"]) or form.get("drop") or "").replace("，", ",").split(",") if x.strip()]
    use_qa = form.get(PLAN_FORM["use_qa"], form.get("use_qa", True)) not in (False, "false", "아니오", [], "")
    fb = [f"# 사람 검토가 돌려준 계획 고칠 점 ({pl.get('round', 1) + 1}번째 계획)",
          "아래를 반영해 계획 전체를 다시 쓴다. 사람이 적은 것이 가장 먼저다. 규칙(게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없음)은 사람의 요청보다 앞선다."]
    fb += [f"- [high] [사람] {ln.strip().lstrip('-').strip()}" for ln in notes.splitlines() if ln.strip()]
    if drop:
        fb.append(f"- [high] [사람] 이 일은 빼라: {', '.join(drop)}")
    if use_qa and pl.get("qa_feedback"):
        fb += [ln for ln in pl["qa_feedback"].splitlines() if ln.startswith("- ")]
    return dec, "\n".join(fb), drop


def node_plan_review(ctx, s, form: dict | None = None):
    """끼어들기 노드 (계획): 사람이 Planner QA 뒤의 계획을 보고 승인 · 고쳐서 다시 짜기 · 중단. 승인 때 뺄 일은 바로 뺀다"""
    import json as _j
    from .planner import drop_tasks, save_plan
    pl = s.setdefault("planning", {}); pl.setdefault("round", 1)
    route, fb, drop = plan_feedback(pl, form or {})
    notes = str((form or {}).get(PLAN_FORM["notes"]) or (form or {}).get("notes") or "")
    pl.setdefault("history", []).append({"round": pl["round"], "verdict": pl.get("verdict"), "decision": route, "notes": notes, "drop": drop})
    if route == "revise" and pl["round"] >= s.get("max_rounds", 3):
        route = "stop"; pl["stop_reason"] = f"최대 {s['max_rounds']}번을 다 씀"
    f = ctx.paths.out / "plan" / "plan.json"
    if f.exists():
        plan = _j.loads(f.read_text(encoding="utf-8"))
        if route == "approve" and drop:
            plan = drop_tasks(plan, drop)
        plan["review"] = {"qa_verdict": pl.get("verdict"), "decision": route, "round": pl["round"], "notes": notes}
        save_plan(ctx.paths, plan)
        s["plan"] = {**s.get("plan", {}), "tasks": len(plan["tasks"]), "list": [f"{t['id']} [{t['agent']}] {t['title']}" for t in plan["tasks"]]}
    if route == "revise":
        pl["next_feedback"] = fb; pl["drop"] = sorted(set(pl.get("drop", [])) | set(drop)); pl["round"] += 1
    pl["route"] = route
    pl.pop("review_html", None)
    return _log(s, "plan_review", decision=route, drop=len(drop))


def node_mechanics(ctx, s):
    from .mechanics import MechanicsAgent
    r = MechanicsAgent(ctx.llm, ctx.paths).run()
    s["mechanics"] = {"problems": r.get("problems", []), "skipped": r.get("skipped", False)}
    return _log(s, "mechanics")


def node_design(ctx, s):
    """Designer. 실패해도 실행을 끝내지 않는다 (사람이 정함 2026-12-02): 오류를 적어 디자인 사람 검토로 넘기고,
    거기서 '고쳐서 다시 만들기'를 고르면 Planner를 다시 돌리지 않고 Designer로 돌아온다."""
    d = s.setdefault("design", {}); d.setdefault("round", 1); d.pop("error", None)
    try:
        m = ctx.make_designer().run(feedback=d.get("next_feedback") or None, round_no=d["round"])
    except Exception as e:   # noqa: BLE001 — PixelLab · Claude 오류 모두
        d["error"] = f"{type(e).__name__}: {str(e)[:400]}"
        d["summary"] = {"error": d["error"]}
        log.warning("[Designer] 끝나지 못함 → 디자인 사람 검토로 (Planner는 다시 하지 않음): %s", d["error"])
        return _log(s, "design", round=d["round"], error=True)
    d["summary"] = {"sprites": len(m.get("sprites", {})), "images": len(m.get("images", {})), "sounds": len(m.get("sounds", {})),
                    "problems": m.get("problems", [])[:20], "art": m.get("art", "spec"), "pixellab": m.get("pixellab")}
    return _log(s, "design", round=d["round"])


def node_design_qa(ctx, s):
    from .qa import feedback_text
    from .qa_designer import DesignerQAAgent
    from .review import form_html
    d = s["design"]
    if d.get("error"):   # Designer가 끝나지 못한 차례: 검사 대신 오류를 사람 검토에 올린다
        rep = {"target": "designer", "verdict": "fail", "issues": [{"severity": "high", "asset": "Designer", "problem": f"Designer가 끝나지 못함: {d['error']}",
                                              "fix": "'고쳐서 다시 만들기'를 고르면 Designer부터 다시 한다 (Planner는 다시 하지 않는다)"}]}
    else:
        rep = DesignerQAAgent(ctx.llm, ctx.paths).run(round_no=d["round"])
    d["verdict"] = rep["verdict"]
    d["issues"] = [{k: i.get(k, "") for k in ("severity", "asset", "problem", "fix")} for i in rep.get("issues", [])][:80]
    d["qa_feedback"] = feedback_text(rep, d["round"] + 1)
    d["review_url"] = f"{s.get('agent_url') or ctx.base_url}/review?round={d['round']}"
    d["review_html"] = form_html(ctx.paths, s.get("agent_url") or ctx.base_url, d)
    return _log(s, "design_qa", verdict=d["verdict"], issues=len(d["issues"]))


def human_feedback(d: dict, form: dict) -> tuple[str, str]:
    """사람 검토 양식 → (route, 다음 차례에 Designer에게 줄 고칠 점). 사람의 줄은 '- [사람] [스프라이트] player: ...' 꼴"""
    raw = str(form.get(FORM["decision"]) or form.get("decision") or "").strip()
    dec = DECISIONS.get(raw) or (raw if raw in DECISIONS.values() else None)
    if dec is None:   # 읽지 못한 결정을 승인으로 치지 않는다
        raise ValueError(f"사람 검토의 결정을 읽지 못함: {raw!r} (승인 / 고쳐서 다시 만들기 / 중단)")
    lines = []
    for part, tag in TAGS.items():
        txt = form.get(FORM[part]) or form.get(part) or ""
        for ln in str(txt).splitlines():
            ln = ln.strip().lstrip("-").strip()
            if ln:
                lines.append(f"- [high] {tag} {ln}")   # 사람의 고칠 점은 가장 먼저
    use_qa = form.get(FORM["use_qa"], form.get("use_qa", True))
    use_qa = use_qa not in (False, "false", "아니오", [], "")
    fb = [f"# 사람 검토가 돌려준 고칠 점 ({d.get('round', 1) + 1}번째 만들기)",
          "아래 문제를 고쳐 다시 만든다. 사람이 적은 것이 가장 먼저다. 문제가 없는 부분은 그대로 둔다."] + lines
    if use_qa and d.get("qa_feedback"):
        fb += [ln for ln in d["qa_feedback"].splitlines() if ln.startswith("- ")]
    return dec, "\n".join(fb)


def node_human_review(ctx, s, form: dict | None = None):
    """끼어들기 노드: 사람의 결정(form)을 받아 route를 정한다. n8n은 Wait 노드 양식의 답을 form으로 보낸다"""
    d = s["design"]
    route, fb = human_feedback(d, form or {})
    d.setdefault("history", []).append({"round": d["round"], "verdict": d.get("verdict"), "decision": route,
                                        "human": {k: (form or {}).get(v, "") for k, v in FORM.items() if k != "decision"}})
    if route == "revise" and d["round"] >= s.get("max_rounds", 3):
        route = "stop"; d["stop_reason"] = f"최대 {s['max_rounds']}번을 다 씀"
    if route == "revise":
        d["next_feedback"] = fb; d["round"] += 1
    d["route"] = route
    d.pop("review_html", None)
    return _log(s, "human_review", decision=route)


DEV_FILES = ("index.html", "game.js", "sprite_definition.json")


def keep_dev_code(paths) -> bool:
    """STAIRS_KEEP_DEV=1 이면 Developer가 Claude를 부르지 않고 지금 게임 코드(output/dev_out)를 그대로 쓴다.
    dev_out이 비어 있으면 마지막 빌드(output/build)에서 되살린다. 쓸 코드가 없으면 False (평소대로 만든다).
    (긴 응답 하나가 13~15분에 끊기는 동안 Design · 사람 검토를 먼저 돌리려고 둔 스위치)"""
    import os
    import shutil
    if os.environ.get("STAIRS_KEEP_DEV") != "1":
        return False
    out = paths.dev_out
    if all((out / f).exists() for f in DEV_FILES):
        return True
    build = paths.build
    src = {"index.html": build / "index.html", "game.js": build / "game.js",
           "sprite_definition.json": build / "assets" / "sprite_definition.json"}
    if not all(p.exists() for p in src.values()):
        return False
    out.mkdir(parents=True, exist_ok=True)
    for name, p in src.items():
        shutil.copy2(p, out / name)
    log.info("[Developer] 지금 게임 코드를 마지막 빌드에서 되살림 → %s", out)
    return True


def node_developer(ctx, s):
    from .developer import DeveloperAgent
    v = s.setdefault("dev", {}); v.setdefault("round", 1)
    if keep_dev_code(ctx.paths):
        log.info("[Developer] STAIRS_KEEP_DEV=1: Claude를 부르지 않고 지금 게임 코드를 그대로 쓴다")
        return _log(s, "developer", round=v["round"], kept=True)
    DeveloperAgent(ctx.llm, ctx.paths).run(feedback=v.get("next_feedback") or None, round_no=v["round"])
    return _log(s, "developer", round=v["round"])


def node_developer_qa(ctx, s):
    from .llm import ReplayClient
    from .qa import feedback_text
    from .qa_developer import DeveloperQAAgent
    v = s["dev"]
    rep = DeveloperQAAgent(ctx.llm, ctx.paths).run(round_no=v["round"])
    v["verdict"] = rep["verdict"]; v["issues"] = len(rep.get("issues", []))
    can_retry = not isinstance(ctx.llm, ReplayClient)   # 재생 모드는 다시 만들어도 같은 응답
    if rep["verdict"] == "pass" or v["round"] >= s.get("max_rounds", 3) or not can_retry:
        v["route"] = "pass"
    else:
        v["route"] = "revise"; v["next_feedback"] = feedback_text(rep, v["round"] + 1); v["round"] += 1
    return _log(s, "developer_qa", verdict=v["verdict"], route=v["route"])


def node_publisher(ctx, s):
    from .publisher import PublisherAgent
    p = PublisherAgent(ctx.paths)
    if not s.get("publisher_test", True):
        p.test = lambda: False
    r = p.run()
    s["publisher"] = {"passed": r.get("passed"), "zip": str(r.get("zip"))}
    return _log(s, "publisher", passed=r.get("passed"))


def node_screens_qa(ctx, s):
    if not s.get("publisher_test", True):
        s["screens"] = {"verdict": "skipped"}; return _log(s, "screens_qa", verdict="skipped")
    from .qa_screens import run_screen_qa
    rep = run_screen_qa(ctx.llm, ctx.paths)
    s["screens"] = {"verdict": rep["verdict"], "issues": len(rep.get("issues", []))}
    return _log(s, "screens_qa", verdict=rep["verdict"])


def node_finish(ctx, s):
    s["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    s["result"] = "stopped" if "stop" in (s.get("design", {}).get("route"), s.get("planning", {}).get("route")) else "done"
    out = {k: v for k, v in s.items() if k not in ("design", "planning")} | {
        "design": {k: v for k, v in s.get("design", {}).items() if k != "review_html"},
        "planning": {k: v for k, v in s.get("planning", {}).items() if k != "review_html"}}
    write_json(ctx.paths.out / "graph_runs" / f"{s['run_id']}.json", out)
    return _log(s, "finish", result=s["result"])


def _log(s, node, **kw):
    s.setdefault("log", []).append({"node": node, "t": time.strftime("%H:%M:%S"), **kw})
    log.info("[그래프] %s %s", node, " ".join(f"{k}={v}" for k, v in kw.items()))
    return s


NODES = {"init": node_init, "plan": node_plan, "plan_qa": node_plan_qa, "plan_review": node_plan_review, "mechanics": node_mechanics, "design": node_design, "design_qa": node_design_qa,
         "human_review": node_human_review, "developer": node_developer, "developer_qa": node_developer_qa,
         "publisher": node_publisher, "screens_qa": node_screens_qa, "finish": node_finish}
INTERRUPTS = {"plan_review", "human_review"}
EDGES = [(START, "init"), ("init", "plan"), ("plan", "plan_qa"), ("plan_qa", "plan_review"), ("mechanics", "design"), ("mechanics", "developer"),   # 갈래 둘
         ("design", "design_qa"), ("design_qa", "human_review"), ("developer", "developer_qa"),
         (JOIN, "publisher"), ("publisher", "screens_qa"), ("screens_qa", "finish"), ("finish", END)]
CONDITIONAL = {"plan_review": (lambda s: s["planning"]["route"], {"approve": "mechanics", "revise": "plan", "stop": "finish"}),
               "human_review": (lambda s: s["design"]["route"], {"approve": JOIN, "revise": "design", "stop": "finish"}),
               "developer_qa": (lambda s: s["dev"]["route"], {"pass": JOIN, "revise": "developer"})}
BRANCHES = {"design": ["design", "design_qa", "human_review"], "dev": ["developer", "developer_qa"]}   # JOIN이 기다리는 두 갈래


def run(ctx: Context, state: dict | None = None, human=None, plan_human=None) -> dict:
    """n8n 없이 그래프를 돈다. human(state) -> 양식 답(dict): 디자인 사람 검토에서 묻는 함수, plan_human(state): 계획 사람 검토에서 묻는 함수
    (명령줄 입력, 답 파일, 시험의 자동 답). 없으면 승인"""
    s = node_init(ctx, state or {})
    # 계획 루프 (사람이 들어감): plan → plan_qa → plan_review
    while True:
        s = node_plan_qa(ctx, node_plan(ctx, s))
        s = node_plan_review(ctx, s, plan_human(s) if plan_human else {"decision": "approve"})
        nxt = CONDITIONAL["plan_review"][1][CONDITIONAL["plan_review"][0](s)]
        if nxt != "plan":
            break
    if nxt == "finish":
        return node_finish(ctx, s)
    s = node_mechanics(ctx, s)
    # 갈래 1: 디자인 루프 (사람이 들어감)
    while True:
        s = node_design_qa(ctx, node_design(ctx, s))
        s = node_human_review(ctx, s, human(s) if human else {"decision": "approve"})
        nxt = CONDITIONAL["human_review"][1][CONDITIONAL["human_review"][0](s)]
        if nxt != "design":
            break
    if nxt == "finish":
        return node_finish(ctx, s)
    # 갈래 2: 개발 루프 (자동)
    while True:
        s = node_developer_qa(ctx, node_developer(ctx, s))
        if CONDITIONAL["developer_qa"][1][CONDITIONAL["developer_qa"][0](s)] == JOIN:
            break
    s = node_screens_qa(ctx, node_publisher(ctx, s))
    return node_finish(ctx, s)


def ask_plan_terminal(s: dict) -> dict:
    """명령줄 계획 검토: 할 일 목록과 Planner QA 문제를 보여 주고 결정 · 고칠 점 · 뺄 일을 묻는다"""
    pl = s["planning"]
    print(f"\n=== 계획 사람 검토 ({pl['round']}번째) — Planner QA 판정 {pl.get('verdict')}, 문제 {len(pl.get('issues', []))}개 (docs/PLAN.md)")
    for ln in s.get("plan", {}).get("list", []):
        print("  " + ln)
    for i in pl.get("issues", [])[:15]:
        print(f"  ! [{i['severity']}] {i['asset']}: {i['problem']}")
    dec = input("결정 (1 승인 / 2 고쳐서 다시 짜기 / 3 중단) > ").strip()
    form = {PLAN_FORM["decision"]: {"1": "승인", "2": "고쳐서 다시 짜기", "3": "중단"}.get(dec, "승인")}
    form[PLAN_FORM["drop"]] = input("뺄 일 id (쉼표로, 없으면 Enter) > ")
    if form[PLAN_FORM["decision"]] == "고쳐서 다시 짜기":
        form[PLAN_FORM["notes"]] = input("계획 고칠 점 (없으면 Enter) > ")
    return form


def ask_terminal(s: dict) -> dict:
    """명령줄 사람 검토: 검토 화면 주소를 보여 주고 결정·고칠 점을 묻는다"""
    d = s["design"]
    print(f"\n=== 사람 검토 ({d['round']}번째) — Designer QA 판정 {d.get('verdict')}, 문제 {len(d.get('issues', []))}개")
    print(f"검토 화면: {d.get('review_url')}  (에이전트 서버가 켜져 있을 때)")
    for i in d.get("issues", [])[:15]:
        print(f"  - [{i['severity']}] {i['asset']}: {i['problem']}")
    dec = input("결정 (1 승인 / 2 고쳐서 다시 만들기 / 3 중단) > ").strip()
    form = {FORM["decision"]: {"1": "승인", "2": "고쳐서 다시 만들기", "3": "중단"}.get(dec, "승인")}
    if form[FORM["decision"]] == "고쳐서 다시 만들기":
        for part in ("sprite", "animation", "sound"):
            form[FORM[part]] = input(f"{FORM[part]} (에셋 이름: 문제, 없으면 Enter) > ")
    return form
