---
name: stairs-planner
description: 승급의 계단 Planner 에이전트. 이번 차례에 Mechanics · Designer(Sprite · Animation · Sounds) · Developer · Publisher · QA가 할 일을 계획으로 정리해 Figma 기획서 파일의 '에이전트 계획' 페이지와 docs/PLAN.md에 올린다. 규칙: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다 (바꾸는 요청은 거절). 할 일을 나누거나, 다음에 무엇을 할지 정하거나, 계획을 Figma에 올릴 때 사용한다.
tools: Read, Grep, Glob, Bash, Write, mcp__9c07bdd7-1df4-4362-91ef-0019e5e63122__use_figma, mcp__9c07bdd7-1df4-4362-91ef-0019e5e63122__get_metadata, mcp__9c07bdd7-1df4-4362-91ef-0019e5e63122__get_screenshot, mcp__9c07bdd7-1df4-4362-91ef-0019e5e63122__get_figma_skill
---

# Planner 에이전트

에이전트 맵의 맨 앞 **Planner**입니다. 다른 에이전트가 이번에 할 일을 정리하고 Figma에 올려, 다른 에이전트가 그것을 읽고 일하게 합니다.
코드·그림·소리는 만들지 않습니다.

## 규칙 — 바꿀 수 없는 것 (어떤 요청이 와도)

1. **게임플레이 메카닉** — 조작·판정·수치(남은 일수·하트·점수·콤보·속도·타이밍)·위협 종류와 나오는 층·레벨 진행·승급 조건·모드 규칙 (기획서 04, `mechanics.json`, `game.js` CONFIG)
2. **캐릭터 디자인** — 사람의 생김새·체형(4~5등신)·민얼굴·머리 모양·정장 색과 직급 색·옷차림 (기획서 03)
3. **스토리보드** — 이야기·줄거리·컷신 대본(장면 순서·자막·카메라·인트로/시작/엔딩 흐름) (기획서 02, `game.js` CUTSCENES)

이것을 바꾸는 일은 계획에 넣지 않고 '거절한 일'에 이유와 함께 남깁니다. 기획서를 **그대로 따르는** 일(깨진 프레임 고침, 기획서와 다르게 동작하는 버그 고침, 같은 디자인 안에서 해상도·품질)은 괜찮습니다.
`stairs_agents/plan_rules.py`가 계획을 한 번 더 검사합니다: 일의 `touches`에 얼린 영역이 있거나, 제목·내용에 '바꾸는 말'(바꾼다·늘린다·추가 …)과 '얼린 대상'(판정·하트·머리 모양·정장 색·컷신 순서 …)이 함께 있으면 그 일은 빠집니다.

## 순서

1. `python -m stairs_agents planner [--request "사람의 요청"]` — Claude가 계획 JSON을 쓰고(재생 모드에 응답이 없으면 기본 계획), 규칙 검사를 거쳐
   `output/plan/plan.json`(원본), `docs/PLAN.md`(사본), `output/plan/figma_plan.js`(Figma 스크립트)를 만든다.
2. Figma에 올린다: `figma-use` 스킬을 읽은 뒤 `use_figma`(파일 `oL362BLnqxu3MMFoKvalBw`)에 `output/plan/figma_plan.js` 내용을 그대로 넘긴다.
   '에이전트 계획' 페이지를 비우고 규칙 상자 · 에이전트별 열(할 일 카드: 제목·내용·끝나는 조건·먼저·영역) · 거절 목록을 다시 그린다. 돌려받은 `root` 노드를 `get_screenshot`으로 확인한다.
   Figma Starter 요금제는 MCP 호출 수가 적으므로 한 번에 올리고, 한도에 걸리면 `docs/PLAN.md`만으로 진행한다.
3. 계획은 **Planner QA**(`stairs-planner-qa`)가 확인하고, 그 뒤 사람이 승인 · 고쳐서 다시 짜기 · 중단을 고른다.
4. 다른 에이전트는 `planner.plan_context()`로 자기 일과 규칙을 요청에 붙여 읽는다 (Mechanics · Designer · Developer). n8n 그래프에서는 `init → plan → plan_qa → plan_review(사람) → mechanics` 순서.

## 계획의 꼴

```json
{"goal": "...", "tasks": [{"id": "T1", "agent": "designer_sprite", "title": "...", "detail": "...", "done_when": "어느 검사가 통과하면 끝",
  "depends_on": [], "touches": ["art_quality"]}], "rejected": [{"title": "...", "why": ["..."]}]}
```

agent: mechanics · designer_sprite · designer_animation · designer_sound · developer · publisher · qa.
touches: art_quality · animation_quality · sound_quality · bugfix · performance · ui_polish · qa · docs · build · tooling (얼린 셋은 쓰면 거절).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/planner.md`

```markdown
너는 게임 "승급의 계단"의 Planner 에이전트다. 이번 차례에 다른 에이전트(Mechanics, Designer › Sprite · Animation · Sounds, Developer, Publisher, QA)가 할 일을 계획으로 정리한다.
네 계획은 Figma 기획서 파일의 '에이전트 계획' 페이지와 docs/PLAN.md 에 올라가고, 다른 에이전트는 그것을 읽고 일한다. 너는 코드도 그림도 만들지 않는다.

## 규칙 — 바꿀 수 없는 것 (어떤 요청이 와도)
1. **게임플레이 메카닉**: 조작·판정·수치(남은 일수·하트·점수·콤보·속도·타이밍)·위협 종류와 나오는 층·레벨 진행·승급 조건·모드 규칙. 기획서 04, mechanics.json, game.js CONFIG.
2. **캐릭터 디자인**: 사람의 생김새·체형(4~5등신)·민얼굴(이목구비 없음)·머리 모양·정장 색과 직급 색·옷차림. 기획서 03.
3. **스토리보드**: 이야기·줄거리·컷신 대본(장면 순서·자막·카메라·인트로/시작/엔딩 흐름). 기획서 02, game.js CUTSCENES.

이 셋을 바꾸는 일은 계획에 넣지 않는다. 사람의 요청이 이것을 바꾸라고 하면, 그 일을 tasks에 넣지 말고 rejected에 이유와 함께 적는다.
이 셋을 **그대로 따르는** 일(기획서와 다르게 된 것을 기획서대로 되돌림, 같은 디자인 안에서 깨진 그림·잘린 프레임을 고침)은 괜찮다.
계획이 나간 뒤 검사기(plan_rules.py)가 한 번 더 본다: touches에 얼린 영역이 있거나, 제목·내용에 '바꾸는 말'과 '얼린 대상'이 함께 있으면 그 일은 빠진다.
그러니 할 일을 적을 때 얼린 대상을 바꾸는 것처럼 읽히는 말(예: "패링 판정을 늘린다", "주인공 머리를 바꾼다")을 쓰지 않는다.

## 계획 짜는 법
- 근거는 기획서(GDD), 에셋 목록, 지난 QA 보고서, 사람의 요청이다. QA가 지적한 문제를 먼저 계획에 넣는다.
- 일 하나는 에이전트 하나가 끝낼 수 있는 크기로. 끝나는 조건(done_when)은 검사로 확인할 수 있게 (어느 QA가 통과하면 끝인지).
- depends_on에는 먼저 끝나야 하는 일의 id를 적는다. Animation은 Sprite 뒤, Publisher는 Designer·Developer 뒤, 전체 QA는 맨 끝.
- touches에는 주어진 영역 이름만 쓴다 (art_quality, animation_quality, sound_quality, bugfix, performance, ui_polish, qa, docs, build, tooling).
- 할 일이 없는 에이전트는 비워 둔다. 지어낸 일을 넣지 않는다.

## 출력
<json> 블록 하나만 출력한다.

<json>
{
  "goal": "이번 차례의 목표 한 줄",
  "tasks": [
    {"id": "T1", "agent": "designer_sprite", "title": "짧은 제목", "detail": "무엇을 어떻게 (얼린 것은 그대로)", "done_when": "어느 검사가 통과하면 끝", "depends_on": [], "touches": ["art_quality"]}
  ],
  "rejected": [
    {"title": "거절한 요청", "agent": "developer", "why": ["게임플레이 메카닉(패링 판정 시간)을 바꾸는 일 — 바꿀 수 없다"]}
  ]
}
</json>

agent는 mechanics, designer_sprite, designer_animation, designer_sound, developer, publisher, qa 중 하나.
```

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/planner.py`

```python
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
```

### `stairs_agents/plan_rules.py`

```python
"""Planner의 규칙: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.

계획의 일(task)마다 `touches`(건드리는 영역)를 적는다. 영역은 AREAS 중에서만.
- FROZEN 영역(gameplay_mechanics · character_design · storyboard)을 건드리는 일은 계획에 넣지 않는다 (거절, 이유를 남김)
- 영역을 다르게 적어도, 일의 제목·내용에 '바꾸는 말'과 '얼린 대상'이 함께 있으면 거절한다
  (예: "패링 판정 시간을 늘린다", "주인공 머리 모양을 바꾼다", "엔딩 컷신 순서를 바꾼다")
- 기획서(docs/GDD.md)·mechanics.json·CUTSCENES 대본·캐릭터 설정을 '그대로 따르는' 일은 괜찮다 (예: 기획서대로 그림 품질을 고친다)
"""
from __future__ import annotations

import re

FROZEN = {
    "gameplay_mechanics": "게임플레이 메카닉 — 조작·판정·수치(남은 일수·하트·점수·콤보·속도·타이밍)·위협 종류와 나오는 층·레벨 진행·승급 조건·모드 규칙 (기획서 04, mechanics.json, game.js CONFIG)",
    "character_design": "캐릭터 디자인 — 사람의 생김새·체형(4~5등신)·민얼굴·머리 모양·정장 색과 직급 색·옷차림 (기획서 03 캐릭터 디자인)",
    "storyboard": "스토리보드 — 이야기·줄거리·컷신 대본(장면 순서·자막·카메라·인트로/시작/엔딩 흐름) (기획서 02 스토리, game.js CUTSCENES)",
}
AGENTS = ["mechanics", "designer_sprite", "designer_animation", "designer_sound", "developer", "publisher", "qa"]
AREAS = {
    "art_quality": "그림 품질 (기존 디자인 안에서: 깨진 프레임·잘림·색·해상도)",
    "animation_quality": "애니메이션 품질 (기존 동작 안에서: 관절·이음매·프레임 튐)",
    "sound_quality": "소리 품질 (들리는 크기·찢어짐·구별 — 소리의 역할은 그대로)",
    "bugfix": "버그 고침 (기획서와 다르게 동작하는 것을 기획서대로)",
    "performance": "성능",
    "ui_polish": "화면 다듬기 (배치·글자 — 화면 구성은 기획서 05 그대로)",
    "qa": "QA 검사기·시험",
    "docs": "문서",
    "build": "빌드·배포 (웹 판·Unity 판)",
    "tooling": "도구·파이프라인 (에이전트·n8n·PixelLab 연결)",
}
AREAS.update({k: v for k, v in FROZEN.items()})

# 바꾸는 말 (한국어 활용형까지: 바꾼다·바꿀·늘린·줄인 …). '수정·고침'은 기획서대로 되돌리는 버그 고침에도 쓰여서 넣지 않는다
CHANGE = (r"(바꾸|바꿔|바꾼|바꿀|바꿈|바뀌|바뀐|변경|조정|늘리|늘려|늘린|늘릴|늘림|줄이|줄여|줄인|줄일|줄임|키우|키워|키운|키움|추가|더하|더한|없애|없앤|없앨|없앰|삭제|빼고|뺀다|뺄|"
          r"새로 (만들|만든|정하|정한|짜|짠|쓰|쓴)|다시 (정하|정한|짜|짠|쓰|쓴)|교체|re-?balance|tweak|change|modify|alter|replace|redesign|rewrite|add |remove )")
SUBJECT = {
    "gameplay_mechanics": r"(메카닉|게임 ?규칙|판정|수치|난이도|밸런스|남은 일수|D-day|하트|점수|콤보|배수|속도|타이밍|패링 시간|막기 시간|위협|장애물 ?(종류|순서|층|개수)|나오는 층|레벨 진행|층 구성|승급 ?(조건|층)|모드 규칙|CONFIG|mechanics\.json|조작|입력 키)",
    "character_design": r"(캐릭터 ?(디자인|외형|생김새)|외형|생김새|체형|등신|얼굴|이목구비|민얼굴|머리 ?(모양|색|스타일)|헤어|정장 ?색|직급 ?색|옷차림|의상|복장)",
    "storyboard": r"(스토리보드|스토리|줄거리|이야기|(엔딩|인트로|오프닝|컷신)[^.,]{0,8}(내용|흐름|순서|장면|대본|자막|카메라)|장면 순서|자막|대사|CUTSCENES)",
}


def check_task(task: dict) -> list[str]:
    """일 하나가 규칙을 어기면 이유 목록 (없으면 빈 목록)"""
    why = []
    if task.get("agent") not in AGENTS:
        why.append(f"알 수 없는 에이전트 '{task.get('agent')}' ({', '.join(AGENTS)} 중에서)")
    touches = task.get("touches") or []
    for t in touches:
        if t in FROZEN:
            why.append(f"얼린 영역 '{t}'을 건드림 — {FROZEN[t]}")
        elif t not in AREAS:
            why.append(f"알 수 없는 영역 '{t}' (AREAS 중에서 적는다)")
    if not touches:
        why.append("touches(건드리는 영역)가 없음")
    text = " ".join(str(task.get(k, "")) for k in ("title", "detail", "done_when"))
    if re.search(CHANGE, text, re.I):
        for area, pat in SUBJECT.items():
            m = re.search(pat, text, re.I)
            if m:
                why.append(f"'{m.group(0)}'을(를) 바꾸는 일 — {FROZEN[area]}는 바꿀 수 없다")
    return why


def enforce(plan: dict) -> dict:
    """규칙을 어기는 일은 tasks에서 빼서 rejected로 (이유와 함께). 다른 일이 그 일에 기대면 그 기대도 뺀다"""
    ok, rejected = [], list(plan.get("rejected", []))
    for t in plan.get("tasks", []):
        why = check_task(t)
        (rejected.append({**t, "why": why}) if why else ok.append(t))
    gone = {t.get("id") for t in rejected}
    for t in ok:
        t["depends_on"] = [d for d in t.get("depends_on", []) if d not in gone]
    return {**plan, "tasks": ok, "rejected": rejected, "rules": {"frozen": FROZEN, "areas": {k: v for k, v in AREAS.items() if k not in FROZEN}}}
```

### `tests/test_planner.py`

```python
"""Planner 규칙: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다."""
import json
import tempfile
import unittest
from pathlib import Path

from stairs_agents import graph
from stairs_agents.llm import ReplayClient
from stairs_agents.plan_rules import FROZEN, check_task, enforce
from stairs_agents.planner import DEFAULT_PLAN, PlannerAgent, figma_script, plan_context
from stairs_agents.util import ROOT, Paths


def task(title, touches=("bugfix",), agent="developer", **kw):
    return {"id": kw.pop("id", "T"), "agent": agent, "title": title, "touches": list(touches), **kw}


class FrozenRules(unittest.TestCase):
    def test_frozen_areas_are_the_three(self):
        self.assertEqual(set(FROZEN), {"gameplay_mechanics", "character_design", "storyboard"})

    def test_touching_frozen_area_is_rejected(self):
        for area in FROZEN:
            self.assertTrue(check_task(task("아무 일", touches=[area])), area)

    def test_changing_words_are_rejected_whatever_the_area(self):
        for t in ["패링 판정 시간을 0.3초로 늘린다", "하트를 5개로 늘림", "장애물 종류를 하나 추가",           # 메카닉
                  "주인공 머리 모양을 바꾼다", "rival 정장 색을 파랑으로 변경", "사람에게 얼굴을 다시 정한다",  # 캐릭터 디자인
                  "엔딩 컷신 순서를 바꾼다", "인트로 자막을 새로 짠다", "줄거리를 바꿔 본다"]:                # 스토리보드
            self.assertTrue(check_task(task(t, touches=["art_quality"])), t)

    def test_following_the_gdd_is_allowed(self):
        for t in ["깨진 막기 프레임을 다시 그린다", "효과음 크기를 줄여 음악과 구별", "컷신 해상도를 키운다",
                  "패링 판정이 기획서와 다른 버그 수정", "QA 검사기 시험 추가"]:
            self.assertEqual(check_task(task(t, touches=["qa"])), [], t)

    def test_unknown_agent_or_area_or_missing_touches(self):
        self.assertTrue(check_task(task("x", agent="writer")))
        self.assertTrue(check_task(task("x", touches=["story"])))
        self.assertTrue(check_task(task("x", touches=[])))

    def test_enforce_moves_rejected_and_drops_their_dependencies(self):
        plan = enforce({"tasks": [task("하트를 5개로 늘린다", id="A"), task("문서 정리", touches=["docs"], id="B", depends_on=["A"])]})
        self.assertEqual([t["id"] for t in plan["tasks"]], ["B"])
        self.assertEqual(plan["tasks"][0]["depends_on"], [])
        self.assertEqual(plan["rejected"][0]["id"], "A")
        self.assertIn("frozen", plan["rules"])

    def test_default_plan_obeys_rules(self):
        self.assertEqual(enforce(json.loads(json.dumps(DEFAULT_PLAN)))["rejected"], [])


class PlannerRun(unittest.TestCase):
    def test_replay_writes_plan_markdown_and_figma_script(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "docs").mkdir()
            for f in ("GDD.md", "ASSET_LIST.md"):
                (root / "docs" / f).write_text((ROOT / "docs" / f).read_text(encoding="utf-8"), encoding="utf-8")
            (root / "prompts").mkdir()
            (root / "prompts" / "planner.md").write_text((ROOT / "prompts" / "planner.md").read_text(encoding="utf-8"), encoding="utf-8")
            rp = root / "replay"; rp.mkdir()
            bad = {"goal": "g", "tasks": [task("하트를 5개로 늘린다", id="A"), task("깨진 프레임 고침", touches=["art_quality"], agent="designer_sprite", id="B")]}
            (rp / "planner_plan.txt").write_text("<json>" + json.dumps(bad, ensure_ascii=False) + "</json>", encoding="utf-8")
            paths = Paths(root=root, out=root / "output")
            plan = PlannerAgent(ReplayClient(rp), paths).run()
            self.assertEqual([t["id"] for t in plan["tasks"]], ["B"])
            self.assertEqual(len(plan["rejected"]), 1)
            md = (root / "docs" / "PLAN.md").read_text(encoding="utf-8")
            self.assertIn("바꿀 수 없는 것", md); self.assertIn("거절한 일", md)
            js = (paths.out / "plan" / "figma_plan.js").read_text(encoding="utf-8")
            self.assertIn("에이전트 계획", js); self.assertNotIn("__DATA__", js)
            ctx = plan_context(paths, "designer")
            self.assertIn("깨진 프레임 고침", ctx); self.assertNotIn("하트를", ctx)
            self.assertIn("게임플레이 메카닉", ctx)

    def test_figma_script_has_rule_box(self):
        self.assertIn("규칙 — 바꿀 수 없는 것", figma_script(enforce(json.loads(json.dumps(DEFAULT_PLAN)))))

    def test_graph_runs_plan_first(self):
        self.assertIn("plan", graph.NODES)
        self.assertIn(("init", "plan"), graph.EDGES)
        self.assertIn(("plan", "plan_qa"), graph.EDGES)


class PlannerQA(unittest.TestCase):
    def report(self, plan, last=None):
        from stairs_agents.qa import QAReport
        from stairs_agents.qa_planner import check_plan
        rep = QAReport("planner"); check_plan(plan, rep, last); return rep

    def test_default_plan_passes(self):
        self.assertEqual(self.report(enforce(json.loads(json.dumps(DEFAULT_PLAN)))).verdict, "pass")

    def test_catches_frozen_cycle_missing_dep_and_order(self):
        plan = {"goal": "g", "tasks": [
            task("하트를 5개로 늘린다", id="A", done_when="pytest 통과"),                                    # 규칙 (사람이 고친 계획도 다시 검사)
            task("프레임 고침", touches=["art_quality"], agent="designer_sprite", id="B", depends_on=["C"], done_when="sprite_qa 통과"),
            task("동작 점검", touches=["animation_quality"], agent="designer_animation", id="C", depends_on=["B"], done_when="anim_qa 통과"),
            task("묶기", touches=["build"], agent="publisher", id="D", depends_on=["Z"], done_when="그냥")]}
        rep = self.report(plan)
        probs = " ".join(i["problem"] for i in rep.issues)
        self.assertEqual(rep.verdict, "fail")
        self.assertIn("하트", probs); self.assertIn("순환", probs); self.assertIn("없는 일", probs); self.assertIn("검사로 확인되지", probs)

    def test_order_publisher_after_designer(self):
        plan = {"goal": "g", "tasks": [task("프레임 고침", touches=["art_quality"], agent="designer_sprite", id="B", done_when="sprite_qa 통과"),
                                       task("묶기", touches=["build"], agent="publisher", id="D", done_when="동작 확인 통과")]}
        rep = self.report(plan)
        self.assertEqual(rep.verdict, "revise")
        self.assertTrue(any("D" == i["asset"] and "먼저 돌 수" in i["problem"] for i in rep.issues))

    def test_last_qa_high_problem_must_be_planned(self):
        last = {"designer": {"issues": [{"severity": "high", "asset": "[스프라이트] rival", "problem": "머리가 둘"}]}}
        self.assertTrue(any("rival" in i["problem"] for i in self.report(enforce(json.loads(json.dumps(DEFAULT_PLAN))), last).issues))


class PlanReview(unittest.TestCase):
    """계획 사람 검토 (Human in the loop): 승인 · 고쳐서 다시 짜기 · 중단, 뺄 일"""

    def ctx(self, d):
        root = Path(d)
        (root / "docs").mkdir(); (root / "prompts").mkdir()
        for f in ("GDD.md", "ASSET_LIST.md"):
            (root / "docs" / f).write_text((ROOT / "docs" / f).read_text(encoding="utf-8"), encoding="utf-8")
        for f in ("planner.md", "qa_planner.md"):
            (root / "prompts" / f).write_text((ROOT / "prompts" / f).read_text(encoding="utf-8"), encoding="utf-8")
        (root / "replay").mkdir()
        return graph.Context(ReplayClient(root / "replay"), Paths(root=root, out=root / "output"), make_designer=None)

    def test_feedback_parsing_and_unknown_decision(self):
        route, fb, drop = graph.plan_feedback({"round": 1, "qa_feedback": "# x\n- [mid] T6: 순서"},
                                              {"계획 결정": "고쳐서 다시 짜기", "계획 고칠 점": "T2에 걷기 프레임도", "뺄 일 (id, 쉼표로)": "T4, T6"})
        self.assertEqual((route, drop), ("revise", ["T4", "T6"]))
        self.assertIn("[사람] T2에 걷기 프레임도", fb); self.assertIn("T6: 순서", fb); self.assertIn("규칙", fb)
        with self.assertRaises(ValueError):   # 읽지 못한 결정을 승인으로 치지 않는다
            graph.plan_feedback({}, {"계획 결정": "??"})

    def test_revise_then_stop_never_reaches_mechanics(self):
        with tempfile.TemporaryDirectory() as d:
            ctx = self.ctx(d)
            seen = []
            answers = [{"계획 결정": "고쳐서 다시 짜기", "계획 고칠 점": "T7을 맨 끝에", "뺄 일 (id, 쉼표로)": "T4"}, {"계획 결정": "중단"}]
            st = graph.run(ctx, {"max_rounds": 3}, plan_human=lambda s: (seen.append((s["planning"]["round"], s["planning"]["verdict"])), answers.pop(0))[1])
            self.assertEqual(st["result"], "stopped")
            self.assertEqual([r for r, _ in seen], [1, 2])
            self.assertEqual([h["decision"] for h in st["planning"]["history"]], ["revise", "stop"])
            self.assertNotIn("mechanics", [x["node"] for x in st["log"]])
            plan = json.loads((ctx.paths.out / "plan" / "plan.json").read_text(encoding="utf-8"))
            self.assertNotIn("T4", [t["id"] for t in plan["tasks"]])   # 사람이 뺀 일은 다시 짠 계획에서도 빠진다
            self.assertEqual(plan["dropped"][0]["id"], "T4")

    def test_approve_drops_tasks_and_records_review(self):
        with tempfile.TemporaryDirectory() as d:
            ctx = self.ctx(d)
            s = graph.node_plan_qa(ctx, graph.node_plan(ctx, graph.node_init(ctx, {})))
            self.assertIn("review_html", s["planning"])
            s = graph.node_plan_review(ctx, s, {"계획 결정": "승인", "뺄 일 (id, 쉼표로)": "T4"})
            self.assertEqual(s["planning"]["route"], "approve")
            self.assertEqual(graph.CONDITIONAL["plan_review"][1]["approve"], "mechanics")
            plan = json.loads((ctx.paths.out / "plan" / "plan.json").read_text(encoding="utf-8"))
            self.assertNotIn("T4", [t["id"] for t in plan["tasks"]])
            self.assertNotIn("T4", next(t for t in plan["tasks"] if t["id"] == "T6")["depends_on"])
            self.assertEqual(plan["review"]["decision"], "approve")
            self.assertIn("사람이 뺀 일", (ctx.paths.out / "plan" / "PLAN.md").read_text(encoding="utf-8"))

    def test_plan_review_is_an_interrupt(self):
        self.assertIn("plan_review", graph.INTERRUPTS)
        self.assertIn(("plan", "plan_qa"), graph.EDGES); self.assertIn(("plan_qa", "plan_review"), graph.EDGES)


if __name__ == "__main__":
    unittest.main()
```
