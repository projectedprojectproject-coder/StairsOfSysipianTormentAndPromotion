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
