---
name: stairs-designer-sound
description: 승급의 계단 Designer › Sounds 에이전트. 반복 음악·환경음과 효과음을 설계해 WAV(게임 판은 ogg·mp3)로 만든다. 효과음은 작은 스피커에서도 들리고 음악보다 크게, 패링 타이밍 소리는 박이 막을 순간에 가장 세게, 공격마다 서로 다르게 만든다. 음악·효과음을 만들거나 고칠 때 사용한다.
tools: Read, Grep, Glob, Bash, Edit, Write, mcp__pixellab__create_sound_effect, mcp__pixellab__create_music, mcp__pixellab__get_sound_effect, mcp__pixellab__get_music, mcp__pixellab__list_sound_effects, mcp__pixellab__list_music, mcp__pixellab__wait_for_jobs, mcp__pixellab__list_jobs, mcp__pixellab__get_balance, mcp__pixellab__get_upload_url, mcp__pixellab__export_asset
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

## PixelLab으로 다시 만들기

PixelLab(픽셀 아트 생성 AI)으로 이 하위 에이전트의 에셋을 다시 만들 수 있다. 토큰은 환경 변수 `PIXELLAB_API_TOKEN`(https://www.pixellab.ai/account).

- **이 세션에서 (MCP)**: 프로젝트의 `.mcp.json`에 PixelLab MCP 서버(`pixellab`, https://api.pixellab.ai/mcp)가 있다. 도구는 `mcp__pixellab__*`. 만들기 도구는 바로 작업 id를 돌려주고 뒤에서 2~5분 돈다 → `wait_for_jobs`로 기다리고 `get_*`/`export_asset`으로 받는다.
- **파이프라인에서 (REST)**: `python -m stairs_agents designer --art pixellab` — 설계표(`stairs_agents/pixellab_plan.py`)대로 `stairs_agents/pixellab.py`가 REST API v2를 부르고, 결과를 `replay_pixellab/`에 저장해 같은 요청은 다시 보내지 않는다.
- 생성은 계정의 생성 횟수·크레딧을 쓴다. 여러 개를 한꺼번에 만들기 전에 사람에게 개수와 대략의 비용(`get_balance`)을 알리고 승인을 받는다.
- 받은 그림·소리는 프레임 크기에 맞춰 넣고(파이프라인은 `pixellab.fit_frame`: 테두리를 자르고 가장 가까운 픽셀로 줄여 아래 가운데) 위의 QA를 다시 돌린다. 사람 검토(n8n 디자인 루프)에서 고칠 점이 오면 해당 에셋 설명에 붙여 그것만 다시 만든다.

- 효과음: `create_sound_effect`(0.5~30초, 설명에 "작은 스피커에서도 또렷한 중·고음", 타이밍 소리는 박이 오는 시각). 음악·환경음: `create_music`(연주곡, 반복).
- PixelLab 소리는 2단계 구독이 필요하다. 쓸 수 없으면(402·403) 파이프라인은 합성(`synth.py`)으로 되돌린다. 받은 효과음도 `tools/sounds/master_sfx.py`의 마스터링과 Sounds QA를 거친다.

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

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

- 효과음은 귀를 찌르지 않게 낮고 따뜻한 중음역으로 만든다 (사람이 정함 2026-12-02: 너무 높게 들렸다): 음의 기본 주파수(f0 · f1)는 효과음 대부분을 150~900Hz에, 높아도 1500Hz 안에 둔다. 작은 스피커에서 들리게 하려고 음을 높이지 않는다 — 대신 짧은 어택과 크기로 또렷하게 한다. 잡음(noise)은 짧게만 쓴다.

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
PixelLab으로 (art="pixellab"): run_pixellab이 설계표대로 음악은 /music(연주곡), 효과음·환경음은 /sound-effects로 만든다.
      PixelLab 소리는 2단계 구독이 필요하다 — 402·403이면 Designer가 이 에이전트의 합성(run)으로 되돌린다.
"""
from __future__ import annotations

import shutil
from concurrent.futures import ThreadPoolExecutor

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

    def run_pixellab(self, out, plan: dict, pl) -> dict:
        def make(sid, so):
            src = pl.music(sid, so["style"], so.get("length_s", 30), so.get("bpm")) if so["kind"] == "music" else pl.sound_effect(sid, so["prompt"], so["seconds"])
            shutil.copy(src, out / f"{sid}.wav")
            return sid, {"file": f"{sid}.wav", "loop": bool(so.get("loop")), "duration": round(synth_duration(out / f"{sid}.wav"), 3), "source": "pixellab"}
        log.info("[Designer/Sounds] PixelLab 소리 %d개", len(plan["sounds"]))
        with ThreadPoolExecutor(max_workers=4) as ex:
            return dict(f.result() for f in [ex.submit(make, sid, so) for sid, so in plan["sounds"].items()])


def synth_duration(path) -> float:
    import wave
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()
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
