---
name: stairs-sprite-qa
description: 승급의 계단 Sprite QA Checker 에이전트. 스프라이트가 현실과 맞는지 확인한다: 사람은 민얼굴(불특정 다수 — 눈·코·입·귀 없음)이고 현실의 사람과 같은 몸(머리 하나가 몸통 위, 목, 팔 둘·손 둘은 어깨에서 팔 길이 안, 다리 둘, 비율), 물건은 현실의 물건과 같은 모양 비율·바닥·받침·색. 스프라이트를 만들거나 고친 뒤 사용한다.
tools: Read, Grep, Glob, Bash
---

# Sprite QA 에이전트

Designer › Sprite의 결과물을 확인합니다. 고치지 않고, 고칠 점을 `[스프라이트]` 표시로 보고합니다.

## 확인 방법

1. 규칙 검사:
   - `tools/qa/sprite_real_qa.py` — 민얼굴: 컷신 사람(얼굴 약 20px)은 그림으로 눈·눈썹·입(얼굴 안의 아주 어두운 점)·귀(머리카락에 닿은 그늘진 피부, 뒷모습의 머리카락 높이 살색)를 찾고, 게임 스프라이트(얼굴 약 10px, 눈 1~2px라 그림만으로는 구별 못 함)는 `demo_api/assets/people_faces.json`의 faceless(민얼굴로 그린 방법)에 있어야 한다. 사람: 머리 하나가 몸통 위 가운데, 목으로 이어짐, 다리 기둥 1~2개, 머리 높이/키 비율(게임 1/2.5~1/5, 컷신 1/5.5~1/8). 물건: 모양 비율, 바닥, 바퀴 받침, 색(화분 잎은 위, 종이는 밝게), 한 덩어리
   - `tools/qa/anatomy_qa.py` — 손은 둘 이하, 손은 어깨에서 팔 길이(키 × 0.42) 안, 몸통에 붙은 손 조각 없음. 손은 얼굴과 같은 피부색(밝기를 뺀 g/r·b/r이 0.06 안)만 — 서류가방·상자의 밝은 갈색은 손이 아님, 손잡이에 나뉜 손바닥·손가락은 손 하나
2. 눈으로: 시트를 Read로 보고 규칙이 못 보는 것(손가락 수가 어색함, 물건의 생김새가 현실과 다름)을 본다. 일부러 웅크리거나 과장한 자세는 그 뜻을 적는다.
3. 판정: 사람의 몸 구조가 틀리면 high, 물건 비율·색은 mid.

## 실행

```bash
python tools/qa/sprite_real_qa.py demo_api/assets
python -m stairs_agents qa-sprite --replay replay   # 파이프라인 결과물 (output/qa_out/sprite_qa.md)
```

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/qa_sprite.md`

```markdown
너는 게임 "승급의 계단"의 Sprite QA 에이전트다. Designer › Sprite가 만든 스프라이트 시트가 현실과 맞는지 검토하고, Sprite가 바로 고칠 수 있는 지시를 돌려준다.

## 받는 것
- 규칙 검사 결과 JSON (sprite_real_qa.py: 머리·목·몸통·다리·비율, 물건의 모양 비율·바닥·받침·색 / anatomy_qa.py: 팔 둘·손 둘·팔 길이)

## 볼 것
0. 민얼굴인가: 사람은 모두 불특정 다수를 뜻하므로 얼굴에 단정지을 수 있는 이목구비(눈·눈썹·코·입·귀)가 없어야 한다. 얼굴은 피부색 면(그늘만). 이목구비가 보이면 high.
1. 사람이 현실의 사람과 같은 몸인가: 머리 하나가 몸통 위 가운데에 목으로 이어지고, 팔 둘은 어깨에서, 손 둘은 팔 끝에, 다리 둘은 엉덩이에서 나온다. 몸통에 박힌 팔·손 조각, 떠 있는 머리, 다리 셋은 high.
2. 물건이 현실의 물건과 같은가: 커피 컵은 세로가 길고, 서류가방·스테이플러·편지는 가로가 길고, 냉수기·서류함은 키가 크고, 바닥에 놓이는 것은 밑이 바닥에 닿고, 바퀴 의자는 밑에 바퀴 받침이 넓다. 화분의 잎은 위에 있다.
3. 규칙 검사에서 문제로 나온 것이 실제로 문제인지(예: 일부러 웅크린 자세) 판단해 설명한다.

## 하지 말 것
- 그림체(작은 몸의 게임 스프라이트)를 현실 비율로 바꾸라고 하지 않는다. 몸의 구조(머리·팔·다리 수와 붙은 자리)와 물건의 모양을 본다.
- 기획서에 없는 새 에셋을 요구하지 않는다.

## 출력 형식
<json> 와 </json> 사이에 아래 JSON만 넣는다.
{ "verdict": "pass" 또는 "revise", "summary": "두세 문장",
  "issues": [ { "asset": "[스프라이트] 에셋 ID/동작", "severity": "high" | "mid" | "low", "problem": "무엇이 현실과 다른가", "fix": "Sprite 명세에서 바꿀 것" } ] }
```

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/qa_sprite.py`

```python
"""Sprite QA 에이전트 (Designer › Sprite 확인).

봄: 사람이 현실의 사람과 같은지 — 머리 하나가 몸통 위 가운데, 목으로 이어짐, 팔 둘·손 둘은 어깨에서 팔 길이 안, 다리 둘, 비율.
    물건이 현실의 물건과 같은지 — 모양 비율(컵은 세로가 길고 서류가방은 가로가 김), 바닥에 놓임, 바퀴 의자의 받침, 색(화분 잎은 위).
규칙 검사: tools/qa/sprite_real_qa.py (사람·물건) + tools/qa/anatomy_qa.py (팔·손). 그다음 Claude가 시트 미리보기를 보고 검토한다.
출력: output/qa_out/sprite_qa.md, .json — 고칠 점은 [스프라이트] 표시로 Designer › Sprite에게 간다.
"""
from __future__ import annotations

import json
import time

from .qa import QAReport, ask_review, save
from .qa_parts import run_tool, stage, to_report

SEV = [(r"머리|목·몸통|다리 기둥|손이 \d+개|팔 길이|몸통에 붙은", "high")]


class SpriteQAAgent:
    name = "qa_sprite"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1, assets=None) -> dict:
        t0 = time.time(); rep = QAReport("sprite")
        a = assets or stage(self.paths)
        if a is None:
            rep.check("결과물", False, "design_manifest.json 없음", "high", fix="Designer를 먼저 실행한다")
            return save(self.paths, rep, "Sprite QA 보고서", t0)
        for script, fix in (("sprite_real_qa.py", "사람은 머리 하나·목·팔 둘(손은 어깨에서)·다리 둘로, 물건은 현실의 모양 비율·바닥·받침·색으로 다시 그린다"),
                            ("anatomy_qa.py", "몸통에 박힌 팔·손 조각을 지우고 손이 어깨에서 팔 길이 안에 오게 한다")):
            n, issues, summary = run_tool(script, a)
            to_report(rep, "[스프라이트]", n, issues, summary, SEV, fix)
        user = "# Sprite 규칙 검사 결과\n" + json.dumps(rep.to_dict(), ensure_ascii=False, indent=1) + "\n\n위 출력 형식으로 검토하라."
        ask_review(self.llm, self.paths, rep, self.name, user, round_no=round_no)
        return save(self.paths, rep, "Sprite QA 보고서", t0)
```

### `tools/qa/sprite_real_qa.py`

```python
"""스프라이트 QA (Sprite QA Checker): 사람은 현실의 사람처럼, 물건은 현실의 물건처럼 생겼는지.

사람 (player, rival, staff, commuter, cs_hero) — 모든 동작 프레임
- 머리 하나: 피부·머리카락 덩어리가 실루엣 맨 위에 있고, 몸통 위 가운데에 얹혀 있다 (몸통 가로 범위 안)
- 목: 머리와 몸통이 붙어 있다 (머리 아래 4px 안에 옷·피부가 이어짐)
- 팔·손: 손은 둘 이하, 손은 어깨에서 팔 길이 안 (anatomy_qa.py와 같은 기준)
- 다리: 실루엣 아래 1/4에서 다리 기둥이 1~2개 (셋 이상이면 다리가 하나 더), 발은 실루엣 맨 아래
- 비율: 머리 높이 / 키 — 게임 스프라이트(작은 몸)는 1/2.5~1/5, 컷신 사람은 1/5.5~1/8 (현실 사람은 약 1/7.5)
물건 — 동작의 첫 프레임
- 모양 비율(가로/세로)이 현실 물건과 맞는가: 커피 컵은 세로가 길고, 서류가방·스테이플러·편지·종이비행기는 가로가 길고, 냉수기·서류함은 키가 크다
- 바닥에 놓이는 것(냉수기·상자·화분·서류함·의자)은 밑이 프레임 바닥에 닿고, 바퀴 의자는 밑에 바퀴 받침이 넓게 퍼져 있다
- 색: 화분은 위가 초록(잎)이고 아래가 화분, 종이·편지는 밝은 색, 커피 컵은 흰·갈색
- 한 덩어리 (조각난 물건이 아니다)
사용: python tools/qa/sprite_real_qa.py [assets 폴더=demo_api/assets]   문제가 있으면 종료 코드 1."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
A = Path(sys.argv[1]) if len(sys.argv) > 1 else next(p for p in (ROOT / 'demo_api' / 'assets', ROOT / 'WebReference' / 'assets') if p.exists())
d = json.load(open(A / 'sprite_definition.json', encoding='utf-8'))
issues, report = [], []


def skin(f):
    r, g, b = (f[..., i].astype(int) for i in range(3))
    return (f[..., 3] > 0) & (r > 120) & (r - b > 45) & (r - g > 18) & (g > 80) & (r - g < 70) & (b > 95)


def dark_hair(f, warm=False):
    """머리카락: 아주 어두운 색. 컷신은 양복도 거의 검정이라 따뜻한 갈색 쪽(r ≥ b+5)만 머리카락으로 본다"""
    r, g, b = (f[..., i].astype(int) for i in range(3))
    m = (f[..., 3] > 0) & (r + g + b < 3 * 70)
    return m & (r >= b + 5) if warm else m


def runs(row):   # 한 줄에서 이어진 불투명 구간들
    out, start = [], None
    for x, v in enumerate(list(row) + [False]):
        if v and start is None: start = x
        elif not v and start is not None: out.append((start, x)); start = None
    return out


def comps(m):
    h, w = m.shape; seen = np.zeros_like(m); out = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and not seen[y, x]:
                st = [(y, x)]; seen[y, x] = True; n = 0
                while st:
                    cy, cx = st.pop(); n += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = cy + dy, cx + dx
                            if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
                out.append(n)
    return out


def face_marks(f, head, K, warm=False):
    """컷신처럼 얼굴이 큰(약 20px) 사람의 이목구비 — 돌려줌: (눈·눈썹·입 픽셀, 귀 픽셀)
    - 얼굴 = 머리 상자 안의 피부(그늘진 피부 포함, 테두리 빛 제외) 중 가장 큰 덩어리
    - 눈·눈썹·입 = 얼굴 피부 줄 안에서 얼굴보다 아주 어두운(35% 아래) 점으로 좌우 2px 안 양쪽이 피부인 것
    - 귀 = 둘레의 35% 넘게 머리카락에 닿은 그늘진 피부 조각(옆모습), 또는 뒷모습에서 머리카락 높이(목 위)의 살색
    게임 스프라이트(얼굴 약 10px)는 눈이 1~2px라 머리카락 가닥과 구별되지 않아 이 검사를 쓰지 않는다 (people_faces.json으로 확인)"""
    strict = skin(f) & (f[..., 0] < 248)
    sk = (strict | skin_shade(f)) & (f[..., 0] < 248)
    hy0, hx0 = np.nonzero(head)
    if not len(hy0):
        return 0, 0
    box = np.zeros_like(head); box[hy0.min():hy0.max() + 1, hx0.min():hx0.max() + 1] = True
    hair = dark_hair(f, warm) & box
    face = largest(sk & box)
    inner = 0
    if face.sum() >= 6 * K * K:
        flum = float(f[face][:, :3].astype(float).mean()); lum = f[..., :3].astype(float).mean(-1)
        mark = (f[..., 3] > 0) & ~sk & (lum < 0.35 * flum)
        ys = np.nonzero(face.any(1))[0]
        for y in ys:
            xs = np.nonzero(face[y])[0]
            for x in np.nonzero(mark[y, xs.min():xs.max() + 1])[0] + xs.min():
                if sk[y, max(0, x - 2):x].any() and sk[y, x + 1:x + 3].any(): inner += 1
    ear = 0
    shade = sk & ~strict & box
    lab = np.zeros(shade.shape, int); n = 0
    for (yy, xx) in zip(*np.nonzero(shade)):
        if lab[yy, xx]: continue
        n += 1; st = [(yy, xx)]; lab[yy, xx] = n; pts = []
        while st:
            cy, cx = st.pop(); pts.append((cy, cx))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                y2, x2 = cy + dy, cx + dx
                if 0 <= y2 < shade.shape[0] and 0 <= x2 < shade.shape[1] and shade[y2, x2] and not lab[y2, x2]: lab[y2, x2] = n; st.append((y2, x2))
        if len(pts) < 2 * K * K: continue
        ring = {(cy + dy, cx + dx) for cy, cx in pts for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= cy + dy < shade.shape[0] and 0 <= cx + dx < shade.shape[1] and lab[cy + dy, cx + dx] != n}
        if ring and sum(hair[p] for p in ring) >= 0.35 * len(ring): ear += len(pts)
    hy_, hx_ = np.nonzero(hair)
    if len(hx_) and face.sum() < 6 * K * K:   # 뒷모습(얼굴이 안 보임): 머리카락 높이의 살색은 귀 (목이 보이는 맨 아래 3K줄은 빼고)
        side = sk.copy(); side[:hy_.min()] = False; side[int(hy_.max() - 3 * K):] = False
        side[:, :max(0, hx_.min() - int(3 * K))] = False; side[:, hx_.max() + int(3 * K) + 1:] = False
        ear += int(side.sum())
    return inner, ear


def skin_shade(f):
    """그늘진 피부까지 (얼굴 판정용): 밝기를 뺀 색 비율로 — g/r 0.5~0.85, b/r 0.3~0.75, r > 100.
    빨간 넥타이·빨간 양복(g/r 0.33), 크림 양복(g/r 0.94), 머리카락(어두움)은 빠진다"""
    r, g, b = (f[..., i].astype(float) for i in range(3))
    rr = np.maximum(r, 1)
    return (f[..., 3] > 0) & (r > 100) & (g / rr >= 0.5) & (g / rr <= 0.85) & (b / rr >= 0.3) & (b / rr <= 0.75)


def dilate1(m):
    p = np.pad(m, 1); out = np.zeros_like(p)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): out |= np.roll(np.roll(p, dy, 0), dx, 1)
    return out[1:-1, 1:-1]


def close1(m):
    """3x3 닫기 (넓혔다 좁히기): 1px 틈을 메운다"""
    p = np.pad(m, 1)
    dil = np.zeros_like(p)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): dil |= np.roll(np.roll(p, dy, 0), dx, 1)
    ero = np.ones_like(dil)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): ero &= np.roll(np.roll(dil, dy, 0), dx, 1)
    return ero[1:-1, 1:-1]


def largest(m):
    h, w = m.shape; seen = np.zeros_like(m); best = []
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
                if len(pts) > len(best): best = pts
    out = np.zeros_like(m)
    for y, x in best: out[y, x] = True
    return out


PEOPLE = {'player': 'game', 'rival': 'game', 'staff': 'game', 'commuter': 'game', 'cs_hero': 'cutscene'}
SITTING = {('staff', 8), ('staff', 9), ('cs_hero', 0), ('cs_hero', 1), ('cs_hero', 2), ('cs_hero', 10), ('cs_hero', 11), ('cs_hero', 12)}   # 앉아서 아래가 책상에 가림
BOX = {('player', 6), ('player', 7)}   # 상자를 든 모습 (팔이 상자에 가림)
def neutral(sid, c, sp):
    """비율은 똑바로 서거나 걷는 프레임에서만 잰다 (팔을 치켜들거나 웅크리면 머리 덩어리·키를 그림만으로 잴 수 없다)"""
    if sid == 'cs_hero': return c in (3, 13, 14, 15, 16, 17)
    return any(c in a['frames'] for an, a in sp['animations'].items() if an in ('idle', 'walk', 'climb', 'climb_r', 'climb_l', 'step'))


RATIO = {'game': (1 / 5.0, 1 / 2.5), 'cutscene': (1 / 8.5, 1 / 5.5)}


def check_faceless_sources():
    """게임 스프라이트의 사람은 민얼굴로 그린 시트여야 한다: people_faces.json의 faceless 목록 (어떻게 민얼굴인지 적힌 것)에 있어야.
    얼굴이 10px 남짓이라 눈이 1~2px — 그림만으로는 머리카락 가닥과 구별되지 않아, 그린 방법(민얼굴 캐릭터·민얼굴 그림 코드)으로 확인한다.
    목록에 없으면 문제. 실제 그림은 Sprite QA의 Claude 이미지 검토와 n8n 디자인 루프의 사람 검토가 본다"""
    pf = A / 'people_faces.json'
    decl = json.loads(pf.read_text(encoding='utf-8')).get('faceless', {}) if pf.exists() else {}
    for sid, kind in PEOPLE.items():
        if kind != 'game' or sid not in d['sprites']: continue
        if sid not in decl:
            issues.append(f"{sid}: 민얼굴로 그린 시트가 아님 (people_faces.json의 faceless에 없음) — 사람은 불특정 다수라 이목구비를 그리지 않는다")


def check_people():
    check_faceless_sources()
    n = 0
    for sid, kind in PEOPLE.items():
        sp = d['sprites'].get(sid)
        if not sp: continue
        img = np.array(Image.open(A / sp['file']).convert('RGBA')); fw, fh = sp['frame_w'], sp['frame_h']
        K = (1.0 if sp.get('density') == 2 else d.get('pixel_scale', 2) / 2) * (2 if kind == 'cutscene' else 1)
        used = sorted({c for a in sp['animations'].values() for c in a['frames']})
        rows = 1 if kind == 'cutscene' else img.shape[0] // fh
        for r in range(rows):
            for c in used:
                f = img[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw]; m = f[..., 3] > 0
                if not m.any(): continue
                tag = f"{sid} 행{r} 칸{c}"; n += 1
                ys, xs = np.nonzero(m); top, bot = ys.min(), ys.max(); H = bot - top + 1
                frac = 0.6 if (sid, c) in SITTING else 0.32   # 앉아 허리 위만 보이면 실루엣 키가 반이라 머리가 위쪽 60%에
                head = (skin(f) | dark_hair(f, kind == 'cutscene')) & (np.arange(fh)[:, None] < top + H * frac)
                head = largest(close1(head)) & head   # 손을 치켜들면 손도 위쪽에 있다: 가장 큰 덩어리가 머리. 머리카락의 밝은 가닥(윤기)이 가른 틈은 1px 메워 잇는다
                hy, hx = np.nonzero(head)
                if len(hy) < 50 * K * K: issues.append(f"{tag}: 머리를 찾지 못함 (실루엣 위쪽에 얼굴·머리카락 덩어리가 없음, {len(hy)}px)"); continue
                head_bot = hy.max(); hcx = hx.mean()
                if kind == 'cutscene':   # 민얼굴 (사람은 불특정 다수): 얼굴이 큰 컷신은 그림으로 확인
                    inner, ear = face_marks(f, head, K, True)
                    if inner > K: issues.append(f"{tag}: 얼굴에 이목구비(눈·눈썹·입)로 보이는 무늬 {inner}px — 사람은 불특정 다수라 민얼굴로")
                    if ear > K * K: issues.append(f"{tag}: 귀가 {ear}px — 사람은 불특정 다수라 귀도 그리지 않는다")
                # 몸통: 머리 아래 실루엣 가운데 덩어리
                ty = min(bot, int(head_bot + 4 * K)); tr = runs(m[ty])
                if not tr: issues.append(f"{tag}: 머리 아래에 목·몸통이 없음 (머리가 떠 있음)"); continue
                body = max(tr, key=lambda t: t[1] - t[0])
                if not (body[0] - 2 * K <= hcx <= body[1] + 2 * K): issues.append(f"{tag}: 머리가 몸통 위에 있지 않음 (머리 가운데 {hcx / K:.0f}, 몸통 {body[0] / K:.0f}~{body[1] / K:.0f})")
                if (sid, c) not in SITTING:
                    ly = int(top + H * 0.86); legs = [t for t in runs(m[ly]) if t[1] - t[0] >= 2 * K]
                    if len(legs) > 2: issues.append(f"{tag}: 다리 기둥이 {len(legs)}개 (사람은 둘)")
                    if not legs: issues.append(f"{tag}: 다리가 없음")
                hh = head_bot - hy.min() + 1; ratio = hh / (bot - hy.min() + 1); lo, hi = RATIO[kind]   # 키 = 정수리~발 (치켜든 손은 빼고)
                if neutral(sid, c, sp) and not (lo - 0.02 <= ratio <= hi + 0.02):
                    issues.append(f"{tag}: 머리 높이/키 1/{1 / ratio:.1f} ({'게임' if kind == 'game' else '컷신'} 사람은 1/{1 / hi:.1f}~1/{1 / lo:.1f})")
    report.append(f"사람 프레임 {n}개: 머리·목·몸통·다리·비율")


# 물건: (시트, 동작 또는 칸, 행) → 규칙
OBJ = [
    ('projectiles', 'coffee', dict(ratio=(0.5, 1.0), colors=['white'], name='커피 컵 (세로가 김)')),
    ('projectiles', 'suitcase', dict(ratio=(1.05, 2.4), name='서류가방 (가로가 김, 손잡이 포함 약 45x38cm)')),
    ('projectiles', 'phone', dict(ratio=(1.0, 2.4), name='전화기 (가로가 김)')),
    ('projectiles', 'monitor', dict(ratio=(0.9, 1.8), name='모니터 (가로가 같거나 김)')),
    ('projectiles', 'document', dict(colors=['light'], name='서류 (밝은 종이)')),
    ('props', 'cooler', dict(ratio=(0.25, 0.75), ground=True, name='냉수기 (키가 큼)')),
    ('props', 'cabinet', dict(ratio=(0.3, 0.9), ground=True, name='서류함 (키가 큼)')),
    ('props', 'plant', dict(ground=True, colors=['green_top'], name='화분 (위는 잎, 아래는 화분)')),
    ('props', 'boxes', dict(ratio=(0.6, 1.6), ground=True, name='상자')),
    ('obstacles', ('roll', 0), dict(ratio=(0.55, 1.3), base=True, ground=True, name='바퀴 의자 (밑에 바퀴 받침)')),
    ('obstacles', ('fly', 1), dict(ratio=(1.2, 3.0), colors=['light'], name='편지 (가로가 긴 밝은 봉투)')),
    ('obstacles', ('snap', 2), dict(ratio=(1.4, 4.0), name='스테이플러 (가로가 김)')),
    ('obstacles', ('flap', 3), dict(ratio=(1.0, 3.5), colors=['light'], name='종이비행기 (밝은 종이)')),
    ('cs_button', 'f0', dict(ratio=(0.9, 3.0), name='폭파 버튼 (손바닥만 한 상자)')),
    ('cs_paper', 'f0', dict(ratio=(1.3, 2.4), colors=['light'], name='통보 종이 (누운 종이)')),
]


def check_objects():
    n = 0
    for sid, an, rule in OBJ:
        sp = d['sprites'].get(sid)
        if not sp: continue
        row = 0
        if isinstance(an, tuple): an, row = an
        a = sp['animations'].get(an)
        if not a: issues.append(f"{sid}.{an}: 동작이 없음"); continue
        img = np.array(Image.open(A / sp['file']).convert('RGBA')); fw, fh = sp['frame_w'], sp['frame_h']
        c = a['frames'][0]; f = img[row * fh:(row + 1) * fh, c * fw:(c + 1) * fw]; m = f[..., 3] > 0
        tag = f"{sid}.{an} ({rule['name']})"; n += 1
        if not m.any(): issues.append(f"{tag}: 비어 있음"); continue
        ys, xs = np.nonzero(m); w_, h_ = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
        if 'ratio' in rule:
            lo, hi = rule['ratio']; rt = w_ / h_
            if not (lo <= rt <= hi): issues.append(f"{tag}: 가로/세로 {rt:.2f} (현실 물건은 {lo}~{hi})")
        if rule.get('ground') and fh - 1 - ys.max() > 2 * d.get('pixel_scale', 2): issues.append(f"{tag}: 바닥에 닿지 않음 (밑에서 {fh - 1 - ys.max()}px 떠 있음)")
        if rule.get('base'):
            band = m[ys.max() - max(2, h_ // 8):ys.max() + 1]; bx = np.nonzero(band.any(0))[0]
            if len(bx) == 0 or (bx.max() - bx.min() + 1) < 0.55 * w_: issues.append(f"{tag}: 밑의 바퀴 받침이 좁음 ({(bx.max() - bx.min() + 1) if len(bx) else 0}px / 폭 {w_}px)")
        big = [s for s in comps(m) if s > 6]
        if len(big) > 2 and sid not in ('obstacles',): issues.append(f"{tag}: {len(big)}조각으로 나뉨")
        rgb = f[..., :3].astype(int)
        for col in rule.get('colors', []):
            if col == 'light':
                lum = rgb[m].mean(-1)
                if (lum > 170).mean() < 0.35: issues.append(f"{tag}: 밝은 종이 색이 적음 ({(lum > 170).mean():.0%})")
            elif col == 'white':
                if ((rgb[m] > 190).all(-1)).mean() < 0.15: issues.append(f"{tag}: 흰 컵 색이 적음")
            elif col == 'green_top':
                green = m & (rgb[..., 1] > rgb[..., 0] + 10) & (rgb[..., 1] > rgb[..., 2] + 10)
                gy = np.nonzero(green)[0]
                if len(gy) == 0 or gy.mean() > ys.min() + h_ * 0.6: issues.append(f"{tag}: 잎(초록)이 위에 있지 않음")
    report.append(f"물건 {n}개: 모양 비율 · 바닥 · 받침 · 색 · 덩어리")


check_people(); check_objects()
print('\n'.join(report))
print(f"\n문제 {len(issues)}개")
print('\n'.join(issues[:80]) if issues else '없음')
sys.exit(1 if issues else 0)
```
