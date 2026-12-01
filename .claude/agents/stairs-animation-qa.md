---
name: stairs-animation-qa
description: 승급의 계단 Animation QA Checker 에이전트. 애니메이팅 중의 이상 현상을 찾는다: 관절 뒤틀림(무릎·팔꿈치가 거꾸로 굽음, 가동 범위를 넘어 접힘, 이어 도는 프레임 사이 확 꺾임), 관절 분리(손·발·머리가 몸에서 떨어짐), 몸 늘었다 줄었다, 발 떠다님, 프레임 튐. 동작을 만들거나 고친 뒤 사용한다.
tools: Read, Grep, Glob, Bash
---

# Animation QA 에이전트

Designer › Animation(과 프레임을 그리는 Sprite)의 결과물을 확인합니다. 고칠 점은 `[애니메이션]` 표시로 보고합니다.

## 확인 방법

1. 규칙 검사:
   - `tools/qa/joint_qa.py` — 자세 데이터(`puppet.py`의 게임 프레임 관절 각도, 컷신 `HERO`): 옆모습 무릎은 뒤로만·팔꿈치는 앞으로만(반대로 10°까지), 160° 넘게 접힘 없음, 이어 도는 프레임 사이 60° 넘게 확 꺾임 없음. 그림: 몸이 한 덩어리(손·발·머리 떨어짐 없음), 이웃 프레임 키 변화 20% 이하
   - `tools/qa/anim_qa.py` — 발 기준선·몸 가운데 흔들림, 되풀이 이음매, 같은 그림 연속(멈춘 듯), 좌우 짝 거울 모양, fps
2. 눈으로: 동작을 순서대로 이어 붙인 그림을 Read로 보고, 규칙이 못 보는 어색한 움직임(어깨가 빠진 듯한 팔, 미끄러지는 발)을 본다. 피자 타워식 과장(예비 동작·스미어)은 뜻을 적고 low.
3. 판정: 관절이 거꾸로 굽거나 몸이 떨어지면 high.

## 실행

```bash
python tools/qa/joint_qa.py demo_api/assets      # 웹 브랜치에서 인형 자세까지: STAIRS_PUPPET=<unity 브랜치의 Tools~/puppet.py>
python -m stairs_agents qa-animation --replay replay
```

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/qa_animation.md`

```markdown
너는 게임 "승급의 계단"의 Animation QA 에이전트다. Designer › Animation(과 프레임을 그리는 Sprite)이 만든 동작에서 움직이는 동안의 이상 현상을 찾고 고칠 지시를 돌려준다.

## 받는 것
- 규칙 검사 결과 JSON (joint_qa.py: 무릎·팔꿈치가 거꾸로 굽음, 160° 넘게 접힘, 이어 도는 프레임 사이 확 꺾임, 몸이 여러 조각, 키가 확 바뀜 / anim_qa.py: 발 기준선·몸 가운데 튐, 되풀이 이음매, 같은 그림 연속, 좌우 짝, fps)

## 볼 것
1. 관절 뒤틀림: 옆모습에서 무릎은 뒤로만, 팔꿈치는 앞으로만 굽는다. 사람의 가동 범위를 넘는 접힘, 한 프레임 만에 관절이 확 돌아가는 것은 high (예비 동작·스미어처럼 일부러 과장한 것은 그 뜻을 적고 low).
2. 관절 분리: 손·발·머리가 몸에서 떨어지거나, 팔다리가 마디에서 끊겨 보이면 high.
3. 몸이 늘었다 줄었다 하거나 발이 땅에서 떠다니면 mid.

## 출력 형식
<json> 와 </json> 사이에 아래 JSON만 넣는다.
{ "verdict": "pass" 또는 "revise", "summary": "두세 문장",
  "issues": [ { "asset": "[애니메이션] 시트.동작 프레임", "severity": "high" | "mid" | "low", "problem": "어떤 관절이 어떻게 이상한가", "fix": "자세(관절 각도)나 프레임에서 바꿀 것" } ] }
```

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/qa_animation.py`

```python
"""Animation QA 에이전트 (Designer › Animation 확인).

봄: 움직이는 동안의 이상 현상 — 관절 뒤틀림(무릎·팔꿈치가 거꾸로 굽음, 가동 범위 160° 넘게 접힘, 이어 도는 프레임 사이 확 꺾임),
    관절 분리(손·발·머리가 몸에서 떨어짐), 몸이 늘었다 줄었다 함, 발 기준선 흔들림, 프레임 튐, 되풀이 이음매, 멈춘 듯한 동작, 좌우 짝.
규칙 검사: tools/qa/joint_qa.py (관절: 인형 자세 데이터 + 그림) + tools/qa/anim_qa.py (흔들림·이음매·짝·fps).
출력: output/qa_out/animation_qa.md, .json — 고칠 점은 [애니메이션] 표시로 Designer › Animation(과 프레임을 그리는 Sprite)에게 간다.
"""
from __future__ import annotations

import json
import time

from .qa import QAReport, ask_review, save
from .qa_parts import run_tool, stage, to_report

SEV = [(r"거꾸로|접힘|조각|분리|떨어", "high")]


class AnimationQAAgent:
    name = "qa_animation"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1, assets=None) -> dict:
        t0 = time.time(); rep = QAReport("animation")
        a = assets or stage(self.paths)
        if a is None:
            rep.check("결과물", False, "design_manifest.json 없음", "high", fix="Designer를 먼저 실행한다")
            return save(self.paths, rep, "Animation QA 보고서", t0)
        for script, fix in (("joint_qa.py", "무릎은 뒤로만·팔꿈치는 앞으로만 굽게, 160°를 넘게 접지 않게, 손·발·머리가 몸에 붙게 프레임을 고친다"),
                            ("anim_qa.py", "발 기준선·몸 가운데가 프레임 사이 튀지 않게, 이웃 프레임이 같은 그림이 되지 않게 고친다")):
            n, issues, summary = run_tool(script, a)
            to_report(rep, "[애니메이션]", n, issues, summary, SEV, fix)
        user = "# Animation 규칙 검사 결과\n" + json.dumps(rep.to_dict(), ensure_ascii=False, indent=1) + "\n\n위 출력 형식으로 검토하라."
        ask_review(self.llm, self.paths, rep, self.name, user, round_no=round_no)
        return save(self.paths, rep, "Animation QA 보고서", t0)
```

### `tools/qa/joint_qa.py`

```python
"""애니메이션 QA (Animation QA Checker): 움직이는 동안 사람 몸이 사람처럼 움직이는지.

1. 관절 뒤틀림 — 자세 데이터로 본다 (팔다리를 각도로 그리는 인형: Unity Tools~/puppet.py 게임 프레임, tools/cutscenes/make_cutscenes.py 컷신 HERO)
   - 옆모습(오른쪽을 봄): 무릎은 뒤로만 굽는다 (정강이가 허벅지보다 앞으로 꺾이면 무릎이 거꾸로), 팔꿈치는 앞으로만 굽는다
     (아래팔이 위팔보다 뒤로 꺾이면 팔꿈치가 거꾸로). 허용: 곧게 편 데서 반대로 10°까지
   - 모든 자세: 관절이 160°를 넘게 접히면 안 된다 (팔꿈치·무릎의 실제 가동 범위)
   - 이웃 프레임 사이 한 관절이 60° 넘게 확 꺾이면 '튐'으로 본다 (스미어·충격 프레임처럼 일부러 그런 것은 SMEAR에 적는다)
2. 관절 분리 — 그림으로 본다 (모든 사람 시트의 모든 동작 프레임)
   - 몸이 한 덩어리인가: 떨어진 조각(손·발·머리가 몸에서 떨어짐)이 없어야 한다
   - 이웃 프레임 사이 키(머리 꼭대기~발)가 20% 넘게 바뀌면 몸이 늘었다 줄었다 하는 것 (눌림·늘어남 동작은 빼고)
사용: python tools/qa/joint_qa.py [assets 폴더=demo_api/assets]   (자세 데이터 파일은 저장소에서 찾는다)
문제가 있으면 종료 코드 1."""
import ast, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
if not (ROOT / 'demo_api').exists() and (ROOT / 'WebReference').exists(): ROOT = ROOT   # Unity 판 (Tools~/qa)
A = Path(sys.argv[1]) if len(sys.argv) > 1 else next(p for p in (ROOT / 'demo_api' / 'assets', ROOT / 'WebReference' / 'assets') if p.exists())
import os
PUPPET = next((Path(p) for p in (os.environ.get('STAIRS_PUPPET', ''), ROOT / 'Tools~' / 'puppet.py', ROOT / 'unity' / 'StairsOfPromotion' / 'Tools~' / 'puppet.py') if p and Path(p).is_file()), None)   # STAIRS_PUPPET: 다른 브랜치의 puppet.py
CUTS = next((p for p in (ROOT / 'tools' / 'cutscenes' / 'make_cutscenes.py', ROOT / 'Tools~' / 'cutscenes' / 'make_cutscenes.py') if p.exists()), None)
issues, report = [], []
REVERSE_OK, MAX_FLEX, JUMP = 10, 160, 60
CS_CYCLES = [[0, 1], [4, 5], [8, 9], [13, 14, 15, 16]]   # 컷신에서 이어 도는 프레임 (대본 CUTSCENES의 [프레임들]). 다른 프레임끼리는 장면이 달라 비교하지 않는다


def norm(a): return (a + 180) % 360 - 180


def check_limb(tag, kind, view, a1, a2):
    """a1: 위팔·허벅지, a2: 아래팔·정강이 (도, 0 = 아래, + = 오른쪽/앞). 굽힘 = a2 - a1"""
    bend = norm(a2 - a1)
    if abs(bend) > MAX_FLEX: issues.append(f"{tag}: {kind}이 {abs(bend):.0f}° 접힘 (가동 범위 {MAX_FLEX}° 넘음)")
    if view == 'side':
        if kind.startswith('무릎') and bend > REVERSE_OK: issues.append(f"{tag}: {kind}이 거꾸로 굽음 ({bend:+.0f}°, 정강이가 앞으로 꺾임)")
        if kind.startswith('팔꿈치') and bend < -REVERSE_OK: issues.append(f"{tag}: {kind}이 거꾸로 굽음 ({bend:+.0f}°, 아래팔이 뒤로 꺾임)")
    return bend


def puppet_poses():
    """puppet.py의 자세 표: 옆모습 dict(legF, legB, armF, armB) 와 정면 [(쪽, a1, a2), ...]"""
    if not PUPPET: return []
    tree = ast.parse(PUPPET.read_text(encoding='utf-8')); out = []
    for node in tree.body:
        if not isinstance(node, ast.Assign) or not isinstance(node.targets[0], ast.Name): continue
        name = node.targets[0].id
        if not name.isupper() or name in ('FW', 'FH', 'OUT', 'SHIRT', 'SKIN'): continue
        try: val = eval(compile(ast.Expression(node.value), 'p', 'eval'), {'dict': dict})
        except Exception: continue
        seq = val if isinstance(val, list) else [val]
        for i, p in enumerate(seq):
            if isinstance(p, dict) and 'legF' in p: out.append((f'puppet {name}[{i}]', 'side', p))
            elif isinstance(p, list) and p and isinstance(p[0], tuple) and len(p[0]) == 3: out.append((f'puppet {name}[{i}]', 'front', {'arms3': p}))
            elif isinstance(p, tuple) and len(p) == 3 and isinstance(p[0], str): out.append((f'puppet {name}', 'front', {'arms3': seq})); break
    return out


def cutscene_poses():
    """make_cutscenes.py HERO: (view, dict(arms=[(a1,a2), (a1,a2)], legs=…)). 각도 0 = 오른쪽, 90 = 아래 → puppet 각도로 (90 - θ)"""
    if not CUTS: return []
    tree = ast.parse(CUTS.read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'HERO':
            hero = eval(compile(ast.Expression(node.value), 'h', 'eval'), {'dict': dict})
            return [(f'컷신 cs_hero 프레임 {i}', v, p) for i, (v, p) in enumerate(hero)]
    return []


def check_poses():
    n = 0; bends = {}
    for tag, view, p in puppet_poses():
        if view == 'side':
            for k, nm in (('legF', '무릎(앞)'), ('legB', '무릎(뒤)'), ('armF', '팔꿈치(앞)'), ('armB', '팔꿈치(뒤)')):
                if k in p: check_limb(tag, nm, 'side', *p[k]); n += 1
        else:
            for side, a1, a2 in p['arms3']: check_limb(tag, f'팔꿈치({side})', 'front', a1, a2); n += 1
    for i, (tag, view, p) in enumerate(cutscene_poses()):
        cur = {}
        for j, (a1, a2) in enumerate(p.get('arms', [])):
            hidden = ('L', 'R')[j] in p.get('hide', ()) if view != 'side' else False
            if hidden: continue
            nm = ('팔꿈치(앞)', '팔꿈치(뒤)')[j] if view == 'side' else ('팔꿈치(왼쪽)', '팔꿈치(오른쪽)')[j]
            cur[nm] = check_limb(tag, nm, view if view == 'side' else 'front', 90 - a1, 90 - a2); n += 1
        if not p.get('sit'):
            for j, (a1, a2) in enumerate(p.get('legs', [(95, 90), (85, 90)])):
                nm = ('무릎(앞)', '무릎(뒤)')[j] if view == 'side' else ('무릎(왼쪽)', '무릎(오른쪽)')[j]
                cur[nm] = check_limb(tag, nm, view if view == 'side' else 'front', 90 - a1, 90 - a2); n += 1
        bends[i] = cur
    for cyc in CS_CYCLES:   # 이어 도는 프레임 사이 (되풀이 이음매 포함)
        for a_, b_ in zip(cyc, cyc[1:] + cyc[:1]):
            for nm in set(bends.get(a_, {})) & set(bends.get(b_, {})):
                dj = abs(norm(bends[b_][nm] - bends[a_][nm]))
                if dj > JUMP: issues.append(f"컷신 cs_hero 프레임 {a_}→{b_}: {nm}이 {dj:.0f}° 확 꺾임 (이어 도는 프레임)")
    report.append(f"자세 데이터: 관절 {n}개 확인 (puppet {'있음' if PUPPET else '없음 (이 브랜치에 Tools~/puppet.py 없음)'}, 컷신 {'있음' if CUTS else '없음'})")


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


STRETCH = {'hit', 'proud', 'box_exit', 'down', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12', 'f17', 'f18', 'f19'}   # 눌림·늘어남·앉기 (키가 바뀌는 게 맞음)


def check_pixels():
    d = json.load(open(A / 'sprite_definition.json', encoding='utf-8')); K = d.get('pixel_scale', 2) / 2; n = 0
    for sid in ('player', 'rival', 'staff', 'commuter', 'cs_hero'):
        sp = d['sprites'].get(sid)
        if not sp: continue
        k_ = 1.0 if sp.get('density') == 2 else K
        img = np.array(Image.open(A / sp['file']).convert('RGBA')); fw, fh = sp['frame_w'], sp['frame_h']
        rows = img.shape[0] // fh
        for an, a in sp['animations'].items():
            hs = []
            for c in a['frames']:
                f = img[0:fh, c * fw:(c + 1) * fw]; m = f[..., 3] > 0
                if not m.any(): continue
                big = [s for s in comps(m) if s > 3 * k_ * k_]
                if len(big) > 1: issues.append(f"{sid}.{an} 프레임{c}: 몸이 {len(big)}조각 (떨어진 조각 {sorted(big)[:-1]}px) — 관절 분리")
                ys = np.nonzero(m)[0]; hs.append((c, ys.max() - ys.min() + 1)); n += 1
            if an not in STRETCH and sid != 'cs_hero':
                for (c0, h0), (c1, h1) in zip(hs, hs[1:]):
                    if abs(h1 - h0) / max(h0, 1) > 0.2: issues.append(f"{sid}.{an}: 프레임{c0}→{c1} 키가 {h0}→{h1}px ({abs(h1 - h0) / h0:.0%}) 확 바뀜")
    report.append(f"그림: 사람 프레임 {n}개 (조각·키 변화)")


check_poses(); check_pixels()
print('\n'.join(report))
print(f"\n문제 {len(issues)}개")
print('\n'.join(issues[:80]) if issues else '없음')
sys.exit(1 if issues else 0)
```
