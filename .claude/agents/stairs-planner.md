---
name: stairs-planner
description: 승급의 계단 Planner 에이전트. 이번 차례에 Mechanics · Designer(Sprite · Animation · Sounds) · Developer · Publisher · QA가 할 일을 계획으로 정리해 Figma 기획서 파일의 '에이전트 계획' 페이지와 docs/PLAN.md에 올린다. 규칙: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다 (바꾸는 요청은 거절). 할 일을 나누거나, 다음에 무엇을 할지 정하거나, 계획을 Figma에 올릴 때 사용한다.
tools: Read, Grep, Glob, Bash, Write, mcp__9c07bdd7-1df4-4362-91ef-0019e5e63122__use_figma, mcp__9c07bdd7-1df4-4362-91ef-0019e5e63122__get_metadata, mcp__9c07bdd7-1df4-4362-91ef-0019e5e63122__get_screenshot, mcp__9c07bdd7-1df4-4362-91ef-0019e5e63122__get_figma_skill
---

# Planner 에이전트

에이전트 맵의 맨 앞 **Planner**입니다. 다른 에이전트가 이번에 할 일을 정리하고 Figma에 올려, 다른 에이전트가 그것을 읽고 일하게 합니다.
코드·그림·소리는 만들지 않습니다.

## 규칙 — 바꿀 수 없는 것 (어떤 요청이 와도)

구체적인 금기 목록은 `plan_rules.TABOOS`(docs/PLAN.md · Figma 금기 상자와 같다).

1. **게임플레이 메카닉** — 조작·판정·수치(남은 일수·하트·점수·콤보·속도·타이밍)·위협 종류와 나오는 층·레벨 진행·승급 조건·모드 규칙 (기획서 04, `mechanics.json`, `game.js` CONFIG)
2. **캐릭터 디자인** — 사람의 생김새·체형(4~5등신)·민얼굴·머리 모양·정장 색과 직급 색·옷차림 (기획서 03)
3. **스토리보드** — 이야기·줄거리·컷신 대본(장면 순서·자막·카메라·인트로/시작/엔딩 흐름) (기획서 02, `game.js` CUTSCENES)

이것을 바꾸는 일은 계획에 넣지 않고 '거절한 일'에 이유와 함께 남깁니다. 기획서를 **그대로 따르는** 일(깨진 프레임 고침, 기획서와 다르게 동작하는 버그 고침, 같은 디자인 안에서 해상도·품질)은 괜찮습니다.
`stairs_agents/plan_rules.py`가 계획을 한 번 더 검사합니다: 일의 `touches`에 얼린 영역이 있거나, 제목·내용에 '바꾸는 말'(바꾼다·늘린다·추가 …)과 '얼린 대상'(판정·하트·머리 모양·정장 색·컷신 순서 …)이 함께 있으면 그 일은 빠집니다.

## 순서

1. `python -m stairs_agents planner [--request "사람의 요청"]` — Claude가 계획 JSON을 쓰고(재생 모드에 응답이 없으면 기본 계획), 규칙 검사를 거쳐
   `output/plan/plan.json`(원본), `docs/PLAN.md`(사본), `output/plan/figma_plan.js`(Figma 스크립트)를 만든다.
2. Figma에 올린다: `figma-use` 스킬을 읽은 뒤 `use_figma`(파일 `oL362BLnqxu3MMFoKvalBw`)에 `output/plan/figma_plan.js` 내용을 그대로 넘긴다.
   '에이전트 계획' 페이지를 비우고 머리말(목표 · 상태) · **금기 상자** · 해도 되는 것 · 흐름 · 실행 순서 · 에이전트별 할 일 카드 · 거절/뺀 일 · 계획 데이터(plan.json, 금기 포함)를 다시 그린다.
   틀은 모두 자동 배치(높이는 내용만큼)라 찌그러지지 않는다. 돌려받은 `root` 노드를 `get_screenshot`으로 확인한다 (`flat`이 비어 있어야 한다).
   Figma Starter 요금제는 MCP 호출 수가 적으므로 한 번에 올리고, 한도에 걸리면 `docs/PLAN.md`만으로 진행한다.
   **금기 백업**: 계획을 저장할 때마다 `docs/rules/RULES.txt` · `RULES.docx` · `RULES.xlsx`를 원본으로 다시 쓴다 (`rules_files.py`). Figma를 못 읽으면 이것을 읽는다.
   **Figma에서 읽을 때는 금기도 함께 읽는다**: `output/plan/figma_read.js`를 `use_figma`로 돌려 계획 데이터와 금기 상자의 줄을 함께 받고, `planner.from_figma(결과)`로 계획을 만든다. from_figma는 코드의 금기(`plan_rules.TABOOS`)를 늘 붙이고 금기 검사를 다시 한다 — 페이지에서 금기를 지우거나 금기를 어기는 일을 넣어도 그대로 쓰이지 않는다.
3. 계획은 **Planner QA**(`stairs-planner-qa`)가 확인하고, 그 뒤 사람이 승인 · 고쳐서 다시 짜기 · 중단을 고른다.
4. 다른 에이전트는 `planner.plan_context()`로 자기 일과 규칙을 요청에 붙여 읽는다 (Mechanics · Designer · Developer). n8n 그래프에서는 `init → plan → plan_qa → plan_review(사람) → mechanics` 순서.

## 계획의 꼴

```json
{"goal": "...", "tasks": [{"id": "T1", "agent": "designer_sprite", "title": "...", "detail": "...", "done_when": "어느 검사가 통과하면 끝",
  "depends_on": [], "touches": ["art_quality"]}], "rejected": [{"title": "...", "why": ["..."]}]}
```

agent: mechanics · designer_sprite · designer_animation · designer_sound · developer · publisher · qa.
touches: art_quality · animation_quality · sound_quality · bugfix · performance · ui_polish · qa · docs · build · tooling (얼린 셋은 쓰면 거절).

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/planner.md`

```markdown
너는 게임 "승급의 계단"의 Planner 에이전트다. 이번 차례에 다른 에이전트(Mechanics, Designer › Sprite · Animation · Sounds, Developer, Publisher, QA)가 할 일을 계획으로 정리한다.
네 계획은 Figma 기획서 파일의 '에이전트 계획' 페이지와 docs/PLAN.md 에 올라가고, 다른 에이전트는 그것을 읽고 일한다. 너는 코드도 그림도 만들지 않는다.

## 규칙 — 바꿀 수 없는 것 (어떤 요청이 와도)
1. **게임플레이 메카닉**: 조작·판정·수치(남은 일수·하트·점수·콤보·속도·타이밍)·위협 종류와 나오는 층·레벨 진행·승급 조건·모드 규칙. 기획서 04, mechanics.json, game.js CONFIG.
2. **캐릭터 디자인**: 사람의 생김새·체형(PR #5 디자인 참고 비율, 약 3.5등신)·민얼굴(이목구비 없음)·머리 모양·정장 색과 직급 색·옷차림. 기획서 03.
3. **스토리보드**: 이야기의 큰 줄기(기승전결: 입사 → 구조조정 통보 → 간부 승급 → 명단 → CEO → 다시 1층)와 결과 화면 판정 문구. 기획서 02.
   컷신(intro · runstart · ending)은 다시 만들 수 있다: 그림, 장면 구성 · 순서 · 길이 · 자막 · 카메라 모두 바꿔도 된다. 단 컷신이 이야기의 큰 줄기와 다른 이야기를 하면 안 되고, 컷신 안의 사람도 민얼굴이다.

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
    "character_design": "캐릭터 디자인 — 사람의 생김새·체형(PR #5 디자인 참고 비율, 약 3.5등신)·민얼굴·머리 모양·정장 색과 직급 색·옷차림 (기획서 03 캐릭터 디자인)",
    "storyboard": "스토리보드 — 이야기의 큰 줄기(기승전결: 입사 → 구조조정 통보 → 간부 승급 → 명단 → CEO → 다시 1층)와 결과 화면 판정 문구 (기획서 02 스토리)",
}
# 금기 (Taboos): 얼린 영역마다 '하면 안 되는 것'을 구체적으로. Figma · docs/PLAN.md · 에이전트 요청에 계획과 늘 함께 붙는다
# (기획서 docs/GDD.md 02 · 03 · 04, game.js CONFIG · CUTSCENES 그대로)
TABOOS = {
    "gameplay_mechanics": [
        "조작을 바꾸지 않는다: ←/→ 계단 오르기, Q/E 왼쪽·오른쪽 패링, 이동과 패링 동시 입력",
        "기획서 04 수치를 바꾸지 않는다: 하트 3 · 남은 일수 최대 30일(1일 ≈ 0.33초) · 계단 1칸 +1일 · 패링 성공 +1.5일 · 패링 판정 0.20초 · 공격 예고 1.0초",
        "위협 4종과 나오는 층을 바꾸지 않는다: 서류 1층~ · 경쟁 사원 21층~(1번 막으면 퇴장) · 결재판 41층~(좌우 동시) · 전화기 61층~ — 새 위협·장애물을 더하거나 빼지 않는다",
        "레벨 진행을 바꾸지 않는다: 승급 20 · 40 · 60 · 100층, 60층 노말 엔딩, 100층 CEO 엔딩 뒤 1층부터 순환",
        "승급 층은 오르는 순간 하트 1 회복 · 직급 상승뿐이다 — 승급 심사 · 쉬어 가는 층 · 공격 없는 층 · 시험 같은 장치를 넣지 않는다 (요청하지 않은 기능)",
        "점수 · 콤보 배수 · 게임 오버 조건(남은 일수 0 또는 하트 0 = 구조조정) · 모드(보통 · 무한 · 연습) 규칙을 바꾸지 않는다",
    ],
    "character_design": [
        "사람은 모두 PR #5 디자인 참고 시트(data/design_reference/characters)의 비율 — 주인공 · 경쟁 사원 약 3.5등신, 단순한 픽셀 실루엣 (사람이 정함 2026-12-02, 이전 4~5등신) — 체형 비율을 바꾸지 않는다",
        "사람은 모두 민얼굴(불특정 다수): 눈 · 코 · 입 · 귀를 그리지 않는다, 표정 대신 자세로 마음을 보인다",
        "직급은 정장 색과 사원증으로만 구분한다 — 직급별 정장 색 · 사원증 · 머리 모양 · 옷차림을 바꾸지 않는다",
        "주인공 · 경쟁 사원 · 행인은 같은 몸(주인공의 몸 · 머리 · 머리 모양)이고 정장 색으로만 다르다 — 경쟁 사원 빨간 정장 #A13D3D, 행인 회색 정장 (디자인 통일, 2026-12-02)",
        "주인공 · 경쟁 사원 · 직원 · 행인의 생김새를 새로 정하지 않는다 (같은 디자인 안에서 깨진 프레임만 고친다)",
    ],
    "storyboard": [
        "이야기(기승전결)를 바꾸지 않는다: 입사 → 구조조정 1개월 통보 → 60층 간부 승급(노말 엔딩) → 명단에 남아 있음을 앎 → 100층 CEO → 체제는 그대로, 1층부터 다시",
        "컷신(intro · runstart · ending)은 다시 만들 수 있지만 이야기의 큰 줄기는 그대로 둔다 — 컷신이 다른 이야기를 하게 만들지 않는다",
        "긴 컷신 · 튜토리얼을 넣지 않는다 (기획서 00 '하지 않을 것')",
        "결과 화면의 판정 문구(구조조정 대상 · 승급 · 노말 엔딩 · CEO 취임)를 바꾸지 않는다",
    ],
}
ALLOWED = [
    "같은 디자인 안에서 깨진 프레임 · 잘림 · 이음매 · 해상도를 고친다 (컷신 픽셀 늘리기 포함)",
    "컷신(intro · runstart · ending)을 다시 만든다: 그림을 게임 아트 그림체(16비트 픽셀 · 03 팔레트 · 이목구비 없는 민얼굴 사람)로, 장면 구성 · 순서 · 길이 · 자막 · 카메라 · 소리 신호도 바꿀 수 있다 — 이야기의 큰 줄기만 그대로",
    "사람 그림을 민얼굴 규칙대로 고친다 (이목구비를 없앤다)",
    "기획서와 다르게 동작하는 버그를 기획서대로 고친다",
    "소리의 역할은 그대로 두고 크기 · 구별 · 찢어짐을 고친다",
    "QA 검사기 · 시험 · 문서 · 빌드 · 도구를 고친다",
]


def taboo_lines() -> list[str]:
    """금기를 한 줄씩 (영역 이름을 앞에)"""
    names = {"gameplay_mechanics": "게임플레이 메카닉", "character_design": "캐릭터 디자인", "storyboard": "스토리보드"}
    return [f"[{names[a]}] {t}" for a, ts in TABOOS.items() for t in ts]


AGENTS = ["mechanics", "designer_sprite", "designer_animation", "designer_sound", "developer", "publisher", "qa"]
AREAS = {
    "art_quality": "그림 품질 (기존 디자인 안에서: 깨진 프레임·잘림·색·해상도)",
    "animation_quality": "애니메이션 품질 (기존 동작 안에서: 관절·이음매·프레임 튐)",
    "sound_quality": "소리 품질 (들리는 크기·찢어짐·구별 — 소리의 역할은 그대로)",
    "bugfix": "버그 고침 (기획서와 다르게 동작하는 것을 기획서대로)",
    "performance": "성능",
    "ui_polish": "화면 다듬기 (배치·글자 — 화면 구성은 기획서 05 그대로)",
    "cutscene": "컷신 (그림·장면 구성·순서·길이·자막·카메라를 다시 만들 수 있음 — 이야기의 큰 줄기는 그대로)",
    "qa": "QA 검사기·시험",
    "docs": "문서",
    "build": "빌드·배포 (웹 판·Unity 판)",
    "tooling": "도구·파이프라인 (에이전트·n8n·PixelLab 연결)",
}
AREAS.update({k: v for k, v in FROZEN.items()})

# 바꾸는 말 (한국어 활용형까지: 바꾼다·바꿀·늘린·줄인 …). '수정·고침'은 기획서대로 되돌리는 버그 고침에도 쓰여서 넣지 않는다
CHANGE = (r"(바꾸|바꿔|바꾼|바꿀|바꿈|바뀌|바뀐|변경|(?<!구조)조정|늘리|늘려|늘린|늘릴|늘림|줄이|줄여|줄인|줄일|줄임|키우|키워|키운|키움|추가|더하|더한|없애|없앤|없앨|없앰|삭제|빼고|뺀다|뺄|"
          r"새로 (만들|만든|정하|정한|짜|짠|쓰|쓴)|다시 (정하|정한|짜|짠|쓰|쓴)|교체|re-?balance|tweak|change|modify|alter|replace|redesign|rewrite|add |remove )")
SUBJECT = {
    "gameplay_mechanics": r"(메카닉|게임 ?규칙|판정|수치|난이도|밸런스|남은 일수|D-day|하트|점수|콤보|배수|속도|타이밍|패링 시간|막기 시간|위협|장애물 ?(종류|순서|층|개수)|나오는 층|레벨 진행|층 구성|승급 ?(조건|층)|모드 규칙|CONFIG|mechanics\.json|조작|입력 키)",
    "character_design": r"(캐릭터 ?(디자인|외형|생김새)|외형|생김새|체형|등신|얼굴|이목구비|민얼굴|표정|(?<![가-힣])(눈|코|입|귀|눈썹)(?=[과와을를이가·,\s]|$)|머리 ?(모양|색|스타일)|헤어|정장 ?색|직급 ?색|옷차림|의상|복장)",
    "storyboard": r"(스토리보드|스토리|줄거리|이야기|기승전결|결말)",
}
# 절(clause) 나누기: 문장 부호와 이음말(…고 · …며 · …지만 · …면서) 뒤에서 자른다. 바꾸는 말과 얼린 대상이 같은 절에 있을 때만 본다
CLAUSE = r"(?<!\d)\.|\.(?!\d)|[,;:\n()]+|(?:고|며|지만|면서)\s+"   # 0.3초 같은 숫자의 점에서는 자르지 않는다
# 그대로 두는 절 ("순서는 바꾸지 않는다" · "그대로 둔다" · "유지한다")은 바꾸는 일이 아니다
KEEP = r"(지\s*않|지\s*말|그대로|유지|건드리지|손대지)"
# 민얼굴 규칙을 따르는 절 (이목구비를 없앤다 · 민얼굴로 그린다)은 캐릭터 디자인을 바꾸는 일이 아니다. '민얼굴을 없앤다'는 해당하지 않는다
FACELESS = r"((이목구비|눈\s*·?\s*코|(?<!민)얼굴\s*(요소|픽셀|부위))[^.]{0,20}(없애|없앤|없앨|지우|지운|빼|없이|없는)|민얼굴\s*(로|으로|대로|규칙|화))"


# 요청하지 않은 승급 심사 장치 (바꾸는 말이 없어도 거절한다 — '넣지 않는다'처럼 그대로 두는 절은 괜찮다)
NO_REVIEW = r"(승급\s*심사|심사\s*층|쉬어\s*가는\s*(층|지점)|휴식\s*층|공격\s*없는\s*층|review\s*floor)"


def _clauses(text: str) -> list[str]:
    return [c.strip() for c in re.split(CLAUSE, text) if c and c.strip()]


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
    text = " . ".join(str(task.get(k, "")) for k in ("title", "detail", "done_when"))
    hit = {}
    for c in _clauses(text):
        if re.search(KEEP, c):
            continue
        m = re.search(NO_REVIEW, c, re.I)
        if m and "no_review" not in hit:
            hit["no_review"] = m.group(0)
        if not re.search(CHANGE, c, re.I):
            continue
        for area, pat in SUBJECT.items():
            m = re.search(pat, c, re.I)
            if not m or area in hit:
                continue
            if area == "character_design" and re.search(FACELESS, c):
                continue
            hit[area] = m.group(0)
    for area, word in hit.items():
        if area == "no_review":
            why.append(f"'{word}' — 요청하지 않은 승급 심사 장치는 넣지 않는다 (승급 층은 하트 1 회복 · 직급 상승뿐)")
        else:
            why.append(f"'{word}'을(를) 바꾸는 일 — {FROZEN[area]}는 바꿀 수 없다")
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

### `stairs_agents/rules_files.py`

```python
"""금기와 규칙의 백업 파일 — Figma를 못 읽을 때(요금제 한도 등)에도 에이전트가 금기를 읽게.

Planner가 계획을 저장할 때마다 plan_rules.py(원본)로 같은 내용을 세 형식으로 쓴다:
  docs/rules/RULES.txt    사람·에이전트가 바로 읽는 글 (한 줄에 금기 하나: "[영역키] 금기")
  docs/rules/RULES.docx   Word 문서 (금기 표)
  docs/rules/RULES.xlsx   Excel (시트: 금기 · 해도 되는 것 · 영역 · 에이전트)
read_rules(경로)는 어느 형식이든 다시 읽어 {"taboos", "allowed"}로 돌려주고, check_rules()는 세 파일이 원본과 같은지 본다 (Planner QA가 확인).
원본은 언제나 plan_rules.TABOOS다 — 파일이 고쳐져 있으면 따르지 않고 문제로 보고한다.

  python -m stairs_agents rules          # 세 파일 다시 쓰기
  python -m stairs_agents rules --check  # 원본과 같은지만
"""
from __future__ import annotations

import re
from pathlib import Path

from .plan_rules import AGENTS, ALLOWED, AREAS, FROZEN, TABOOS

NAMES = {"gameplay_mechanics": "게임플레이 메카닉", "character_design": "캐릭터 디자인", "storyboard": "스토리보드"}
FILES = ("RULES.txt", "RULES.docx", "RULES.xlsx")
TITLE = "승급의 계단 — 금기와 규칙 (Planner 백업)"
INTRO = [
    "이 파일은 stairs_agents/plan_rules.py(원본)에서 Planner가 만든 백업이다. Figma '에이전트 계획' 페이지를 읽지 못할 때 이 파일을 읽는다.",
    "모든 에이전트(Planner, Planner QA, Mechanics, Designer › Sprite · Animation · Sounds, Developer, Publisher, QA)는 일하기 전에 금기를 읽고 따른다.",
    "금기를 바꾸는 일은 계획에 넣지 않는다. 사람 검토의 고칠 점도 금기를 넘지 못한다. 이 파일을 고쳐도 원본이 이긴다 (Planner QA가 다르면 문제로 보고).",
]
CHECKS = [
    "일마다 touches(건드리는 영역)를 적는다. 얼린 영역(gameplay_mechanics · character_design · storyboard)을 적으면 그 일은 거절한다.",
    "영역을 다르게 적어도, 제목·내용에 '바꾸는 말'(바꾼다 · 늘린다 · 줄인다 · 추가 · 삭제 …)과 '얼린 대상'(판정 · 하트 · 위협 · 머리 모양 · 정장 색 · 컷신 순서 · 자막 …)이 함께 있으면 거절한다.",
    "Figma나 파일에서 읽은 계획에도 원본 금기를 다시 붙이고 다시 검사한다 (planner.from_figma).",
]


def rules_dir(paths) -> Path:
    """기본 출력 폴더면 저장소의 docs/rules, 아니면(시험 등) 출력 폴더 안 plan/rules"""
    default = Path(paths.out).resolve() == (Path(paths.root) / "output").resolve()
    return (Path(paths.docs) / "rules") if default else (Path(paths.out) / "plan" / "rules")


def _txt() -> str:
    out = [TITLE, "=" * 40, ""] + INTRO + ["", "## 금기 — 바꿀 수 없는 것", ""]
    for a, ts in TABOOS.items():
        out += [f"### {NAMES[a]} ({a}) — {FROZEN[a].split(' — ', 1)[1]}"] + [f"[{a}] {t}" for t in ts] + [""]
    out += ["## 해도 되는 것 (기획서를 그대로 따르는 일)", ""] + [f"[allowed] {t}" for t in ALLOWED]
    out += ["", "## 검사 방법 (plan_rules.py)", ""] + [f"- {t}" for t in CHECKS]
    out += ["", "## 영역 (touches에 쓰는 이름)", ""] + [f"- {k}: {v}" + ("  ← 얼린 영역 (쓰면 거절)" if k in FROZEN else "") for k, v in AREAS.items()]
    out += ["", "## 에이전트 (agent에 쓰는 이름)", "", ", ".join(AGENTS), ""]
    return "\n".join(out)


def _docx(path: Path):
    from docx import Document
    from docx.shared import Pt, RGBColor
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Malgun Gothic"; st.font.size = Pt(10)
    st.element.rPr.rFonts.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia", "Malgun Gothic")
    d.add_heading(TITLE, 0)
    for t in INTRO:
        d.add_paragraph(t)
    d.add_heading("금기 — 바꿀 수 없는 것", 1)
    tb = d.add_table(rows=1, cols=3); tb.style = "Table Grid"
    for c, h in zip(tb.rows[0].cells, ("영역 키", "영역", "금기")):
        c.text = h; c.paragraphs[0].runs[0].bold = True
    for a, ts in TABOOS.items():
        for t in ts:
            r = tb.add_row().cells; r[0].text = a; r[1].text = NAMES[a]; r[2].text = t
    d.add_heading("해도 되는 것", 1)
    for t in ALLOWED:
        d.add_paragraph(t, style="List Bullet")
    d.add_heading("검사 방법", 1)
    for t in CHECKS:
        d.add_paragraph(t, style="List Bullet")
    d.add_heading("영역 (touches)", 1)
    for k, v in AREAS.items():
        p = d.add_paragraph(f"{k}: {v}", style="List Bullet")
        if k in FROZEN:
            p.runs[0].font.color.rgb = RGBColor(0xA1, 0x3D, 0x3D)
    d.add_heading("에이전트", 1)
    d.add_paragraph(", ".join(AGENTS))
    d.core_properties.title = TITLE
    d.save(path)


def _xlsx(path: Path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    ws = wb.active; ws.title = "금기"
    ws.append(["영역 키", "영역", "금기"])
    for a, ts in TABOOS.items():
        for t in ts:
            ws.append([a, NAMES[a], t])
    ws2 = wb.create_sheet("해도 되는 것"); ws2.append(["해도 되는 것"]); [ws2.append([t]) for t in ALLOWED]
    ws3 = wb.create_sheet("영역"); ws3.append(["영역 키", "설명", "얼림"])
    for k, v in AREAS.items():
        ws3.append([k, v, "얼림 (쓰면 거절)" if k in FROZEN else ""])
    ws4 = wb.create_sheet("에이전트"); ws4.append(["에이전트"]); [ws4.append([a]) for a in AGENTS]
    ws5 = wb.create_sheet("읽는 법"); [ws5.append([t]) for t in [TITLE] + INTRO + CHECKS]
    for s, widths in ((ws, (22, 18, 120)), (ws2, (110,)), (ws3, (22, 90, 18)), (ws4, (24,)), (ws5, (140,))):
        for i, w in enumerate(widths):
            s.column_dimensions[chr(65 + i)].width = w
        for c in s[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="A13D3D" if s is ws else "5A5F66")
        for row in s.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    wb.save(path)


def write_rules(paths) -> list[Path]:
    d = rules_dir(paths); d.mkdir(parents=True, exist_ok=True)
    (d / "RULES.txt").write_text(_txt(), encoding="utf-8")
    out = [d / "RULES.txt"]
    for name, fn in (("RULES.docx", _docx), ("RULES.xlsx", _xlsx)):
        try:
            f = d / name
            if f.exists():   # 내용이 원본과 같으면 다시 쓰지 않는다 (docx · xlsx는 쓸 때마다 시각이 바뀌어 git에 차이가 생김)
                try:
                    got = read_rules(f)
                    if got["taboos"] == TABOOS and got["allowed"] == ALLOWED:
                        out.append(f); continue
                except Exception:
                    pass
            fn(f); out.append(f)
        except ImportError:   # python-docx · openpyxl이 없으면 txt만 (requirements.txt에 있다)
            pass
    return out


def read_rules(path) -> dict:
    """백업 파일 하나 → {"taboos": {영역키: [금기...]}, "allowed": [...]}"""
    path = Path(path); tab, allowed = {a: [] for a in TABOOS}, []
    if path.suffix == ".txt":
        for ln in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\[(\w+)\] (.+)$", ln.strip())
            if m and m.group(1) in tab:
                tab[m.group(1)].append(m.group(2))
            elif m and m.group(1) == "allowed":
                allowed.append(m.group(2))
    elif path.suffix == ".xlsx":
        from openpyxl import load_workbook
        wb = load_workbook(path, read_only=True)
        try:
            for a, _, t in list(wb["금기"].iter_rows(min_row=2, values_only=True)):
                if a in tab and t:
                    tab[a].append(str(t))
            allowed = [str(r[0]) for r in wb["해도 되는 것"].iter_rows(min_row=2, values_only=True) if r[0]]
        finally:
            wb.close()   # 읽기 전용은 파일을 열어 둔다 (Windows에서 지우거나 다시 쓰지 못함)
    elif path.suffix == ".docx":
        from docx import Document
        d = Document(path)
        for row in d.tables[0].rows[1:]:
            a, _, t = (c.text for c in row.cells)
            if a in tab:
                tab[a].append(t)
        ps = d.paragraphs
        i = next(i for i, p in enumerate(ps) if p.style.name.startswith("Heading") and p.text == "해도 되는 것")
        for p in ps[i + 1:]:
            if p.style.name.startswith("Heading"):
                break
            allowed.append(p.text)
    else:
        raise ValueError(f"읽을 수 없는 형식: {path}")
    return {"taboos": tab, "allowed": allowed}


def check_rules(paths) -> list[str]:
    """세 백업 파일이 원본(plan_rules)과 같은지. 다른 점 목록 (빈 목록이면 같음)"""
    d, probs = rules_dir(paths), []
    for name in FILES:
        f = d / name
        if not f.exists():
            probs.append(f"{name} 없음 (python -m stairs_agents rules 로 만든다)"); continue
        try:
            got = read_rules(f)
        except Exception as e:   # 깨진 파일
            probs.append(f"{name} 을 읽지 못함: {e}"); continue
        for a, ts in TABOOS.items():
            if got["taboos"].get(a) != ts:
                probs.append(f"{name} 의 {NAMES[a]} 금기가 원본과 다름 ({len(got['taboos'].get(a) or [])}줄 / 원본 {len(ts)}줄)")
        if got["allowed"] != ALLOWED:
            probs.append(f"{name} 의 '해도 되는 것'이 원본과 다름")
    return probs


def backup_text(paths) -> str:
    """에이전트 요청에 붙일 금기 (백업 파일에서). 파일이 원본과 다르거나 없으면 원본으로"""
    d = rules_dir(paths)
    for name in FILES:
        f = d / name
        if f.exists():
            try:
                got = read_rules(f)
            except Exception:
                continue
            if all(got["taboos"].get(a) == ts for a, ts in TABOOS.items()):
                return f"# 금기와 규칙 (백업 {f.name})\n" + "\n".join(f"- [{NAMES[a]}] {t}" for a, ts in got["taboos"].items() for t in ts)
    return "# 금기와 규칙 (plan_rules.py 원본)\n" + "\n".join(f"- [{NAMES[a]}] {t}" for a, ts in TABOOS.items() for t in ts)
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
                  "player 시트에 눈과 입을 추가한다", "민얼굴을 없앤다",                                         # 캐릭터 디자인 (얼굴)
                  "엔딩 이야기를 바꾼다", "기승전결을 새로 짠다", "줄거리를 바꿔 본다",                          # 스토리보드 (큰 줄기)
                  "순서는 그대로 두고 하트 수를 바꾼다",                                                       # 그대로 두는 절 뒤의 바꾸는 절
                  "20층에 승급 심사를 넣는다", "승급 층을 공격 없는 층으로 만든다", "40층을 쉬어 가는 층으로"]:   # 요청하지 않은 승급 심사 장치
            self.assertTrue(check_task(task(t, touches=["art_quality"])), t)

    def test_cutscenes_can_be_remade_keeping_the_rough_storyline(self):
        for t in ["인트로 컷신의 장면 순서와 자막을 바꾼다", "엔딩 컷신 길이를 줄인다", "컷신 장면 그림을 게임 아트 그림체로 다시 그린다"]:
            self.assertEqual(check_task(task(t, touches=["cutscene"], agent="designer_sprite")), [], t)

    def test_keeping_or_following_a_rule_is_not_a_change(self):
        for t in ["소리만 키우고 패링 판정 타이밍은 바꾸지 않는다", "화면 배치를 다듬는다. 새 위협·장애물을 더하거나 빼지 않는다",
                  "눈·코·입·귀 같은 이목구비 픽셀을 없애고 체형은 그대로 둔다", "사람 시트를 민얼굴 규칙대로 바꾼다",
                  "줄거리는 입사 → 구조조정 통보 → 간부 승급 → 명단 → CEO → 다시 1층을 따른다",
                  "승급 층에는 승급 심사 장치를 넣지 않는다"]:   # '구조조정'의 '조정'은 바꾸는 말이 아니다
            self.assertEqual(check_task(task(t, touches=["art_quality"], agent="designer_sprite")), [], t)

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

    def test_figma_script_has_taboo_box_and_machine_data(self):
        js = figma_script(enforce(json.loads(json.dumps(DEFAULT_PLAN))))
        self.assertIn("금기 — 바꿀 수 없는 것", js); self.assertIn("금기 (Taboos)", js)
        self.assertIn("plan.json (에이전트가 읽는 것)", js)
        self.assertIn("패링 판정 0.20초", js); self.assertIn("민얼굴", js); self.assertIn("기승전결", js)
        self.assertNotIn(".resize(w, 10)", js)   # 높이를 고정해 찌그러뜨리던 것

    def test_reading_from_figma_always_carries_taboos(self):
        from stairs_agents.plan_rules import TABOOS
        from stairs_agents.planner import from_figma, with_taboos
        plan = enforce(json.loads(json.dumps(DEFAULT_PLAN)))
        # 페이지의 계획 데이터에서 금기를 지워도, 사람이 금기를 어기는 일을 넣어도
        data = {k: v for k, v in plan.items() if k not in ("taboos", "allowed", "rules")}
        data["tasks"] = data["tasks"] + [task("하트를 5개로 늘린다", id="T9", done_when="pytest 통과")]
        got = from_figma({"data": json.dumps(data, ensure_ascii=False), "taboos": []})
        self.assertEqual(got["taboos"], TABOOS)
        self.assertNotIn("T9", [t["id"] for t in got["tasks"]]); self.assertIn("T9", [t["id"] for t in got["rejected"]])
        self.assertFalse(got["source"]["taboos_on_page"])
        self.assertTrue(from_figma({"data": json.dumps(data), "taboos": ["x"]})["source"]["taboos_on_page"])
        self.assertEqual(with_taboos({"taboos": {"x": []}})["taboos"], TABOOS)   # 계획에 적힌 금기보다 코드의 금기가 이긴다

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
        plan = enforce(json.loads(json.dumps(DEFAULT_PLAN)))
        # 그 하위 에이전트의 일이 있으면 들어간 것 ([사운드] → T4)
        covered = {"sound": {"issues": [{"severity": "high", "asset": "[사운드] sfx_step (0.08초)", "problem": "묻힘"}]}}
        self.assertEqual(self.report(plan, covered).verdict, "pass")
        # 맡을 일이 없는 문제는 빠진 것
        last = {"screens": {"issues": [{"severity": "high", "asset": "cs_hero", "problem": "컷신 주인공이 잘림"}]}}
        self.assertTrue(any("cs_hero" in i["problem"] for i in self.report(plan, last).issues))
        no_sound = {**plan, "tasks": [t for t in plan["tasks"] if t["id"] != "T4"]}
        self.assertTrue(any("sfx_step" in i["problem"] for i in self.report(no_sound, covered).issues))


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


class RulesBackup(unittest.TestCase):
    """금기와 규칙 백업 파일 (Figma를 못 읽을 때): txt · docx · xlsx"""

    def paths(self, d):
        root = Path(d); (root / "docs").mkdir()
        return Paths(root=root, out=root / "output")

    def test_three_formats_read_back_the_same_taboos(self):
        from stairs_agents.plan_rules import ALLOWED, TABOOS
        from stairs_agents.rules_files import check_rules, read_rules, rules_dir, write_rules
        with tempfile.TemporaryDirectory() as d:
            p = self.paths(d)
            files = write_rules(p)
            self.assertEqual([f.name for f in files], ["RULES.txt", "RULES.docx", "RULES.xlsx"])
            self.assertEqual(rules_dir(p), p.docs / "rules")
            for f in files:
                got = read_rules(f)
                self.assertEqual(got["taboos"], TABOOS, f.name); self.assertEqual(got["allowed"], ALLOWED, f.name)
            self.assertEqual(check_rules(p), [])

    def test_edited_or_missing_backup_is_reported_and_not_trusted(self):
        from stairs_agents.rules_files import backup_text, check_rules, rules_dir, write_rules
        with tempfile.TemporaryDirectory() as d:
            p = self.paths(d); write_rules(p)
            f = rules_dir(p) / "RULES.txt"
            f.write_text(f.read_text(encoding="utf-8").replace("패링 판정 0.20초", "패링 판정 0.50초"), encoding="utf-8")
            (rules_dir(p) / "RULES.xlsx").unlink()
            probs = check_rules(p)
            self.assertTrue(any("RULES.txt" in x and "게임플레이 메카닉" in x for x in probs))
            self.assertTrue(any("RULES.xlsx 없음" in x for x in probs))
            txt = backup_text(p)   # 고친 txt는 건너뛰고 원본과 같은 docx를 읽는다
            self.assertIn("RULES.docx", txt); self.assertIn("0.20초", txt); self.assertNotIn("0.50초", txt)

    def test_agents_get_taboos_even_without_plan_or_figma(self):
        from stairs_agents.rules_files import write_rules
        with tempfile.TemporaryDirectory() as d:
            p = self.paths(d)
            self.assertIn("민얼굴", plan_context(p, "designer"))   # 백업 파일도 없으면 원본에서
            write_rules(p)
            ctx = plan_context(p, "developer")
            self.assertIn("RULES.txt", ctx); self.assertIn("패링 판정 0.20초", ctx); self.assertIn("기승전결", ctx)

    def test_planner_writes_backup_and_planner_qa_checks_it(self):
        from stairs_agents.qa_planner import PlannerQAAgent
        from stairs_agents.rules_files import rules_dir
        with tempfile.TemporaryDirectory() as d:
            ctx = PlanReview().ctx(d)
            PlannerAgent(ctx.llm, ctx.paths).run()
            self.assertTrue((rules_dir(ctx.paths) / "RULES.xlsx").exists())
            rep = PlannerQAAgent(ctx.llm, ctx.paths).run()
            self.assertTrue(next(c for c in rep["checks"] if c["id"] == "금기 백업 파일")["ok"])
            (rules_dir(ctx.paths) / "RULES.docx").unlink()
            rep = PlannerQAAgent(ctx.llm, ctx.paths).run()
            self.assertFalse(next(c for c in rep["checks"] if c["id"] == "금기 백업 파일")["ok"])


if __name__ == "__main__":
    unittest.main()
```
