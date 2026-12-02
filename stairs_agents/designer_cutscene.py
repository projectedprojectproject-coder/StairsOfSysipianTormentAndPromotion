"""Designer › 컷신 그림 (사람이 정함 2026-12-02: 컷신 그림을 게임 아트로 다시 그리되, 게임 화면보다 세밀하고 깊이 있게).

컷신(intro · runstart · ending)의 그림 — 시트 cs_hero · cs_paper · cs_fx · cs_boom · cs_button · cs_hand 와 배경 cs_* — 을
PixelLab 이전 그림(data/reference/pre_pixellab, Unity 판이 쓰는 그림)을 시작 그림(init_image)으로 삼아 PixelLab으로 다시 그린다.
 - 시작 그림의 구도를 따르므로 장면 · 순서 · 이야기의 큰 줄기(기승전결)는 그대로다 (금기: 스토리보드).
 - 사람은 민얼굴. 컷신은 납작한 2D 규칙(게임 스프라이트용) 대신 짙은 명암 · 디더링 · 앞/중간/뒤 층으로 깊이를 준다.
 - PixelLab 크기 한도(400px)를 넘는 그림은 절반으로 줄여 그리고 가장 가까운 픽셀로 키운다.
결과는 design_out에 같은 파일 이름 · 같은 프레임 배치로 저장하고 manifest(sprites · images)에 넣는다 — 게임 코드의 정의와 그대로 맞는다.
PixelLab을 쓸 수 없으면(오류) 그 그림은 넘기고, Publisher가 PixelLab 이전 파일로 채운다.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

from .pixellab_plan import PERSON, STYLE
from .util import log

REFERENCE = ("data", "reference", "pre_pixellab")
MAX = 400
INIT_STRENGTH = 140   # 시작 그림의 힘 (PixelLab 기본 300): 낮춰서 구도는 따르되 화풍은 새로 (300이면 거의 같은 그림이 나왔다)
GUIDANCE = 10         # 설명을 따르는 정도 (기본 8)
WHAT = {   # 장면 이름 → 무엇을 그린 그림인지 (구도는 시작 그림이 정한다)
    "cs_hero": "the hero office worker in different story poses", "cs_paper": "a restructuring notice paper held up",
    "cs_fx": "small cutscene effects: sparks, dust, speed lines", "cs_boom": "a cartoon explosion burst",
    "cs_button": "a big red button", "cs_hand": "a hand reaching to press a button",
    "cs_office_night": "an empty office at night", "cs_office_fg": "office desks in the foreground",
    "cs_desk_close": "a close-up of an office desk", "cs_desk_morning": "an office desk in the morning",
    "cs_rage_bg": "a dramatic red background for an angry moment", "cs_window_tall": "a tall office window with the city outside",
    "cs_ceo_room": "the CEO office", "cs_tower_night": "the company tower at night",
    "cs_office_morning": "the office in the morning", "cs_office_morning_fg": "office foreground in the morning",
    "cs_ceo_fg": "the CEO office foreground", "cs_button_close": "a close-up of the big red button",
}
PEOPLE = {"cs_hero", "cs_hand"}


def _desc(name: str) -> str:
    who = (" " + PERSON) if name in PEOPLE else " Any people are " + PERSON
    # 컷신은 게임 화면보다 깊이 있게 (사람이 정함 2026-12-02): 짙은 명암 · 디더링 · 재질 · 앞/중간/뒤 층이 있는 무거운 분위기의 세밀한 픽셀 아트
    return (f"Cutscene art for a Korean office story: {WHAT.get(name, name)}. Keep the exact composition, layout and story moment "
            f"of the start image, redraw it as detailed, moody, gritty pixel art: muted desaturated bureaucratic palette, heavy dithering "
            f"and surface texture, strong directional light with deep shadows, clear foreground, midground and background layers for depth, "
            f"chunky but richly detailed shapes and clothing folds.{who}. No text or letters. {STYLE}")


def _fit(img: Image.Image, w: int, h: int) -> tuple[Image.Image, int]:
    """PixelLab 한도에 맞게 줄인 시작 그림과 그 배율"""
    k = 1
    while w // k > MAX or h // k > MAX:
        k *= 2
    return img.resize((max(16, w // k), max(16, h // k)), Image.NEAREST), k


def run_pixellab(root: Path, out: Path, pl, workers: int = 6) -> dict:
    from concurrent.futures import ThreadPoolExecutor
    ref = root.joinpath(*REFERENCE)
    try:
        d = json.loads((ref / "sprite_definition.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"sprites": {}, "images": {}}
    jobs, frozen = {}, {}   # (종류, id, 칸) → future · 얼린 시트
    sheets = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        approved = root / "data" / "approved" / "files"
        for sid, sp in d.get("sprites", {}).items():
            if not sid.startswith("cs_") or not (ref / sp["file"]).exists():
                continue
            if (approved / sp["file"]).exists():   # 사람이 승인해 얼린 시트는 다시 그리지 않는다 (마무리 단계가 그 파일을 쓴다)
                import shutil
                shutil.copy2(approved / sp["file"], out / sp["file"])
                frozen[sid] = {k2: sp[k2] for k2 in ("file", "frame_w", "frame_h", "variants", "animations")} | {"native_density": True}
                log.info("[Designer/Cutscene] %s: 승인된 그림을 그대로 씀", sid)
                continue
            src = Image.open(ref / sp["file"]).convert("RGBA"); fw, fh = sp["frame_w"], sp["frame_h"]; sheets[sid] = (sp, src)
            for row in range(src.height // fh):
                for col in range(src.width // fw):
                    frame = src.crop((col * fw, row * fh, (col + 1) * fw, (row + 1) * fh))
                    if frame.getbbox():
                        init, _ = _fit(frame, fw, fh)
                        jobs[("s", sid, (row, col))] = ex.submit(pl.image, f"{sid}_{row}_{col}", _desc(sid), init.width, init.height, True, 1, "side", init, INIT_STRENGTH, GUIDANCE)
        for iid, im in d.get("images", {}).items():
            if not iid.startswith("cs_") or not (ref / im["file"]).exists():
                continue
            src = Image.open(ref / im["file"]).convert("RGBA"); init, _ = _fit(src, src.width, src.height)
            jobs[("i", iid, src.size)] = ex.submit(pl.image, iid, _desc(iid), init.width, init.height, False, 1, None, init, INIT_STRENGTH, GUIDANCE)
        res = {}
        for key, f in jobs.items():
            try:
                res[key] = f.result()
            except Exception as e:   # PixelLab 오류는 그 그림만 넘긴다 (Publisher가 PixelLab 이전 파일로)
                log.warning("[Designer/Cutscene] %s 실패, 넘김: %s", key[1], str(e)[:120])
    sprites, images = dict(frozen), {}
    for sid, (sp, src) in sheets.items():
        cells = {k[2]: v for k, v in res.items() if k[0] == "s" and k[1] == sid}
        need = sum(1 for k in jobs if k[0] == "s" and k[1] == sid)
        if len(cells) != need:   # 한 칸이라도 실패하면 시트를 통째로 PixelLab 이전 파일에 맡긴다
            continue
        fw, fh = sp["frame_w"], sp["frame_h"]; sheet = Image.new("RGBA", src.size, (0, 0, 0, 0))
        for (row, col), got in cells.items():
            sheet.alpha_composite(got.convert("RGBA").resize((fw, fh), Image.NEAREST), (col * fw, row * fh))
        sheet.save(out / sp["file"])
        sprites[sid] = {k2: sp[k2] for k2 in ("file", "frame_w", "frame_h", "variants", "animations")} | {"native_density": True}
    for (kind, iid, size), got in res.items():
        if kind != "i":
            continue
        im = d["images"][iid]; got.convert("RGBA").resize(size, Image.NEAREST).save(out / im["file"])
        images[iid] = {k2: im[k2] for k2 in ("file", "w", "h", "density") if k2 in im}
    log.info("[Designer/Cutscene] 컷신 그림: 시트 %d종, 배경 %d장 (PixelLab 요청 %d개, PixelLab 이전 그림을 시작 그림으로)",
             len(sprites), len(images), len(jobs))
    return {"sprites": sprites, "images": images}
