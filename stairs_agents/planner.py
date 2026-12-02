"""Planner 에이전트.

역할 (에이전트 맵): 이번 차례에 에이전트들이 할 일을 계획으로 정리하고, Figma의 '에이전트 계획' 페이지에 올려 다른 에이전트가 읽게 한다.
짜는 법 (LangGraph 그래프 PlannerAgent.graph, LLM Parallelization — 나누어 동시에): 영역(LANES: mechanics · designer · developer · publish_qa)마다 Send로 Claude를 동시에 불러
  초안을 짠다(planner_lane_<영역>) → 합치기(planner_merge: 겹친 일을 하나로, id T1…) → 금기 검사(enforce) → 순서 맞추기(fix_order).
  영역별 응답이 없으면 한 번에 짠다(planner_plan).
규칙 (plan_rules.py): 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다. 이것을 건드리는 일은 계획에 넣지 않고 거절 목록에 남긴다.
입력: docs/GDD.md, docs/ASSET_LIST.md, 지난 QA 보고서(output/qa_out/*.json), 사람이 준 요청(--request)
출력: output/plan/plan.json (에이전트가 읽는 원본), docs/PLAN.md (Figma를 못 읽을 때 읽는 사본),
      output/plan/figma_plan.js (Figma use_figma로 '에이전트 계획' 페이지를 다시 그리는 스크립트 — stairs-planner 서브에이전트가 실행)
"""
from __future__ import annotations

import json
import shutil
import time
import operator
from typing import Annotated, TypedDict

from .llm import LLMError, ReplayClient
from .plan_rules import AGENTS, ALLOWED, AREAS, FROZEN, TABOOS, enforce, taboo_lines
from .util import Paths, extract_json, load_prompt, log, read

FIGMA_FILE = "oL362BLnqxu3MMFoKvalBw"   # 기획서 Figma 파일 (페이지: 게임 기획서 · 에이전트 맵 · 에이전트 계획)
FIGMA_PAGE = "에이전트 계획"
AGENT_LABEL = {"mechanics": "Mechanics", "designer_sprite": "Designer › Sprite", "designer_animation": "Designer › Animation",
               "designer_sound": "Designer › Sounds", "developer": "Developer", "publisher": "Publisher", "qa": "QA"}

# 재생 모드에 Planner 응답이 없을 때의 기본 계획: 얼린 영역은 그대로 두고 품질·검사만 (기획서를 따르는 일)
DEFAULT_PLAN = {
    "goal": "기획서(GDD) 그대로, 결과물의 품질과 검사를 지킨다",
    "tasks": [
        {"id": "T1", "agent": "mechanics", "title": "mechanics.json을 기획서 04와 대조", "detail": "기획서 값과 다른 곳이 있으면 보고만 한다 (값은 기획서가 정한 것)",
         "done_when": "validate() 문제 0건", "depends_on": [], "touches": ["qa"]},
        {"id": "T2", "agent": "designer_sprite", "title": "깨진 스프라이트 프레임 다시 그리기", "detail": "QA가 잘림·이음매로 지적한 프레임만, 지금 디자인(민얼굴·직급 정장 색) 그대로",
         "done_when": "sprite_real_qa · anatomy_qa 통과", "depends_on": [], "touches": ["art_quality"]},
        {"id": "T3", "agent": "designer_animation", "title": "프레임 튐·관절 분리 점검", "detail": "동작 이름과 프레임 수는 sprite_definition.json 그대로",
         "done_when": "anim_qa · joint_qa 통과", "depends_on": ["T2"], "touches": ["animation_quality"]},
        {"id": "T4", "agent": "designer_sound", "title": "효과음이 음악에 묻히지 않는지 점검", "detail": "소리의 역할(어떤 일에 나는 소리)은 그대로, 크기·구별만",
         "done_when": "sound_qa 통과", "depends_on": [], "touches": ["sound_quality"]},
        {"id": "T5", "agent": "developer", "title": "기획서와 다르게 동작하는 버그 고침", "detail": "Developer QA가 지적한 것만, CONFIG 수치는 mechanics.json 그대로",
         "done_when": "Developer QA pass · qa_physics 통과", "depends_on": ["T1"], "touches": ["bugfix"]},
        {"id": "T6", "agent": "publisher", "title": "동작 확인 후 웹 판 묶기", "detail": "Playwright 9개 항목",
         "done_when": "동작 확인 통과, zip 생성", "depends_on": ["T3", "T4", "T5"], "touches": ["build"]},
        {"id": "T7", "agent": "qa", "title": "전체 QA (run_all)", "detail": "python tools/qa/run_all.py",
         "done_when": "문제 0개", "depends_on": ["T6"], "touches": ["qa"]},
    ],
}


def plan_path(paths: Paths):
    return paths.out / "plan" / "plan.json"


def run_order(plan: dict) -> list[list[str]]:
    """depends_on으로 정한 실행 단계: 같은 단계의 일은 동시에 돌 수 있다"""
    tasks = {t["id"]: t for t in plan.get("tasks", [])}
    done, steps = set(), []
    while len(done) < len(tasks):
        ready = [i for i, t in tasks.items() if i not in done and all(d in done or d not in tasks for d in t.get("depends_on", []))]
        if not ready:   # 순환 (Planner QA가 잡는다): 남은 것을 한 단계로
            steps.append(sorted(set(tasks) - done)); break
        steps.append(ready); done |= set(ready)
    return steps


def plan_context(paths: Paths, agent: str | None = None) -> str:
    """다른 에이전트가 요청에 붙여 읽는 계획 (자기 일 + 금기). 계획이 없으면 빈 문자열."""
    from .rules_files import backup_text
    src = plan_path(paths)
    if not src.exists():
        src = paths.docs / "PLAN.md"
        if not src.exists():   # 계획이 없어도 금기는 (백업 파일 docs/rules/RULES.*에서)
            return backup_text(paths)
        text = read(src)
        if "## 금기" not in text:   # 금기 없이 읽은 계획은 쓰지 않는다
            text = backup_text(paths) + "\n\n" + text
        return "# 이번 계획 (Planner, docs/PLAN.md)\n" + text
    plan = with_taboos(json.loads(read(src)))
    mine = [t for t in plan.get("tasks", []) if agent is None or t["agent"] == agent or (agent == "designer" and t["agent"].startswith("designer"))]
    lines = ["# 이번 계획 (Planner, Figma '에이전트 계획' 페이지와 같다)", f"목표: {plan.get('goal', '')}",
             "## 금기 — 바꿀 수 없는 것 (어기는 결과물은 QA와 사람 검토에서 되돌린다)"] + [f"- {t}" for t in taboo_lines()] + ["## 네 일"]
    lines += [f"- [{t['id']}] {t['title']} — {t.get('detail', '')} (끝: {t.get('done_when', '')}, 먼저: {', '.join(t.get('depends_on', [])) or '-'})" for t in mine] or ["- 없음"]
    if plan.get("request"):
        lines += ["## 사람의 요청 (그대로 — 네 일과 함께 지킨다. 금기가 앞선다)", plan["request"]]
    return "\n".join(lines)


def with_taboos(plan: dict) -> dict:
    """계획에 금기를 늘 붙인다 (Figma · 파일 어디서 읽었든). 계획에 적힌 금기가 달라도 코드의 금기(plan_rules.TABOOS)가 이긴다"""
    return {**plan, "taboos": TABOOS, "allowed": ALLOWED}


def from_figma(read_result: dict | str) -> dict:
    """Figma '에이전트 계획' 페이지에서 읽은 것(FIGMA_READ_JS의 결과) → 계획. 금기를 붙이고 규칙 검사를 다시 한다.
    페이지의 금기 상자가 없거나 비어 있으면 그 사실을 남긴다 (taboos_on_page False) — 계획은 금기와 함께가 아니면 쓰지 않는다"""
    r = json.loads(read_result) if isinstance(read_result, str) else read_result
    data = r.get("data")
    plan = json.loads(data) if isinstance(data, str) else (data or {})
    plan = enforce({**plan, "tasks": plan.get("tasks", []), "rejected": plan.get("rejected", [])})
    plan = with_taboos(plan)
    plan["source"] = {"figma": r.get("file", FIGMA_FILE), "page": FIGMA_PAGE, "taboos_on_page": bool(r.get("taboos")),
                      "taboo_lines_on_page": len(r.get("taboos") or [])}
    return plan


def to_markdown(plan: dict) -> str:
    plan = with_taboos(plan)
    rv = plan.get("review") or {}
    out = ["# 에이전트 계획 (Planner)", "",
           f"> `python -m stairs_agents planner`가 만들고 Planner QA와 사람 검토를 거친다. 원본은 `output/plan/plan.json`, "
           f"Figma 파일 `{FIGMA_FILE}`의 '{FIGMA_PAGE}' 페이지에 같은 내용이 있다. 이 계획을 읽는 에이전트는 **금기를 함께 읽고 따른다**.", "",
           f"**목표**: {plan.get('goal', '')}", "",
           f"**상태**: {plan.get('round', 1)}번째 계획 · Planner QA {rv.get('qa_verdict', '아직')} · 사람의 결정 {DECISION_KO.get(rv.get('decision'), '아직')} · {plan.get('created', '')}", "",
           "## 금기 — 바꿀 수 없는 것", ""]
    for a, ts in TABOOS.items():
        out += [f"**{FROZEN[a].split(' — ')[0]}**", ""] + [f"- {t}" for t in ts] + [""]
    out += ["이것을 바꾸는 일은 계획에 넣지 않는다 (`plan_rules.py`가 빼고 '거절한 일'에 남긴다). 사람의 고칠 점도 금기를 넘지 못한다.", "",
            "## 해도 되는 것", ""] + [f"- {t}" for t in ALLOWED] + ["", "## 흐름", "", "Planner → Planner QA → **사람 검토**(승인 · 고쳐서 다시 짜기 · 중단) → Mechanics → "
            "(Designer: Sprite ∥ Sounds → Animation → Designer QA → **사람 검토**) ∥ (Developer → Developer QA) → Publisher → 화면 대조 QA", "",
            "## 실행 순서", ""]
    by = {t["id"]: t for t in plan["tasks"]}
    out += [f"{i}. " + " · ".join(f"{x} {by[x]['title']}" for x in step) + (" (동시)" if len(step) > 1 else "") for i, step in enumerate(run_order(plan), 1)]
    out.append("")
    for a in AGENTS:
        ts = [t for t in plan["tasks"] if t["agent"] == a]
        if not ts:
            continue
        out += [f"## {AGENT_LABEL[a]}", "", "| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |", "|---|---|---|---|---|---|"]
        out += [f"| {t['id']} | {t['title']} | {t.get('detail', '')} | {t.get('done_when', '')} | {', '.join(t.get('depends_on', [])) or '-'} | {', '.join(t['touches'])} |" for t in ts]
        out.append("")
    if plan.get("rejected"):
        out += ["## 거절한 일 (금기 위반)", ""]
        out += [f"- {t.get('title', '')} ({t.get('agent', '?')}): " + " / ".join(t["why"]) for t in plan["rejected"]]
        out.append("")
    if plan.get("dropped"):
        out += ["## 사람이 뺀 일", ""]
        out += [f"- {t.get('id', '')} {t.get('title', '')} ({t.get('agent', '?')})" for t in plan["dropped"]]
        out.append("")
    if rv:
        out += ["## 검토", "", f"- Planner QA 판정: {rv.get('qa_verdict', '-')} · 사람의 결정: {DECISION_KO.get(rv.get('decision'), rv.get('decision', '-'))} ({rv.get('round', 1)}번째 계획)"]
        if rv.get("notes"):
            out.append(f"- 사람의 고칠 점: {rv['notes']}")
        out.append("")
    return "\n".join(out)


DECISION_KO = {"approve": "승인", "revise": "고쳐서 다시 짜기", "stop": "중단"}


def figma_script(plan: dict) -> str:
    """use_figma에 그대로 넘기는 스크립트: '에이전트 계획' 페이지를 비우고 상태 · 금기 · 해도 되는 것 · 흐름 · 실행 순서 · 에이전트별 할 일 ·
    검토 기록 · 계획 데이터(JSON, 금기 포함 — 에이전트가 Figma에서 읽는 것)를 다시 그린다"""
    plan = with_taboos(plan)
    rv = plan.get("review") or {}
    by = {t["id"]: t for t in plan["tasks"]}
    names = {a: FROZEN[a].split(" — ")[0] for a in FROZEN}
    data = {"page": FIGMA_PAGE, "goal": plan.get("goal", ""), "stamp": plan.get("created", ""),
            "status": f"{plan.get('round', 1)}번째 계획 · Planner QA {rv.get('qa_verdict', '아직')} · 사람의 결정 {DECISION_KO.get(rv.get('decision'), '아직')}"
                      + (f" · 사람의 고칠 점: {rv['notes']}" if rv.get("notes") else ""),
            "taboos": [{"area": names[a], "lines": ts} for a, ts in TABOOS.items()], "allowed": ALLOWED,
            "flow": ["Planner", "Planner QA", "사람 검토", "Mechanics", "Designer ∥ Developer", "Designer QA · 사람 검토 ∥ Developer QA", "Publisher", "화면 대조 QA"],
            "order": [" · ".join(f"{x} {by[x]['title']}" for x in step) + ("  (동시)" if len(step) > 1 else "") for step in run_order(plan)],
            "cols": [{"agent": AGENT_LABEL[a], "tasks": [t for t in plan["tasks"] if t["agent"] == a]} for a in AGENTS],
            "rejected": [f"{t.get('title', '')} ({t.get('agent', '')}): " + " / ".join(t["why"]) for t in plan.get("rejected", [])],
            "dropped": [f"{t.get('id', '')} {t.get('title', '')} ({t.get('agent', '')})" for t in plan.get("dropped", [])],
            "machine": json.dumps({k: plan[k] for k in ("goal", "tasks", "rejected", "dropped", "review", "round", "created", "taboos", "allowed") if k in plan},
                                  ensure_ascii=False)}
    return FIGMA_JS.replace("__DATA__", json.dumps(data, ensure_ascii=False))


# Figma에서 계획을 읽는 스크립트 (use_figma): 계획 데이터와 금기 상자를 함께 돌려준다 → from_figma()
FIGMA_READ_JS = r"""const page = figma.root.children.find(p => p.name === "__PAGE__");
if (!page) return { error: "페이지 없음" };
await figma.setCurrentPageAsync(page);
const data = page.findOne(n => n.type === "TEXT" && n.name === "plan.json (에이전트가 읽는 것)");
const tab = page.findOne(n => n.type === "FRAME" && n.name === "금기 (Taboos)");
const taboos = tab ? tab.findAll(n => n.type === "TEXT" && n.name === "금기 줄").map(n => n.characters) : [];
return { file: figma.fileKey, data: data ? data.characters : null, taboos };
""".replace("__PAGE__", FIGMA_PAGE)


FIGMA_JS = r"""const D = __DATA__;
const F = n => ({ family: "Noto Sans KR", style: n });
for (const s of ["Regular", "Bold", "Black"]) await figma.loadFontAsync(F(s));
let page = figma.root.children.find(p => p.name === D.page);
if (!page) { page = figma.createPage(); page.name = D.page; }
await figma.setCurrentPageAsync(page);
for (const n of [...page.children]) n.remove();
const rgb = h => ({ r: parseInt(h.slice(1, 3), 16) / 255, g: parseInt(h.slice(3, 5), 16) / 255, b: parseInt(h.slice(5, 7), 16) / 255 });
const W = 1880;
// 자동 배치 틀: 너비는 고정 또는 부모를 채움, 높이는 내용만큼 (resize를 먼저 하고 크기 방식을 뒤에 — resize가 높이를 고정해 버린다)
function frame(parent, name, dir, opt = {}) {
  const f = figma.createFrame(); f.name = name; f.layoutMode = dir;
  f.itemSpacing = opt.gap ?? 10; const p = opt.pad ?? 20; f.paddingTop = f.paddingBottom = f.paddingLeft = f.paddingRight = p;
  f.fills = opt.fill ? [{ type: "SOLID", color: rgb(opt.fill) }] : [];
  if (opt.stroke) { f.strokes = [{ type: "SOLID", color: rgb(opt.stroke) }]; f.strokeWeight = opt.sw ?? 2; }
  f.cornerRadius = opt.r ?? 10;
  if (parent) parent.appendChild(f);
  if (opt.w) { f.resize(opt.w, 100); f.layoutSizingHorizontal = "FIXED"; }
  else if (parent && parent.layoutMode) f.layoutSizingHorizontal = opt.hug ? "HUG" : "FILL";
  f.layoutSizingVertical = "HUG";
  return f;
}
function txt(parent, s, size, style, color, opt = {}) {
  const t = figma.createText(); t.fontName = F(style); t.fontSize = size; t.characters = String(s);
  t.fills = [{ type: "SOLID", color: rgb(color) }]; if (opt.name) t.name = opt.name;
  t.lineHeight = { value: Math.round(size * 1.45), unit: "PIXELS" };
  parent.appendChild(t);
  if (opt.hug) t.textAutoResize = "WIDTH_AND_HEIGHT"; else { t.layoutSizingHorizontal = "FILL"; t.textAutoResize = "HEIGHT"; }
  return t;
}
const INK = "#1E1F22", MUTED = "#5A5F66", RED = "#A13D3D", OLIVE = "#8A9A5B", CREAM = "#E8E6DF";
const root = frame(null, "에이전트 계획 (Planner)", "VERTICAL", { fill: CREAM, pad: 40, gap: 24, r: 0 });
root.resize(W + 80, 100); root.layoutSizingHorizontal = "FIXED"; root.layoutSizingVertical = "HUG"; root.x = 0; root.y = 0;
page.appendChild(root);
// 머리말
const head = frame(root, "머리말", "VERTICAL", { pad: 0, gap: 6 });
txt(head, "에이전트 계획 — Planner", 40, "Black", INK);
txt(head, "목표: " + D.goal, 20, "Bold", INK);
txt(head, D.status + "   ·   " + D.stamp, 16, "Regular", MUTED);
txt(head, "이 페이지를 읽는 에이전트는 아래 '금기'를 계획과 함께 읽고 따른다. 계획 데이터(맨 아래 plan.json)에도 금기가 들어 있다.", 16, "Regular", RED);
// 금기
const tab = frame(root, "금기 (Taboos)", "VERTICAL", { fill: "#F6E3E3", stroke: RED, sw: 3, pad: 24, gap: 14 });
txt(tab, "금기 — 바꿀 수 없는 것 (이것을 바꾸는 일은 계획에 넣지 않고, 사람의 고칠 점도 넘지 못한다)", 22, "Black", RED);
const tcols = frame(tab, "금기 세 영역", "HORIZONTAL", { pad: 0, gap: 16 });
for (const a of D.taboos) {
  const c = frame(tcols, a.area, "VERTICAL", { fill: "#FFFFFF", stroke: RED, pad: 16, gap: 8 }); c.layoutSizingHorizontal = "FILL";
  txt(c, "✕ " + a.area, 18, "Bold", RED);
  for (const l of a.lines) txt(c, "· " + l, 14, "Regular", INK, { name: "금기 줄" });
}
// 해도 되는 것 + 흐름
const row1 = frame(root, "해도 되는 것 · 흐름", "HORIZONTAL", { pad: 0, gap: 16 });
const ok = frame(row1, "해도 되는 것", "VERTICAL", { fill: "#EEF1E6", stroke: OLIVE, pad: 20, gap: 8 }); ok.layoutSizingHorizontal = "FILL";
txt(ok, "○ 해도 되는 것 (기획서를 그대로 따르는 일)", 18, "Bold", "#4F5B2E");
for (const l of D.allowed) txt(ok, "· " + l, 14, "Regular", INK);
const fl = frame(row1, "흐름", "VERTICAL", { fill: "#FFFFFF", stroke: MUTED, pad: 20, gap: 10 }); fl.layoutSizingHorizontal = "FILL";
txt(fl, "흐름 (사람이 두 번 끼어든다)", 18, "Bold", INK);
const chips = frame(fl, "흐름 단계", "HORIZONTAL", { pad: 0, gap: 6 }); chips.layoutWrap = "WRAP"; chips.counterAxisSpacing = 6;
D.flow.forEach((s, i) => {
  const human = s.includes("사람");
  const ch = frame(chips, s, "HORIZONTAL", { fill: human ? "#F6E3E3" : CREAM, stroke: human ? RED : MUTED, pad: 8, r: 14, hug: true });
  txt(ch, s, 13, human ? "Bold" : "Regular", human ? RED : INK, { hug: true });
  if (i < D.flow.length - 1) txt(chips, "→", 14, "Bold", MUTED, { hug: true });
});
txt(fl, "사람 검토: 승인 → 다음으로 · 고쳐서 다시 짜기 → Planner(사람의 고칠 점 + Planner QA 고칠 점) · 중단 → 끝. 뺄 일은 승인 때 바로 뺀다.", 13, "Regular", MUTED);
// 실행 순서
const ord = frame(root, "실행 순서", "VERTICAL", { fill: "#FFFFFF", stroke: MUTED, pad: 20, gap: 6 });
txt(ord, "실행 순서 (depends_on대로 — 같은 줄은 동시에)", 18, "Bold", INK);
D.order.forEach((s, i) => txt(ord, (i + 1) + ".  " + s, 14, "Regular", INK));
// 에이전트별 할 일
txt(root, "에이전트별 할 일", 22, "Black", INK);
const cols = frame(root, "에이전트별 할 일", "HORIZONTAL", { pad: 0, gap: 12 });
for (const c of D.cols) {
  const col = frame(cols, c.agent, "VERTICAL", { fill: "#FFFFFF", stroke: MUTED, pad: 12, gap: 10 }); col.layoutSizingHorizontal = "FILL";
  txt(col, c.agent, 16, "Bold", INK);
  if (!c.tasks.length) txt(col, "이번엔 할 일 없음", 12, "Regular", MUTED);
  for (const t of c.tasks) {
    const card = frame(col, t.id + " " + t.title, "VERTICAL", { fill: "#EEF1E6", stroke: OLIVE, pad: 10, gap: 4, r: 8 });
    txt(card, t.id + "  " + t.title, 14, "Bold", INK);
    if (t.detail) txt(card, t.detail, 12, "Regular", INK);
    txt(card, "끝: " + (t.done_when || "-"), 12, "Bold", "#4F5B2E");
    txt(card, "먼저: " + ((t.depends_on || []).join(", ") || "-"), 11, "Regular", MUTED);
    txt(card, "영역: " + t.touches.join(", "), 11, "Regular", MUTED);
  }
}
// 거절 · 뺀 일 · 계획 데이터
if (D.rejected.length || D.dropped.length) {
  const rj = frame(root, "거절 · 뺀 일", "VERTICAL", { fill: "#FFFFFF", stroke: RED, pad: 20, gap: 6 });
  txt(rj, "거절한 일 (금기 위반) · 사람이 뺀 일", 18, "Bold", RED);
  for (const r of D.rejected) txt(rj, "✕ " + r, 13, "Regular", INK);
  for (const r of D.dropped) txt(rj, "− " + r, 13, "Regular", INK);
}
const mc = frame(root, "계획 데이터", "VERTICAL", { fill: "#FFFFFF", stroke: MUTED, pad: 16, gap: 6 });
txt(mc, "계획 데이터 — 에이전트가 Figma에서 읽는 것 (금기 포함, stairs_agents.planner.from_figma)", 14, "Bold", MUTED);
txt(mc, D.machine, 9, "Regular", MUTED, { name: "plan.json (에이전트가 읽는 것)" });
const all = root.findAll(() => true);
return { page: page.id, root: root.id, w: Math.round(root.width), h: Math.round(root.height), nodes: all.length,
         flat: all.filter(n => n.type === "FRAME" && n.height < 24).map(n => n.name).slice(0, 10) };
"""


def save_plan(paths: Paths, plan: dict) -> dict:
    """plan.json · docs/PLAN.md · figma_plan.js를 한꺼번에 쓴다 (사람이 고친 계획도 이것으로)"""
    out = paths.out / "plan"; out.mkdir(parents=True, exist_ok=True)
    plan["created"] = time.strftime("%Y-%m-%d %H:%M")
    plan["figma"] = {"file": FIGMA_FILE, "page": FIGMA_PAGE}
    plan = with_taboos(plan)   # plan.json에도 금기를 (어디서 읽든 계획과 금기가 함께)
    (out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "figma_plan.js").write_text(figma_script(plan), encoding="utf-8")
    (out / "figma_read.js").write_text(FIGMA_READ_JS, encoding="utf-8")
    from .rules_files import write_rules
    write_rules(paths)   # 금기와 규칙 백업: docs/rules/RULES.txt · .docx · .xlsx (Figma를 못 읽을 때)   # Figma에서 읽기 (결과 → from_figma: 금기가 늘 붙는다)
    md = to_markdown(plan)
    (out / "PLAN.md").write_text(md, encoding="utf-8")
    if paths.out.resolve() == (paths.root / "output").resolve():   # 기본 출력 폴더일 때만 저장소의 docs/PLAN.md를 (시험·다른 출력은 건드리지 않음)
        (paths.docs / "PLAN.md").write_text(md, encoding="utf-8")
    return plan


# ---------------------------------------------------------------- 나란히 짜기 (LLM Parallelization: sectioning)
# 영역(lane)마다 Claude를 한 번씩 동시에 불러 그 에이전트들의 일만 짜게 하고(planner_lane_<lane>),
# 합치기(planner_merge)가 겹친 일을 하나로 하고 id를 T1…로 다시 매긴다. 순서(depends_on)는 마지막에 코드(fix_order)가 맞춘다.
LANES = {
    "mechanics": ["mechanics"],
    "designer": ["designer_sprite", "designer_animation", "designer_sound"],
    "developer": ["developer"],
    "publish_qa": ["publisher", "qa"],
}
RANK = {"mechanics": 0, "designer_sprite": 0, "designer_sound": 0, "developer": 0, "designer_animation": 1, "publisher": 2, "qa": 3}
AFTER = {"designer_animation": ["designer_sprite"], "publisher": ["designer_sprite", "designer_animation", "designer_sound", "developer"],
         "qa": ["publisher"]}   # qa_planner.AFTER와 같다: 이 에이전트의 일은 (있으면) 저 에이전트들의 일 뒤에


def _merge_dicts(a: dict, b: dict) -> dict:
    return {**(a or {}), **(b or {})}


class PlanState(TypedDict, total=False):
    """Planner 그래프의 상태. drafts · failed는 동시에 도는 lane 노드가 함께 쓰므로 합치는 법(reducer)을 단다"""
    base: str
    sfx: str
    system: str
    lane: str
    drafts: Annotated[dict, _merge_dicts]
    failed: Annotated[list, operator.add]
    raw: dict
    how: str
    plan: dict


import re as _re
CHECKER = _re.compile(r"(검사기|검사 ?(추가|파일|정리|기준)|오탐|시험 추가|QA 도구)")


def is_checker_task(t: dict) -> bool:
    """검사기를 고치는 QA 일 — 그 검사기로 확인하는 일보다 먼저 돌아야 하므로 'QA는 Publisher 뒤' 순서에서 뺀다
    (최종 QA · 화면 QA처럼 결과물을 보는 QA 일만 Publisher 뒤)"""
    if t.get("agent") != "qa" or _re.search(r"(최종|전체|재검사|재실행)", t.get("title", "")):
        return False
    return bool(CHECKER.search(f"{t.get('title', '')} {t.get('detail', '')[:80]}"))


def rank_of(t: dict) -> int:
    return 0 if is_checker_task(t) else RANK.get(t.get("agent"), 0)


def fix_order(plan: dict) -> dict:
    """depends_on을 에이전트 순서대로 맞춘다 (Sprite → Animation, Designer·Developer → Publisher → QA).
    거꾸로 가리키는 것(예: Publisher 일이 QA 일을 기다림)은 빼서 순환을 끊고, 빠진 선행 일을 넣는다."""
    tasks = plan.get("tasks", [])
    by = {t.get("id"): t for t in tasks}
    for t in tasks:
        r = rank_of(t)
        deps = [d for d in t.get("depends_on", []) if d in by and d != t.get("id") and rank_of(by[d]) <= r]
        if not is_checker_task(t):
            for o in tasks:
                if o.get("agent") in AFTER.get(t.get("agent"), []) and not is_checker_task(o) and o.get("id") not in deps and o.get("id") != t.get("id"):
                    deps.append(o["id"])
        t["depends_on"] = deps
    return plan


def _lane_ask(base: str, lane: str, agents: list) -> str:
    return (base + f"\n\n# 이번에 네가 맡은 영역: {lane}\n"
            f"아래 에이전트의 일만 짠다: {', '.join(agents)}. 다른 에이전트의 일은 쓰지 않는다 (다른 영역은 동시에 따로 짠다).\n"
            f"id는 {lane}-1, {lane}-2 … 로 쓰고, depends_on에는 이 영역 안의 id만 쓴다 (영역 사이 순서는 합칠 때 맞춘다).\n"
            "맡은 에이전트에 할 일이 없으면 tasks를 비운다. 출력 형식은 같다 (goal, tasks, rejected).")


MERGE_ASK = ("# 합치기\n위는 영역마다 따로 짠 계획 초안이다. 하나의 계획으로 합쳐라.\n"
             "- 겹치거나 같은 일을 하는 것은 하나로 합친다. 지어낸 일을 더하지 않는다.\n"
             "- id를 T1, T2 … 로 다시 매기고, depends_on도 새 id로 바꾼다. 영역 사이 순서도 적는다 "
             "(Animation은 Sprite 뒤, Publisher는 Designer·Developer 뒤, QA는 Publisher 뒤).\n"
             "- 초안의 rejected는 모두 남긴다. goal은 한 줄로 다시 쓴다.\n"
             "출력 형식은 같다 (goal, tasks, rejected).")


def concat_drafts(drafts: dict) -> dict:
    """합치기 응답이 없을 때: 영역별 초안을 차례로 이어 붙이고 id를 T1…로 다시 매긴다"""
    tasks, rejected, goals, new_id = [], [], [], {}
    for lane, d in drafts.items():
        goals += [d["goal"]] if d.get("goal") else []
        rejected += d.get("rejected", [])
        for t in d.get("tasks", []):
            new_id[(lane, t.get("id"))] = f"T{len(tasks) + 1}"
            tasks.append({**t, "id": f"T{len(tasks) + 1}", "_lane": lane})
    for t in tasks:
        t["depends_on"] = [new_id[(t["_lane"], x)] for x in t.get("depends_on", []) if (t["_lane"], x) in new_id]
        t.pop("_lane")
    return {"goal": " · ".join(goals[:2]) or "이번 차례의 계획", "tasks": tasks, "rejected": rejected}


def drop_tasks(plan: dict, ids) -> dict:
    """사람이 뺀 일: tasks에서 빼서 dropped로 (다른 일의 depends_on에서도 뺀다)"""
    ids = {str(i).strip() for i in ids if str(i).strip()}
    keep = [t for t in plan["tasks"] if t.get("id") not in ids]
    gone = [t for t in plan["tasks"] if t.get("id") in ids]
    for t in keep:
        t["depends_on"] = [d for d in t.get("depends_on", []) if d not in ids]
    return {**plan, "tasks": keep, "dropped": plan.get("dropped", []) + [{**t, "why": ["사람 검토에서 뺌"]} for t in gone]}


class PlannerAgent:
    name = "planner"

    def __init__(self, llm, paths: Paths):
        self.llm, self.paths = llm, paths

    def _context(self, request: str) -> str:
        p = self.paths
        parts = ["# 기획서 (GDD)\n" + read(p.docs / "GDD.md"), "# 공통 에셋 목록 (ASSET_LIST)\n" + read(p.docs / "ASSET_LIST.md")]
        qa = p.out / "qa_out"
        if qa.exists():
            for f in [f for f in sorted(qa.glob("*_qa.json")) if f.name != "planner_qa.json"][:8]:
                parts.append(f"# 지난 QA 보고서 ({f.name})\n" + read(f)[:6000])
        parts.append("# 금기 — 바꿀 수 없는 것 (이것을 바꾸는 일은 계획에 넣지 않는다)\n" + "\n".join(f"- {t}" for t in taboo_lines()))
        parts.append("# 해도 되는 것\n" + "\n".join(f"- {t}" for t in ALLOWED))
        parts.append("# 영역 (touches에 쓰는 이름)\n" + "\n".join(f"- {k}: {v}" for k, v in AREAS.items()))
        parts.append("# 에이전트 (agent에 쓰는 이름)\n" + ", ".join(AGENTS))
        if request:
            parts.append("# 사람의 요청\n" + request)
        return "\n\n".join(parts)

    def graph(self):
        """Planner의 LangGraph 그래프 (LLM Parallelization — 나누어 동시에):
            START ─Send×4→ lane (영역마다 초안, 동시에) → collect ─┬ 모두 됨 → merge (합치기) ─┐
                                                                └ 하나라도 실패 → single (한 번에) ─┴→ order (금기 검사 · 순서) → END"""
        from langgraph.graph import END, START, StateGraph
        from langgraph.types import Send
        llm, name = self.llm, self.name

        def lane(st: dict) -> dict:
            ln = st["lane"]
            try:
                d = extract_json(llm.complete(name, f"lane_{ln}{st['sfx']}", st["system"], _lane_ask(st["base"], ln, LANES[ln])))
            except (LLMError, ValueError) as e:
                if not isinstance(llm, ReplayClient):
                    log.warning("[Planner] 영역 %s 초안 실패: %s", ln, str(e)[:120])
                return {"failed": [ln]}
            d["tasks"] = [t for t in d.get("tasks", []) if t.get("agent") in LANES[ln]]   # 영역 밖 에이전트의 일은 버린다
            return {"drafts": {ln: d}}

        def collect(st: dict) -> dict:
            if not st.get("failed"):
                log.info("[Planner] 영역별 초안 (동시에 %d개): %s", len(st["drafts"]),
                         ", ".join(f"{k} {len(v.get('tasks', []))}개" for k, v in st["drafts"].items()))
            return {}

        def merge(st: dict) -> dict:
            drafts = {k: st["drafts"][k] for k in LANES if k in st["drafts"]}
            ask = st["base"] + "\n\n# 영역별 초안\n" + json.dumps(drafts, ensure_ascii=False, indent=1) + "\n\n" + MERGE_ASK
            try:
                raw = extract_json(llm.complete(name, f"merge{st['sfx']}", st["system"], ask))
            except (LLMError, ValueError) as e:   # 합치기 응답이 없으면 코드로 이어 붙인다
                log.warning("[Planner] 합치기 응답 없음, 초안을 이어 붙임: %s", str(e)[:120])
                raw = concat_drafts(drafts)
            return {"raw": raw, "how": "parallel"}

        def single(st: dict) -> dict:
            if not isinstance(llm, ReplayClient):
                log.warning("[Planner] 영역별 초안이 다 오지 않아 한 번에 짠다 (실패: %s)", ", ".join(st.get("failed", [])))
            try:
                raw = extract_json(llm.complete(name, "plan" + st["sfx"], st["system"], st["base"] + "\n\n위 근거로 이번 차례의 계획을 JSON으로 써라."))
            except LLMError as e:
                if not isinstance(llm, ReplayClient):
                    raise
                log.warning("[Planner] 재생 응답이 없어 기본 계획을 씀: %s", e)
                raw = json.loads(json.dumps(DEFAULT_PLAN))
            return {"raw": raw, "how": "single"}

        def order(st: dict) -> dict:
            return {"plan": fix_order(enforce(st["raw"]))}

        g = StateGraph(PlanState)
        for n, f in (("lane", lane), ("collect", collect), ("merge", merge), ("single", single), ("order", order)):
            g.add_node(n, f)
        g.add_conditional_edges(START, lambda st: [Send("lane", {**st, "lane": ln}) for ln in LANES], ["lane"])
        g.add_edge("lane", "collect")
        g.add_conditional_edges("collect", lambda st: "single" if st.get("failed") else "merge", ["merge", "single"])
        g.add_edge("merge", "order"); g.add_edge("single", "order"); g.add_edge("order", END)
        return g.compile()

    def run(self, request: str = "", feedback: str | None = None, round_no: int = 1, drop: list | None = None) -> dict:
        """feedback: Planner QA · 사람 검토가 돌려준 고칠 점. drop: 사람이 뺀 일의 id (다시 짠 계획에서도 뺀다)
        짜는 법: LangGraph 그래프(self.graph) — 영역별 초안을 동시에(Send) → 합치기 → 금기 검사(enforce) → 순서 맞추기(fix_order).
        영역별 응답이 다 오지 않으면(재생 파일이 없을 때 등) 한 번에 짠다(planner_plan)."""
        t0 = time.time()
        out = self.paths.out / "plan"
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        base = self._context(request)
        if feedback:
            base += "\n\n" + feedback
        sfx = f"_r{round_no}" if round_no > 1 else ""
        res = self.graph().invoke({"base": base, "sfx": sfx, "system": load_prompt(self.paths, "planner")})
        plan = res["plan"]
        plan["round"] = round_no
        plan["how"] = res["how"]
        if request:
            plan["request"] = request   # 다른 에이전트도 사람의 요청을 그대로 읽는다 (plan_context)
        if drop:
            plan = drop_tasks(plan, drop)
        save_plan(self.paths, plan)
        for r in plan["rejected"]:
            log.warning("[Planner] 거절: %s — %s", r.get("title"), " / ".join(r["why"]))
        log.info("[Planner] 완료: 일 %d개, 거절 %d개 (%.1f초) → output/plan/plan.json, docs/PLAN.md, Figma '%s'",
                 len(plan["tasks"]), len(plan["rejected"]), time.time() - t0, FIGMA_PAGE)
        return plan
