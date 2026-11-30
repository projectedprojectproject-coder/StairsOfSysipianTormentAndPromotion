"""Designer › Animation 에이전트 (애니메이션).

역할: Sprite가 그린 시트의 동작마다 프레임 순서와 빠르기(fps)를 정한다. 사람이 움직이는 것처럼 — 서 있기는 느리게 숨 쉬고(1~4fps),
      걷기·오르기는 발이 땅을 디딜 만큼(걷기 4~14, 오르기 6~18), 되풀이 동작은 둘 이상의 프레임이 있어야 한다.
      관절이 거꾸로 굽거나 몸이 떨어지는 프레임은 Animation QA(qa_animation.py)가 잡고, 그 고칠 점은 그림을 그리는 Sprite에게도 간다.
입력: Sprite의 결과 (manifest의 sprites: 동작마다 frames·fps), docs/ASSET_LIST.md의 동작 이름
출력: manifest sprites[*].animations의 fps를 정한 범위로 맞추고, output/design_out/_spec_animations.json (동작표와 바꾼 것)
LLM을 부르지 않는 규칙 에이전트라 재생 모드에서도 같다.
"""
from __future__ import annotations

from .util import log, write_json

FPS = {'idle': (1, 4), 'walk': (4, 14), 'climb': (6, 16), 'climb_r': (6, 18), 'climb_l': (6, 18), 'down': (4, 12), 'roll': (6, 16),
       'fly': (6, 14), 'flap': (8, 18), 'snap': (6, 14), 'type': (3, 10), 'blink': (2, 10)}
LOOPS = {'idle', 'walk', 'climb', 'climb_r', 'climb_l', 'type', 'roll', 'fly', 'flap', 'blink'}


class AnimationDesignerAgent:
    name = "designer_animation"
    role = "Animation"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, out, manifest: dict, contract: dict) -> dict:
        table, changes, notes = {}, [], []
        for aid, sp in manifest.get("sprites", {}).items():
            for an, a in sp.get("animations", {}).items():
                fps = a.get("fps", 1); lo, hi = FPS.get(an, (1, 24))
                if len(a.get("frames", [])) > 1 and not (lo <= fps <= hi):
                    new = min(max(fps, lo), hi); changes.append(f"{aid}.{an}: fps {fps} → {new}"); a["fps"] = new
                if an in LOOPS and len(a.get("frames", [])) < 2:
                    notes.append(f"{aid}.{an}: 되풀이 동작인데 프레임이 하나뿐 (멈춘 듯 보임) — Sprite에게 프레임을 더 그리게 한다")
                table[f"{aid}.{an}"] = {"frames": a.get("frames", []), "fps": a.get("fps", 1)}
            for an in contract.get("sheets", {}).get(aid, {}).get("animations", []):
                if an not in sp.get("animations", {}):
                    notes.append(f"{aid}.{an}: ASSET_LIST의 동작이 시트에 없음")
        write_json(out / "_spec_animations.json", {"animations": table, "changes": changes, "notes": notes})
        for c in changes: log.info("[Designer/Animation] %s", c)
        for n in notes: log.warning("[Designer/Animation] %s", n)
        log.info("[Designer/Animation] 동작 %d개의 프레임 순서·빠르기 확인 (바꿈 %d)", len(table), len(changes))
        return {"animations": table, "changes": changes, "notes": notes}
