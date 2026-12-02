"""Publisher 1b: Designer 결과를 게임 코드(Unity 판의 웹 사본)의 스프라이트 정의에 맞춘다 (사람이 정함 2026-12-02).

게임 코드는 Unity 판(unity-port-standalone 브랜치 WebReference)을 쓴다 — 메카닉을 바꾸거나 빼지 않으려고.
그 정의에는 Designer가 아직 만들지 않는 것(장애물 · 직원 · 컷신 그림, 그 효과음)과 동작(오르기 · 내려가기 · 막기 단계)이 있다.
 1. 밀도: 정의의 pixel_scale(4)과 Designer의 pixel_scale(2)이 다르면 Designer 시트를 그만큼 키운다 (가장 가까운 픽셀).
 2. 빠진 동작: 같은 시트의 비슷한 동작 프레임을 쓴다 (ALIASES — climb_r → step, parry_hit_left2 → parry_left …).
 3. 빠진 시트 · 그림 · 소리: PixelLab 이전 파일(data/reference/pre_pixellab)로 채운다. 연결 문제로 두지 않고 보고서에 남긴다.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from PIL import Image

from .util import log

REFERENCE = ("data", "reference", "pre_pixellab")
ALIASES = {"climb_r": ["step", "walk"], "climb_l": ["step", "walk"], "climb": ["walk", "step"], "down": ["step", "walk"],
           "idle": ["walk", "step"]}

# 위협(장애물) · 발판(계단 타일) · 플레이어 걸음 소리는 PixelLab 이전(Unity 판) 효과음을 쓴다 (사람이 정함 2026-12-03).
# 모니터 깨짐(sfx_monitor_shatter)만은 새로 합성한 소리 (data/approved/files, 사람이 정함 2026-12-03)
PRE_SOUNDS = {"sfx_step", "sfx_warning", "sfx_light_flicker", "sfx_stair_crack", "sfx_camera_flash",
              "sfx_electric", "sfx_phone_ring", "sfx_escalator", "sfx_vanish", "sfx_gaze_warn", "sfx_gaze_laser", "sfx_chair_hop"}


def pre_sound(aid: str) -> bool:
    return aid in PRE_SOUNDS or aid.startswith("sfx_cue_")


def _alias(name: str, have: dict) -> str | None:
    base = re.sub(r"\d+$", "", name).replace("_hit", "")   # parry_hit_left2 → parry_left
    for cand in [base] + ALIASES.get(name, []) + ALIASES.get(base, []):
        if cand in have:
            return cand
    return None


def fill(paths, resolved: dict, manifest: dict, definition: dict, report: dict) -> dict:
    assets = paths.build / definition.get("assets_dir", "assets")
    ref = paths.root.joinpath(*REFERENCE)
    notes = report.setdefault("reference_fill", [])

    # 1. 밀도
    want = definition.get("pixel_scale", 1); have = manifest.get("pixel_scale", want)
    k = want / have if have else 1
    if k != 1 and k == int(k):
        k = int(k)
        for aid, e in resolved["sprites"].items():
            if e.get("native_density"):   # 컷신 시트처럼 이미 게임 밀도로 만든 것은 그대로
                continue
            f = assets / e["file"]
            if f.exists():
                im = Image.open(f).convert("RGBA"); im.resize((im.width * k, im.height * k), Image.NEAREST).save(f)
                e["frame_w"], e["frame_h"] = e["frame_w"] * k, e["frame_h"] * k
        notes.append(f"Designer 시트를 {k}배로 키움 (pixel_scale {have} → {want})")

    # 2. 빠진 동작
    for aid, w in definition.get("sprites", {}).items():
        got = resolved["sprites"].get(aid)
        if not got:
            continue
        for an in w.get("animations", []):
            if an not in got["animations"]:
                src = _alias(an, got["animations"])
                if src:
                    got["animations"][an] = dict(got["animations"][src]); notes.append(f"{aid}.{an} ← {src} 프레임")

    # 3. 빠진 시트 · 그림 · 소리 (PixelLab 이전 파일)
    try:
        import json
        refdef = json.loads((ref / "sprite_definition.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        refdef = {}
    for aid in list(resolved.get("sounds", {})):   # 위협 · 발판 · 걸음 소리는 PixelLab 이전 파일로 (사람이 정함 2026-12-03)
        r = refdef.get("sounds", {}).get(aid) or {}
        files = [r["file"]] if "file" in r else list((r.get("files") or {}).values())
        if pre_sound(aid) and files and all((ref / f).exists() for f in files):
            del resolved["sounds"][aid]; notes.append(f"sounds.{aid} ← PixelLab 이전 파일 (위협 · 발판 · 걸음)")
    for group in ("sprites", "images", "sounds"):
        for aid in definition.get(group, {}):
            if aid in resolved[group]:
                continue
            r = refdef.get(group, {}).get(aid)
            if not r:
                continue
            files = [r["file"]] if "file" in r else list((r.get("files") or {}).values())
            if not all((ref / f).exists() for f in files):
                continue
            for f in files:
                shutil.copy2(ref / f, assets / Path(f).name)
            resolved[group][aid] = dict(r)
            if group == "sounds":
                resolved[group][aid].setdefault("loop", False)
            notes.append(f"{group}.{aid} ← PixelLab 이전 파일")
    for meta in ("people_faces.json", "pixellab_sheets.json"):   # 사람 시트를 그린 방법 (민얼굴 규칙 QA가 읽는다) — 사람이 승인한 사본
        src = paths.root / "data" / "approved" / meta
        if src.exists():
            shutil.copy2(src, assets / meta)
    if notes:
        log.info("[Publisher] 정의에 맞춤: %d건 (밀도 · 빠진 동작 · PixelLab 이전 파일) — %s", len(notes), "; ".join(notes[:6]))
    return resolved
