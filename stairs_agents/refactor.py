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
