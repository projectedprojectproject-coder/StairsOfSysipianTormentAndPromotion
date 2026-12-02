"""효과음 마스터링: 소리가 어디서나 잘 들리고 무슨 소리인지 알게 다듬는다 (원본 tools/sounds/src/ → demo_api/assets).

효과음(루프가 아닌 소리)마다
1. 박 강조: 패링 타이밍 소리(CONFIG.cues)는 '앞당김 - 0.1초'의 박이 가장 센 소리가 되게, 박 앞 소리를 줄인다 (예: 전화기는 두 번째 벨이 박)
2. 작은 스피커: 300Hz 위 에너지가 45%보다 적으면(쿵·우르르 같은 낮은 소리) 파형을 살짝 찌그러뜨려 만든 배음을 300Hz 위로 더해
   노트북·휴대폰 스피커에서도 들리게 한다. 60Hz 아래 낮은 울림은 줄인다 (작은 스피커가 못 내는 소리)
3. 크기 맞춤: 가장 센 50ms가 -10dBFS가 되게 (게임 볼륨에서 음악보다 3dB 넘게 크게)
4. 찢어짐 방지: -0.5dBFS 위는 부드럽게 눌러 클리핑이 없게
음악·환경음 루프는 건드리지 않는다. 몇 번 돌려도 같다 (늘 원본에서 만든다).
사용: python tools/sounds/master_sfx.py [원본=tools/sounds/src] [출력=demo_api/assets] [game.js]   (ffmpeg 필요)
원본이 없으면 처음 한 번 지금 assets의 ogg를 원본으로 옮겨 둔다."""
import json, re, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'tools' / 'sounds' / 'src'
DST = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'demo_api' / 'assets'
GAME = Path(sys.argv[3]) if len(sys.argv) > 3 else DST.parent / 'game.js'
SR = 22050
d = json.load(open(DST / 'sprite_definition.json', encoding='utf-8'))
src = GAME.read_text(encoding='utf-8') if GAME.exists() else ''
CUES = {cid: float(lead) for cid, lead in re.findall(r"\[\s*'(sfx_[\w]+)',\s*([\d.]+)\s*\]", re.search(r'cues:\s*\{(.*?)\}\s*,', src, re.S).group(1))} if 'cues:' in src else {}
TARGET = {'sfx_step': -10.5}   # 가장 센 50ms 목표 (dBFS). 나머지는 -10


def decode(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)


def env(x, hop):
    n = max(1, int(SR * hop)); k = max(1, -(-len(x) // n)); y = np.pad(x, (0, k * n - len(x))); return np.sqrt((y.reshape(k, n) ** 2).mean(1))   # 끝 조각도 넣는다


def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(f)
    if lo: g *= np.clip((f - lo * 0.7) / (lo * 0.3), 0, 1)
    if hi: g *= np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(X * g, len(x))


def hi_share(x):
    P = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return P[f >= 300].sum() / max(P.sum(), 1e-12)


def master(sid, x):
    notes = []
    if sid in CUES:   # 1 박 강조
        beat = CUES[sid] - 0.1; e = env(x, 0.005); t = (np.arange(len(e)) + 0.5) * 0.005
        pre, at = e[t < beat - 0.05], e[(t >= beat - 0.04) & (t <= beat + 0.06)]
        if len(pre) and len(at) and pre.max() > at.max() * 0.8:
            k = at.max() * 0.65 / pre.max(); cut = int((beat - 0.05) * SR); fade = int(0.01 * SR)
            g = np.ones(len(x)); g[:cut] = k; g[cut:cut + fade] = np.linspace(k, 1, len(g[cut:cut + fade])); x = x * g
            notes.append(f'박 앞 x{k:.2f}')
    x = fft_filter(x, lo=60)   # 2 작은 스피커가 못 내는 60Hz 아래는 줄이고
    if hi_share(x) < 0.45:     #   낮은 소리뿐이면 배음을 더한다
        pk = max(np.abs(x).max(), 1e-9); h = fft_filter(np.tanh(4 * x / pk) * pk, lo=300)
        y = x
        for g in np.arange(0.2, 3.01, 0.2):
            y = x + g * h
            if hi_share(y) >= 0.45: break
        x = y; notes.append(f'배음 +{g:.1f}')
    loud = 20 * np.log10(max(env(x, 0.05).max(), 1e-9))   # 3 크기 맞춤
    x = x * 10 ** ((TARGET.get(sid, -10.0) - loud) / 20)
    th, rng = 0.6, 0.34   # 4 부드러운 누름 (꼭대기 < 0.94 ≈ -0.5dBFS)
    a = np.abs(x); x = np.where(a > th, np.sign(x) * (th + rng * np.tanh((a - th) / rng)), x)
    return x, notes


def encode(name, x):
    tmp = DST / f'_{name}.wav'
    with wave.open(str(tmp), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    for ext, args in (('ogg', ['-c:a', 'libvorbis', '-q:a', '5']), ('mp3', ['-c:a', 'libmp3lame', '-b:a', '96k'])):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(tmp), '-ar', str(SR), '-ac', '1', *args, str(DST / f'{name}.{ext}')], check=True)
    tmp.unlink()


if __name__ == '__main__':
    SRC.mkdir(parents=True, exist_ok=True)
    n = 0
    for sid, s in d['sounds'].items():
        if s.get('loop'): continue
        ogg = s.get('files', {}).get('ogg')
        if not ogg: continue
        if not (SRC / ogg).exists(): shutil.copy(DST / ogg, SRC / ogg)   # 처음 한 번: 지금 소리를 원본으로
        x, notes = master(sid, decode(SRC / ogg))
        encode(Path(ogg).stem, x); n += 1
        print(sid, ', '.join(notes) or '크기만')
    print('mastered', n)
