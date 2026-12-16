"""게임의 장애물 스프라이트(projectiles · obstacles · sticky)를 PixelLab으로 다시 그린다.

물건마다 PixelLab create-image-pixflux로 바탕 그림 하나(시트 프레임 크기, 배경 없음), 여러 프레임 동작은 animate-with-text-v3로
(서류가 펄럭임, 커피 김, 스테이플러가 벌어졌다 닫힘, 종이비행기 날개, 의자 바퀴 …). 포스트잇은 분홍 한 장을 그려 다섯 색으로 칠한다.
그다음 사람 스프라이트와 같이 한 단계 거칠게(pixellab_people.crunch: 그림 픽셀 = 시트 2x2) — 게임은 장애물을 가운데 기준으로 그리므로
프레임 가운데에, 한 동작의 프레임은 같은 배율로 놓는다. 시트의 칸 배치(sprite_definition.json)는 그대로.

  python tools/sprites/pixellab_obstacles.py gen      # PixelLab에서 만들기 (토큰 PIXELLAB_API_TOKEN, 결과는 tools/sprites/pixellab/)
  python tools/sprites/pixellab_obstacles.py build    # 저장된 것으로 시트를 묶어 demo_api/assets 에 (토큰 없이)
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools" / "sprites"))
from stairs_agents.pixellab import PixelLab  # noqa: E402
import pixellab_people as pp  # noqa: E402

CACHE = pp.CACHE
ASSETS = pp.ASSETS
STYLE = "16-bit pixel art game item, single object, clean dark outline, flat shading, muted office colors, plain transparent background"

# 시트 → 동작 → (설명, 움직임 설명 또는 None(한 장)). 프레임 수는 정의대로
OBJ = {   # (바탕 그림 설명, 둘째 모습 설명 또는 None(한 장)) — 그림은 게임 해상도로 (프레임/2 px) 바로 그린다
    "projectiles": {
        "document": ("a single white sheet of office paper with five dark grey printed text lines, tilted", "the same white paper sheet curled and bent while fluttering"),
        "clipboard": ("a brown clipboard with a silver clip at the top holding white paper with dark text lines", "the same brown clipboard rotated slightly"),
        "phone": ("a grey office desk telephone with the handset on top and a keypad, seen from the front", "the same grey desk telephone with the handset jumping up while ringing"),
        "monitor": ("a grey computer monitor on a stand with a dark blue screen", "the same grey computer monitor with a cracked flickering screen"),
        "coffee": ("a white paper coffee cup with a brown sleeve and white lid, taller than wide, steam above", "the same white paper coffee cup with the steam curling to the other side"),
        "suitcase": ("a brown leather briefcase with a top handle and two gold latches, wider than tall", "the same brown leather briefcase bulging as if about to burst"),
        "suitcase_open": ("a brown leather briefcase burst open, its lid flung up showing a red lining and white papers flying out, wider than tall", None),
    },
    "obstacles": {   # 변형(행)마다 동작 하나, 프레임은 바탕·둘째 모습을 번갈아
        "chair": ("a blue office swivel chair with a backrest, seat, gas lift and black five-wheel base, seen from the side", "the same blue office swivel chair tilted back while bouncing"),
        "envelope": ("a white mail envelope with a red wax seal, flap closed, seen from the front", "the same white mail envelope with its flap open"),
        "stapler": ("a long flat black office stapler with a red tip, closed, seen from the side, about three times longer than it is tall", "the same long flat black office stapler with its top jaw lifted open"),
        "plane": ("a white folded paper airplane seen from the side, pointing right, wings level", "the same white folded paper airplane with its wings tilted up"),
    },
    "sticky": {"fly": ("a square pink sticky note with a folded bottom right corner and two short dark pen lines", "the same pink sticky note slightly curled while flying")},
}
STICKY = {"pink": None, "blue": (110, 170, 230), "green": (120, 200, 120), "yellow": (240, 210, 90), "white": (236, 236, 232)}


def client(offline=False):
    return PixelLab(cache_dir=CACHE, offline=offline, max_jobs=60, poll=5)


def frames_for(pl, sheet, name, desc, alt, size, n):
    """게임 해상도(프레임/2)로 바로 그린 바탕 그림과, 그것에서 시작해 그린 둘째 모습을 번갈아 n장"""
    art = max(32, size // pp.CRUNCH)   # PixelLab은 32x32보다 작게 못 그린다 (48 프레임은 32로 1:1, 64 프레임은 32로 2배)
    base = pl.image(f"obj2_{sheet}_{name}", f"{desc}. {STYLE}", art, art, no_background=True, seed=3, view=None)
    second = pl.image(f"obj2_{sheet}_{name}_b", f"{alt}. {STYLE}", art, art, no_background=True, seed=3, view=None, init_image=base) if n > 1 and alt else None
    want = size // pp.CRUNCH
    if want < art:   # 48 프레임: 32로 그린 것을 PixelLab /resize로 24로 (픽셀 아트답게) → 시트에서 2배 (사람과 같은 거칠기)
        base = pl.resize(f"obj2_{sheet}_{name}", base, desc, want, want)
        if second is not None: second = pl.resize(f"obj2_{sheet}_{name}_b", second, alt, want, want)
    if second is None:
        return [base] * max(1, n)
    return [(base, second)[i % 2] for i in range(n)]


def fit_center(frames, fw, fh, fill=0.9):
    """한 동작의 프레임(게임 해상도)을 같은 정수 배율로 키워 프레임 가운데에 (게임은 장애물을 가운데 기준으로 그린다)"""
    from PIL import Image
    boxes = [f.getbbox() for f in frames if f.getbbox()]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes); x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    s = min(fw * fill / (x1 - x0), fh * fill / (y1 - y0))
    s = max(1, int(s)) if s >= 1 else s   # 정수배로 키워 픽셀이 고르게 (그림 픽셀 = 시트 정수 x 정수)
    out = []
    for f in frames:
        c = f.crop((x0, y0, x1, y1)); c = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.NEAREST)
        o = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); o.paste(c, ((fw - c.width) // 2, (fh - c.height) // 2), c); out.append(o)
    return out


def sticky_recolor(img, col):
    """분홍 종이 부분만 다른 색으로 (밝기 비율을 지킴)"""
    from PIL import Image
    a = pp._np(img).copy(); rgb = a[..., :3].astype(float)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    pink = (a[..., 3] > 0) & (r > 120) & (r > g + 25) & (b > g - 10)
    base = np.median(rgb[pink], axis=0) if pink.any() else np.array([230, 140, 170.0])
    k = (rgb.mean(-1) / max(base.mean(), 1))[..., None]
    a[..., :3] = np.where(pink[..., None], np.clip(np.array(col, float) * k, 0, 255), rgb).astype(np.uint8)
    return Image.fromarray(a)


def build(offline=True):
    from PIL import Image
    pl = client(offline)
    d = json.loads((ASSETS / "sprite_definition.json").read_text(encoding="utf-8"))
    jobs = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        for sheet, items in OBJ.items():
            sp = d["sprites"][sheet]; fw, fh = sp["frame_w"], sp["frame_h"]
            for name, (desc, action) in items.items():
                an = name if sheet != "obstacles" else {"chair": "roll", "envelope": "fly", "stapler": "snap", "plane": "flap"}[name]
                n = len(sp["animations"][an]["frames"])
                jobs[(sheet, name)] = ex.submit(frames_for, pl, sheet, name, desc, action, fw, n)
        res = {k: f.result() for k, f in jobs.items()}
    report = {}
    for sheet, items in OBJ.items():
        sp = d["sprites"][sheet]; fw, fh = sp["frame_w"], sp["frame_h"]
        cur = Image.open(ASSETS / sp["file"]).convert("RGBA")
        out = Image.new("RGBA", cur.size, (0, 0, 0, 0))
        for name in items:
            fr = fit_center(res[(sheet, name)], fw, fh)
            if sheet == "projectiles":
                for i, c in enumerate(sp["animations"][name]["frames"]): out.paste(fr[i], (c * fw, 0))
            elif sheet == "obstacles":
                an = {"chair": "roll", "envelope": "fly", "stapler": "snap", "plane": "flap"}[name]; row = sp["variants"][name]
                for i, c in enumerate(sp["animations"][an]["frames"]): out.paste(fr[i], (c * fw, row * fh))
            else:   # sticky: 행 = 색
                for vname, row in sp["variants"].items():
                    col = STICKY.get(vname)
                    for i, c in enumerate(sp["animations"]["fly"]["frames"]):
                        f = fr[i] if col is None else sticky_recolor(fr[i], col)
                        out.paste(f, (c * fw, row * fh))
        out = pp.quantize_rows(out, fh, colors=48)
        out.save(ASSETS / sp["file"]); report[sheet] = len(items)
    mk = ASSETS / "pixellab_sheets.json"
    m = json.loads(mk.read_text(encoding="utf-8")) if mk.exists() else {"sheets": []}
    m["sheets"] = sorted(set(m.get("sheets", [])) | set(OBJ)); m["obstacles_source"] = "tools/sprites/pixellab_obstacles.py"
    mk.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print("build", report, pl.summary())


if __name__ == "__main__":
    st = sys.argv[1] if len(sys.argv) > 1 else "build"
    build(offline=(st != "gen"))
    if st == "gen":
        print(json.dumps(client().balance()))
