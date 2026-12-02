"""Designer가 PixelLab 결과를 시트로 묶은 뒤 마지막으로 다듬는 일 (사람이 정함 2026-12-02).

1. 승인된 파일 (approved_files): data/approved/files/ 의 파일을 그대로 쓴다 (예전 로고 · 방향과 Q/E가 그려진 버튼 아이콘).
2. 예전 크기에 맞추기 (fit_reference): 계단 · 장애물은 PixelLab 이전 그림(data/reference/pre_pixellab — unity-port-standalone 브랜치
   01cd9f4의 WebReference/assets, Unity 판이 맞추는 웹 사본)의 같은 프레임이 차지하던 자리와 크기에 맞춘다.
   (예전 계단은 칸의 가운데 절반을 채운 덩어리, 새 그림은 칸 전체를 채워 계단이 너무 넓어 보였다)
   사람 · 소품은 시트 전체를 한 배율로 맞춘다 (scale_to_reference, 발은 바닥에 그대로) — Ratio QA(qa_ratio.py)가 이 비율을 검사한다.
3. 장애물 움직임 (spin_frames): 프레임이 하나뿐인 장애물에 기울인 프레임을 더해 날아오며 도는 움직임을 만든다 (PixelLab 이전 그림도 둘째 프레임이 기울어 있다).
4. 효과음 음높이 (lower_sfx_pitch): 지금은 쓰지 않는다 — 효과음은 Claude 신시사이저 명세가 처음부터 낮고 따뜻하게 만든다.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from .util import log

REFERENCE = ("data", "reference", "pre_pixellab")   # PixelLab 이전 그림 (sprite_definition.json + 시트)
FIT_SHEETS = {"stairs": "crop", "projectiles": "center", "sticky": "center", "warning": "center"}   # 시트 → 맞춤 (crop: 크기는 그대로 예전 덩어리 너비로 가운데를 잘라 위에 맞춤 · center: 비율 유지해 줄이고 늘림)
SPIN_SHEETS = {"projectiles": {"suitcase_open"}}   # 시트 → 돌리지 않을 동작
SPIN_FPS = 8
SPIN_DEG = 30   # 둘째 프레임의 기울기
SFX_PITCH = 0.6   # 효과음 음높이 배율 (0.6 ≈ 9반음 낮게)


def approved_files(root: Path, out: Path, manifest: dict) -> list[str]:
    src = root / "data" / "approved" / "files"
    if not src.exists():
        return []
    from PIL import Image
    done = []
    for f in sorted(src.iterdir()):
        if not f.is_file() or f.suffix.lower() == ".json":
            continue
        shutil.copy2(f, out / f.name); done.append(f.name)
        side = f.with_suffix(".json")   # Designer가 만들지 않는 시트(예: staff)는 옆 파일의 정의로 manifest에 넣는다
        if side.exists():
            manifest.setdefault("sprites", {})[f.stem] = json.loads(side.read_text(encoding="utf-8"))
        img = manifest.get("images", {}).get(f.stem)
        if img is not None and f.suffix.lower() == ".png":
            with Image.open(f) as im:
                img["w"], img["h"] = im.size
    if done:
        log.info("[Designer] 승인된 파일을 그대로 씀: %s", ", ".join(done))
    return done


def _bbox(frame):
    return frame.getchannel("A").getbbox()


def fit_reference(root: Path, out: Path, sprites: dict) -> list[str]:
    """PixelLab 이전 시트(REFERENCE)의 같은 (변형, 동작, 프레임)이 차지하던 상대 위치·크기에 새 그림을 맞춘다 (비율 유지)"""
    from PIL import Image
    ref_dir = root.joinpath(*REFERENCE)
    try:
        ref_def = json.loads((ref_dir / "sprite_definition.json").read_text(encoding="utf-8"))["sprites"]
    except (OSError, ValueError, KeyError):
        return []
    done = []
    for aid, valign in FIT_SHEETS.items():
        new, old = sprites.get(aid), ref_def.get(aid)
        if not new or not old or not (ref_dir / old["file"]).exists() or not (out / new["file"]).exists():
            continue
        sheet = Image.open(out / new["file"]).convert("RGBA"); ref = Image.open(ref_dir / old["file"]).convert("RGBA")
        fw, fh, ofw, ofh = new["frame_w"], new["frame_h"], old["frame_w"], old["frame_h"]
        orow = {v: r for v, r in old["variants"].items()}
        for v, row in new["variants"].items():
            r_old = orow.get(v, min(row, max(orow.values())))
            for an, a in new["animations"].items():
                ofr = old["animations"].get(an, {}).get("frames") or []
                if not ofr:
                    continue
                for i, col in enumerate(a["frames"]):
                    oc = ofr[i % len(ofr)]
                    ob = _bbox(ref.crop((oc * ofw, r_old * ofh, (oc + 1) * ofw, (r_old + 1) * ofh)))
                    box = (col * fw, row * fh, (col + 1) * fw, (row + 1) * fh)
                    frame = sheet.crop(box); nb = _bbox(frame)
                    if not ob or not nb:
                        continue
                    tx0, ty0, tx1, ty1 = (ob[0] * fw / ofw, ob[1] * fh / ofh, ob[2] * fw / ofw, ob[3] * fh / ofh)
                    tw, th = max(1, round(tx1 - tx0)), max(1, round(ty1 - ty0))
                    part = frame.crop(nb)
                    if valign == "crop":   # 계단 칸은 이어지는 무늬: 픽셀 크기는 그대로, 예전 덩어리 너비만큼 가운데를 자른다
                        cw = min(part.width, tw); cx = (part.width - cw) // 2
                        part = part.crop((cx, 0, cx + cw, min(part.height, th))); pw, ph = part.size
                    else:
                        s = min(tw / part.width, th / part.height)
                        pw, ph = max(1, round(part.width * s)), max(1, round(part.height * s))
                    if part.size != (pw, ph):
                        part = part.resize((pw, ph), Image.NEAREST)
                    x = round(tx0 + (tw - pw) / 2)
                    y = round(ty0) if valign == "crop" else round(ty0 + (th - ph) / 2)
                    blank = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); blank.alpha_composite(part, (max(0, x), max(0, y)))
                    sheet.paste(blank, box)
        sheet.save(out / new["file"]); done.append(aid)
    if done:
        log.info("[Designer] 예전 게임의 크기·자리에 맞춤: %s", ", ".join(done))
    return done


SCALE_SHEETS = {"player": "idle", "rival": "walk", "commuter": "walk", "props": None}   # 시트 → 키를 잴 동작 (None: 모든 동작)


def scale_to_reference(root: Path, out: Path, sprites: dict) -> list[str]:
    """사람 · 소품은 시트 전체를 같은 배율로 키우거나 줄여 PixelLab 이전 그림이 프레임에서 차지하던 키에 맞춘다 (발은 바닥에 그대로).
    프레임마다 따로 맞추면 동작 중에 크기가 튀므로(공격할 때 작아짐) 모든 프레임에 한 배율을 쓴다. 옆으로 나가는 팔·물건 끝은 잘린다."""
    from PIL import Image
    ref_dir = root.joinpath(*REFERENCE)
    try:
        ref_def = json.loads((ref_dir / "sprite_definition.json").read_text(encoding="utf-8"))["sprites"]
    except (OSError, ValueError, KeyError):
        return []
    done = []

    def frames(img, sp, anim):
        fw, fh = sp["frame_w"], sp["frame_h"]
        for v, row in sp["variants"].items():
            for an, a in sp["animations"].items():
                if anim and an != anim:
                    continue
                for c in a["frames"]:
                    yield (c * fw, row * fh, (c + 1) * fw, (row + 1) * fh), img.crop((c * fw, row * fh, (c + 1) * fw, (row + 1) * fh))

    def rel_h(img, sp, anim):
        hs = [(b[3] - b[1]) / sp["frame_h"] for _, f in frames(img, sp, anim) if (b := _bbox(f))]
        return sorted(hs)[len(hs) // 2] if hs else None

    for aid, anim in SCALE_SHEETS.items():
        sp, rp = sprites.get(aid), ref_def.get(aid)
        if not sp or not rp or not (out / sp["file"]).exists() or not (ref_dir / rp["file"]).exists():
            continue
        sheet = Image.open(out / sp["file"]).convert("RGBA"); ref = Image.open(ref_dir / rp["file"]).convert("RGBA")
        nh, rh = rel_h(sheet, sp, anim), rel_h(ref, rp, anim if anim in rp["animations"] else None)
        from .design_reference import char_east   # 사람은 PR #5 디자인 참고의 옆모습 키를 따른다 (있으면)
        east = char_east(root, aid) if aid in ("player", "rival", "commuter") else None
        if east is not None and (b := _bbox(east)):
            rh = (b[3] - b[1]) / east.height
        if not nh or not rh or abs(rh / nh - 1) < 0.05:
            continue
        k = rh / nh; fw, fh = sp["frame_w"], sp["frame_h"]
        for box, f in list(frames(sheet, sp, None)):
            b = _bbox(f)
            if not b:
                continue
            kf = min(k, b[3] / (b[3] - b[1]))   # 모든 프레임이 같은 배율 (키가 프레임 위로 나갈 때만 덜 키움). 옆으로 나가는 팔·물건 끝은 잘린다
            part = f.crop(b); pw, ph = max(1, round(part.width * kf)), max(1, round(part.height * kf))
            part = part.resize((pw, ph), Image.NEAREST)
            cx = (b[0] + b[2]) / 2; x = round(fw / 2 + (cx - fw / 2) * kf - pw / 2)   # 가운데에서의 치우침도 같은 배율로
            y = fh - (fh - b[3]) - ph                                             # 발(아래 끝)은 그대로
            blank = Image.new("RGBA", (fw + 2 * pw, fh), (0, 0, 0, 0)); blank.alpha_composite(part, (x + pw, max(0, y)))
            sheet.paste(blank.crop((pw, 0, pw + fw, fh)), box)
        sheet.save(out / sp["file"]); done.append(f"{aid}×{k:.2f}")
    if done:
        log.info("[Designer] PixelLab 이전 키에 맞춰 시트 크기를 바꿈: %s", ", ".join(done))
    return done


def spin_frames(out: Path, sprites: dict) -> list[str]:
    """프레임이 하나뿐인 장애물 동작에 90도 돌린 프레임을 시트 오른쪽에 더한다"""
    from PIL import Image
    done = []
    for aid, skip in SPIN_SHEETS.items():
        sp = sprites.get(aid)
        if not sp or not (out / sp["file"]).exists() or sp["frame_w"] != sp["frame_h"]:
            continue
        sheet = Image.open(out / sp["file"]).convert("RGBA"); fw, fh = sp["frame_w"], sp["frame_h"]
        todo = [an for an, a in sp["animations"].items() if an not in skip and len(a["frames"]) == 1]
        if not todo:
            continue
        cols = sheet.width // fw; grown = Image.new("RGBA", (sheet.width + len(todo) * fw, sheet.height), (0, 0, 0, 0))
        grown.paste(sheet, (0, 0))
        for k, an in enumerate(todo):
            a = sp["animations"][an]; c = a["frames"][0]; nc = cols + k
            for row in range(sheet.height // fh):
                f = sheet.crop((c * fw, row * fh, (c + 1) * fw, (row + 1) * fh)).rotate(-SPIN_DEG, resample=Image.NEAREST)
                grown.paste(f, (nc * fw, row * fh))
            a["frames"] = [c, nc]; a["fps"] = SPIN_FPS
            done.append(f"{aid}.{an}")
        grown.save(out / sp["file"])
    if done:
        log.info("[Designer] 장애물이 날아오며 도는 프레임을 더함: %s", ", ".join(done))
    return done


def _has_rubberband() -> bool:
    try:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, timeout=20)
        return " rubberband " in r.stdout
    except (OSError, subprocess.SubprocessError):
        return False


def lower_sfx_pitch(out: Path, sounds: dict, factor: float = SFX_PITCH) -> list[str]:
    """효과음 음높이를 factor배로 (길이 유지: asetrate로 낮추고 atempo로 원래 빠르기)"""
    done = []
    for sid, s in sounds.items():
        if not sid.startswith("sfx_"):
            continue
        f = out / (s.get("file") or f"{sid}.wav")
        if not f.exists() or f.suffix.lower() != ".wav":
            continue
        tmp = f.with_name(f.stem + "_pitch.wav")
        try:
            sr = 44100
            import wave
            with wave.open(str(f)) as w:
                sr = w.getframerate()
            # rubberband: 음높이만 바꾸고 시간 · 어택(박)은 그대로. 없으면 asetrate + atempo
            af = f"rubberband=pitch={factor}:transients=crisp" if _has_rubberband() else f"asetrate={round(sr * factor)},aresample={sr},atempo={1 / factor:.4f}"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-af", af, str(tmp)], check=True)
            tmp.replace(f); done.append(sid)
        except (OSError, subprocess.CalledProcessError) as e:
            log.warning("[Designer/Sounds] %s 음높이를 낮추지 못함: %s", sid, e)
            tmp.unlink(missing_ok=True)
    if done:
        log.info("[Designer/Sounds] 효과음 %d개의 음높이를 %.1f배로 낮춤 (길이 · 박 위치 그대로)", len(done), factor)
    return done


def approved_frames(root: Path, out: Path, sprites: dict) -> list[str]:
    """사람이 고른 낱장 프레임: data/approved/frames/<시트>_<변형>_<동작>.png 를 시트의 그 칸에 그대로 붙인다 (마지막에, 다시 맞추지 않는다).
    예: stairs_zone3_riser.png — PixelLab이 계단 몸체를 자꾸 잘못 그려 PR #5 디자인 참고 조각을 그대로 쓴다 (사람이 정함 2026-12-02)"""
    from PIL import Image
    src = root / "data" / "approved" / "frames"
    if not src.exists():
        return []
    done = []
    for aid, sp in sprites.items():
        f = out / sp["file"]
        if not f.exists():
            continue
        picks = [(v, an, src / f"{aid}_{v}_{an}.png") for v in sp["variants"] for an in sp["animations"]]
        picks = [x for x in picks if x[2].exists()]
        if not picks:
            continue
        sheet = Image.open(f).convert("RGBA"); fw, fh = sp["frame_w"], sp["frame_h"]
        for v, an, pf in picks:
            row = sp["variants"][v]
            fr = Image.open(pf).convert("RGBA")
            if fr.size != (fw, fh):
                fr = fr.resize((fw, fh), Image.NEAREST)
            for col in sp["animations"][an]["frames"]:
                sheet.paste(fr, (col * fw, row * fh)); done.append(f"{aid}.{v}.{an}")
        sheet.save(f)
    if done:
        log.info("[Designer] 승인된 낱장 프레임을 그대로 붙임: %s", ", ".join(done))
    return done


def finish(root: Path, out: Path, manifest: dict) -> None:
    fit_reference(root, out, manifest.get("sprites", {}))
    scale_to_reference(root, out, manifest.get("sprites", {}))
    approved_frames(root, out, manifest.get("sprites", {}))
    spin_frames(out, manifest.get("sprites", {}))
    approved_files(root, out, manifest)   # 마지막에: 사람이 얼린 시트 · 그림은 다듬은 결과 그대로 (다시 맞추지 않는다)
    # 효과음 음높이 낮추기(lower_sfx_pitch)는 쓰지 않는다 (사람이 정함 2026-12-02): 높은 배음이 깎여 작은 스피커에서 안 들렸다.
    # 대신 Claude 신시사이저 명세(prompts/designer_sound.md)가 처음부터 낮고 따뜻하지만 들리는 소리로 만든다.
