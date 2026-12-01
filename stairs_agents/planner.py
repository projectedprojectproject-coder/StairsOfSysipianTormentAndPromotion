"""Planner 에이전트.

역할 (에이전트 맵): 이번 차례에 에이전트들이 할 일을 계획으로 정리하고, Figma의 '에이전트 계획' 페이지에 올려 다른 에이전트가 읽게 한다.
규칙 (plan_rules.py): 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다. 이것을 건드리는 일은 계획에 넣지 않고 거절 목록에 남긴다.
입력: docs/GDD.md, docs/ASSET_LIST.md, 지난 QA 보고서(output/qa_out/*.json), 사람이 준 요청(--request)
출력: output/plan/plan.json (에이전트가 읽는 원본), docs/PLAN.md (Figma를 못 읽을 때 읽는 사본),
      output/plan/figma_plan.js (Figma use_figma로 '에이전트 계획' 페이지를 다시 그리는 스크립트 — stairs-planner 서브에이전트가 실행)
"""
from __future__ import annotations

import json
import shutil
import time

from .llm import LLMError, ReplayClient
from .plan_rules import AGENTS, AREAS, FROZEN, enforce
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


def plan_context(paths: Paths, agent: str | None = None) -> str:
    """다른 에이전트가 요청에 붙여 읽는 계획 (자기 일 + 얼린 규칙). 계획이 없으면 빈 문자열."""
    src = plan_path(paths)
    if not src.exists():
        src = paths.docs / "PLAN.md"
        if not src.exists():
            return ""
        return "# 이번 계획 (Planner, docs/PLAN.md)\n" + read(src)
    plan = json.loads(read(src))
    mine = [t for t in plan.get("tasks", []) if agent is None or t["agent"] == agent or (agent == "designer" and t["agent"].startswith("designer"))]
    lines = ["# 이번 계획 (Planner, Figma '에이전트 계획' 페이지와 같다)", f"목표: {plan.get('goal', '')}",
             "## 바꿀 수 없는 것 (규칙)"] + [f"- {v}" for v in FROZEN.values()] + ["## 네 일"]
    lines += [f"- [{t['id']}] {t['title']} — {t.get('detail', '')} (끝: {t.get('done_when', '')})" for t in mine] or ["- 없음"]
    return "\n".join(lines)


def to_markdown(plan: dict) -> str:
    out = ["# 에이전트 계획 (Planner)", "",
           f"> `python -m stairs_agents planner`가 만든다. 원본은 `output/plan/plan.json`, Figma 파일 `{FIGMA_FILE}`의 '{FIGMA_PAGE}' 페이지에 같은 내용이 있다.", "",
           f"**목표**: {plan.get('goal', '')}", "", "## 바꿀 수 없는 것 (규칙)", ""]
    out += [f"- **{k}** — {v}" for k, v in FROZEN.items()]
    out += ["", "이것을 건드리는 일은 계획에 넣지 않는다 (아래 '거절한 일'). 기획서·mechanics.json·CUTSCENES를 그대로 따르는 일은 괜찮다.", ""]
    for a in AGENTS:
        ts = [t for t in plan["tasks"] if t["agent"] == a]
        if not ts:
            continue
        out += [f"## {AGENT_LABEL[a]}", "", "| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |", "|---|---|---|---|---|---|"]
        out += [f"| {t['id']} | {t['title']} | {t.get('detail', '')} | {t.get('done_when', '')} | {', '.join(t.get('depends_on', [])) or '-'} | {', '.join(t['touches'])} |" for t in ts]
        out.append("")
    if plan.get("rejected"):
        out += ["## 거절한 일 (규칙 위반)", ""]
        out += [f"- {t.get('title', '')} ({t.get('agent', '?')}): " + " / ".join(t["why"]) for t in plan["rejected"]]
        out.append("")
    if plan.get("dropped"):
        out += ["## 사람이 뺀 일", ""]
        out += [f"- {t.get('id', '')} {t.get('title', '')} ({t.get('agent', '?')})" for t in plan["dropped"]]
        out.append("")
    if plan.get("review"):
        r = plan["review"]
        out += ["## 검토", "", f"- Planner QA 판정: {r.get('qa_verdict', '-')} · 사람의 결정: {r.get('decision', '-')} ({r.get('round', 1)}번째 계획)"]
        if r.get("notes"):
            out.append(f"- 사람의 고칠 점: {r['notes']}")
        out.append("")
    return "\n".join(out)


def figma_script(plan: dict) -> str:
    """use_figma에 그대로 넘기는 스크립트: '에이전트 계획' 페이지를 비우고 규칙 상자 + 에이전트별 열 + 거절 목록을 그린다"""
    data = json.dumps({"page": FIGMA_PAGE, "goal": plan.get("goal", ""), "frozen": list(FROZEN.values()),
                       "cols": [{"agent": AGENT_LABEL[a], "tasks": [t for t in plan["tasks"] if t["agent"] == a]} for a in AGENTS],
                       "rejected": [{"title": t.get("title", ""), "agent": t.get("agent", ""), "why": t["why"]} for t in plan.get("rejected", [])],
                       "stamp": plan.get("created", "")}, ensure_ascii=False)
    return FIGMA_JS.replace("__DATA__", data)


FIGMA_JS = r"""const D = __DATA__;
const F = n => ({ family: "Noto Sans KR", style: n });
for (const s of ["Regular", "Bold", "Black"]) await figma.loadFontAsync(F(s));
let page = figma.root.children.find(p => p.name === D.page);
if (!page) { page = figma.createPage(); page.name = D.page; }
await figma.setCurrentPageAsync(page);
for (const n of [...page.children]) n.remove();
const rgb = h => ({ r: parseInt(h.slice(1, 3), 16) / 255, g: parseInt(h.slice(3, 5), 16) / 255, b: parseInt(h.slice(5, 7), 16) / 255 });
function txt(parent, s, size, style, color, w) {
  const t = figma.createText(); t.fontName = F(style); t.fontSize = size; t.characters = s; t.fills = [{ type: "SOLID", color: rgb(color) }];
  if (w) { t.textAutoResize = "HEIGHT"; t.resize(w, t.height); }
  parent.appendChild(t); return t;
}
function box(parent, name, fill, stroke, w) {
  const f = figma.createFrame(); f.name = name; f.layoutMode = "VERTICAL"; f.itemSpacing = 8; f.paddingTop = f.paddingBottom = f.paddingLeft = f.paddingRight = 16;
  f.resize(w, 10); f.counterAxisSizingMode = "FIXED"; f.primaryAxisSizingMode = "AUTO"; f.cornerRadius = 8;   // resize 뒤에 AUTO (resize가 높이를 고정해 버림)
  f.fills = [{ type: "SOLID", color: rgb(fill) }]; if (stroke) { f.strokes = [{ type: "SOLID", color: rgb(stroke) }]; f.strokeWeight = 2; }
  parent.appendChild(f); return f;
}
const root = figma.createFrame(); root.name = "에이전트 계획 (Planner)"; root.x = 0; root.y = 0;
root.layoutMode = "VERTICAL"; root.itemSpacing = 24; root.paddingTop = root.paddingBottom = root.paddingLeft = root.paddingRight = 40;
root.primaryAxisSizingMode = "AUTO"; root.counterAxisSizingMode = "AUTO"; root.fills = [{ type: "SOLID", color: rgb("#E8E6DF") }];
page.appendChild(root);
txt(root, "에이전트 계획 — Planner", 36, "Black", "#1E1F22");
txt(root, "목표: " + D.goal + (D.stamp ? "   (" + D.stamp + ")" : ""), 18, "Regular", "#1E1F22", 2196);
const rule = box(root, "규칙: 바꿀 수 없는 것", "#F6E3E3", "#A13D3D", 2196);
txt(rule, "규칙 — 바꿀 수 없는 것 (이것을 바꾸는 일은 계획에 넣지 않는다)", 20, "Bold", "#A13D3D");
for (const s of D.frozen) txt(rule, "■ " + s, 15, "Regular", "#1E1F22", 2156);
const row = figma.createFrame(); row.name = "에이전트별 할 일"; row.layoutMode = "HORIZONTAL"; row.itemSpacing = 16; row.fills = [];
row.primaryAxisSizingMode = "AUTO"; row.counterAxisSizingMode = "AUTO"; root.appendChild(row);
for (const c of D.cols) {
  const col = box(row, c.agent, "#FFFFFF", "#5A5F66", 300);
  txt(col, c.agent, 18, "Bold", "#1E1F22");
  if (!c.tasks.length) txt(col, "이번엔 할 일 없음", 13, "Regular", "#5A5F66", 268);
  for (const t of c.tasks) {
    const card = box(col, t.id + " " + t.title, "#EEF1E6", "#8A9A5B", 268); card.paddingTop = card.paddingBottom = card.paddingLeft = card.paddingRight = 10; card.itemSpacing = 4;
    txt(card, t.id + "  " + t.title, 14, "Bold", "#1E1F22", 248);
    if (t.detail) txt(card, t.detail, 12, "Regular", "#1E1F22", 248);
    txt(card, "끝: " + (t.done_when || "-"), 12, "Regular", "#5A5F66", 248);
    txt(card, "먼저: " + ((t.depends_on || []).join(", ") || "-") + "   영역: " + t.touches.join(", "), 11, "Regular", "#5A5F66", 248);
  }
}
if (D.rejected.length) {
  const rj = box(root, "거절한 일 (규칙 위반)", "#FFFFFF", "#A13D3D", 2196);
  txt(rj, "거절한 일 (규칙 위반)", 18, "Bold", "#A13D3D");
  for (const r of D.rejected) txt(rj, "✕ " + r.title + " (" + r.agent + "): " + r.why.join(" / "), 13, "Regular", "#1E1F22", 2156);
}
return { page: page.id, root: root.id, columns: D.cols.length, rejected: D.rejected.length, w: Math.round(root.width), h: Math.round(root.height) };
"""


def save_plan(paths: Paths, plan: dict) -> dict:
    """plan.json · docs/PLAN.md · figma_plan.js를 한꺼번에 쓴다 (사람이 고친 계획도 이것으로)"""
    out = paths.out / "plan"; out.mkdir(parents=True, exist_ok=True)
    plan["created"] = time.strftime("%Y-%m-%d %H:%M")
    plan["figma"] = {"file": FIGMA_FILE, "page": FIGMA_PAGE}
    (out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "figma_plan.js").write_text(figma_script(plan), encoding="utf-8")
    md = to_markdown(plan)
    (out / "PLAN.md").write_text(md, encoding="utf-8")
    if paths.out.resolve() == (paths.root / "output").resolve():   # 기본 출력 폴더일 때만 저장소의 docs/PLAN.md를 (시험·다른 출력은 건드리지 않음)
        (paths.docs / "PLAN.md").write_text(md, encoding="utf-8")
    return plan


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
        parts.append("# 영역 (touches에 쓰는 이름)\n" + "\n".join(f"- {k}: {v}" for k, v in AREAS.items()))
        parts.append("# 에이전트 (agent에 쓰는 이름)\n" + ", ".join(AGENTS))
        if request:
            parts.append("# 사람의 요청\n" + request)
        return "\n\n".join(parts)

    def run(self, request: str = "", feedback: str | None = None, round_no: int = 1, drop: list | None = None) -> dict:
        """feedback: Planner QA · 사람 검토가 돌려준 고칠 점. drop: 사람이 뺀 일의 id (다시 짠 계획에서도 뺀다)"""
        t0 = time.time()
        out = self.paths.out / "plan"
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        ask = self._context(request) + "\n\n위 근거로 이번 차례의 계획을 JSON으로 써라."
        if feedback:
            ask += "\n\n" + feedback
        try:
            raw = extract_json(self.llm.complete(self.name, "plan" + (f"_r{round_no}" if round_no > 1 else ""), load_prompt(self.paths, "planner"), ask))
        except LLMError as e:
            if not isinstance(self.llm, ReplayClient):
                raise
            log.warning("[Planner] 재생 응답이 없어 기본 계획을 씀: %s", e)
            raw = json.loads(json.dumps(DEFAULT_PLAN))
        plan = enforce(raw)
        plan["round"] = round_no
        if drop:
            plan = drop_tasks(plan, drop)
        save_plan(self.paths, plan)
        for r in plan["rejected"]:
            log.warning("[Planner] 거절: %s — %s", r.get("title"), " / ".join(r["why"]))
        log.info("[Planner] 완료: 일 %d개, 거절 %d개 (%.1f초) → output/plan/plan.json, docs/PLAN.md, Figma '%s'",
                 len(plan["tasks"]), len(plan["rejected"]), time.time() - t0, FIGMA_PAGE)
        return plan
