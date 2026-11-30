---
name: stairs-designer-sound
description: 승급의 계단 Designer › Sounds 에이전트. 반복 음악·환경음과 효과음을 설계해 WAV(게임 판은 ogg·mp3)로 만든다. 효과음은 작은 스피커에서도 들리고 음악보다 크게, 패링 타이밍 소리는 박이 막을 순간에 가장 세게, 공격마다 서로 다르게 만든다. 음악·효과음을 만들거나 고칠 때 사용한다.
tools: Read, Grep, Glob, Bash, Edit, Write
---

# Designer › Sounds 에이전트

## 입력과 출력

- 입력: `docs/GDD.md`, `docs/ASSET_LIST.md`(사운드 ID), 원본 리소스 DB, 게임의 볼륨·타이밍 소리(`CONFIG.sfxVolume`, `bgmVolume`, `cues`)
- 출력: `output/design_out/`의 WAV, `_spec_sound.json`. 게임 판은 `demo_api/assets/`의 ogg·mp3
- 확인: **Sounds QA**(`stairs-sound-qa`). 고칠 점은 `[사운드]` 표시로 온다

## 작업 방법

1. Claude에 사운드 설계를 요청하고(`prompts/designer_sound.md`) `synth.py`가 WAV로 합성한다. 게임 판의 새 소리는 `make_sounds.py`(장애물), `tools/cutscenes/make_cs_sounds.py`(컷신).
2. 효과음 마스터링: `python tools/sounds/master_sfx.py` — 원본(`tools/sounds/src/`)에서 박 강조(타이밍 소리는 '앞당김 - 0.1초'의 박이 가장 세게), 300Hz 위 배음(작은 스피커), 크기 맞춤(가장 센 50ms를 -10dBFS), 찢어짐 방지(-0.5dBFS 위는 부드럽게)를 거쳐 `demo_api/assets/`로.
3. 공격마다 음색·리듬을 다르게 해 소리만 듣고도 어느 공격인지 알게 한다.

## 확인

```bash
python tools/qa/sound_qa.py demo_api/assets demo_api/game.js
```

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/designer_sound.md`

```markdown
너는 게임 "승급의 계단"의 Designer 에이전트다. 생성형 AI로서 8비트 음악, 환경음, 효과음을 설계한다.
너의 출력은 JSON 하나이며, Python 신시사이저가 이 JSON을 그대로 오디오 파일로 만든다.

## 반드시 지킬 것
- 기획서 03 사운드 음악을 근거로 한다: 타자기, 도장, 형광등 소리 환경음 + 단조로운 8비트 루프, 층수가 오를수록 불협화음을 섞어 긴장감 고조.
- ASSET_LIST의 모든 사운드 ID를 빠짐없이 만든다.
- bgm_loop_tense는 bgm_loop와 같은 길이, 같은 bpm으로 만들어 게임이 두 곡을 자연스럽게 바꿀 수 있게 한다.
- bgm_stage1~5는 구간마다 바뀌는 플레이 음악이다. 같은 4마디 길이로, 1(사무실, 기본 주제)에서 5(CEO실)로 갈수록 빠르고 긴장되게 만든다.
- 패링 타이밍 소리는 ASSET_LIST에 적힌 "박"의 시작 시각을 정확히 지킨다(게임이 박이 판정 창 한가운데 오도록 그만큼 앞에서 튼다): sfx_cue_clipboard 나무판 "딱… 딱!" 두 번째 딱 0.30초, sfx_cue_rival 짧은 "헤이!" 모음 0.045초(앞은 'ㅎ' 잡음), sfx_phone_ring 벨 두 번 중 두 번째 벨 0.40초, sfx_cue_paper 바스락 뒤 "착" 접는 소리 0.25초. 박 앞의 쉼은 volume 0 구간으로 만든다. sfx_monitor_shatter는 높은 잡음이 터지고 짧은 유리 조각 소리가 흩어지는 0.4초 안팎의 소리다.

## 출력 형식
<json> 와 </json> 사이에 아래 구조의 JSON만 넣는다.

{
  "sample_rate": 22050,
  "music": {
    "<ID>": {
      "bpm": 숫자, "loop": true,
      "channels": [
        { "wave": "square|triangle|noise", "duty": 0.125~0.5, "volume": 0~1,
          "notes": "음표 토큰을 공백으로 구분한 문자열" }
      ]
    }
  },
  "ambience": {
    "<ID>": { "duration": 초, "loop": true,
      "layers": [
        { "type": "hum", "freq": Hz, "volume": 0~1 },
        { "type": "typewriter", "rate": 초당 타건 수, "volume": 0~1, "seed": 정수 },
        { "type": "stamp", "times": [초, ...], "volume": 0~1 }
      ] }
  },
  "sfx": {
    "<ID>": { "segments": [ { "wave": "square|triangle|noise", "f0": Hz, "f1": Hz, "dur": 초, "volume": 0~1, "duty": 0.125~0.5 } ] }
  }
}

## 음표 토큰
- "C4:2" 는 C4를 16분음표 2개 길이만큼, "-:4" 는 16분음표 4개 길이의 쉼표.
- 음 이름은 C, C#, D, D#, E, F, F#, G, G#, A, A#, B 와 옥타브 숫자.
- 모든 채널의 총 길이(16분음표 수)는 같아야 한다.
```

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/designer_sound.py`

```python
"""Designer › Sounds 에이전트 (음악·효과음).

역할: 반복 음악(bgm)·환경음과 효과음을 설계하고 WAV로 합성한다. 효과음은 작은 스피커에서도 들리게(300Hz 위 소리가 충분히),
      음악보다 크게, 패링 타이밍 소리는 박(막을 순간)이 가장 세게, 공격마다 서로 다르게 만든다. 확인은 Sounds QA(qa_sound.py)가 한다.
      게임 판(demo_api)은 효과음을 tools/sounds/master_sfx.py로 한 번 더 다듬는다 (박 강조·배음·크기·찢어짐 방지).
입력: docs/GDD.md, docs/ASSET_LIST.md (사운드 ID), 원본 리소스 DB
출력: output/design_out/ 의 WAV, _spec_sound.json
"""
from __future__ import annotations

from . import synth
from .util import extract_json, load_prompt, log, write_json


class SoundDesignerAgent:
    name = "designer"          # 응답 기록·재생 파일 이름 (replay/designer_sound.txt)
    role = "Sounds"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, out, ctx: str, feedback: str = "", round_no: int = 1) -> dict:
        sfx = f"_r{round_no}" if round_no > 1 else ""
        fb = ("\n\n" + feedback) if feedback else ""
        log.info("[Designer/Sounds] 음악·효과음 설계 요청")
        spec = extract_json(self.llm.complete(self.name, "sound" + sfx, load_prompt(self.paths, "designer_sound"),
                                              ctx + "\n\nASSET_LIST의 모든 사운드를 위 출력 형식으로 설계하라. "
                                              "효과음은 작은 스피커에서도 들리게 300Hz 위 소리를 충분히 넣고, 공격마다 서로 다른 소리로 한다." + fb))
        write_json(out / "_spec_sound.json", spec)
        return synth.render_all(spec, out)
```

### `stairs_agents/synth.py`

```python
"""Designer의 사운드 JSON 명세를 WAV로 합성하는 8비트 신시사이저 (numpy)."""
from __future__ import annotations

import re
import wave
from pathlib import Path

import numpy as np

NOTE_IDX = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
TOKEN = re.compile(r"^(-|[A-G]#?\d):(\d+)$")


def note_freq(name: str) -> float:
    pitch, octave = name[:-1], int(name[-1])
    midi = 12 * (octave + 1) + NOTE_IDX[pitch]
    return 440.0 * 2 ** ((midi - 69) / 12)


def osc(wave_type: str, freq: np.ndarray | float, n: int, sr: int, duty: float = 0.5, rng=None) -> np.ndarray:
    if wave_type == "noise":
        rng = rng or np.random.default_rng(0)
        # 8비트풍 노이즈: 주파수에 따라 샘플을 유지
        f = float(np.mean(freq)) if np.ndim(freq) else float(freq)
        hold = max(1, int(sr / max(f, 1)))
        vals = rng.uniform(-1, 1, n // hold + 1)
        return np.repeat(vals, hold)[:n]
    phase = np.cumsum(np.broadcast_to(freq, (n,)) / sr) % 1.0
    if wave_type == "square":
        return np.where(phase < duty, 1.0, -1.0)
    if wave_type == "triangle":
        return 4 * np.abs(phase - 0.5) - 1
    raise ValueError(f"알 수 없는 파형: {wave_type}")


def envelope(n: int, sr: int, attack=0.005, release=0.03) -> np.ndarray:
    env = np.ones(n)
    a, r = min(n, int(attack * sr)), min(n, int(release * sr))
    if a:
        env[:a] = np.linspace(0, 1, a)
    if r:
        env[-r:] *= np.linspace(1, 0, r)
    return env


def render_music(spec: dict, sr: int) -> np.ndarray:
    step = 60.0 / spec["bpm"] / 4  # 16분음표 길이(초)
    tracks, lengths = [], []
    for ch in spec["channels"]:
        parts = []
        for tok in ch["notes"].split():
            m = TOKEN.match(tok)
            if not m:
                raise ValueError(f"음표 토큰 형식 오류: {tok}")
            name, units = m.group(1), int(m.group(2))
            n = int(round(units * step * sr))
            if name == "-":
                parts.append(np.zeros(n))
            else:
                sig = osc(ch["wave"], note_freq(name), n, sr, ch.get("duty", 0.5))
                parts.append(sig * envelope(n, sr))
        tr = np.concatenate(parts) * ch.get("volume", 0.3)
        tracks.append(tr)
        lengths.append(len(tr))
    n = max(lengths)
    mix = np.zeros(n)
    for tr in tracks:
        mix[: len(tr)] += tr
    return mix


def render_ambience(spec: dict, sr: int) -> np.ndarray:
    n = int(spec["duration"] * sr)
    t = np.arange(n) / sr
    mix = np.zeros(n)
    for layer in spec["layers"]:
        kind, vol = layer["type"], layer.get("volume", 0.2)
        if kind == "hum":
            f = layer["freq"]
            mix += vol * (0.7 * np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t))
        elif kind == "typewriter":
            rng = np.random.default_rng(layer.get("seed", 1))
            count = int(spec["duration"] * layer["rate"])
            for s in rng.uniform(0, spec["duration"] - 0.05, count):
                i, k = int(s * sr), int(0.012 * sr)
                click = rng.uniform(-1, 1, k) * np.linspace(1, 0, k) ** 2
                mix[i:i + k] += vol * click
        elif kind == "stamp":
            k = int(0.12 * sr)
            tt = np.arange(k) / sr
            thud = np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 35)
            thud += 0.4 * np.random.default_rng(3).uniform(-1, 1, k) * np.exp(-tt * 60)
            for s in layer["times"]:
                i = int(s * sr)
                mix[i:i + k] += vol * thud[: max(0, min(k, n - i))]
        else:
            raise ValueError(f"알 수 없는 환경음 층: {kind}")
    return mix


def render_sfx(spec: dict, sr: int) -> np.ndarray:
    parts = []
    for seg in spec["segments"]:
        n = int(seg["dur"] * sr)
        freq = np.linspace(seg["f0"], seg["f1"], n)
        sig = osc(seg["wave"], freq, n, sr, seg.get("duty", 0.5))
        parts.append(sig * envelope(n, sr, 0.002, min(0.02, seg["dur"] / 3)) * seg.get("volume", 0.4))
    return np.concatenate(parts)


def write_wav(path: Path, sig: np.ndarray, sr: int) -> float:
    peak = np.max(np.abs(sig)) if len(sig) else 0
    if peak > 0.98:
        sig = sig / peak * 0.98
    data = (sig * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data.tobytes())
    return len(data) / sr


def render_all(spec: dict, out_dir: Path) -> dict:
    sr = spec.get("sample_rate", 22050)
    manifest = {}
    groups = [("music", render_music), ("ambience", render_ambience), ("sfx", render_sfx)]
    for group, fn in groups:
        for sid, s in spec.get(group, {}).items():
            fname = f"{sid}.wav"
            dur = write_wav(out_dir / fname, fn(s, sr), sr)
            manifest[sid] = {"file": fname, "loop": bool(s.get("loop", False)), "duration": round(dur, 3)}
    return manifest
```
