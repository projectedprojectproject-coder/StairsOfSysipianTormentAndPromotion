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
