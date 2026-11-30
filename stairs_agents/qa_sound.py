"""Sounds QA 에이전트 (Designer › Sounds 확인).

봄: 소리가 잘 들리고 유저가 확실히 알 수 있는지 — 찢어짐(클리핑) 없음, 들리는 크기, 작은 스피커에서도 들림(300Hz 위 에너지),
    길이·루프 이음매, 게임 볼륨에서 음악에 묻히지 않음, 패링 타이밍 소리의 박이 막을 순간에 옴, 공격마다 소리가 서로 구별됨.
규칙 검사: tools/qa/sound_qa.py (game.js가 있으면 CONFIG의 볼륨·타이밍 소리를 읽는다).
출력: output/qa_out/sound_qa.md, .json — 고칠 점은 [사운드] 표시로 Designer › Sounds에게 간다.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .qa import QAReport, ask_review, save
from .qa_parts import run_tool, stage, to_report

SEV = [(r"찢어짐|안 들림|묻힘|구별하지 못함|박이", "high")]


class SoundQAAgent:
    name = "qa_sound"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1, assets=None) -> dict:
        t0 = time.time(); rep = QAReport("sound")
        a = assets or stage(self.paths)
        if a is None:
            rep.check("결과물", False, "design_manifest.json 없음", "high", fix="Designer를 먼저 실행한다")
            return save(self.paths, rep, "Sounds QA 보고서", t0)
        game = Path(a).parent / f"{Path(a).name}_game.js"
        if not game.exists(): game = Path(a).parent / "game.js"
        n, issues, summary = run_tool("sound_qa.py", a, *([str(game)] if game.exists() else []))
        to_report(rep, "[사운드]", n, issues, summary, SEV,
                  "효과음은 300Hz 위 소리를 넣고 음악보다 크게, 꼭대기는 0dBFS 아래로, 타이밍 소리는 박이 가장 세게, 공격마다 다른 음색·리듬으로 만든다")
        user = "# Sounds 규칙 검사 결과\n" + json.dumps(rep.to_dict(), ensure_ascii=False, indent=1) + "\n\n위 출력 형식으로 검토하라."
        ask_review(self.llm, self.paths, rep, self.name, user, round_no=round_no)
        return save(self.paths, rep, "Sounds QA 보고서", t0)
