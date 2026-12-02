---
name: stairs-refactor
description: 승급의 계단 Refactor 에이전트(리팩토링 하네스 1회). Developer QA를 통과한 game.js를 코드 생성 기준(docs/rules/CODEGEN.md)으로 재고, 위반이 있으면 동작을 바꾸지 않는 리팩토링 후보를 만든 뒤 기준 점수·문법·동작 동일성(고정 프레임 재생 비교)을 모두 통과할 때만 쓴다. 코드 품질 기준을 재거나 리팩토링할 때 사용한다.
tools: Read, Grep, Glob, Bash, Edit, Write
---

# Refactor 에이전트 (리팩토링 하네스 1회)

Developer 개발 루프 뒤, 합류(JOIN) 전에 한 번 도는 하네스입니다. 코드 생성 기준은 `docs/rules/CODEGEN.md`에 있습니다.

```
developer → developer_qa → refactor → refactor_qa → join → publisher
```

## 입력과 출력

- 입력: `output/dev_out/game.js` (또는 `--target` 폴더), `docs/rules/CODEGEN.md`, `prompts/refactor.md`
- 출력: `output/refactor/` — `before/game.js`, `candidate/game.js`, `refactor_report.md`·`.json` (전후 측정값, 받아들였는지, 되돌린 이유)

## 하는 일

1. **refactor**: `codegen_metrics.py`가 기준 C1~C7(외부 의존, CONFIG 밖 숫자, 함수 길이, 중첩, 중복, 긴 줄, 시험 훅)을 잰다. mid·high 위반이 있으면 위반 목록만 Claude에 주어 리팩토링 후보를 받는다. 없으면 건너뛴다.
2. **refactor_qa**: 셋 다 통과해야 후보를 `game.js`에 쓴다. 하나라도 틀리면 리팩토링 전 코드를 그대로 둔다.
   - 기준 점수: 벌점이 늘지 않고, 새 high 위반이 없고, `window.__stairs` 키가 그대로 (`codegen_metrics.compare`)
   - 문법: `node --check`
   - 동작 동일성(C10): `behavior_check.py`가 requestAnimationFrame·performance.now·Date.now·Math.random을 고정해 1/60초씩 돌리고, 시나리오 `bot`·`idle`·`keys`에서 전후 `window.__stairs` 기록이 한 프레임도 다르지 않은지 본다
3. 금기(게임플레이 메카닉·캐릭터 디자인·스토리보드)는 리팩토링에서도 그대로다. CONFIG 숫자는 바꾸지 않고, 이름 없는 숫자를 같은 값으로 옮기기만 한다.

## 실행

```bash
python -m stairs_agents refactor --measure-only --target demo_api   # 기준만 재기
python -m stairs_agents refactor --replay replay --target demo_api  # 재생 응답(replay/refactor_game_demo_api.txt)으로 한 번
python -m stairs_agents refactor                                    # Claude API, output/dev_out
python -m stairs_agents.behavior_check 이전폴더 이후폴더             # 동작 동일성만
```

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/refactor.md`

```markdown
너는 게임 "승급의 계단"의 Refactor 에이전트다. Developer가 만든 game.js를 코드 생성 기준(docs/rules/CODEGEN.md)에 맞게 리팩토링한다.

## 가장 중요한 규칙: 동작을 바꾸지 않는다
- 너의 결과는 같은 시드·같은 입력·고정 프레임으로 리팩토링 전 코드와 나란히 돌려 비교한다. window.__stairs 상태가 한 프레임이라도 다르면 너의 결과는 버려진다.
- 그러니 계산 순서, 난수(rand) 호출 순서와 횟수, 프레임마다 하는 일의 순서, 조건의 경계(<, <=)를 그대로 둔다.
- CONFIG의 숫자 값을 바꾸지 않는다. 규칙 함수 안의 이름 없는 숫자를 CONFIG로 옮길 때는 같은 값으로 옮긴다.
- 기능을 더하거나 빼지 않는다. 버그처럼 보여도 고치지 않는다 (그건 Developer의 일이다).
- 금기: 게임플레이 메카닉, 캐릭터 디자인, 스토리보드·컷신(CUTSCENES)을 바꾸지 않는다.
- window.__stairs의 키, 화면 이름 문자열, 키 코드(ArrowLeft/Right, KeyQ/E, Escape, Enter)를 그대로 둔다.

## 할 일 (입력의 "기준 위반 목록"만)
- C3 긴 함수 → 역할별 보조 함수로 나눈다 (예: drawPlayWorld → 배경·계단·인물·효과 그리기)
- C4 깊은 중첩 → 일찍 돌려주기, 보조 함수
- C2 규칙 함수 안 숫자 → CONFIG에 이름 붙여 옮기고 주석에 "리팩토링: 원래 ○○ 안의 값"
- C5 중복 → 공통 함수
- C6 긴 줄 → 나눈다
- 위반 목록에 없는 부분은 건드리지 않는다. 주석은 한국어로 유지한다.

## 출력 형식
<file path="game.js"> ... 리팩토링한 game.js 전체 ... </file>
블록 밖에는 무엇을 왜 바꿨는지 5줄 이내로 쓴다.
```

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/refactor.py`

````python
"""Refactor 에이전트와 Refactor QA — Developer 뒤에 한 번 도는 리팩토링 하네스 (docs/rules/CODEGEN.md).

  refactor     : game.js를 코드 생성 기준으로 재고, mid·high 위반이 있으면 Claude에 리팩토링을 맡겨 후보를 받는다
  refactor_qa  : 후보가 (1) 기준 벌점을 늘리지 않고 (2) 문법이 맞고 (3) 동작이 같을 때만 game.js를 바꾼다. 아니면 그대로 둔다

  python -m stairs_agents refactor                     # output/dev_out (파이프라인 결과)
  python -m stairs_agents refactor --target demo_api   # 지금 게임 폴더에 바로
"""
from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

from . import codegen_metrics as cm
from .llm import LLMError, ReplayClient
from .util import Paths, extract_files, load_prompt, log, read, write_json


class RefactorAgent:
    name = "refactor"

    def __init__(self, llm, paths: Paths, target: Path | None = None):
        self.llm, self.paths = llm, paths
        self.target = Path(target) if target else paths.dev_out
        self.out = paths.out / "refactor"

    def run(self, round_no: int = 1) -> dict:
        """후보 game.js를 output/refactor/candidate/에 만든다. 결과: {status, before, reason}"""
        t0 = time.time()
        game = self.target / "game.js"
        if self.out.exists():
            shutil.rmtree(self.out)
        (self.out / "before").mkdir(parents=True)
        code = read(game)
        (self.out / "before" / "game.js").write_text(code, encoding="utf-8")
        before = cm.measure(code)
        res = {"target": str(self.target), "before": before, "status": "skipped", "reason": ""}
        todo = [i for i in before["issues"] if i["severity"] in ("high", "mid")]
        if not todo:
            res["reason"] = "기준 위반 없음 (mid·high 0건)"
        else:
            req = ("# 코드 생성 기준 (docs/rules/CODEGEN.md)\n" + read(self.paths.root / "docs" / "rules" / "CODEGEN.md") +
                   "\n\n# 기준 위반 목록 (이것만 고친다)\n" +
                   "\n".join(f"- [{i['severity']}] {i['rule']} {i['target']}: {i['problem']} -> {i['fix']}" for i in todo) +
                   "\n\n# 리팩토링할 game.js\n```js\n" + code + "\n```")
            # 재생 응답은 대상 폴더별로 (output/dev_out → refactor_game.txt, demo_api → refactor_game_demo_api.txt)
            step = ("game" if self.target == self.paths.dev_out else f"game_{self.target.name}") + (f"_r{round_no}" if round_no > 1 else "")
            try:
                files = extract_files(self.llm.complete(self.name, step, load_prompt(self.paths, "refactor"), req))
                if "game.js" not in files:
                    raise ValueError("응답에 game.js가 없음")
                (self.out / "candidate").mkdir(parents=True)
                (self.out / "candidate" / "game.js").write_text(files["game.js"], encoding="utf-8")
                res["status"], res["reason"] = "candidate", f"위반 {len(todo)}건을 고친 후보"
            except LLMError as e:
                if not isinstance(self.llm, ReplayClient):
                    raise
                res["reason"] = f"재생 응답 없음 — 측정만 함 ({e})"
        write_json(self.out / "refactor_agent.json", res)
        log.info("[Refactor] %s: %s (벌점 %d, %.1f초)", res["status"], res["reason"], before["penalty"], time.time() - t0)
        return res


def _node_check(path: Path) -> tuple[bool, str]:
    try:
        r = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True, timeout=60)
        return r.returncode == 0, (r.stderr or "통과").strip()[:300]
    except FileNotFoundError:
        return True, "node 없음, 건너뜀"


class RefactorQAAgent:
    """후보를 받아들일지 정한다. 받아들이면 target/game.js를 바꾸고, 아니면 그대로 둔다(되돌림)."""
    name = "qa_refactor"

    def __init__(self, paths: Paths, target: Path | None = None, scenarios=None, behavior=True):
        self.paths, self.scenarios, self.behavior = paths, scenarios, behavior
        self.target = Path(target) if target else paths.dev_out
        self.out = paths.out / "refactor"

    def run(self) -> dict:
        t0 = time.time()
        cand = self.out / "candidate" / "game.js"
        before = cm.measure(read(self.out / "before" / "game.js")) if (self.out / "before" / "game.js").exists() \
            else cm.measure(read(self.target / "game.js"))
        rep = {"target": str(self.target), "accepted": False, "checks": [], "before": before["metrics"],
               "beforePenalty": before["penalty"]}
        if not cand.exists():
            rep["verdict"], rep["reason"] = "skipped", "후보 없음 (위반이 없거나 재생 응답 없음)"
            return self._save(rep, t0)
        code = read(cand)
        after = cm.measure(code)
        rep.update(after=after["metrics"], afterPenalty=after["penalty"], afterIssues=after["issues"])
        worse = cm.compare(before, after)
        rep["checks"].append({"id": "기준 점수", "ok": not worse, "detail": "; ".join(w["problem"] for w in worse) or
                              f"벌점 {before['penalty']} → {after['penalty']}"})
        ok, msg = _node_check(cand)
        rep["checks"].append({"id": "JS 문법", "ok": ok, "detail": msg})
        if self.behavior and all(c["ok"] for c in rep["checks"]):
            from .behavior_check import compare, with_game_js
            b = compare(self.target, with_game_js(self.target, code), self.scenarios)
            diff = {k: v["first_diff"] for k, v in b["scenarios"].items() if not v["same"]}
            rep["checks"].append({"id": "동작 동일성 (C10)", "ok": b["same"],
                                  "detail": "시나리오 " + ", ".join(f"{k} {v['samples']}칸" for k, v in b["scenarios"].items()) +
                                            ("" if b["same"] else f" — 갈라짐: {diff}")})
        rep["accepted"] = all(c["ok"] for c in rep["checks"])
        if rep["accepted"]:
            shutil.copy(cand, self.target / "game.js")
            rep["verdict"], rep["reason"] = "pass", "리팩토링본을 씀"
        else:
            rep["verdict"] = "reverted"
            rep["reason"] = "리팩토링 전 코드를 그대로 둠: " + ", ".join(c["id"] for c in rep["checks"] if not c["ok"])
        return self._save(rep, t0)

    def _save(self, rep: dict, t0: float) -> dict:
        rep["seconds"] = round(time.time() - t0, 1)
        write_json(self.out / "refactor_report.json", rep)
        lines = [f"# 리팩토링 하네스 보고 — {rep['verdict']}", "", rep.get("reason", ""), ""]
        if "after" in rep:
            lines += ["| 측정 | 전 | 후 |", "|---|---|---|"]
            for k in ("lines", "functions", "maxFunctionLines", "longFunctions", "maxNest", "magicInLogic", "duplicateBlocks", "longLines"):
                lines.append(f"| {k} | {rep['before'].get(k)} | {rep['after'].get(k)} |")
            lines.append(f"| 벌점 | {rep['beforePenalty']} | {rep['afterPenalty']} |")
        lines += ["", "## 확인"] + [f"- {'통과' if c['ok'] else '실패'} {c['id']}: {c['detail']}" for c in rep["checks"]]
        (self.out / "refactor_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        log.info("[Refactor QA] %s — %s (%.1f초)", rep["verdict"], rep.get("reason", ""), rep["seconds"])
        return rep
````

### `stairs_agents/codegen_metrics.py`

```python
"""코드 생성 기준(docs/rules/CODEGEN.md)을 game.js에서 잰다. LLM 없이 도는 정적 측정.

  python -m stairs_agents.codegen_metrics demo_api/game.js

기준마다 측정값과 문제(severity)를 돌려준다. 리팩토링 하네스는 이 결과를 리팩토링 전후로 비교한다.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

# 기준값 (docs/rules/CODEGEN.md와 같게 유지)
FN_MID, FN_HIGH = 80, 150           # C3 함수 길이(줄)
NEST_MID = 6                        # C4 함수 안 중괄호 중첩 깊이
DUP_WINDOW = 4                      # C5 중복으로 보는 연속 줄 수
LINE_MAX = 220                      # C6 한 줄 길이
MAGIC_OK = {0, 1, 2, -1, 0.5, 100, 1000, 60}   # C2 어디에 써도 되는 숫자
LOGIC_PREFIX = ("update", "try", "spawn", "hurt", "promote", "endRun", "pick", "bot", "apply", "revive", "onNew", "newRun")
FORBIDDEN = {"import ": r"^\s*import\s", "require(": r"\brequire\(", "fetch(": r"\bfetch\(", "eval(": r"\beval\(",
             "new Function": r"new\s+Function\(", "외부 주소": r"https?://(?!localhost)"}
HOOK_RE = re.compile(r"window\.__stairs\s*=\s*\{(.*?)\};", re.S)
SEV_W = {"high": 10, "mid": 3, "low": 1}


def _strip(code: str) -> str:
    """문자열·주석을 같은 길이의 공백으로 지워 괄호 세기와 숫자 찾기가 틀리지 않게 한다 (줄 번호는 그대로)."""
    out, i, n = [], 0, len(code)
    while i < n:
        c = code[i]
        if code.startswith("//", i):
            j = code.find("\n", i); j = n if j < 0 else j
            out.append(" " * (j - i)); i = j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2); j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", code[i:j])); i = j
        elif c in "\"'`":
            j = i + 1
            while j < n and code[j] != c:
                j += 2 if code[j] == "\\" else 1
            out.append(c + re.sub(r"[^\n]", " ", code[i + 1:j]) + c); i = j + 1
        else:
            out.append(c); i += 1
    return "".join(out)


def functions(code: str) -> list[dict]:
    """function 이름(...) { ... } 과 const 이름 = (...) => { ... } 의 시작·끝 줄과 최대 중첩."""
    s = _strip(code)
    out = []
    for m in re.finditer(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{|\b(?:const|let)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>\s*\{", s):
        name, start = m.group(1) or m.group(2), m.end() - 1
        depth, peak, i = 0, 0, start
        while i < len(s):
            if s[i] == "{":
                depth += 1; peak = max(peak, depth)
            elif s[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        l0, l1 = s.count("\n", 0, m.start()) + 1, s.count("\n", 0, i) + 1
        out.append({"name": name, "start": l0, "end": l1, "lines": l1 - l0 + 1, "nest": peak, "body": (m.end(), i)})
    return out


def config_span(code: str) -> tuple[int, int]:
    m = re.search(r"const CONFIG = \{.*?\n\s*\};", code, re.S)
    return (m.start(), m.end()) if m else (0, 0)


def hook_keys(code: str) -> list[str]:
    m = HOOK_RE.search(code)
    return sorted(set(re.findall(r"([A-Za-z_]\w*)\s*:", _strip(m.group(1))))) if m else []


def measure(code: str) -> dict:
    """기준마다 측정값과 문제 목록."""
    s, issues = _strip(code), []

    def bad(rule, sev, target, problem, fix=""):
        issues.append({"rule": rule, "severity": sev, "target": target, "problem": problem, "fix": fix})

    # C1 외부 의존 금지
    for name, pat in FORBIDDEN.items():
        hits = [i + 1 for i, ln in enumerate(code.splitlines()) if re.search(pat, _strip(ln) if name != "외부 주소" else ln)]
        if hits:
            bad("C1", "high", f"line {hits[0]}", f"금지된 사용: {name} ({len(hits)}곳)", "단일 파일·외부 요청 없이")
    fns = functions(code)
    # C3 함수 길이, C4 중첩
    for f in fns:
        if f["lines"] > FN_HIGH:
            bad("C3", "high", f["name"], f"함수 {f['lines']}줄 (> {FN_HIGH})", "역할별 작은 함수로 나눈다")
        elif f["lines"] > FN_MID:
            bad("C3", "mid", f["name"], f"함수 {f['lines']}줄 (> {FN_MID})", "역할별 작은 함수로 나눈다")
        if f["nest"] > NEST_MID:
            bad("C4", "mid", f["name"], f"중첩 깊이 {f['nest']} (> {NEST_MID})", "일찍 돌려주기(early return)·보조 함수")
    # C2 규칙 함수 안의 매직 넘버 (CONFIG 밖)
    c0, c1 = config_span(code)
    magic = Counter()
    for f in fns:
        if not f["name"].startswith(LOGIC_PREFIX):
            continue
        a, b = f["body"]
        if c0 <= a <= c1:
            continue
        for num in re.findall(r"(?<![\w.$])(\d+(?:\.\d+)?)(?![\w.])", s[a:b]):
            if float(num) not in MAGIC_OK:
                magic[f["name"]] += 1
    for name, k in magic.items():
        if k >= 3:
            bad("C2", "mid", name, f"규칙 함수 안 숫자 {k}개 — CONFIG 밖", "이름 붙인 CONFIG 값으로 옮긴다")
    # C5 중복 코드
    norm = [re.sub(r"\s+", " ", ln).strip() for ln in s.splitlines()]
    seen, dups = {}, 0
    for i in range(len(norm) - DUP_WINDOW):
        win = norm[i:i + DUP_WINDOW]
        if sum(len(w) for w in win) < 120 or any(len(w) < 8 for w in win):
            continue
        key = "\n".join(win)
        if key in seen and i - seen[key] >= DUP_WINDOW:
            dups += 1
            if dups <= 5:
                bad("C5", "mid", f"line {i + 1}", f"{seen[key] + 1}줄과 같은 {DUP_WINDOW}줄 묶음", "공통 함수로 묶는다")
        seen.setdefault(key, i)
    # C6 긴 줄
    long_lines = [i + 1 for i, ln in enumerate(code.splitlines()) if len(ln) > LINE_MAX]
    if len(long_lines) > 10:
        bad("C6", "low", f"line {long_lines[0]}", f"{LINE_MAX}자 넘는 줄 {len(long_lines)}개", "줄을 나눈다")
    # C7 시험 훅
    keys = hook_keys(code)
    if not keys:
        bad("C7", "high", "window.__stairs", "시험 훅이 없음", "Publisher가 읽는 window.__stairs 유지")
    metrics = {"lines": len(code.splitlines()), "functions": len(fns),
               "maxFunctionLines": max((f["lines"] for f in fns), default=0),
               "longFunctions": sum(f["lines"] > FN_MID for f in fns),
               "maxNest": max((f["nest"] for f in fns), default=0),
               "magicInLogic": sum(magic.values()), "duplicateBlocks": dups, "longLines": len(long_lines),
               "hookKeys": keys}
    return {"metrics": metrics, "issues": issues, "penalty": sum(SEV_W[i["severity"]] for i in issues)}


def compare(before: dict, after: dict) -> list[dict]:
    """리팩토링 전후 비교: 나빠진 것만 문제로 돌려준다."""
    out, b, a = [], before["metrics"], after["metrics"]
    if after["penalty"] > before["penalty"]:
        out.append({"severity": "high", "target": "penalty", "problem": f"기준 벌점이 늘었다 {before['penalty']} → {after['penalty']}"})
    lost = set(b["hookKeys"]) - set(a["hookKeys"])
    if lost:
        out.append({"severity": "high", "target": "window.__stairs", "problem": f"시험 훅 키가 사라짐: {sorted(lost)}"})
    new_high = {(i["rule"], i["target"]) for i in after["issues"] if i["severity"] == "high"} - \
               {(i["rule"], i["target"]) for i in before["issues"] if i["severity"] == "high"}
    for r, t in sorted(new_high):
        out.append({"severity": "high", "target": t, "problem": f"새 high 위반 {r}"})
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = measure(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps({"metrics": r["metrics"], "penalty": r["penalty"]}, ensure_ascii=False, indent=1))
    for i in r["issues"]:
        print(f"[{i['severity']}] {i['rule']} {i['target']}: {i['problem']}")
```

### `stairs_agents/behavior_check.py`

```python
"""동작 동일성 검사: 리팩토링 전후 game.js가 같은 입력에 같은 상태를 내는지 비교한다 (CODEGEN.md C10).

게임을 브라우저(Playwright)에서 '고정 시간'으로 돌린다.
- requestAnimationFrame · performance.now · Date.now 를 가짜 시계로 바꿔 한 번에 1/60초씩만 흐르게 한다
- Math.random 도 고정 씨앗으로 바꾼다 (게임 자체 난수는 ?seed= 로 고정)
그러면 같은 코드는 매번 똑같이 돌고, 리팩토링으로 동작이 바뀌면 상태 기록(window.__stairs)이 어느 프레임에서 갈라진다.

  python -m stairs_agents.behavior_check 이전폴더 이후폴더      # 두 폴더(index.html + game.js)를 비교
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

FIELDS = ("screen", "floor", "rank", "hearts", "days", "score", "steps", "maxMult")
FAKE_CLOCK = """(() => {
  let t = 0, seed = 12345; const q = [];
  window.requestAnimationFrame = (cb) => { q.push(cb); return q.length; };
  window.cancelAnimationFrame = () => {};
  performance.now = () => t;
  const base = 1700000000000; Date.now = () => base + Math.floor(t);
  Math.random = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  window.__step = (n) => { for (let i = 0; i < n; i++) { t += 1000 / 60; const cbs = q.splice(0); for (const cb of cbs) cb(t); } };
})();"""
# 시나리오: (URL 매개변수, [(프레임 수만큼 진행 | 키 누르기)...], 몇 프레임마다 기록)
SCENARIOS = {
    "bot": ("?seed=7&bot=1&mute=1", [("step", 40), ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 40),
                                      ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 3600)], 30),
    "idle": ("?seed=3&mute=1", [("step", 40), ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 40),
                                ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 1500)], 30),
    "keys": ("?seed=11&mute=1", [("step", 40), ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 40), ("key", "Enter"),
                                 ("step", 40), ("key", "Enter")] + [x for i in range(60) for x in
                                 (("key", "ArrowLeft" if i % 3 else "ArrowRight"), ("step", 7), ("key", "KeyQ" if i % 2 else "KeyE"), ("step", 5))]
                                + [("key", "Escape"), ("step", 30), ("key", "Escape"), ("step", 300)], 15),
}


def _snap(page) -> dict:
    s = page.evaluate("window.__stairs ? JSON.parse(JSON.stringify(window.__stairs)) : null") or {}
    return {k: (round(s[k], 3) if isinstance(s.get(k), float) else s.get(k)) for k in FIELDS}


def trace(game_dir: Path, scenario: str, browser) -> list[dict]:
    query, steps, every = SCENARIOS[scenario]
    page = browser.new_page(viewport={"width": 960, "height": 540})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script(FAKE_CLOCK)
    page.goto((game_dir / "index.html").resolve().as_uri() + query)
    # 에셋 불러오기는 진짜 시간으로 기다리고, 준비 표시가 첫 프레임 안에서 켜지는 게임도 있어 한 프레임씩 밀어 준다
    page.wait_for_function("typeof window.__step === 'function'", timeout=20000)
    for _ in range(400):
        if page.evaluate("!!(window.__stairs && window.__stairs.ready)"):
            break
        page.wait_for_timeout(50); page.evaluate("window.__step(1)")
    else:
        raise TimeoutError(f"{game_dir}: window.__stairs.ready 가 켜지지 않음")
    out, frame = [], 0
    for kind, arg in steps:
        if kind == "key":
            page.keyboard.press(arg)
            out.append({"frame": frame, "event": arg, **_snap(page)})
            continue
        for _ in range(arg // every):
            page.evaluate(f"window.__step({every})"); frame += every
            out.append({"frame": frame, **_snap(page)})
        rest = arg % every
        if rest:
            page.evaluate(f"window.__step({rest})"); frame += rest
    page.close()
    if errors:
        out.append({"frame": frame, "pageerror": errors[:3]})
    return out


def compare(before: Path, after: Path, scenarios=None) -> dict:
    """두 폴더를 시나리오마다 돌려 처음 갈라지는 프레임을 찾는다. 결과: {same, scenarios: {이름: {same, frames, first_diff}}}"""
    from playwright.sync_api import sync_playwright
    res = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for name in scenarios or SCENARIOS:
            a, b = trace(before, name, br), trace(after, name, br)
            diff = next(({"index": i, "before": x, "after": y} for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
            if diff is None and len(a) != len(b):
                diff = {"index": min(len(a), len(b)), "before": a[-1:], "after": b[-1:]}
            res[name] = {"same": diff is None, "samples": len(a), "first_diff": diff,
                         "end": a[-1] if a else None}
        br.close()
    return {"same": all(r["same"] for r in res.values()), "scenarios": res}


def with_game_js(game_dir: Path, game_js: str) -> Path:
    """같은 폴더(에셋 포함)를 임시로 복사하고 game.js만 바꾼 폴더."""
    tmp = Path(tempfile.mkdtemp(prefix="stairs_refactor_"))
    shutil.copytree(game_dir, tmp / "game", dirs_exist_ok=True)
    (tmp / "game" / "game.js").write_text(game_js, encoding="utf-8")
    return tmp / "game"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = compare(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(r, ensure_ascii=False, indent=1)[:4000])
    sys.exit(0 if r["same"] else 1)
```

### `tests/test_refactor.py`

```python
"""리팩토링 하네스 시험: python -m unittest tests.test_refactor"""
import shutil
import tempfile
import unittest
from pathlib import Path

from stairs_agents import codegen_metrics as cm
from stairs_agents.util import ROOT, Paths

MINI = ROOT / "tests" / "fixtures" / "mini_game"
LONG_FN = "function updateBig() {\n" + "\n".join(f"  run.x += {i % 2};" for i in range(90)) + "\n}\n"
HOOK = "window.__stairs = { ready: true, screen: 'title', floor: 1 };\n"

try:
    import playwright  # noqa: F401
    HAS_BROWSER = True
except ImportError:
    HAS_BROWSER = False


class MetricsTest(unittest.TestCase):
    def test_long_function_and_magic(self):
        r = cm.measure(HOOK + LONG_FN + "function updateX(){ a = 3 * 7 + 9 / 4; }\n")
        rules = {(i["rule"], i["target"]) for i in r["issues"]}
        self.assertIn(("C3", "updateBig"), rules)
        self.assertIn(("C2", "updateX"), rules)

    def test_forbidden_and_hook(self):
        r = cm.measure("fetch('x');\n")
        self.assertTrue(any(i["rule"] == "C1" for i in r["issues"]))
        self.assertTrue(any(i["rule"] == "C7" for i in r["issues"]))

    def test_strings_and_comments_ignored(self):
        r = cm.measure(HOOK + "function updateY(){ log('fetch( 1 2 3 4'); /* eval( 5 6 7 */ }\n")
        self.assertEqual([i for i in r["issues"] if i["rule"] in ("C1", "C2")], [])

    def test_compare_flags_worse(self):
        before = cm.measure(HOOK + "function f(){}\n")
        after = cm.measure("window.__stairs = { ready: true };\n" + LONG_FN)
        probs = " ".join(p["problem"] for p in cm.compare(before, after))
        self.assertIn("시험 훅 키가 사라짐", probs)
        self.assertIn("벌점이 늘었다", probs)

    def test_current_game_measures(self):
        r = cm.measure((ROOT / "demo_api" / "game.js").read_text(encoding="utf-8"))
        self.assertGreater(r["metrics"]["functions"], 50)
        self.assertIn("score", r["metrics"]["hookKeys"])


@unittest.skipUnless(HAS_BROWSER, "playwright 없음")
class RefactorQATest(unittest.TestCase):
    """후보가 동작을 바꾸면 되돌리고, 같으면 쓴다."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.target = self.tmp / "mini"
        shutil.copytree(MINI, self.target)
        self.paths = Paths(out=self.tmp / "out")
        self.orig = (self.target / "game.js").read_text(encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _qa(self, candidate: str):
        from stairs_agents.refactor import RefactorQAAgent
        d = self.paths.out / "refactor"
        (d / "before").mkdir(parents=True)
        (d / "candidate").mkdir()
        (d / "before" / "game.js").write_text(self.orig, encoding="utf-8")
        (d / "candidate" / "game.js").write_text(candidate, encoding="utf-8")
        return RefactorQAAgent(self.paths, self.target, scenarios=["idle"]).run()

    def test_behavior_change_is_reverted(self):
        rep = self._qa(self.orig.replace("dayStep: 0.02", "dayStep: 0.03"))
        self.assertEqual(rep["verdict"], "reverted")
        self.assertEqual((self.target / "game.js").read_text(encoding="utf-8"), self.orig)

    def test_same_behavior_is_accepted(self):
        cand = self.orig.replace("function updatePlay(dt) {", "// 리팩토링: 이름만 정리\nfunction updatePlay(dt) {")
        rep = self._qa(cand)
        self.assertEqual(rep["verdict"], "pass")
        self.assertEqual((self.target / "game.js").read_text(encoding="utf-8"), cand)


if __name__ == "__main__":
    unittest.main()
```
