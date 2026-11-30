"""Designer › Sounds 에이전트 (음악·효과음).

역할: 반복 음악(bgm)·환경음과 효과음을 설계하고 WAV로 합성한다. 효과음은 작은 스피커에서도 들리게(300Hz 위 소리가 충분히),
      음악보다 크게, 패링 타이밍 소리는 박(막을 순간)이 가장 세게, 공격마다 서로 다르게 만든다. 확인은 Sounds QA(qa_sound.py)가 한다.
      게임 판(demo_api)은 효과음을 tools/sounds/master_sfx.py로 한 번 더 다듬는다 (박 강조·배음·크기·찢어짐 방지).
입력: docs/GDD.md, docs/ASSET_LIST.md (사운드 ID), 원본 리소스 DB
출력: output/design_out/ 의 WAV, _spec_sound.json
"""
from __future__ import annotations

from . import synth
from .util import extract_json, load_prompt, log, write_json


class SoundDesignerAgent:
    name = "designer"          # 응답 기록·재생 파일 이름 (replay/designer_sound.txt)
    role = "Sounds"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, out, ctx: str, feedback: str = "", round_no: int = 1) -> dict:
        sfx = f"_r{round_no}" if round_no > 1 else ""
        fb = ("\n\n" + feedback) if feedback else ""
        log.info("[Designer/Sounds] 음악·효과음 설계 요청")
        spec = extract_json(self.llm.complete(self.name, "sound" + sfx, load_prompt(self.paths, "designer_sound"),
                                              ctx + "\n\nASSET_LIST의 모든 사운드를 위 출력 형식으로 설계하라. "
                                              "효과음은 작은 스피커에서도 들리게 300Hz 위 소리를 충분히 넣고, 공격마다 서로 다른 소리로 한다." + fb))
        write_json(out / "_spec_sound.json", spec)
        return synth.render_all(spec, out)
