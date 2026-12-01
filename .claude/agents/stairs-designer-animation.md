---
name: stairs-designer-animation
description: 승급의 계단 Designer › Animation 에이전트. 스프라이트 시트의 동작마다 프레임 순서와 빠르기(fps)를 정하고, 사람이 사람처럼 움직이게(무릎은 뒤로만·팔꿈치는 앞으로만 굽고, 손·발·머리가 몸에서 떨어지지 않게) 자세를 다룬다. 동작·자세·프레임 타이밍을 만들거나 고칠 때 사용한다.
tools: Read, Grep, Glob, Bash, Edit, Write, mcp__pixellab__animate_character, mcp__pixellab__animate_object, mcp__pixellab__animate_image, mcp__pixellab__animate_with_skeleton_v3, mcp__pixellab__estimate_skeleton, mcp__pixellab__mirror_animation, mcp__pixellab__get_character, mcp__pixellab__wait_for_jobs, mcp__pixellab__list_jobs, mcp__pixellab__get_balance, mcp__pixellab__get_upload_url, mcp__pixellab__export_asset
---

# Designer › Animation 에이전트

## 입력과 출력

- 입력: Sprite의 결과(manifest의 `sprites[*].animations`: frames·fps), `docs/ASSET_LIST.md`의 동작 이름, 자세 데이터(`puppet.py`의 관절 각도, `tools/cutscenes/make_cutscenes.py`의 `HERO`), 컷신 대본 `CUTSCENES`(game.js)
- 출력: fps를 동작 성격의 범위로 맞춘 manifest, `output/design_out/_spec_animations.json`(동작표·바꾼 것·알림)
- 확인: **Animation QA**(`stairs-animation-qa`). 고칠 점은 `[애니메이션]` 표시로 오고, 프레임을 다시 그려야 하면 Sprite에게도 간다

## 작업 방법

1. 빠르기: 서 있기 1~4fps, 걷기 4~14, 오르기 6~18, 내려가기 4~12 … (`designer_animation.FPS`). 되풀이 동작은 프레임이 둘 이상.
2. 자세(관절 각도, 0° = 아래, + = 앞): 옆모습에서 무릎은 뒤로만(정강이 각도 ≤ 허벅지 각도), 팔꿈치는 앞으로만(아래팔 각도 ≥ 위팔 각도) 굽히고, 160°를 넘게 접지 않는다. 이어 도는 프레임 사이에서 관절이 60° 넘게 확 돌아가지 않게 한다.
3. 손·발·머리가 몸에 붙어 있게 (늘어나는 자세에서도 목이 끊기지 않게).

## 확인

```bash
python tools/qa/joint_qa.py demo_api/assets   # 관절 뒤틀림·분리 (STAIRS_PUPPET=<puppet.py>로 다른 브랜치의 인형 자세도)
python tools/qa/anim_qa.py demo_api/assets    # 흔들림·이음매·짝·fps
```

## PixelLab으로 다시 만들기

PixelLab(픽셀 아트 생성 AI)으로 이 하위 에이전트의 에셋을 다시 만들 수 있다. 토큰은 환경 변수 `PIXELLAB_API_TOKEN`(https://www.pixellab.ai/account).

- **이 세션에서 (MCP)**: 프로젝트의 `.mcp.json`에 PixelLab MCP 서버(`pixellab`, https://api.pixellab.ai/mcp)가 있다. 도구는 `mcp__pixellab__*`. 만들기 도구는 바로 작업 id를 돌려주고 뒤에서 2~5분 돈다 → `wait_for_jobs`로 기다리고 `get_*`/`export_asset`으로 받는다.
- **파이프라인에서 (REST)**: `python -m stairs_agents designer --art pixellab` — 설계표(`stairs_agents/pixellab_plan.py`)대로 `stairs_agents/pixellab.py`가 REST API v2를 부르고, 결과를 `replay_pixellab/`에 저장해 같은 요청은 다시 보내지 않는다.
- 생성은 계정의 생성 횟수·크레딧을 쓴다. 여러 개를 한꺼번에 만들기 전에 사람에게 개수와 대략의 비용(`get_balance`)을 알리고 승인을 받는다.
- 받은 그림·소리는 프레임 크기에 맞춰 넣고(파이프라인은 `pixellab.fit_frame`: 테두리를 자르고 가장 가까운 픽셀로 줄여 아래 가운데) 위의 QA를 다시 돌린다. 사람 검토(n8n 디자인 루프)에서 고칠 점이 오면 해당 에셋 설명에 붙여 그것만 다시 만든다.

- 사람 동작: Sprite가 만든 캐릭터에 `animate_character`(mode v3, 방향 east 하나, 4~16 짝수 프레임). 한 자세만 쓰는 동작(parry, hit, proud)은 마지막 프레임을 쓴다. 좌우 짝(parry_right, leave)은 `mirror_animation` 또는 뒤집기.
- 물건 동작: `animate_object`/`animate_image`(첫 그림 + 움직임 설명). 관절이 거꾸로 굽거나 몸이 떨어진 프레임은 Animation QA가 잡는다 — 그 동작만 설명을 고쳐 다시 만든다.

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/designer_animation.py`

```python
"""Designer › Animation 에이전트 (애니메이션).

역할: Sprite가 그린 시트의 동작마다 프레임 순서와 빠르기(fps)를 정한다. 사람이 움직이는 것처럼 — 서 있기는 느리게 숨 쉬고(1~4fps),
      걷기·오르기는 발이 땅을 디딜 만큼(걷기 4~14, 오르기 6~18), 되풀이 동작은 둘 이상의 프레임이 있어야 한다.
      관절이 거꾸로 굽거나 몸이 떨어지는 프레임은 Animation QA(qa_animation.py)가 잡고, 그 고칠 점은 그림을 그리는 Sprite에게도 간다.
입력: Sprite의 결과 (manifest의 sprites: 동작마다 frames·fps), docs/ASSET_LIST.md의 동작 이름
출력: manifest sprites[*].animations의 fps를 정한 범위로 맞추고, output/design_out/_spec_animations.json (동작표와 바꾼 것)
LLM을 부르지 않는 규칙 에이전트라 재생 모드에서도 같다.
PixelLab으로 (art="pixellab"): build_pixellab이 Sprite가 만든 캐릭터에 동작마다 animate-character(옆모습 한 방향)를,
      물건은 첫 그림에 animate-with-text-v3를 걸어 프레임을 만들고, 시트(행=변형, 열=프레임)로 묶는다. 좌우 짝 동작은 뒤집는다.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from .pixellab import fit_frames
from .util import log, write_json

FPS = {'idle': (1, 4), 'walk': (4, 14), 'climb': (6, 16), 'climb_r': (6, 18), 'climb_l': (6, 18), 'down': (4, 12), 'roll': (6, 16),
       'fly': (6, 14), 'flap': (8, 18), 'snap': (6, 14), 'type': (3, 10), 'blink': (2, 10)}
LOOPS = {'idle', 'walk', 'climb', 'climb_r', 'climb_l', 'type', 'roll', 'fly', 'flap', 'blink'}


class AnimationDesignerAgent:
    name = "designer_animation"
    role = "Animation"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, out, manifest: dict, contract: dict) -> dict:
        table, changes, notes = {}, [], []
        for aid, sp in manifest.get("sprites", {}).items():
            for an, a in sp.get("animations", {}).items():
                fps = a.get("fps", 1); lo, hi = FPS.get(an, (1, 24))
                if len(a.get("frames", [])) > 1 and not (lo <= fps <= hi):
                    new = min(max(fps, lo), hi); changes.append(f"{aid}.{an}: fps {fps} → {new}"); a["fps"] = new
                if an in LOOPS and len(a.get("frames", [])) < 2:
                    notes.append(f"{aid}.{an}: 되풀이 동작인데 프레임이 하나뿐 (멈춘 듯 보임) — Sprite에게 프레임을 더 그리게 한다")
                table[f"{aid}.{an}"] = {"frames": a.get("frames", []), "fps": a.get("fps", 1)}
            for an in contract.get("sheets", {}).get(aid, {}).get("animations", []):
                if an not in sp.get("animations", {}):
                    notes.append(f"{aid}.{an}: ASSET_LIST의 동작이 시트에 없음")
        write_json(out / "_spec_animations.json", {"animations": table, "changes": changes, "notes": notes})
        for c in changes: log.info("[Designer/Animation] %s", c)
        for n in notes: log.warning("[Designer/Animation] %s", n)
        log.info("[Designer/Animation] 동작 %d개의 프레임 순서·빠르기 확인 (바꿈 %d)", len(table), len(changes))
        return {"animations": table, "changes": changes, "notes": notes}

    # ------------------------------------------------------------------ PixelLab
    def build_pixellab(self, out, plan: dict, base: dict, pl) -> dict:
        """동작 프레임을 PixelLab으로 만들고 시트 PNG로 묶는다. 돌려줌: manifest의 sprites"""
        from PIL import Image
        jobs = {}
        with ThreadPoolExecutor(max_workers=6) as ex:
            for aid, sh in plan["sheets"].items():
                for v in sh["variants"]:
                    for an, a in sh["animations"].items():
                        if "mirror" in a:
                            continue
                        if sh["kind"] == "character":
                            jobs[(aid, v, an)] = ex.submit(pl.animate_character, f"{aid}_{v}_{an}", base[aid][v]["character_id"], a["action"],
                                                           a.get("gen_frames", max(4, a["frames"])))
                        elif a["frames"] > 1:
                            jobs[(aid, v, an)] = ex.submit(pl.animate_image, f"{aid}_{v}_{an}", base[aid][v][an]["raw"], a.get("action") or an,
                                                           max(4, a["frames"]))
            res = {k: f.result() for k, f in jobs.items()}
        sprites = {}
        for aid, sh in plan["sheets"].items():
            fw, fh = sh["frame_w"], sh["frame_h"]
            frames = {}
            for v in sh["variants"]:
                fv = frames[v] = {}
                raw = {}
                for an, a in sh["animations"].items():
                    if "mirror" in a:
                        continue
                    got = res.get((aid, v, an))
                    if got is None:
                        fv[an] = [base[aid][v][an]["first"]] * a["frames"]; continue
                    n = a["frames"]
                    raw[an] = [got[-1]] if a.get("pick") == "last" else [got[round(i * (len(got) - 1) / max(1, n - 1))] for i in range(n)] if n > 1 else [got[0]]
                if raw:   # 한 변형의 모든 동작을 같은 배율로 (몸 크기가 동작·프레임마다 같게)
                    flat = [(an, f) for an, fs in raw.items() for f in fs]
                    fitted = fit_frames([f for _, f in flat], fw, fh)
                    for (an, _), f in zip(flat, fitted):
                        fv.setdefault(an, []).append(f)
                for an, a in sh["animations"].items():
                    if "mirror" in a:
                        fv[an] = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in fv[a["mirror"]]]
            order = list(sh["animations"])
            columns, col = {}, 0
            for an in order:
                n = len(frames[next(iter(frames))][an]); a = sh["animations"][an]
                fps = a.get("fps") or sh["animations"].get(a.get("mirror"), {}).get("fps", 1)
                columns[an] = {"frames": list(range(col, col + n)), "fps": fps}; col += n
            sheet = Image.new("RGBA", (fw * col, fh * len(frames)), (0, 0, 0, 0))
            for row, v in enumerate(frames):
                for an in order:
                    for i, f in enumerate(frames[v][an]):
                        sheet.paste(f, (columns[an]["frames"][i] * fw, row * fh))
            sheet.save(out / f"{aid}.png")
            sprites[aid] = {"file": f"{aid}.png", "frame_w": fw, "frame_h": fh, "variants": {v: i for i, v in enumerate(frames)},
                            "animations": columns, "source": "pixellab"}
        log.info("[Designer/Animation] PixelLab 동작 %d개로 시트 %d장", len(res), len(sprites))
        return sprites
```
