"""민얼굴 규칙 시험 (tools/qa/sprite_real_qa.py): 사람은 모두 불특정 다수라 이목구비(눈·코·입·귀)를 그리지 않는다.

- 컷신 사람(얼굴 약 20px)은 그림으로: 눈을 찍으면, 뒷모습에 귀를 그리면 잡는다. 지금 컷신 주인공은 통과
- 게임 스프라이트(얼굴 약 10px)는 그린 방법으로: people_faces.json의 faceless에 없는 사람 시트는 잡는다
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "tools" / "qa" / "sprite_real_qa.py"
SKIN_D, EYE = (160, 118, 94, 255), (12, 10, 12, 255)


def run(assets):
    p = subprocess.run([sys.executable, str(QA), str(assets)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    return p.stdout


def copy_assets(tmp):
    dst = tmp / "assets"
    shutil.copytree(ROOT / "demo_api" / "assets", dst, ignore=shutil.ignore_patterns("*.ogg", "*.mp3", "*.wav"))
    return dst


def frame(a):
    """cs_hero의 프레임 크기와 2배 밀도 대비 배율 (4배 밀도면 2)"""
    sp = json.loads((a / "sprite_definition.json").read_text(encoding="utf-8"))["sprites"]["cs_hero"]
    return sp["frame_w"], sp["frame_h"], sp.get("density", 2) // 2


def face_lines(out, sid):
    return [ln for ln in out.splitlines() if ln.startswith(sid) and ("이목구비" in ln or "귀가" in ln or "민얼굴로 그린 시트가 아님" in ln)]


def test_cutscene_hero_and_npcs_are_faceless():
    out = run(ROOT / "demo_api" / "assets")
    for sid in ("cs_hero", "rival", "staff", "commuter"):
        assert not face_lines(out, sid), face_lines(out, sid)


def test_eyes_on_cutscene_face_are_caught(tmp_path):
    a = copy_assets(tmp_path)
    im = Image.open(a / "cs_hero.png").convert("RGBA"); d = ImageDraw.Draw(im)
    fw, fh, k = frame(a)
    x0 = 8 * fw   # 칸 8: 앞모습 (두 손을 든 채 통보를 쥔 자세), 얼굴 가운데 x ≈ 프레임 가운데
    pts = [(x, y) for y in range(fh) for x in range(x0 + fw // 2 - 8 * k, x0 + fw // 2 + 8 * k) if im.getpixel((x, y))[:3] == (198, 154, 124)]
    y = (min(p[1] for p in pts) + max(p[1] for p in pts)) // 2; cx = sum(p[0] for p in pts) // len(pts)
    for ex in (cx - 3 * k, cx + 2 * k):
        d.rectangle([ex, y, ex + k, y + k], fill=EYE)   # 눈 둘
    im.save(a / "cs_hero.png")
    out = run(a)
    assert any("칸8" in ln and "이목구비" in ln for ln in face_lines(out, "cs_hero")), out[-800:]


def test_ear_on_cutscene_back_view_is_caught(tmp_path):
    a = copy_assets(tmp_path)
    im = Image.open(a / "cs_hero.png").convert("RGBA"); d = ImageDraw.Draw(im)
    fw, fh, k = frame(a)
    x0 = 1 * fw   # 칸 1: 뒷모습. 머리카락 옆 가장자리에 귀
    span = range(x0 + fw // 2 - 15 * k, x0 + fw // 2 + 15 * k)
    ys = [y for y in range(fh) if any(im.getpixel((x, y))[:3] == (30, 24, 21) for x in span)]
    ymid = (min(ys) + max(ys)) // 2
    hx = min(x for x in span if im.getpixel((x, ymid))[:3] == (30, 24, 21))
    d.rectangle([hx, ymid, hx + k, ymid + 3 * k], fill=SKIN_D)
    im.save(a / "cs_hero.png")
    out = run(a)
    assert any("칸1" in ln and "귀" in ln for ln in face_lines(out, "cs_hero")), out[-800:]


def test_undeclared_people_sheet_is_caught(tmp_path):
    a = copy_assets(tmp_path)
    pf = a / "people_faces.json"; d = json.loads(pf.read_text(encoding="utf-8")); d["faceless"].pop("rival", None)
    pf.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    out = run(a)
    assert any("민얼굴로 그린 시트가 아님" in ln for ln in face_lines(out, "rival")), out[-800:]
