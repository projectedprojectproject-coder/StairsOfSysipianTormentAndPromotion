"""Designer › Animation 에이전트 (애니메이션).

역할: Sprite가 그린 시트의 동작마다 프레임 순서와 빠르기(fps)를 정한다. 사람이 움직이는 것처럼 — 서 있기는 느리게 숨 쉬고(1~4fps),
      걷기·오르기는 발이 땅을 디딜 만큼(걷기 4~14, 오르기 6~18), 되풀이 동작은 둘 이상의 프레임이 있어야 한다.
      관절이 거꾸로 굽거나 몸이 떨어지는 프레임은 Animation QA(qa_animation.py)가 잡고, 그 고칠 점은 그림을 그리는 Sprite에게도 간다.
입력: Sprite의 결과 (manifest의 sprites: 동작마다 frames·fps), docs/ASSET_LIST.md의 동작 이름
출력: manifest sprites[*].animations의 fps를 정한 범위로 맞추고, output/design_out/_spec_animations.json (동작표와 바꾼 것)
LLM을 부르지 않는 규칙 에이전트라 재생 모드에서도 같다.
PixelLab으로 (art="pixellab"): build_pixellab이 Sprite가 만든 캐릭터에 동작마다 animate-character(옆모습 한 방향)를,
      물건은 첫 그림에 animate-with-text-v3를 걸어 프레임을 만들고, 시트(행=변형, 열=프레임)로 묶는다. 좌우 짝 동작은 뒤집는다.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from .pixellab import fit_frames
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

    # ------------------------------------------------------------------ PixelLab
    def build_pixellab(self, out, plan: dict, base: dict, pl) -> dict:
        """동작 프레임을 PixelLab으로 만들고 시트 PNG로 묶는다. 돌려줌: manifest의 sprites"""
        from PIL import Image
        jobs = {}
        with ThreadPoolExecutor(max_workers=6) as ex:
            for aid, sh in plan["sheets"].items():
                for v in sh["variants"]:
                    for an, a in sh["animations"].items():
                        if "mirror" in a:
                            continue
                        if sh["kind"] == "character":
                            jobs[(aid, v, an)] = ex.submit(pl.animate_character, f"{aid}_{v}_{an}", base[aid][v]["character_id"], a["action"],
                                                           a.get("gen_frames", max(4, a["frames"])))
                        elif a["frames"] > 1:
                            jobs[(aid, v, an)] = ex.submit(pl.animate_image, f"{aid}_{v}_{an}", base[aid][v][an]["raw"], a.get("action") or an,
                                                           max(4, a["frames"]))
            res = {k: f.result() for k, f in jobs.items()}
        sprites = {}
        for aid, sh in plan["sheets"].items():
            fw, fh = sh["frame_w"], sh["frame_h"]
            frames = {}
            for v in sh["variants"]:
                fv = frames[v] = {}
                raw = {}
                for an, a in sh["animations"].items():
                    if "mirror" in a:
                        continue
                    got = res.get((aid, v, an))
                    if got is None:
                        fv[an] = [base[aid][v][an]["first"]] * a["frames"]; continue
                    n = a["frames"]
                    raw[an] = [got[-1]] if a.get("pick") == "last" else [got[round(i * (len(got) - 1) / max(1, n - 1))] for i in range(n)] if n > 1 else [got[0]]
                if raw:   # 한 변형의 모든 동작을 같은 배율로 (몸 크기가 동작·프레임마다 같게)
                    flat = [(an, f) for an, fs in raw.items() for f in fs]
                    fitted = fit_frames([f for _, f in flat], fw, fh)
                    for (an, _), f in zip(flat, fitted):
                        fv.setdefault(an, []).append(f)
                for an, a in sh["animations"].items():
                    if "mirror" in a:
                        fv[an] = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in fv[a["mirror"]]]
            order = list(sh["animations"])
            columns, col = {}, 0
            for an in order:
                n = len(frames[next(iter(frames))][an]); a = sh["animations"][an]
                fps = a.get("fps") or sh["animations"].get(a.get("mirror"), {}).get("fps", 1)
                columns[an] = {"frames": list(range(col, col + n)), "fps": fps}; col += n
            sheet = Image.new("RGBA", (fw * col, fh * len(frames)), (0, 0, 0, 0))
            for row, v in enumerate(frames):
                for an in order:
                    for i, f in enumerate(frames[v][an]):
                        sheet.paste(f, (columns[an]["frames"][i] * fw, row * fh))
            sheet.save(out / f"{aid}.png")
            sprites[aid] = {"file": f"{aid}.png", "frame_w": fw, "frame_h": fh, "variants": {v: i for i, v in enumerate(frames)},
                            "animations": columns, "source": "pixellab"}
        log.info("[Designer/Animation] PixelLab 동작 %d개로 시트 %d장", len(res), len(sprites))
        return sprites
