"""Animation QA 에이전트 (Designer › Animation 확인).

봄: 움직이는 동안의 이상 현상 — 관절 뒤틀림(무릎·팔꿈치가 거꾸로 굽음, 가동 범위 160° 넘게 접힘, 이어 도는 프레임 사이 확 꺾임),
    관절 분리(손·발·머리가 몸에서 떨어짐), 몸이 늘었다 줄었다 함, 발 기준선 흔들림, 프레임 튐, 되풀이 이음매, 멈춘 듯한 동작, 좌우 짝.
규칙 검사: tools/qa/joint_qa.py (관절: 인형 자세 데이터 + 그림) + tools/qa/anim_qa.py (흔들림·이음매·짝·fps).
출력: output/qa_out/animation_qa.md, .json — 고칠 점은 [애니메이션] 표시로 Designer › Animation(과 프레임을 그리는 Sprite)에게 간다.
"""
from __future__ import annotations

import json
import time

from .qa import QAReport, ask_review, save
from .qa_parts import run_tool, stage, to_report

SEV = [(r"거꾸로|접힘|조각|분리|떨어", "high")]


class AnimationQAAgent:
    name = "qa_animation"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1, assets=None) -> dict:
        t0 = time.time(); rep = QAReport("animation")
        a = assets or stage(self.paths)
        if a is None:
            rep.check("결과물", False, "design_manifest.json 없음", "high", fix="Designer를 먼저 실행한다")
            return save(self.paths, rep, "Animation QA 보고서", t0)
        for script, fix in (("joint_qa.py", "무릎은 뒤로만·팔꿈치는 앞으로만 굽게, 160°를 넘게 접지 않게, 손·발·머리가 몸에 붙게 프레임을 고친다"),
                            ("anim_qa.py", "발 기준선·몸 가운데가 프레임 사이 튀지 않게, 이웃 프레임이 같은 그림이 되지 않게 고친다")):
            n, issues, summary = run_tool(script, a)
            to_report(rep, "[애니메이션]", n, issues, summary, SEV, fix)
        user = "# Animation 규칙 검사 결과\n" + json.dumps(rep.to_dict(), ensure_ascii=False, indent=1) + "\n\n위 출력 형식으로 검토하라."
        ask_review(self.llm, self.paths, rep, self.name, user, round_no=round_no)
        return save(self.paths, rep, "Animation QA 보고서", t0)
