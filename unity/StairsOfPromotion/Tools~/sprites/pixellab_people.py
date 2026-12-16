"""게임의 사람 스프라이트(player · rival · staff)를 PixelLab으로 다시 그린다.

사람은 모두 같은 몸이고 줄(변형)마다 정장 색만 다르다 (03 캐릭터 디자인: 직급은 정장 색·사원증으로만 구분).
그래서 PixelLab에서 사무직 사원 캐릭터 하나를 만들고(옆모습 east · 앞모습 south), 게임의 동작마다 animate-character로
프레임을 만든 뒤, 줄마다 지금 시트의 정장 색으로 칠해 player(5직급) · rival(빨강) · staff(4명)를 만든다.
시트의 칸 배치(sprite_definition.json)는 그대로 — 게임 코드·Unity 판 시험이 바뀌지 않는다.

  python tools/sprites/pixellab_people.py char      # 바탕 캐릭터 (생성 약 2)
  python tools/sprites/pixellab_people.py anims     # 동작들 (생성 약 2 × 동작 수)
  python tools/sprites/pixellab_people.py build     # 시트로 묶어 demo_api/assets/{player,rival,staff}.png 에 (생성 없음)
PixelLab 결과는 tools/sprites/pixellab/ 에 저장해 다시 만들지 않는다 (토큰 없이 build 가능). upgrade32.py 다음에 돈다.
칸 자리(발 줄·몸 가운데)와 줄마다 정장 색은 바꾸기 전 시트 tools/sprites/pixellab/_reference/ 를 기준으로 한다.
"""
from __future__ import annotations

import json
import sys

import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from stairs_agents.pixellab import PixelLab  # noqa: E402

CACHE = ROOT / "tools" / "sprites" / "pixellab"
ASSETS = ROOT / "demo_api" / "assets"
REF = CACHE / "_reference"   # 바꾸기 전 시트 (칸마다 발 줄·몸 가운데·줄마다 정장 색의 기준). 다시 만들 때도 이것을 기준으로
CHAR = ("Korean male office worker, slim build, short neat black hair, plain charcoal grey business suit, white shirt, "
        "red necktie, small white ID badge on the chest, black leather shoes, both hands empty (no briefcase, no bag), "
        "realistic human anatomy: one head on a neck centred over the shoulders, two arms with two hands, two legs, "
        "about 5 heads tall, calm neutral face, 16-bit side-scrolling game pixel art, single color dark outline")
# 민얼굴 사원 (사람은 모두 불특정 다수 — 이목구비 없음): NPC(경쟁 사원·로비 직원)는 이 캐릭터로
CHAR_FACELESS = ("Faceless Korean male office worker: the face is completely blank smooth skin with NO eyes, NO eyebrows, NO nose, "
                 "NO mouth and NO ears (like a blank mannequin head), short neat black hair, plain charcoal grey business suit, "
                 "white shirt, red necktie, small white ID badge on the chest, black leather shoes, both hands empty (no briefcase, no bag), "
                 "realistic human body: one head on a neck centred over the shoulders, two arms with two hands, two legs, about 5 heads tall, "
                 "16-bit side-scrolling game pixel art, single color dark outline")
SIZE = (64, 96)
# 동작: 이름 → (방향, PixelLab에 보낼 움직임). 프레임은 4장씩 만든다
ANIMS = {
    "idle":   ("east", "standing still, breathing slowly, arms relaxed at the sides"),
    "climb":  ("east", "climbing up a staircase, stepping up one stair at a time, lifting the knee high, arms swinging"),
    "down":   ("east", "stepping down onto a lower stair, knees bending, body crouching slightly"),
    "run":    ("east", "running fast with long strides, arms pumping"),
    "walk":   ("east", "walking at a calm casual pace"),
    "coffee": ("east", "standing and lifting a coffee cup to the mouth to sip"),
    "step":   ("south", "lifting one knee up high as if stepping up a stair"),
    # 막기는 한 팔만 — 다른 팔은 옆에 내린 채 (두 팔을 다 벌리면 T자 자세가 된다)
    "parry_mid":  ("south", "blocking with ONLY ONE arm: the arm on the left side of the picture stretches straight out sideways at shoulder height with the open palm facing out; the other arm stays hanging relaxed down at the side"),
    "parry_low":  ("south", "blocking low with ONLY ONE arm: the arm on the left side of the picture reaches out sideways and downward at hip height with the open palm facing out; the other arm stays hanging relaxed down at the side"),
    "parry_high": ("south", "blocking high with ONLY ONE arm: the arm on the left side of the picture is raised up and out diagonally above the head with the open palm facing out; the other arm stays hanging relaxed down at the side"),
    # 주인공의 막기 (조금 과장되게): 다리를 넓게 벌려 무릎을 굽히고 막는 쪽으로 몸을 기울이며 한 팔을 멀리 뻗는다, 다른 팔은 가슴 앞으로 당김
    "parry_mid_x":  ("south", "dramatic exaggerated one-handed block like a karate palm strike: the body leans hard toward the left side of the picture with a wide stance and bent knees; ONLY the arm on the left side of the picture extends straight out sideways at shoulder height with the open palm facing out, while the arm on the right side of the picture stays bent with its fist held against the stomach (it does NOT extend)"),
    "parry_low_x":  ("south", "dramatic exaggerated one-handed low block: the body leans toward the left side of the picture with bent knees; ONLY the arm on the left side of the picture reaches far out and down at knee height with the open palm facing out, while the arm on the right side of the picture stays bent with its fist held against the stomach (it does NOT extend)"),
    "parry_high_x": ("south", "dramatic exaggerated high block with ONLY ONE arm: wide stance, body leaning back and toward the left side of the picture, the arm on the left side of the picture thrust high up diagonally above the head with the open palm facing out; the other arm pulled in close to the chest"),
    "hit":    ("south", "flinching after being hit, leaning back, both arms raised in front of the face"),
    "proud":  ("south", "raising both fists high above the head in triumph"),
    "box_exit": ("south", "carrying a cardboard box in both arms in front of the chest, head bowed, walking"),
    "attack": ("south", "shoving hard with one arm thrust straight out to the side"),
    "approach": ("south", "walking toward the viewer"),
    "type":   ("south", "typing on a keyboard with both hands in front of the body, looking down"),
    "phone":  ("south", "holding a mobile phone to the ear with one hand and talking"),
}


def client(offline=False):
    return PixelLab(cache_dir=CACHE, offline=offline, max_jobs=60, poll=5)


def base(pl, faceless=False):
    if faceless:
        return pl.character_views("office_worker_faceless", CHAR_FACELESS, *SIZE, dirs=("south", "east"))
    return pl.character_views("office_worker", CHAR, *SIZE, dirs=("south", "east"))


NPC_ANIMS = ["idle", "climb", "down", "run", "walk", "coffee", "attack", "approach", "type", "phone",   # 경쟁 사원·로비 직원
             "step", "parry_mid_x", "parry_low_x", "parry_high_x", "hit", "proud", "box_exit"]                # 주인공 (민얼굴, 막기는 과장되게)


def anims(pl, names=None, faceless=False):
    from concurrent.futures import ThreadPoolExecutor
    cid, _ = base(pl, faceless)
    names = names or (NPC_ANIMS if faceless else list(ANIMS))
    pre = "npc" if faceless else "people"
    with ThreadPoolExecutor(max_workers=4) as ex:
        fut = {n: ex.submit(pl.animate_character, f"{pre}_{n}", cid, ANIMS[n][1], 4, ANIMS[n][0]) for n in names}
        return {n: f.result() for n, f in fut.items()}


def preview(frames: dict, out: Path):
    from PIL import Image, ImageDraw
    rows = list(frames.items()); w = max(f.width for _, fs in rows for f in fs); h = max(f.height for _, fs in rows for f in fs)
    img = Image.new("RGBA", (w * 4 * 2 + 120, h * 2 * len(rows)), (60, 62, 68, 255)); d = ImageDraw.Draw(img)
    for r, (n, fs) in enumerate(rows):
        d.text((4, r * h * 2 + 8), n, fill=(255, 255, 0))
        for i, f in enumerate(fs):
            b = f.resize((f.width * 2, f.height * 2), Image.NEAREST); img.paste(b, (120 + i * w * 2, r * h * 2), b)
    img.save(out)


# ---------------------------------------------------------------- build: 시트로 묶기
# 칸 → (동작, 고를 프레임, 바꾸기). 고를 프레임: 번호 또는 "peak"(첫 프레임과 가장 다른 자세). 바꾸기: L(팔이 화면 왼쪽으로) ·
# M(좌우 뒤집기, 원래 칸) · F(막기 성공 1: 손이 번쩍) · P(막기 성공 2: 몸이 밀림) · W(허리 위만: 앉아서 일하기)
LAYOUT = {
    "player": {2: ("step", "peak"), 3: ("attack", "peak", "L"), 4: ("@3", None, "M"), 5: ("hit", "peak"), 6: ("box_exit", 2), 7: ("box_exit", 3),
               8: ("proud", "peak"), 13: ("@3", None, "F"), 14: ("@3", None, "P"), 15: ("@13", None, "M"), 16: ("@14", None, "M"),
               17: ("idle", 0), 18: ("idle", 2), 19: ("climb", 2), 20: ("climb", 1), 21: ("climb", 3), 22: ("down", 2), 23: ("down", 3),
               24: ("parry_low_x", "peak", "L"), 25: ("@24", None, "F"), 26: ("@24", None, "P"),
               27: ("parry_high_x", "peak", "L"), 28: ("@27", None, "F"), 29: ("@27", None, "P"),
               30: ("@24", None, "M"), 31: ("@25", None, "M"), 32: ("@26", None, "M"), 33: ("@27", None, "M"), 34: ("@28", None, "M"), 35: ("@29", None, "M")},
    "rival": {4: ("attack", 1, "R"), 5: ("attack", "peak", "R"), 6: ("approach", 0), 7: ("approach", 1), 8: ("approach", 2), 9: ("approach", 3),
              16: ("run", 1), 17: ("run", 2), 18: ("run", 3), 19: ("run", 2), 20: ("climb", 1), 21: ("climb", 2), 22: ("climb", 3), 23: ("climb", 2),
              24: ("down", 2), 25: ("down", 3), 26: ("idle", 0), 27: ("idle", 2)},   # 되풀이는 1-2-3-2 (첫 프레임은 서 있는 자세라 건너뜀)
    "staff": {0: ("walk", 1), 1: ("walk", 2), 2: ("walk", 3), 3: ("walk", 2), 4: ("idle", 0), 5: ("idle", 2), 6: ("coffee", 2), 7: ("coffee", 3),
              8: ("type", 0, "W"), 9: ("type", 2, "W"), 10: ("phone", 1), 11: ("phone", 3)},
    "commuter": {0: ("walk", 1), 1: ("walk", 2), 2: ("walk", 3), 3: ("walk", 2)},   # 타이틀 거리를 걷는 직장인
}


def _np(img):
    import numpy as np
    return np.array(img.convert("RGBA"))


def _peak(frames):
    import numpy as np
    a0 = _np(frames[0]).astype(int)
    return max(range(len(frames)), key=lambda i: np.abs(_np(frames[i]).astype(int) - a0).sum())


def _cx(a):
    import numpy as np
    ys, xs = np.nonzero(a[..., 3] > 0)
    return xs.mean() if len(xs) else a.shape[1] / 2


def suit_mask(a):
    """정장(바지 포함): 채도 낮고 중간 밝기. 얼굴 아래만 (머리카락·구두·외곽선의 검정, 셔츠의 흰색, 넥타이 빨강은 빼고)"""
    import numpy as np
    rgb = a[..., :3].astype(int); mx, mn = rgb.max(-1), rgb.min(-1); lum = rgb.mean(-1)
    m = (a[..., 3] > 0) & (mx - mn <= 30) & (lum >= 28) & (lum <= 165)   # 28 아래는 외곽선·구두 (그늘진 뒷다리는 28~40)
    ys = np.nonzero(a[..., 3].any(1))[0]
    top = ys.min() + int(0.2 * (ys.max() - ys.min())) if len(ys) else 0
    m[:top] = False
    return m


def target_suit(sheet, fw, fh, col, row):
    """지금 시트의 그 줄 정장 색 (서 있는 칸에서 피부·흰 셔츠·넥타이·검정을 뺀 픽셀의 가운데 값)"""
    import numpy as np
    a = _np(sheet.crop((col * fw, row * fh, (col + 1) * fw, (row + 1) * fh)))
    rgb = a[..., :3].astype(int); lum = rgb.mean(-1); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = (r > 150) & (r - b > 40) & (g > 100)
    red = (r - g > 60) & (r - b > 50)
    m = (a[..., 3] > 0) & (lum > 30) & (lum < 225) & ~skin & ~red
    ys = np.nonzero(a[..., 3].any(1))[0]
    m[: ys.min() + int(0.25 * (ys.max() - ys.min()))] = False
    px = rgb[m]
    order = np.argsort(px.mean(-1))
    return px[order[len(order) // 2]] if len(px) else np.array([90, 90, 96])


def recolor(img, target, ref_lum):
    import numpy as np
    from PIL import Image
    a = _np(img).copy(); m = suit_mask(a)
    lum = a[..., :3].astype(float).mean(-1)
    lt = float(np.mean(target))   # 밝은 양복(크림)은 그늘을 덜 어둡게: 밝기 비율에 감마 (어두운 양복은 그대로)
    g = 1.0 if lt <= 90 else max(0.45, 1 - (lt - 90) / 150)
    k = ((lum / max(ref_lum, 1.0)) ** g)[..., None]
    a[..., :3] = np.where(m[..., None], np.clip(np.array(target, float)[None, None, :] * k, 0, 255), a[..., :3]).astype(np.uint8)
    return Image.fromarray(a)


def _label(m):
    """8방향으로 이어진 덩어리 번호 (0 = 바탕)"""
    import numpy as np
    lab = np.zeros(m.shape, int); n = 0
    for y, x in zip(*np.nonzero(m)):
        if lab[y, x]: continue
        n += 1; st = [(y, x)]; lab[y, x] = n
        while st:
            cy, cx = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = cy + dy, cx + dx
                    if 0 <= yy < m.shape[0] and 0 <= xx < m.shape[1] and m[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n; st.append((yy, xx))
    return lab, n


def flash(img, side_left=True):
    """막기 성공 1: 뻗은 손을 하얗게 — 얼굴(맨 위 피부 덩어리)을 빼고, 몸 가운데에서 그쪽으로 가장 먼 피부 덩어리"""
    import numpy as np
    from PIL import Image
    a = _np(img).copy(); rgb = a[..., :3].astype(int); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = (a[..., 3] > 0) & (r > 140) & (r - b > 35) & (g > 90)
    lab, n = _label(skin)
    if n:
        comps = [(i, *np.nonzero(lab == i)) for i in range(1, n + 1)]
        cx = _cx(a)
        big = [c for c in comps if len(c[1]) >= 10] or comps
        face = min(big, key=lambda c: abs(c[2].mean() - cx) + 0.2 * c[1].mean())[0]   # 얼굴: 몸 가운데에 가깝고 위쪽의 큰 피부 덩어리
        cand = [c for c in comps if c[0] != face and len(c[1]) >= 3]
        if cand:
            hand = min(cand, key=lambda c: c[2].mean()) if side_left else max(cand, key=lambda c: c[2].mean())
            if (hand[2].mean() < cx) == side_left:
                a[lab == hand[0], :3] = (244, 244, 240)
    return Image.fromarray(a)


def arm_left(pose, neutral):
    """뻗은 팔이 화면 왼쪽인가: 팔을 내린 첫 프레임과 다른 픽셀들이 몸 가운데보다 왼쪽에 많으면"""
    import numpy as np
    a, b = _np(pose)[..., 3] > 0, _np(neutral)[..., 3] > 0
    diff = a & ~b
    ys, xs = np.nonzero(diff)
    return bool(len(xs)) and xs.mean() < _cx(_np(neutral))


def one_arm(pose, neutral):
    """두 팔을 다 벌린 자세에서 한 팔만: 몸 가운데 줄의 왼쪽은 자세, 오른쪽은 같은 동작의 첫 프레임(팔을 내린 자세)에서.
    앞모습은 몸이 좌우로 같고 팔만 움직이므로 이음매가 보이지 않는다 (같은 동작이라 발 자리도 같다)"""
    import numpy as np
    from PIL import Image
    a, b = _np(pose), _np(neutral)
    ys = np.nonzero(b[..., 3].any(1))[0]
    mid = int(round(_cx(b[ys.min() + int(0.3 * np.ptp(ys)):ys.max() - int(0.3 * np.ptp(ys))])))   # 몸통 높이에서 가운데
    out = b.copy(); out[:, :mid] = a[:, :mid]
    return Image.fromarray(out)


def push(img, dx):
    """막기 성공 2: 몸이 dx만큼 밀림 — 칸 끝에서 2px 안쪽까지만 (잘리지 않게)"""
    from PIL import Image
    bb = img.getbbox()
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    if not bb:
        return out
    room = img.width - 2 - bb[2] if dx > 0 else bb[0] - 2
    s = img.crop(bb)
    if room < abs(dx):   # 팔이 칸 끝까지 뻗어 밀 자리가 없으면 팔을 그만큼 좁혀서 민다
        s = squeeze_arms(s, s.width - (abs(dx) - max(0, room)))
    x = bb[0] + dx if dx > 0 else bb[0] + dx + (bb[2] - bb[0] - s.width)
    x = min(max(x, 2), img.width - 2 - s.width)
    out.paste(s, (x, bb[1]), s)
    return out


def place(src, cur, scale, waist=False):
    """만든 프레임을 지금 칸 자리에: 같은 배율로 줄이고, 발 줄(아래 끝)과 몸 가운데를 지금 그림에 맞춘다"""
    import numpy as np
    from PIL import Image
    bb = src.getbbox()
    if not bb:
        return Image.new("RGBA", cur.size, (0, 0, 0, 0))
    s = src.crop(bb)
    if waist:   # 허리 위만 (책상에 앉아 타자): 키의 55%까지
        s = s.crop((0, 0, s.width, int(s.height * 0.55)))
    s = s.resize((max(1, round(s.width * scale)), max(1, round(s.height * scale))), Image.NEAREST)
    ca = _np(cur); ys = np.nonzero(ca[..., 3].any(1))[0]
    bottom = ys.max() + 1 if len(ys) else cur.height
    cx = _cx(ca) if len(ys) else cur.width / 2
    if s.width > cur.width - 4:   # 팔을 뻗어 칸보다 넓으면 몸은 그대로 두고 몸 밖의 팔만 가로로 좁힌다
        s = squeeze_arms(s, cur.width - 4)
    sx = _cx(_np(s))
    x = int(round(cx - sx))
    x = min(max(x, 2), cur.width - 2 - s.width)   # 칸 끝에서 2px 안쪽으로 (잘리지 않게)
    out = Image.new("RGBA", cur.size, (0, 0, 0, 0))
    out.paste(s, (x, int(bottom - s.height)), s)
    return out


def squeeze_arms(s, width):
    """몸(몸통 높이의 폭 + 여유)은 그대로, 그 밖(뻗은 팔·넓게 벌린 다리)의 열만 가로로 좁혀 전체 폭을 width로 (키는 그대로)"""
    import numpy as np
    from PIL import Image
    a = _np(s); h, w = a.shape[:2]
    # 몸 폭 = 높이 30~70% 사이에서 가장 좁은 줄(허리). 팔(어깨 높이)과 넓게 벌린 다리(아래)는 그 밖이라 좁힌다
    best = None
    for y in range(int(h * 0.30), int(h * 0.70)):
        xr = np.nonzero(a[y, :, 3] > 0)[0]
        if len(xr) and (best is None or xr.max() - xr.min() < best[1] - best[0]): best = (xr.min(), xr.max())
    xs = np.array(best) if best else np.array([], int)
    if not len(xs):
        return s.resize((width, h), Image.NEAREST)
    pad = int(0.3 * (xs.max() - xs.min()))   # 허리 폭의 30%씩
    b0, b1 = max(0, xs.min() - pad), min(w, xs.max() + 1 + pad)
    left, right = b0, w - b1; body = b1 - b0
    if body >= width * 0.95:   # 몸 자체가 칸만큼 넓으면 (밀치기 자세) 가로만 좁힌다 — 키는 그대로 (몸 크기가 프레임마다 같게)
        return s.resize((width, h), Image.NEAREST)
    room = max(0, width - body)
    k = room / max(1, left + right)
    nl, nr = int(round(left * k)), room - int(round(left * k))
    cols = [int(i * left / max(1, nl)) for i in range(nl)] + list(range(b0, b1)) + [b1 + int(i * right / max(1, nr)) for i in range(nr)]
    return Image.fromarray(a[:, cols])


FACELESS = {"player", "rival", "staff", "commuter"}   # 민얼굴 캐릭터(CHAR_FACELESS)로 그리는 시트 — 사람은 모두 불특정 다수라 이목구비를 그리지 않는다


CRUNCH = 2   # 게임 스프라이트의 그림 픽셀 = 시트 2x2 (PixelLab 그림이 게임에 비해 너무 고와서 한 단계 거칠게)


def crunch(sheet, f=CRUNCH):
    """그림을 f배 거칠게: f x f 칸마다 한 색 — 반 넘게 투명하면 투명, 아니면 그 칸에서 가장 많은 색(16단계로 묶어 셈, 같은 수면 어두운 쪽)
    (평균을 내면 넥타이 같은 가는 색이 흐려진다). 그다음 f배로 되돌린다 (시트 칸 배치는 그대로)"""
    from PIL import Image
    a = _np(sheet).astype(int); H, W = a.shape[0] // f, a.shape[1] // f
    b = a[:H * f, :W * f].reshape(H, f, W, f, 4).transpose(0, 2, 1, 3, 4).reshape(H, W, f * f, 4)
    op = b[..., 3] > 0
    keep = op.sum(-1) * 2 > f * f
    key = (b[..., 0] // 16) * 256 + (b[..., 1] // 16) * 16 + b[..., 2] // 16
    key = np.where(op, key, -1)
    out = np.zeros((H, W, 4), np.uint8)
    kp = np.pad(keep, 1)
    inner = kp[2:, 1:-1] & kp[:-2, 1:-1] & kp[1:-1, 2:] & kp[1:-1, :-2]   # 둘레가 모두 그림이면 안쪽
    ys, xs = np.nonzero(keep)
    for y, x in zip(ys, xs):
        k = key[y, x]; vals, cnt = np.unique(k[k >= 0], return_counts=True)
        best = vals[cnt == cnt.max()]
        cand = [i for i in range(f * f) if k[i] in best]
        lum = lambda i: b[y, x, i, :3].sum()
        skin_c = [i for i in cand if b[y, x, i, 0] > 140 and b[y, x, i, 0] - b[y, x, i, 2] > 35 and b[y, x, i, 1] > 90]
        if skin_c: cand = skin_c   # 같은 수면 피부가 이긴다 (손 같은 작은 부분이 거칠게 하면서 사라지지 않게)
        i = max(cand, key=lum) if inner[y, x] else min(cand, key=lum)   # 같은 수면: 안쪽은 밝은 쪽(주름이 점으로 남지 않게), 가장자리는 어두운 쪽(테두리)
        out[y, x, :3] = b[y, x, i, :3]; out[y, x, 3] = 255
    return Image.fromarray(out).resize((W * f, H * f), Image.NEAREST)


def quantize_rows(sheet, fh, colors=120):
    from PIL import Image
    out = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    for r in range(sheet.height // fh):
        row = sheet.crop((0, r * fh, sheet.width, (r + 1) * fh))
        alpha = row.getchannel("A").point(lambda v: 255 if v > 0 else 0)
        q = row.convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGBA")
        q.putalpha(alpha)
        out.paste(q, (0, r * fh))
    return out


def build(offline=True):
    import numpy as np
    from PIL import Image
    pl = client(offline=offline)
    # 사람은 모두 민얼굴 캐릭터로 (얼굴이 있는 캐릭터 office_worker는 더 쓰지 않음 — 결과는 pixellab/에 남아 있다)
    cid, views = base(pl, faceless=True); cid_fl = cid
    fr_fl = anims(pl, faceless=True)
    fr_faced = None
    neutral_cx = _cx(_np(views["south"]))
    d = json.loads((ASSETS / "sprite_definition.json").read_text(encoding="utf-8"))
    ref = suit_mask(_np(views["east"]))
    ref_lum = float(_np(views["east"])[..., :3].astype(float).mean(-1)[ref].mean())
    report = {}
    for sid, lay in LAYOUT.items():
        sp = d["sprites"][sid]; fw, fh = sp["frame_w"], sp["frame_h"]
        fr = fr_fl if sid in FACELESS else (fr_faced or anims(pl))
        cur = Image.open(REF / sp["file"]).convert("RGBA")
        rows = cur.height // fh
        # 배율: 서 있는 칸의 지금 키 / PixelLab 서 있기 키
        stand_col = {"player": 17, "rival": 26, "staff": 4, "commuter": 0}[sid]
        cur_stand = _np(cur.crop((stand_col * fw, 0, (stand_col + 1) * fw, fh)))
        ch = np.ptp(np.nonzero(cur_stand[..., 3].any(1))[0]) + 1
        nh = np.ptp(np.nonzero(_np(fr["idle"][0])[..., 3].any(1))[0]) + 1
        scale = ch / nh
        base_frames = {}
        for col, (an, pick, *tr) in lay.items():
            tr = tr[0] if tr else ""
            if an.startswith("@"):
                src = base_frames[int(an[1:])]
                if tr == "M": src = src.transpose(Image.FLIP_LEFT_RIGHT)
                elif tr == "F": src = flash(src, True)
                elif tr == "P": src = push(src, 6)   # 막기 성공 2: 몸이 크게 밀림 (막기 모션을 조금 과장되게)
                base_frames[col] = src; continue
            frames = fr[an]
            i = _peak(frames) if pick == "peak" else pick
            src = frames[i]
            if tr.startswith("H"):   # 두 팔 → 한 팔 (팔은 화면 왼쪽)
                src = one_arm(src, frames[0]); tr = tr[1:]
            if tr in ("L", "R"):   # 막기·밀치기: 팔이 화면 왼쪽(L) · 오른쪽(R)으로
                left = arm_left(src, frames[0])
                if (tr == "L") != left: src = src.transpose(Image.FLIP_LEFT_RIGHT)
            cur_f = cur.crop((col * fw, 0, (col + 1) * fw, fh))
            base_frames[col] = place(src, cur_f, scale, waist=(tr == "W"))
        sheet = Image.new("RGBA", cur.size, (0, 0, 0, 0))
        for r in range(rows):
            tgt = target_suit(cur, fw, fh, stand_col, r)
            for col, f in base_frames.items():
                sheet.paste(recolor(f, tgt, ref_lum), (col * fw, r * fh))
        sheet = quantize_rows(crunch(sheet), fh, colors=48)   # 한 단계 거칠게, 줄마다 48색
        sheet.save(ASSETS / sp["file"])
        report[sid] = {"cols": len(base_frames), "rows": rows, "scale": round(float(scale), 3)}
    (ASSETS / "pixellab_sheets.json").write_text(json.dumps({"sheets": sorted(LAYOUT), "source": "tools/sprites/pixellab_people.py",
                                                            "character": cid, "character_faceless": cid_fl, "faceless_sheets": sorted(FACELESS), "report": report}, ensure_ascii=False, indent=1), encoding="utf-8")
    pf = ASSETS / "people_faces.json"   # 민얼굴로 그린 시트 목록 (sprite_real_qa가 확인)
    faces = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {"faceless": {}}
    for sid in LAYOUT:
        if sid in FACELESS:
            faces["faceless"][sid] = "PixelLab 민얼굴 캐릭터 office_worker_faceless (tools/sprites/pixellab_people.py CHAR_FACELESS)"
        else:
            faces["faceless"].pop(sid, None)
    pf.write_text(json.dumps(faces, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
    print("build", report)


def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else "build"
    if stage in ("anims", "anims_faceless"):
        pl = client()
        fl = stage == "anims_faceless"
        fr = anims(pl, sys.argv[2].split(",") if len(sys.argv) > 2 else None, faceless=fl)
        preview(fr, CACHE / ("_preview_anims_faceless.png" if fl else "_preview_anims.png"))
        print("anims", len(fr), pl.summary(), json.dumps(pl.balance()))
    if stage == "build":
        build(offline=True)
    if stage in ("char", "char_faceless"):
        pl = client()
        cid, views = base(pl, faceless=stage == "char_faceless")
        from PIL import Image
        prev = Image.new("RGBA", (sum(v.width for v in views.values()) * 4, max(v.height for v in views.values()) * 4), (60, 62, 68, 255))
        x = 0
        for v in views.values():
            big = v.resize((v.width * 4, v.height * 4), Image.NEAREST); prev.paste(big, (x, 0), big); x += big.width
        prev.save(CACHE / ("_preview_char_faceless.png" if stage == "char_faceless" else "_preview_char.png"))
        print("character", cid, {k: v.size for k, v in views.items()}, pl.summary(), json.dumps(pl.balance()))


if __name__ == "__main__":
    main()
