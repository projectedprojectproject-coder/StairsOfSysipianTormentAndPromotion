"""같은 몸, 다른 정장: 주인공(player) 그림의 정장 색만 다른 색으로 바꾼다 (경쟁 사원 · 행인을 주인공에서 만든다).

정장 색 찾기: 프레임마다 몸통·다리 띠(키의 35~95%)에서 피부(붉은 기) · 외곽선과 머리카락(아주 어두움) · 셔츠(아주 밝음)를 뺀 색.
그 색들과 같은 색(거리 SAME 안)의 픽셀을 목표 색의 명암 단계로 바꾼다. 밝기 비율을 지켜 음영은 그대로 남는다.
"""
from __future__ import annotations

SAME = 14   # 정장 색으로 볼 색 거리
HEAD = 0.27  # 키의 위쪽 이만큼은 머리라 바꾸지 않는다


def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _is_suit(c) -> bool:
    r, g, b = c[:3]
    L = _lum(c)
    if L > 200 or L < 20:          # 셔츠 · 빛 · 가장 어두운 외곽선
        return False
    if L < 38 and b < r + 8:       # 어두운데 푸른 기가 없으면 외곽선 · 검은 머리 (남색 바지는 남는다)
        return False
    if r > b + 22 and r >= g:      # 피부 · 갈색 · 붉은 것
        return False
    return True


def suit_colours(img, frame_w: int, frame_h: int) -> set:
    """시트(행=변형, 열=프레임)의 프레임마다 몸통 띠에서 정장 색을 모은다"""
    px = img.load(); out = set()
    for fy in range(0, img.height, frame_h):
        for fx in range(0, img.width, frame_w):
            ys = [y for y in range(fy, fy + frame_h) for x in range(fx, fx + frame_w) if px[x, y][3] > 0]
            if not ys:
                continue
            top, bot = min(ys), max(ys); h = bot - top + 1
            for y in range(top + int(h * 0.35), top + int(h * 0.95)):
                for x in range(fx, fx + frame_w):
                    c = px[x, y]
                    if c[3] > 0 and _is_suit(c):
                        out.add(c[:3])
    return out


def recolour(img, frame_w: int, frame_h: int, target: tuple):
    """정장 색을 target(RGB)의 명암으로 바꾼 새 그림을 돌려준다"""
    img = img.convert("RGBA").copy()
    suit = suit_colours(img, frame_w, frame_h)
    if not suit:
        return img
    ref = sorted(_lum(c) for c in suit)[len(suit) // 2] or 1
    px = img.load(); cache = {}
    head = set()   # 프레임마다 키의 위 27%(머리 · 머리카락)는 바꾸지 않는다
    for fy in range(0, img.height, frame_h):
        for fx in range(0, img.width, frame_w):
            ys = [y for y in range(fy, fy + frame_h) for x in range(fx, fx + frame_w) if px[x, y][3] > 0]
            if ys:
                top = min(ys); cut = top + int((max(ys) - top + 1) * HEAD)
                head.update((x, y) for y in range(fy, cut) for x in range(fx, fx + frame_w))
    for y in range(img.height):
        for x in range(img.width):
            c = px[x, y]
            if c[3] == 0 or (x, y) in head:
                continue
            k = c[:3]
            if k not in cache:
                hit = _is_suit(k) and any(sum((a - b) ** 2 for a, b in zip(k, s)) <= SAME * SAME for s in suit)
                f = _lum(k) / ref
                cache[k] = tuple(max(0, min(255, round(t * f))) for t in target) if hit else None
            if cache[k] is not None:
                px[x, y] = cache[k] + (c[3],)
    return img
