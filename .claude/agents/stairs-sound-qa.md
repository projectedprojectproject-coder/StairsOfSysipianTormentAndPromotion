---
name: stairs-sound-qa
description: 승급의 계단 Sounds QA Checker 에이전트. 음악·효과음이 잘 들리고 유저가 무슨 소리인지 확실히 알 수 있는지 확인한다: 찢어짐 없음, 들리는 크기, 작은 스피커에서도 들림(300Hz 위), 음악에 묻히지 않음, 루프 이음매, 패링 타이밍 소리의 박 위치, 공격마다 소리 구별. 소리를 만들거나 고친 뒤 사용한다.
tools: Read, Grep, Glob, Bash
---

# Sounds QA 에이전트

Designer › Sounds의 결과물을 확인합니다. 고칠 점은 `[사운드]` 표시로 보고합니다.

## 확인 방법

1. 규칙 검사 `tools/qa/sound_qa.py` (ffmpeg로 풀어서 잰다):
   - 찢어짐: 0dBFS에 붙은 샘플 0.1% 이하
   - 크기: 효과음 -26~-4dBFS, 루프 -34~-8dBFS
   - 작은 스피커: 효과음 에너지의 40% 이상이 300Hz 위
   - 음악 대비: 게임 볼륨(`sfxVolume`·`bgmVolume`)에서 효과음의 가장 센 50ms가 가장 큰 음악보다 3dB 이상 큼 (컷신 소리는 음악이 없어 뺌)
   - 길이·루프 이음매(틱 소리)
   - 패링 타이밍 소리(`CONFIG.cues`): 박이 '앞당김 - 0.1초'(막을 순간)에 ±0.06초, 타이밍 소리끼리 유사도 0.985 이하(구별됨)
2. 판단: 숫자로 못 보는 것(소리가 그 물건을 떠올리게 하는가, 귀가 아픈가)은 소리 설계(`_spec_sound.json`, `make_sounds.py`)를 읽고 판단한다.
3. 판정: 안 들리거나 헷갈리면 high.

## 실행

```bash
python tools/qa/sound_qa.py demo_api/assets demo_api/game.js
python -m stairs_agents qa-sound --replay replay
```

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/qa_sound.md`

```markdown
너는 게임 "승급의 계단"의 Sounds QA 에이전트다. Designer › Sounds가 만든 음악·효과음이 잘 들리고 유저가 무슨 소리인지 확실히 알 수 있는지 검토하고 고칠 지시를 돌려준다.

## 받는 것
- 규칙 검사 결과 JSON (sound_qa.py: 꼭대기·크기 dBFS, 300Hz 위 에너지, 길이, 루프 이음매, 게임 볼륨에서 음악 대비, 타이밍 소리의 박 위치, 타이밍 소리끼리 유사도)

## 볼 것
1. 들리는가: 찢어짐(클리핑) 없이, 노트북·휴대폰 스피커에서도(300Hz 위 소리), 음악이 나오는 동안에도 들리는가. 안 들리면 high.
2. 알 수 있는가: 공격마다 소리가 달라 소리만 듣고도 어느 공격인지 알 수 있는가, 타이밍 소리의 박(가장 센 소리)이 막을 순간에 오는가. 헷갈리면 high.
3. 너무 크거나 귀가 아픈 소리, 너무 자주 나는 소리가 지나치게 큰 것은 mid.

## 출력 형식
<json> 와 </json> 사이에 아래 JSON만 넣는다.
{ "verdict": "pass" 또는 "revise", "summary": "두세 문장",
  "issues": [ { "asset": "[사운드] 사운드 ID", "severity": "high" | "mid" | "low", "problem": "왜 잘 안 들리거나 헷갈리는가", "fix": "Sounds 명세에서 바꿀 것 (음높이, 길이, 박, 크기)" } ] }
```

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/qa_sound.py`

```python
"""Sounds QA 에이전트 (Designer › Sounds 확인).

봄: 소리가 잘 들리고 유저가 확실히 알 수 있는지 — 찢어짐(클리핑) 없음, 들리는 크기, 작은 스피커에서도 들림(300Hz 위 에너지),
    길이·루프 이음매, 게임 볼륨에서 음악에 묻히지 않음, 패링 타이밍 소리의 박이 막을 순간에 옴, 공격마다 소리가 서로 구별됨.
규칙 검사: tools/qa/sound_qa.py (game.js가 있으면 CONFIG의 볼륨·타이밍 소리를 읽는다).
출력: output/qa_out/sound_qa.md, .json — 고칠 점은 [사운드] 표시로 Designer › Sounds에게 간다.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .qa import QAReport, ask_review, save
from .qa_parts import run_tool, stage, to_report

SEV = [(r"찢어짐|안 들림|묻힘|구별하지 못함|박이", "high")]


class SoundQAAgent:
    name = "qa_sound"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1, assets=None) -> dict:
        t0 = time.time(); rep = QAReport("sound")
        a = assets or stage(self.paths)
        if a is None:
            rep.check("결과물", False, "design_manifest.json 없음", "high", fix="Designer를 먼저 실행한다")
            return save(self.paths, rep, "Sounds QA 보고서", t0)
        game = Path(a).parent / f"{Path(a).name}_game.js"
        if not game.exists(): game = Path(a).parent / "game.js"
        n, issues, summary = run_tool("sound_qa.py", a, *([str(game)] if game.exists() else []))
        to_report(rep, "[사운드]", n, issues, summary, SEV,
                  "효과음은 300Hz 위 소리를 넣고 음악보다 크게, 꼭대기는 0dBFS 아래로, 타이밍 소리는 박이 가장 세게, 공격마다 다른 음색·리듬으로 만든다")
        user = "# Sounds 규칙 검사 결과\n" + json.dumps(rep.to_dict(), ensure_ascii=False, indent=1) + "\n\n위 출력 형식으로 검토하라."
        ask_review(self.llm, self.paths, rep, self.name, user, round_no=round_no)
        return save(self.paths, rep, "Sounds QA 보고서", t0)
```

### `tools/qa/sound_qa.py`

```python
"""사운드 QA (Sounds QA Checker): 소리가 잘 들리고, 유저가 무슨 소리인지 확실히 알 수 있는지.

소리마다 (sprite_definition.json의 sounds, ogg를 ffmpeg로 풀어서)
- 찢어짐 없음: 꼭대기가 0 dBFS에 붙은 샘플(클리핑)이 0.1% 넘지 않는다
- 들리는 크기: 효과음은 소리 나는 부분의 RMS가 -26 dBFS 이상(작으면 안 들림)·-4 dBFS 이하(너무 큼), 음악·환경음 루프는 -34~-8 dBFS
- 작은 스피커에서도: 효과음 에너지의 40% 이상이 300Hz 위에 있다 (노트북·휴대폰 스피커는 300Hz 아래를 거의 못 낸다)
- 길이: 효과음 0.04~3.5초, 루프 2초 이상, 루프 이음매에서 '틱' 소리가 나지 않는다 (끝과 처음 샘플 차이)
- 음악에 묻히지 않음: 게임 볼륨(CONFIG.sfxVolume, bgmVolume)으로 들을 때 효과음의 가장 센 순간(50ms)이 가장 큰 음악보다 3dB 이상 크다
  (컷신 소리 sfx_cs_*는 컷신에 음악이 없으므로 빼고 본다)
패링 타이밍 소리 (CONFIG.cues)
- 박이 제자리: 가장 센 소리(박)가 '앞당김 - 0.1초'(막을 순간 = 판정 창 한가운데)에 온다 (±0.06초)
- 서로 구별: 타이밍 소리끼리 대역별 에너지·길이가 거의 같으면(유사도 0.985 넘음) 유저가 무슨 공격인지 구별하지 못한다
사용: python tools/qa/sound_qa.py [assets 폴더=demo_api/assets] [game.js]   문제가 있으면 종료 코드 1."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
A = Path(sys.argv[1]) if len(sys.argv) > 1 else next(p for p in (ROOT / 'demo_api' / 'assets', ROOT / 'WebReference' / 'assets') if p.exists())
GAME = Path(sys.argv[2]) if len(sys.argv) > 2 else A.parent / 'game.js'
d = json.load(open(A / 'sprite_definition.json', encoding='utf-8'))
src = GAME.read_text(encoding='utf-8') if GAME.exists() else ''
SR = 22050
issues, report = [], []


def cfg(key, default):
    m = re.search(rf'\b{key}:\s*([\d.]+)', src); return float(m.group(1)) if m else default


SFX_VOL, BGM_VOL = cfg('sfxVolume', 0.8), cfg('bgmVolume', 0.45)
CUES = {cid: float(lead) for cid, lead in re.findall(r"\[\s*'(sfx_[\w]+)',\s*([\d.]+)\s*\]", re.search(r'cues:\s*\{(.*?)\}\s*,', src, re.S).group(1))} if 'cues:' in src else {}
CUE_BEAT_OFFSET = 0.1   # 박 = 앞당김 - 0.1초 (판정 창 0.2초의 한가운데)


def load(sid, s):
    f = s.get('files', {}); name = f.get('ogg') or f.get('mp3') or s.get('file')
    p = A / name if name else None
    if not p or not p.exists(): return None, name
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(float), name


def db(x): return 20 * np.log10(max(x, 1e-9))


def env(x, hop=0.005):
    n = int(SR * hop); k = max(1, -(-len(x) // n)); y = np.pad(x, (0, k * n - len(x)))   # 끝 조각도 넣는다 (50ms보다 짧은 소리)
    return np.sqrt((y.reshape(k, n) ** 2).mean(1))


def bands(x):
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR)
    edges = [0, 150, 300, 600, 1200, 2400, 4800, 8000, 11025]
    e = np.array([spec[(fr >= a) & (fr < b)].sum() for a, b in zip(edges, edges[1:])]); return e / max(e.sum(), 1e-12), spec, fr


feats, bgm_db = {}, None
data = {}
for sid, s in d.get('sounds', {}).items():
    x, name = load(sid, s)
    if x is None: issues.append(f"{sid}: 소리 파일이 없음 ({name})"); continue
    if len(x) == 0: issues.append(f"{sid}: 풀리지 않음 ({name})"); continue
    data[sid] = (x, s.get('loop', False))
    if s.get('loop') and sid.startswith('bgm'):
        e = env(x); act = e[e > 10 ** (-50 / 20)]
        if len(act): bgm_db = max(bgm_db or -99, db(np.sqrt((act ** 2).mean())))

for sid, (x, loop) in data.items():
    dur = len(x) / SR; peak = np.abs(x).max(); clip = (np.abs(x) >= 0.999).mean()
    e = env(x); act = e[e > 10 ** (-50 / 20)]; rms = db(np.sqrt((act ** 2).mean())) if len(act) else -99
    e50 = env(x, 0.05); loud = db(e50.max()) if len(e50) else -99   # 가장 센 50ms
    bp, spec, fr = bands(x); hi = bp[2:].sum()   # 300Hz 위
    tag = f"{sid} ({dur:.2f}초, 꼭대기 {db(peak):.1f}dBFS, 크기 {rms:.1f}dBFS, 300Hz 위 {hi:.0%})"
    if clip > 0.001: issues.append(f"{tag}: 찢어짐 — 샘플 {clip:.1%}가 꼭대기(0dBFS)에 붙음")
    if loop:
        if dur < 2: issues.append(f"{tag}: 루프가 2초보다 짧음")
        if not (-34 <= rms <= -8): issues.append(f"{tag}: 루프 크기가 -34~-8dBFS 밖")
        if abs(x[-1] - x[0]) > 0.25: issues.append(f"{tag}: 루프 이음매에서 틱 소리 (끝과 처음 차이 {abs(x[-1] - x[0]):.2f})")
    else:
        if not (0.04 <= dur <= 3.5): issues.append(f"{tag}: 효과음 길이가 0.04~3.5초 밖")
        if rms < -26: issues.append(f"{tag}: 너무 작아 잘 안 들림 (-26dBFS 아래)")
        if rms > -4: issues.append(f"{tag}: 너무 큼 (-4dBFS 위)")
        if hi < 0.4: issues.append(f"{tag}: 낮은 소리뿐이라 작은 스피커에서 안 들림 (300Hz 위 에너지 {hi:.0%})")
        if bgm_db is not None and not sid.startswith('sfx_cs_') and loud + db(SFX_VOL) < bgm_db + db(BGM_VOL) + 3:
            issues.append(f"{tag}: 게임 볼륨에서 음악({bgm_db:.1f}dBFS x {BGM_VOL})에 묻힘 (가장 센 순간 {loud + db(SFX_VOL):.1f} < 음악 {bgm_db + db(BGM_VOL):.1f} + 3dB)")
    if sid in CUES:
        lead = CUES[sid]; beat = lead - CUE_BEAT_OFFSET
        on = np.diff(e, prepend=0); t_peak = (np.argmax(e) + 0.5) * 0.005; t_on = (np.argmax(on) + 0.5) * 0.005
        t = min((t_peak, t_on), key=lambda v: abs(v - beat))
        if abs(t - beat) > 0.06: issues.append(f"{sid}: 박이 {t:.2f}초에 옴 — 막을 순간은 {beat:.2f}초 (앞당김 {lead}초 - 0.1)")
        feats[sid] = np.concatenate([np.sqrt(bp), [min(dur, 2) / 2]])
report.append(f"소리 {len(data)}개 확인 (음악 기준 {bgm_db:.1f}dBFS, 볼륨 효과음 {SFX_VOL} · 음악 {BGM_VOL})" if bgm_db is not None else f"소리 {len(data)}개 확인")

ids = sorted(feats)
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        fa, fb = feats[a], feats[b]; sim = float(fa @ fb / (np.linalg.norm(fa) * np.linalg.norm(fb)))
        if sim > 0.985: issues.append(f"{a} ↔ {b}: 타이밍 소리가 너무 비슷함 (유사도 {sim:.3f}) — 유저가 어느 공격인지 소리로 구별하지 못함")
report.append(f"패링 타이밍 소리 {len(ids)}개: 박 위치 · 서로 구별")

print('\n'.join(report))
print(f"\n문제 {len(issues)}개")
print('\n'.join(issues[:80]) if issues else '없음')
sys.exit(1 if issues else 0)
```

### `stairs_agents/qa_ratio.py`

```python
"""Ratio QA 에이전트 (Designer 결과의 게임 속 비율 확인, 사람이 정함 2026-12-02).

봄:
  1. 사람의 머리:몸 비율 — 금기(사람이 정함 2026-12-02): PR #5 디자인 참고 시트의 비율. 사람마다 참고 시트의 옆모습을 같은 방법으로 재서
     ±REF_TOL 안인지 본다 (참고가 없으면 HEADS 범위).
     프레임마다 실루엣 위쪽에서 가장 좁은 줄(목)까지를 머리로 잰다.
  2. 게임 속 크기 — 게임은 같은 시트의 프레임을 늘 같은 자리·크기로 그리므로, 프레임 안에서 그림이 차지하는 비율이 곧 화면 속 크기다.
     계단 · 장애물 · 소품 · 사람이 PixelLab 이전 그림(data/reference/pre_pixellab)과 비교해 너무 크거나 작지 않은지.
  3. 주인공과의 비율 — 물건의 화면 높이 ÷ 주인공 키가 PixelLab 이전 그림의 같은 비율과 맞는지 (물건끼리의 크기 관계).
규칙만으로 판정한다 (Claude를 부르지 않는다). 고칠 점은 [스프라이트] 표시로 Designer › Sprite에게 간다.
출력: output/qa_out/ratio_qa.md, .json
"""
from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

from .qa import QAReport, save

REFERENCE = ("data", "reference", "pre_pixellab")
PEOPLE = ("player", "rival", "commuter")
HEADS = (3.0, 5.0)          # 참고 시트가 없을 때의 키 ÷ 머리 범위
REF_TOL = 0.6               # 참고 시트의 비율과 이만큼 안이면 통과 (잴 때 생기는 오차)
TARGET_HEADS = 3.5   # 참고 시트가 없을 때의 목표 (PR #5 디자인 참고 ≈ 3.5등신)
SIZE_TOL = (0.20, 0.40)     # PixelLab 이전과의 크기 차이: 20% 넘으면 mid, 40% 넘으면 high
SHEETS = ("player", "rival", "commuter", "stairs", "projectiles", "sticky", "warning", "props")


def _frames(sheet, sp: dict):
    """(변형, 동작, 프레임 그림) 목록"""
    fw, fh = sp["frame_w"], sp["frame_h"]
    for v, row in sp["variants"].items():
        for an, a in sp["animations"].items():
            for c in a.get("frames", []):
                yield v, an, sheet.crop((c * fw, row * fh, (c + 1) * fw, (row + 1) * fh))


def rel_size(img) -> tuple[float, float] | None:
    """프레임 안에서 그림이 차지하는 너비 · 높이 비율 (0~1)"""
    bb = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    if not bb:
        return None
    return (bb[2] - bb[0]) / img.width, (bb[3] - bb[1]) / img.height


def heads_tall(img) -> float | None:
    """키 ÷ 머리 높이. 머리 = 실루엣 맨 위부터 목(위쪽 12~45% 사이에서 가장 좁은 줄)까지"""
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    bb = a.getbbox()
    if not bb:
        return None
    top, bot = bb[1], bb[3]; h = bot - top
    if h < 12:
        return None
    px = a.load()
    widths = []
    for y in range(top, bot):
        xs = [x for x in range(img.width) if px[x, y]]
        widths.append(max(xs) - min(xs) + 1 if xs else 0)
    lo, hi = int(h * 0.12), max(int(h * 0.12) + 1, int(h * 0.45))
    head_w = max(widths[:lo + 1] or [0])
    neck = min(range(lo, hi), key=lambda i: (widths[i], i))
    if widths[neck] >= head_w:          # 목이 안 보이면 (머리와 어깨가 붙음) 재지 않는다
        return None
    return h / max(1, neck)


def _load(path: Path):
    from PIL import Image
    return Image.open(path).convert("RGBA")


class RatioQAAgent:
    name = "qa_ratio"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1, assets=None) -> dict:
        t0 = time.time(); rep = QAReport("ratio"); p = self.paths
        man_path = p.design_out / "design_manifest.json"
        if not man_path.exists():
            rep.check("결과물", False, "design_manifest.json 없음", "high", fix="Designer를 먼저 실행한다")
            return save(p, rep, "Ratio QA 보고서", t0)
        man = json.loads(man_path.read_text(encoding="utf-8"))["sprites"]
        ref_dir = p.root.joinpath(*REFERENCE)
        ref = json.loads((ref_dir / "sprite_definition.json").read_text(encoding="utf-8"))["sprites"] if (ref_dir / "sprite_definition.json").exists() else {}

        # 1. 머리:몸
        for aid in PEOPLE:
            sp = man.get(aid)
            if not sp or not (p.design_out / sp["file"]).exists():
                continue
            vals = [x for _, _, f in _frames(_load(p.design_out / sp["file"]), sp) if (x := heads_tall(f))]
            if not vals:
                rep.check(f"{aid} 머리:몸", False, "목을 찾지 못해 머리:몸 비율을 잴 수 없음", "mid", f"[스프라이트] {aid}",
                          "머리와 몸 사이에 목이 보이게 그린다")
                continue
            med = statistics.median(vals); rep.metrics[f"{aid} 키(머리 수)"] = round(med, 2)
            from .design_reference import char_east   # 금기: PR #5 디자인 참고 시트의 비율 (같은 방법으로 잰 값)
            east = char_east(p.root, aid)
            rh = heads_tall(east) if east is not None else None
            if rh:
                rep.metrics[f"{aid} 디자인 참고 키(머리 수)"] = round(rh, 2)
                lo, hi, target, why = rh - REF_TOL, rh + REF_TOL, rh, f"PR #5 디자인 참고 {rh:.1f}등신 ±{REF_TOL}"
            else:
                lo, hi, target, why = HEADS[0], HEADS[1], TARGET_HEADS, f"허용 {HEADS[0]}~{HEADS[1]}등신"
            ok = lo <= med <= hi
            rep.check(f"{aid} 머리:몸", ok, f"키가 머리의 {med:.1f}배 (머리 1 : 몸 {med - 1:.1f}) — 목표 {why}",
                      "high", f"[스프라이트] {aid}",
                      f"{'머리를 작게, 몸통과 다리를 길게' if med < lo else '머리를 조금 크게, 몸을 짧게'} 그려 키를 머리의 {target:.1f}배로 맞춘다 (디자인 참고 시트처럼)")

        # 2. PixelLab 이전과의 게임 속 크기 · 3. 주인공과의 비율
        sizes, ref_sizes = {}, {}
        for aid in SHEETS:
            sp, rp = man.get(aid), ref.get(aid)
            if not sp or not (p.design_out / sp["file"]).exists():
                continue
            new_img = _load(p.design_out / sp["file"])
            ref_img = _load(ref_dir / rp["file"]) if rp and (ref_dir / rp["file"]).exists() else None
            for an in sp["animations"]:
                ns = [s for v, a, f in _frames(new_img, sp) if a == an and (s := rel_size(f))]
                rs = [s for v, a, f in _frames(ref_img, rp) if a == an and (s := rel_size(f))] if ref_img is not None and an in rp["animations"] else []
                if not ns:
                    continue
                nw, nh = statistics.median(s[0] for s in ns), statistics.median(s[1] for s in ns)
                sizes[(aid, an)] = (nw * sp["frame_w"] / max(1, sp["frame_w"]), nh * sp["frame_h"])   # 높이는 새 프레임 픽셀
                if not rs:
                    continue
                rw, rh = statistics.median(s[0] for s in rs), statistics.median(s[1] for s in rs)
                ref_sizes[(aid, an)] = rh * rp["frame_h"]
                for dim, n, r in (("너비", nw, rw), ("높이", nh, rh)):
                    d = n / r - 1 if r else 0
                    sev = "high" if abs(d) > SIZE_TOL[1] else "mid"
                    rep.check(f"{aid}.{an} {dim}", abs(d) <= SIZE_TOL[0],
                              f"게임 속 {dim}가 PixelLab 이전보다 {abs(d):.0%} {'큼' if d > 0 else '작음'} (프레임의 {n:.0%}, 이전 {r:.0%})",
                              sev, f"[스프라이트] {aid}", f"{aid}.{an}을 프레임의 {r:.0%} {dim}로 맞춘다 (PixelLab 이전 그림과 같은 크기)")
        # 주인공 키와의 비율 (화면 속 높이는 프레임 높이 ÷ 밀도로 같은 단위: 새 시트 2배, 이전 4배)
        new_px, ref_px = 2, 4
        hero = sizes.get(("player", "idle")); hero_ref = ref_sizes.get(("player", "idle"))
        if hero and hero_ref:
            for (aid, an), (_, h) in sizes.items():
                if aid == "player" or (aid, an) not in ref_sizes:
                    continue
                now = (h / new_px) / (hero[1] / new_px); before = (ref_sizes[(aid, an)] / ref_px) / (hero_ref / ref_px)
                d = now / before - 1 if before else 0
                rep.check(f"{aid}.{an} : 주인공", abs(d) <= SIZE_TOL[0],
                          f"주인공 키에 대한 높이 비율 {now:.2f} (PixelLab 이전 {before:.2f}, {abs(d):.0%} {'큼' if d > 0 else '작음'})",
                          "high" if abs(d) > SIZE_TOL[1] else "mid", f"[스프라이트] {aid}",
                          f"주인공 키의 {before:.2f}배 높이가 되게 {aid}.{an}의 크기를 맞춘다")
        return save(p, rep, "Ratio QA 보고서", t0)
```

### `stairs_agents/finish_assets.py`

```python
"""Designer가 PixelLab 결과를 시트로 묶은 뒤 마지막으로 다듬는 일 (사람이 정함 2026-12-02).

1. 승인된 파일 (approved_files): data/approved/files/ 의 파일을 그대로 쓴다 (예전 로고 · 방향과 Q/E가 그려진 버튼 아이콘).
2. 예전 크기에 맞추기 (fit_reference): 계단 · 장애물은 PixelLab 이전 그림(data/reference/pre_pixellab — unity-port-standalone 브랜치
   01cd9f4의 WebReference/assets, Unity 판이 맞추는 웹 사본)의 같은 프레임이 차지하던 자리와 크기에 맞춘다.
   (예전 계단은 칸의 가운데 절반을 채운 덩어리, 새 그림은 칸 전체를 채워 계단이 너무 넓어 보였다)
   사람 · 소품은 시트 전체를 한 배율로 맞춘다 (scale_to_reference, 발은 바닥에 그대로) — Ratio QA(qa_ratio.py)가 이 비율을 검사한다.
3. 장애물 움직임 (spin_frames): 프레임이 하나뿐인 장애물에 기울인 프레임을 더해 날아오며 도는 움직임을 만든다 (PixelLab 이전 그림도 둘째 프레임이 기울어 있다).
4. 효과음 음높이 (lower_sfx_pitch): 효과음(sfx_*)의 음높이를 낮춘다. 길이는 그대로라 박(패링 타이밍)의 위치는 변하지 않는다.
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
        if not f.is_file():
            continue
        shutil.copy2(f, out / f.name); done.append(f.name)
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
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-af",
                            f"asetrate={round(sr * factor)},aresample={sr},atempo={1 / factor:.4f}", str(tmp)], check=True)
            tmp.replace(f); done.append(sid)
        except (OSError, subprocess.CalledProcessError) as e:
            log.warning("[Designer/Sounds] %s 음높이를 낮추지 못함: %s", sid, e)
            tmp.unlink(missing_ok=True)
    if done:
        log.info("[Designer/Sounds] 효과음 %d개의 음높이를 %.1f배로 낮춤 (길이 · 박 위치 그대로)", len(done), factor)
    return done


def finish(root: Path, out: Path, manifest: dict) -> None:
    approved_files(root, out, manifest)
    fit_reference(root, out, manifest.get("sprites", {}))
    scale_to_reference(root, out, manifest.get("sprites", {}))
    spin_frames(out, manifest.get("sprites", {}))
    lower_sfx_pitch(out, manifest.get("sounds", {}))
```
