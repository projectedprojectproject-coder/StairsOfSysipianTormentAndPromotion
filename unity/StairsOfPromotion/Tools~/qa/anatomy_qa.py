"""사람 스프라이트 해부학 QA: 팔은 두 개, 손도 두 개, 손은 어깨에서 팔 길이 안에.

프레임마다 피부색 덩어리를 찾아 가장 큰 것(얼굴)과 목(얼굴 바로 아래 가운데의 작은 덩어리)을 빼면 손이다.
- 손은 얼굴과 같은 피부색이어야 한다: 밝기를 뺀 색(g/r, b/r)이 얼굴과 0.06 안. 그늘진 손은 같고,
  서류가방·상자의 밝은 갈색(b/r이 낮음)은 손이 아니다
- 서로 붙은 조각(2픽셀 안, 4배 밀도는 4픽셀)과 바로 위아래로 나뉜 조각(손잡이를 쥔 손)은 손 하나로 친다 (명암 때문에 손 하나가 여러 조각으로 나뉜다)
- 손이 셋 이상: 몸통에 박힌 팔(옛 몸통 그림의 옷자락 모서리 손)이 남았다
- 손이 어깨에서 너무 멀다: 팔이 늘어났거나 떨어진 손. 팔 길이는 그 프레임의 키에 비례한다 —
  어깨에서 손(손바닥 가운데)까지 현실의 사람은 키의 약 0.40, 한계는 키 × 0.42 (+ 1픽셀). 어깨는 얼굴 아래에서 몸통이 다 넓어진 줄
- 옷자락 모서리의 아주 작은 손(밀도 2배 기준 2픽셀 이하, 4배는 8픽셀 이하)이 다른 손과 함께 있다: 몸통에 붙은 팔 조각
밀도(pixel_scale)에 맞춰 픽셀 한계를 늘린다. 사용: python anatomy_qa.py <assets 폴더>"""
import sys, json
import numpy as np
from PIL import Image

A = sys.argv[1]
d = json.load(open(f"{A}/sprite_definition.json", encoding='utf-8'))
K = d.get('pixel_scale', 2) / 2
PEOPLE = ('player', 'rival', 'staff')   # commuter: 손을 그리지 않는 작은 실루엣
issues, report = [], []
ARM = 0.42        # 어깨 → 손바닥 가운데 / 키 (현실의 사람 약 0.40)
SKIN_CHROMA = 0.06   # 손과 얼굴의 (g/r, b/r) 차이 한계 (손·그늘진 손 0.03 안, 서류가방의 밝은 갈색 0.075~0.17)


def skin_mask(f):
    r, g, b = (f[..., i].astype(int) for i in range(3))
    return (f[..., 3] > 0) & (r > 120) & (r - b > 45) & (r - g > 18) & (g > 80) & (r - g < 70) & (b > 95)   # 상자(골판지 b 낮음)·CEO 크림색 옷(r-b 작음)은 빼고


def blobs(m):
    h, w = m.shape; seen = np.zeros_like(m); out = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and not seen[y, x]:
                st = [(y, x)]; seen[y, x] = True; pts = []
                while st:
                    cy, cx = st.pop(); pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = cy + dy, cx + dx
                            if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
                ys, xs = zip(*pts); out.append({'n': len(pts), 'x': float(np.mean(xs)), 'y': float(np.mean(ys)), 'y0': min(ys), 'y1': max(ys), 'pts': pts})
    return out


def merge_near(bs, gap, K=1):
    """서로 gap 픽셀 안에 붙은 덩어리를 하나로. 거의 바로 아래(가로 2K 안, 세로 5K 안)에 있는 조각도 하나로 —
    손잡이를 쥔 손은 손잡이 줄에 손바닥과 손가락이 위아래로 나뉜다 (몸통에 박힌 조각은 비스듬히 떨어져 있다)"""
    bs = [dict(b) for b in bs]
    changed = True
    while changed:
        changed = False
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                a, b = np.array(bs[i]['pts']), np.array(bs[j]['pts'])
                stacked = abs(bs[i]['x'] - bs[j]['x']) <= 2 * K and abs(bs[i]['y'] - bs[j]['y']) <= 5 * K
                if stacked or np.abs(a[:, None, :] - b[None, :, :]).max(-1).min() <= gap:
                    pts = bs[i]['pts'] + bs[j]['pts']; ys, xs = zip(*pts)
                    bs[i] = {'n': len(pts), 'x': float(np.mean(xs)), 'y': float(np.mean(ys)), 'y0': min(ys), 'y1': max(ys), 'pts': pts}
                    del bs[j]; changed = True; break
            if changed: break
    return bs


def chroma(c):
    """밝기를 뺀 색 (g/r, b/r) — 그늘진 손과 밝은 얼굴은 같고, 서류가방·상자의 갈색은 b/r이 낮다"""
    r = max(float(c[0]), 1.0)
    return np.array([c[1] / r, c[2] / r])


def find_head(f, bs, K):
    """머리(얼굴): 머리카락(실루엣 맨 위의 어두운 픽셀) 가운데 아래, 위쪽에 있는 피부 조각을 모두 합친 것.
    머리카락 가닥에 얼굴이 여러 조각으로 나뉘어도 하나로, 치켜든 손·얼굴 옆의 손(머리카락 폭 밖)은 빼고.
    머리카락을 못 찾으면 가장 큰 피부 덩어리 (예전 방법)"""
    op = f[..., 3] > 0
    ys = np.nonzero(op.any(1))[0]
    top, H = ys.min(), ys.max() - ys.min() + 1
    lum = f[..., :3].astype(int).mean(-1)
    hair = op & (lum < 70); hair[int(top + 0.15 * H):] = False
    hy, hx = np.nonzero(hair)
    if len(hx) < 4 * K * K:
        return max(bs, key=lambda b: b['n'])
    cx = hx.mean()
    parts = [b for b in bs if b['y0'] <= top + 0.3 * H and abs(b['x'] - cx) <= 0.15 * H and hx.min() <= b['x'] <= hx.max()]   # 머리카락 폭 안
    if not parts:
        return max(bs, key=lambda b: b['n'])
    pts = [p for b in parts for p in b['pts']]; yy, xx = zip(*pts)
    return {'n': len(pts), 'x': float(np.mean(xx)), 'y': float(np.mean(yy)), 'y0': min(yy), 'y1': max(yy), 'pts': pts, 'parts': parts}


def shoulder_row(op, head, K):
    """얼굴 아래에서 몸통이 다 넓어진 줄 (옆모습에서 바로 아래 줄은 목·옷깃이라 좁다)"""
    fh = op.shape[0]; y0 = int(min(fh - 1, head['y1'] + 2 * K))
    widths = [(y, np.ptp(np.nonzero(op[y])[0]) + 1 if op[y].any() else 0) for y in range(y0, min(fh, y0 + int(14 * K)))]
    full = max(w for _, w in widths) if widths else 0
    return next((y for y, w in widths if w >= 0.75 * full), y0)


for sid in PEOPLE:
    sp = d['sprites'].get(sid)
    if not sp: continue
    img = np.array(Image.open(f"{A}/{sp['file']}").convert('RGBA')); fw, fh = sp['frame_w'], sp['frame_h']
    used = sorted({c for a in sp['animations'].values() for c in a['frames']})
    names = {c: '/'.join(a for a, v in sp['animations'].items() if c in v['frames']) for c in used}
    rows = img.shape[0] // fh
    for r in range(rows):
        for c in used:
            f = img[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw]
            bs = [b for b in blobs(skin_mask(f)) if b['n'] >= 2 * K * K]
            if not bs: continue
            head = find_head(f, bs, K)
            face = np.mean([f[y, x, :3] for y, x in head['pts']], axis=0)
            in_head = [id(b) for b in head.get('parts', [head])]
            neck = [b for b in bs if id(b) not in in_head and b['y0'] <= head['y1'] + 6 * K and abs(b['x'] - head['x']) < 6 * K and b['n'] <= 4 * K * K]
            cand = [b for b in bs if id(b) not in in_head and b not in neck
                    and np.abs(chroma(np.mean([f[y, x, :3] for y, x in b['pts']], axis=0)) - chroma(face)).max() <= SKIN_CHROMA]
            hands = merge_near(cand, 2 * K, K)
            # 어깨: 얼굴 아래 몸통이 다 넓어진 줄에서 몸 양 끝
            op = f[..., 3] > 0
            rows_ = np.nonzero(op.any(1))[0]
            height = rows_.max() - rows_.min() + 1
            sy = shoulder_row(op, head, K)
            xs = np.nonzero(op[sy])[0]
            if len(xs) == 0: continue
            shoulders = [(xs.min() + 2 * K, sy), (xs.max() - 2 * K, sy)]
            limit = ARM * height + K
            tag = f"{sid} 행{r} 칸{c} ({names[c]})"
            if len(hands) > 2:
                issues.append(f"{tag}: 손이 {len(hands)}개 " + str([(round(h['x'] / K), round(h['y'] / K), h['n']) for h in hands]) + " (팔이 몸통에 박혀 하나 더 있음)")
            for h in hands:
                reach = min(np.hypot(h['x'] - sx, h['y'] - sy_) for sx, sy_ in shoulders)
                if reach > limit: issues.append(f"{tag}: 손이 어깨에서 {reach / K:.1f}px (팔 길이 한계 {limit / K:.1f} = 키 {height / K:.0f} × {ARM})")
            tiny = [h for h in hands if h['n'] <= 2 * K * K and h['y0'] >= 24 * K]
            if tiny and len(hands) >= 2 and any(h['n'] > 4 * K * K for h in hands):
                issues.append(f"{tag}: 옷자락 모서리에 몸통에 붙은 손 조각 {len(tiny)}개")
    report.append(f"{sid}: {len(used)}프레임 × {rows}행")

print('\n'.join(report))
print(f"\n문제 {len(issues)}개")
print('\n'.join(issues[:60]) if issues else '없음')
sys.exit(1 if issues else 0)
