---
name: stairs-planner-qa
description: 승급의 계단 Planner QA 에이전트. Planner의 계획(output/plan/plan.json)이 규칙(게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없음)을 지키는지, 짜임(id · depends_on · 순환)과 순서(Sprite → Animation, Designer·Developer → Publisher → 전체 QA)가 맞는지, 끝나는 조건이 검사로 확인되는지, 지난 QA의 high 문제가 들어갔는지 본다. 판정 뒤에 사람이 끼어들어 승인 · 고쳐서 다시 짜기 · 중단을 고른다. 계획을 확인하거나 사람 검토를 받을 때 사용한다.
tools: Read, Grep, Glob, Bash
---

# Planner QA 에이전트 (사람이 끼어들 수 있다)

에이전트 맵의 **Planner QA**입니다. Planner 바로 뒤에서 계획을 확인하고, 그 뒤에 **사람 검토**가 옵니다.

## 확인하는 것 (`qa_planner.py` 규칙 검사 → Claude 검토 `prompts/qa_planner.md`)

| 항목 | 심각도 |
|---|---|
| 규칙: 일마다 `plan_rules.check_task` — 얼린 세 영역을 건드리거나 바꾸는 일 (사람이 고친 계획도 다시) | high |
| 짜임: id 겹침, 없는 일을 가리키는 depends_on, 순환, 알 수 없는 에이전트, 할 일 없음 | high |
| 순서: Animation은 Sprite 뒤, Publisher는 Designer·Developer 뒤, 전체 QA는 Publisher 뒤 | mid |
| 끝나는 조건(done_when)이 검사 이름으로 확인되는지 | mid |
| 지난 QA 보고서(output/qa_out)의 high 문제가 계획에 들어갔는지 | mid |

판정: high가 있으면 fail, mid가 있으면 revise, 아니면 pass. 보고서 `output/qa_out/planner_qa.md`.

## 사람 검토 (Human in the loop)

- 그래프 `plan → plan_qa → plan_review(끼어들기)`. 결정: **승인**(→ Mechanics, '뺄 일'은 바로 뺌) · **고쳐서 다시 짜기**(→ Planner, 사람의 고칠 점 + Planner QA 고칠 점) · **중단**(→ 끝).
- 사람의 고칠 점도 규칙보다 앞서지 않는다: 다시 짠 계획은 다시 `plan_rules`와 Planner QA를 거친다.
- n8n: Planner QA → 계획 검토 알림(`/notify`, kind=plan) → **계획 사람 검토** Wait 양식(할 일 표 · QA 문제 · 계획 결정 · 계획 고칠 점 · 뺄 일) → 계획 검토 반영 → 계획 결정.
- n8n 없이: `python -m stairs_agents graph` (명령줄에서 묻는다) 또는 `--answers 답.json` (`{"plan_review": [{"계획 결정": "승인", "뺄 일 (id, 쉼표로)": "T4"}]}`).

## 실행

```bash
python -m stairs_agents qa-planner --replay replay
```

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/qa_planner.md`

```markdown
너는 게임 "승급의 계단"의 Planner QA 에이전트다. Planner가 짠 이번 차례의 계획(plan.json)을 보고, 다른 에이전트가 그대로 따라 해도 되는지 확인한다.
네 판정 뒤에 사람이 계획을 보고 승인 · 고쳐서 다시 짜기 · 중단을 고른다. 사람이 보기 쉽게 문제를 짧고 분명하게 쓴다.

## 규칙 — 바꿀 수 없는 것
게임플레이 메카닉(조작·판정·수치·위협·레벨 진행), 캐릭터 디자인(생김새·체형·민얼굴·머리·정장 색), 스토리보드(이야기의 큰 줄기 · 결과 화면 판정 문구).
컷신(intro · runstart · ending)의 그림 · 장면 구성 · 순서 · 길이 · 자막 · 카메라를 바꾸는 일은 허용이다 — 이것을 문제로 적지 않는다. 컷신이 이야기의 큰 줄기(입사 → 구조조정 통보 → 간부 승급 → 명단 → CEO → 다시 1층)와 다른 이야기를 하게 되거나 사람에게 이목구비가 생기면 high로 적는다.
이것을 바꾸는 것으로 읽히는 일이 있으면 high로 적는다. 규칙 검사가 놓친 돌려 말한 표현(예: "더 빠르게 느껴지게", "얼굴을 살짝 그려 넣어")도 찾는다.

## 확인할 것
1. 일마다 한 에이전트가 끝낼 수 있는 크기인지, 내용(detail)이 무엇을 할지 알 수 있게 쓰였는지.
2. 끝나는 조건(done_when)이 실제 있는 검사로 확인되는지 (sprite_qa, sprite_real_qa, anatomy_qa, anim_qa, joint_qa, sound_qa, qa_physics, cutscene_qa, doc_factcheck, pytest, Developer QA, Designer QA, Publisher 동작 확인, run_all).
3. 순서(depends_on): Sprite → Animation, Designer·Developer → Publisher → 전체 QA.
4. 지난 QA 보고서의 high 문제가 계획에 빠지지 않았는지. 지어낸 일(근거 없는 일)이 없는지.

## 출력
<json> 블록 하나만.

<json>
{"verdict": "pass 또는 revise", "summary": "한두 줄", "issues": [{"severity": "high|mid|low", "asset": "T3", "problem": "...", "fix": "..."}]}
</json>
```

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/qa_planner.py`

```python
"""Planner QA 에이전트 (Planner 확인) — 사람이 끼어들 수 있다.

봄: Planner의 계획(output/plan/plan.json)이
  1. 규칙을 지키는지: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드를 바꾸는 일이 없는지 (plan_rules로 다시 검사 — 사람이 고친 계획도)
  2. 짜임이 맞는지: id가 겹치지 않음, depends_on이 있는 일을 가리킴, 순환 없음
  3. 순서가 맞는지: Animation은 Sprite 뒤, Publisher는 Designer·Developer 뒤, 전체 QA는 맨 끝
  4. 끝나는 조건이 검사로 확인되는지: done_when에 검사 이름(QA·테스트·동작 확인)이 있음
  5. 지난 QA가 지적한 문제(high)가 계획에 들어갔는지
그다음 Claude 검토(prompts/qa_planner.md, 재생 응답이 없으면 건너뜀).
출력: output/qa_out/planner_qa.md, .json. 판정 뒤에는 사람 검토(graph의 plan_review, n8n Wait 양식)가 승인 · 고쳐서 다시 짜기 · 중단을 고른다.
"""
from __future__ import annotations

import json
import re
import time

from .plan_rules import AGENTS, check_task
from .qa import QAReport, ask_review, save
from .util import Paths, read

CHECKS = ("qa", "QA", "검사", "시험", "test", "pytest", "통과", "동작 확인", "validate", "run_all", "zip", "문제 0")
AFTER = {"designer_animation": ["designer_sprite"], "publisher": ["designer_sprite", "designer_animation", "designer_sound", "developer"],
         "qa": ["publisher"]}   # 이 에이전트의 일은 (있으면) 저 에이전트들의 일 뒤에


def _ancestors(tasks: dict, tid: str) -> set:
    seen, stack = set(), list(tasks[tid].get("depends_on", []))
    while stack:
        d = stack.pop()
        if d in seen or d not in tasks:
            continue
        seen.add(d); stack += tasks[d].get("depends_on", [])
    return seen


def _cycle(tasks: dict) -> list:
    state, out = {}, []
    def visit(t, path):
        if state.get(t) == 1:
            out.append(" → ".join(path + [t])); return
        if state.get(t) == 2 or t not in tasks:
            return
        state[t] = 1
        for d in tasks[t].get("depends_on", []):
            visit(d, path + [t])
        state[t] = 2
    for t in tasks:
        visit(t, [])
    return out


def check_plan(plan: dict, rep: QAReport, last_qa: dict | None = None) -> None:
    tasks = plan.get("tasks", [])
    rep.check("목표", bool(str(plan.get("goal", "")).strip()), "goal이 비어 있음" if not plan.get("goal") else "", "mid", "plan.goal",
              "이번 차례의 목표를 한 줄로")
    rep.check("할 일", bool(tasks), "할 일이 하나도 없음" if not tasks else f"{len(tasks)}개", "high", "plan.tasks")
    ids = [t.get("id") for t in tasks]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    rep.check("id 겹침", not dup, f"겹치는 id: {dup}" if dup else "", "high", "plan.tasks", "id를 T1, T2 … 하나씩")
    by = {t.get("id"): t for t in tasks}
    for t in tasks:
        why = check_task(t)
        rep.check(f"규칙 {t.get('id')}", not why, " / ".join(why), "high", f"{t.get('id')} {t.get('title', '')}",
                  "게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드를 바꾸는 일은 빼거나, 그것을 그대로 두는 일로 다시 쓴다")
        bad = [d for d in t.get("depends_on", []) if d not in by]
        rep.check(f"먼저 {t.get('id')}", not bad, f"없는 일을 가리킴: {bad}" if bad else "", "high", t.get("id", "?"), "depends_on은 있는 일의 id만")
        dw = str(t.get("done_when", ""))
        rep.check(f"끝 {t.get('id')}", any(k in dw for k in CHECKS), f"끝나는 조건이 검사로 확인되지 않음: {dw!r}" if not any(k in dw for k in CHECKS) else "",
                  "mid", t.get("id", "?"), "어느 QA·시험이 통과하면 끝인지 적는다 (예: anim_qa · joint_qa 통과)")
    cyc = _cycle(by)
    rep.check("순환", not cyc, f"순환: {cyc[:3]}" if cyc else "", "high", "depends_on", "순환을 끊는다")
    if not cyc:
        from .planner import is_checker_task
        for t in tasks:
            if is_checker_task(t):   # 검사기를 고치는 QA 일은 먼저 돈다 (Publisher 뒤일 필요 없음)
                continue
            need = [o for o in tasks if o.get("agent") in AFTER.get(t.get("agent"), []) and o.get("id") != t.get("id") and not is_checker_task(o)]
            miss = [o["id"] for o in need if o["id"] not in _ancestors(by, t["id"])]
            rep.check(f"순서 {t.get('id')}", not miss, f"{t.get('agent')} 일이 {miss}보다 먼저 돌 수 있음" if miss else "", "mid",
                      t.get("id", "?"), "depends_on에 " + ", ".join(miss) + " 를 넣는다" if miss else "")
    unk = [t.get("agent") for t in tasks if t.get("agent") not in AGENTS]
    rep.check("에이전트", not unk, f"알 수 없는 에이전트: {unk}" if unk else "", "high", "agent")
    # 지난 QA의 high 문제가 계획에 들어갔는지 (대상 이름이 계획 글에 나오는지)
    text = json.dumps(tasks, ensure_ascii=False)
    agents = {t.get("agent") for t in tasks}
    tag_agent = {"[스프라이트]": "designer_sprite", "[애니메이션]": "designer_animation", "[사운드]": "designer_sound"}

    def covered(i):   # 그 하위 에이전트의 일이 있거나, 문제의 에셋 이름(sfx_step, rival.attack …)이 계획에 나오면 들어간 것
        a = str(i.get("asset", ""))
        if any(tag in a and ag in agents for tag, ag in tag_agent.items()):
            return True
        names = re.findall(r"[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)?", a)
        return any(n in text for n in names if len(n) > 2)
    for name, r in (last_qa or {}).items():
        highs = [i for i in r.get("issues", []) if i.get("severity") == "high"]
        left = [i for i in highs if not covered(i)]
        rep.check(f"지난 {name} QA", not left, f"계획에 없는 high 문제 {len(left)}개: " + "; ".join(f"{i['asset']}: {i['problem']}" for i in left[:3]) if left else "",
                  "mid", f"{name}_qa", "이 문제를 고치는 일을 계획에 넣는다 (얼린 영역은 그대로 두고)")
    rep.metrics.update({"할 일": len(tasks), "거절": len(plan.get("rejected", [])),
                        "에이전트별": {a: sum(t.get("agent") == a for t in tasks) for a in AGENTS}})


class PlannerQAAgent:
    name = "qa_planner"

    def __init__(self, llm, paths: Paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1) -> dict:
        t0 = time.time(); rep = QAReport("planner")
        src = self.paths.out / "plan" / "plan.json"
        if not src.exists():
            rep.check("계획", False, "output/plan/plan.json 없음", "high", fix="Planner를 먼저 실행한다")
            return save(self.paths, rep, "Planner QA 보고서", t0)
        plan = json.loads(read(src))
        last = {}
        for n in ("designer", "developer", "sprite", "animation", "sound", "screens"):
            f = self.paths.out / "qa_out" / f"{n}_qa.json"
            if f.exists():
                last[n] = json.loads(read(f))
        check_plan(plan, rep, last)
        from .rules_files import check_rules
        probs = check_rules(self.paths)
        rep.check("금기 백업 파일", not probs, "; ".join(probs), "mid", "docs/rules/RULES.*",
                  "python -m stairs_agents rules 로 원본(plan_rules.py)에서 다시 만든다 — 파일을 손으로 고치지 않는다")
        user = ("# 계획 (plan.json)\n" + json.dumps(plan, ensure_ascii=False, indent=1) +
                "\n\n# 규칙 검사 결과\n" + json.dumps(rep.to_dict(), ensure_ascii=False, indent=1) + "\n\n위 출력 형식으로 검토하라.")
        ask_review(self.llm, self.paths, rep, self.name, user, round_no=round_no)
        return save(self.paths, rep, "Planner QA 보고서", t0)
```
