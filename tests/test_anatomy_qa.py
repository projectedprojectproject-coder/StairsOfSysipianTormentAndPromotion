"""팔·손 해부학 QA(tools/qa/anatomy_qa.py)의 기준 시험.

실제 PixelLab 결과(replay_pixellab/의 player 사원 동작)로 만든 시트는 통과하고(서류가방의 밝은 갈색은 손이 아님,
팔 길이는 키에 비례), 떨어진 손 · 몸통에 박힌 세 번째 손은 잡는다. 게임 판(demo_api/assets)도 통과한다.
"""
import glob
import json
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stairs_agents.pixellab import fit_frames  # noqa: E402

QA = ROOT / "tools" / "qa" / "anatomy_qa.py"
FACE, BRIEFCASE = (241, 190, 156, 255), (223, 175, 117, 255)


def run(assets):
    p = subprocess.run([sys.executable, str(QA), str(assets)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={"PYTHONIOENCODING": "utf-8", **__import__("os").environ})
    return p.returncode, p.stdout


def pixellab_sheet(tmp, edit=None):
    strips = sorted(glob.glob(str(ROOT / "replay_pixellab" / "anim_player_*.png")))
    if not strips:
        pytest.skip("replay_pixellab에 PixelLab 결과가 없음")
    frames = []
    for s in strips:
        im = Image.open(s).convert("RGBA"); n = im.width // im.height
        frames += [im.crop((i * im.height, 0, (i + 1) * im.height, im.height)) for i in range(n)]
    fitted = fit_frames(frames, 32, 48)
    sheet = Image.new("RGBA", (32 * len(fitted), 48), (0, 0, 0, 0))
    for i, f in enumerate(fitted):
        sheet.paste(f, (i * 32, 0))
    if edit:
        edit(ImageDraw.Draw(sheet))
    sheet.save(tmp / "player.png")
    (tmp / "sprite_definition.json").write_text(json.dumps({"pixel_scale": 2, "sprites": {"player": {
        "file": "player.png", "frame_w": 32, "frame_h": 48, "variants": {"사원": 0},
        "animations": {"all": {"frames": list(range(len(fitted))), "fps": 6}}}}}), encoding="utf-8")
    return tmp


def test_game_sprites_pass():
    code, out = run(ROOT / "demo_api" / "assets")
    assert code == 0, out


def test_pixellab_person_with_briefcase_passes(tmp_path):
    code, out = run(pixellab_sheet(tmp_path))
    assert code == 0, out


def test_briefcase_coloured_piece_is_not_a_hand(tmp_path):
    code, out = run(pixellab_sheet(tmp_path, lambda d: d.rectangle([16, 22, 18, 24], fill=BRIEFCASE)))
    assert code == 0, out


def test_detached_hand_is_caught(tmp_path):
    code, out = run(pixellab_sheet(tmp_path, lambda d: d.rectangle([1, 44, 3, 46], fill=FACE)))   # 발 옆에 떨어진 손
    assert code == 1 and "칸0" in out and "어깨에서" in out and "키 " in out, out


def test_third_hand_in_torso_is_caught(tmp_path):
    # 칸18(proud: 한 손은 들고 한 손은 가방)에 가슴에 박힌 손을 하나 더 — 옆모습은 손이 하나만 보이는 칸이 많아 두 손이 다 보이는 칸으로
    x = 18 * 32
    code, out = run(pixellab_sheet(tmp_path, lambda d: d.rectangle([x + 15, 21, x + 17, 23], fill=FACE)))
    assert code == 1 and "칸18" in out and "손이 3개" in out, out
