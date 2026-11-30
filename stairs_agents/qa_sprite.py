"""Sprite QA 에이전트 (Designer › Sprite 확인).

봄: 사람이 현실의 사람과 같은지 — 머리 하나가 몸통 위 가운데, 목으로 이어짐, 팔 둘·손 둘은 어깨에서 팔 길이 안, 다리 둘, 비율.
    물건이 현실의 물건과 같은지 — 모양 비율(컵은 세로가 길고 서류가방은 가로가 김), 바닥에 놓임, 바퀴 의자의 받침, 색(화분 잎은 위).
규칙 검사: tools/qa/sprite_real_qa.py (사람·물건) + tools/qa/anatomy_qa.py (팔·손). 그다음 Claude가 시트 미리보기를 보고 검토한다.
출력: output/qa_out/sprite_qa.md, .json — 고칠 점은 [스프라이트] 표시로 Designer › Sprite에게 간다.
"""
from __future__ import annotations

import json
import time

from .qa import QAReport, ask_review, save
from .qa_parts import run_tool, stage, to_report

SEV = [(r"머리|목·몸통|다리 기둥|손이 \d+개|팔 길이|몸통에 붙은", "high")]


class SpriteQAAgent:
    name = "qa_sprite"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1, assets=None) -> dict:
        t0 = time.time(); rep = QAReport("sprite")
        a = assets or stage(self.paths)
        if a is None:
            rep.check("결과물", False, "design_manifest.json 없음", "high", fix="Designer를 먼저 실행한다")
            return save(self.paths, rep, "Sprite QA 보고서", t0)
        for script, fix in (("sprite_real_qa.py", "사람은 머리 하나·목·팔 둘(손은 어깨에서)·다리 둘로, 물건은 현실의 모양 비율·바닥·받침·색으로 다시 그린다"),
                            ("anatomy_qa.py", "몸통에 박힌 팔·손 조각을 지우고 손이 어깨에서 팔 길이 안에 오게 한다")):
            n, issues, summary = run_tool(script, a)
            to_report(rep, "[스프라이트]", n, issues, summary, SEV, fix)
        user = "# Sprite 규칙 검사 결과\n" + json.dumps(rep.to_dict(), ensure_ascii=False, indent=1) + "\n\n위 출력 형식으로 검토하라."
        ask_review(self.llm, self.paths, rep, self.name, user, round_no=round_no)
        return save(self.paths, rep, "Sprite QA 보고서", t0)
