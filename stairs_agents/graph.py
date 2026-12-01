"""에이전트 파이프라인을 LangGraph 꼴의 상태 그래프로 (n8n 워크플로 tools/n8n/stairs_design_loop.json의 원본).

LangGraph처럼:
  - 상태(state): 노드 사이를 오가는 JSON 하나. 노드는 state를 받아 새 state를 돌려준다 (node(ctx, state) -> state).
  - 간선(EDGES): 다음 노드. 조건 간선(CONDITIONAL): 라우터 함수가 고른 이름으로 간다 (QA 판정·사람의 결정).
  - 끼어들기(INTERRUPTS): 사람이 검토할 때까지 멈추는 노드 — Designer QA 뒤의 human_review (Human in the loop).
  - 갈래(fan-out)와 합류(JOIN): mechanics 뒤에 디자인 갈래와 개발 갈래가 동시에, 둘 다 끝나면 publisher.

맨 앞: init → plan(Planner: 계획 → plan.json · docs/PLAN.md · Figma '에이전트 계획') → mechanics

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
    p = PlannerAgent(ctx.llm, ctx.paths).run(s.get("request", ""))
    s["plan"] = {"tasks": len(p["tasks"]), "rejected": [r.get("title") for r in p["rejected"]], "figma": p["figma"]}
    return _log(s, "plan", tasks=len(p["tasks"]), rejected=len(p["rejected"]))


def node_mechanics(ctx, s):
    from .mechanics import MechanicsAgent
    r = MechanicsAgent(ctx.llm, ctx.paths).run()
    s["mechanics"] = {"problems": r.get("problems", []), "skipped": r.get("skipped", False)}
    return _log(s, "mechanics")


def node_design(ctx, s):
    d = s.setdefault("design", {}); d.setdefault("round", 1)
    m = ctx.make_designer().run(feedback=d.get("next_feedback") or None, round_no=d["round"])
    d["summary"] = {"sprites": len(m.get("sprites", {})), "images": len(m.get("images", {})), "sounds": len(m.get("sounds", {})),
                    "problems": m.get("problems", [])[:20], "art": m.get("art", "spec"), "pixellab": m.get("pixellab")}
    return _log(s, "design", round=d["round"])


def node_design_qa(ctx, s):
    from .qa import feedback_text
    from .qa_designer import DesignerQAAgent
    from .review import form_html
    d = s["design"]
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


def node_developer(ctx, s):
    from .developer import DeveloperAgent
    v = s.setdefault("dev", {}); v.setdefault("round", 1)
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
    s["result"] = "stopped" if s.get("design", {}).get("route") == "stop" else "done"
    out = {k: v for k, v in s.items() if k != "design"} | {"design": {k: v for k, v in s.get("design", {}).items() if k != "review_html"}}
    write_json(ctx.paths.out / "graph_runs" / f"{s['run_id']}.json", out)
    return _log(s, "finish", result=s["result"])


def _log(s, node, **kw):
    s.setdefault("log", []).append({"node": node, "t": time.strftime("%H:%M:%S"), **kw})
    log.info("[그래프] %s %s", node, " ".join(f"{k}={v}" for k, v in kw.items()))
    return s


NODES = {"init": node_init, "plan": node_plan, "mechanics": node_mechanics, "design": node_design, "design_qa": node_design_qa,
         "human_review": node_human_review, "developer": node_developer, "developer_qa": node_developer_qa,
         "publisher": node_publisher, "screens_qa": node_screens_qa, "finish": node_finish}
INTERRUPTS = {"human_review"}
EDGES = [(START, "init"), ("init", "plan"), ("plan", "mechanics"), ("mechanics", "design"), ("mechanics", "developer"),   # 갈래 둘
         ("design", "design_qa"), ("design_qa", "human_review"), ("developer", "developer_qa"),
         (JOIN, "publisher"), ("publisher", "screens_qa"), ("screens_qa", "finish"), ("finish", END)]
CONDITIONAL = {"human_review": (lambda s: s["design"]["route"], {"approve": JOIN, "revise": "design", "stop": "finish"}),
               "developer_qa": (lambda s: s["dev"]["route"], {"pass": JOIN, "revise": "developer"})}
BRANCHES = {"design": ["design", "design_qa", "human_review"], "dev": ["developer", "developer_qa"]}   # JOIN이 기다리는 두 갈래


def run(ctx: Context, state: dict | None = None, human=None) -> dict:
    """n8n 없이 그래프를 돈다. human(state) -> 양식 답(dict): 끼어들기 노드에서 사람에게 묻는 함수 (명령줄 입력, 시험의 자동 답)"""
    s = node_init(ctx, state or {})
    s = node_mechanics(ctx, node_plan(ctx, s))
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
