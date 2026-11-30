"""Designer › Sounds 에이전트 (음악·효과음).

역할: 반복 음악(bgm)·환경음과 효과음을 설계하고 WAV로 합성한다. 효과음은 작은 스피커에서도 들리게(300Hz 위 소리가 충분히),
      음악보다 크게, 패링 타이밍 소리는 박(막을 순간)이 가장 세게, 공격마다 서로 다르게 만든다. 확인은 Sounds QA(qa_sound.py)가 한다.
      게임 판(demo_api)은 효과음을 tools/sounds/master_sfx.py로 한 번 더 다듬는다 (박 강조·배음·크기·찢어짐 방지).
입력: docs/GDD.md, docs/ASSET_LIST.md (사운드 ID), 원본 리소스 DB
출력: output/design_out/ 의 WAV, _spec_sound.json
PixelLab으로 (art="pixellab"): run_pixellab이 설계표대로 음악은 /music(연주곡), 효과음·환경음은 /sound-effects로 만든다.
      PixelLab 소리는 2단계 구독이 필요하다 — 402·403이면 Designer가 이 에이전트의 합성(run)으로 되돌린다.
"""
from __future__ import annotations

import shutil
from concurrent.futures import ThreadPoolExecutor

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

    def run_pixellab(self, out, plan: dict, pl) -> dict:
        def make(sid, so):
            src = pl.music(sid, so["style"], so.get("length_s", 30), so.get("bpm")) if so["kind"] == "music" else pl.sound_effect(sid, so["prompt"], so["seconds"])
            shutil.copy(src, out / f"{sid}.wav")
            return sid, {"file": f"{sid}.wav", "loop": bool(so.get("loop")), "duration": round(synth_duration(out / f"{sid}.wav"), 3), "source": "pixellab"}
        log.info("[Designer/Sounds] PixelLab 소리 %d개", len(plan["sounds"]))
        with ThreadPoolExecutor(max_workers=4) as ex:
            return dict(f.result() for f in [ex.submit(make, sid, so) for sid, so in plan["sounds"].items()])


def synth_duration(path) -> float:
    import wave
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()
