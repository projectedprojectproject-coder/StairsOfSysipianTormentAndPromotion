---
name: stairs-designer
description: 승급의 계단 Designer 에이전트 (Designer 묶음의 조율자). 하위 에이전트 Sprite(스프라이트 시트·배경), Animation(동작의 프레임 순서·빠르기), Sounds(음악·효과음)를 돌려 PNG·WAV와 design_manifest.json을 만든다. 스프라이트·애니메이션·사운드를 한꺼번에 만들거나, 어느 하위 에이전트가 맡을지 정할 때 사용한다.
tools: Read, Grep, Glob, Bash, Edit, Write
---

# Designer 에이전트 (조율자)

에이전트 맵의 **Designer** 묶음입니다. 하위 에이전트 셋으로 나뉩니다.

| 하위 에이전트 | 맡는 것 | 확인하는 QA |
|---|---|---|
| **Sprite** (`stairs-designer-sprite`, `designer_sprite.py`) | 사람·물건·계단·HUD 스프라이트 시트, 배경 | **Sprite QA** (`stairs-sprite-qa`): 사람이 현실의 사람처럼, 물건이 현실의 물건처럼 생겼는지 |
| **Animation** (`stairs-designer-animation`, `designer_animation.py`) | 동작마다 프레임 순서·빠르기 | **Animation QA** (`stairs-animation-qa`): 관절 뒤틀림·관절 분리 같은 움직임 이상 |
| **Sounds** (`stairs-designer-sound`, `designer_sound.py`) | 반복 음악·환경음·효과음 | **Sounds QA** (`stairs-sound-qa`): 잘 들리고 무슨 소리인지 알 수 있는지 |

## 순서

1. Sprite와 Sounds를 동시에 돌린다. Sprite가 끝나면 Animation이 그 시트의 동작을 정한다.
2. `contract.py`로 ASSET_LIST의 ID·변형·동작 이름이 모두 있는지 본다 → `output/design_out/design_manifest.json`
3. **Designer QA**(`stairs-designer-qa`)가 공통 규칙을 보고, 그 안에서 Sprite QA·Animation QA·Sounds QA를 돌린다.
4. 고칠 점은 대상 이름 앞의 표시(`[스프라이트]`·`[애니메이션]`·`[사운드]`)로 해당 하위 에이전트에게 나눠 준다. 애니메이션 고칠 점은 프레임을 그리는 Sprite에게도 간다.

## 실행

```bash
python -m stairs_agents designer --replay replay   # 하위 에이전트 셋을 차례로
```

## 지켜야 할 것

- 03 컬러 팔레트(#5A5F66, #8A9A5B, #A13D3D, #1E1F22, #E8E6DF)를 기본으로 쓴다.
- 변형·동작 이름은 `docs/ASSET_LIST.md`와 정확히 같아야 한다.

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/designer.py`

```python
"""Designer 에이전트 (Designer 묶음의 조율자).

역할 (에이전트 맵): 생성형 AI로 스프라이트, 리소스, 사운드를 제작한다. 필요하면 원본 리소스 데이터베이스 파일을 사용한다.
Designer는 하위 에이전트 셋으로 나뉜다.
  - Sprite    (designer_sprite.py)    스프라이트 시트·배경 → PNG        확인: Sprite QA (qa_sprite.py, 현실의 사람·물건과 같은지)
  - Animation (designer_animation.py) 동작마다 프레임 순서·빠르기       확인: Animation QA (qa_animation.py, 관절 뒤틀림·분리)
  - Sounds    (designer_sound.py)     음악·효과음 → WAV                확인: Sounds QA (qa_sound.py, 잘 들리고 알아들을 수 있는지)
Sprite와 Sounds를 동시에 돌리고, Sprite가 끝나면 Animation이 그 시트의 동작을 정한다.
QA가 돌려준 고칠 점은 대상 이름 앞의 표시([스프라이트]·[애니메이션]·[사운드])로 해당 하위 에이전트에게 나눠 준다
(애니메이션 고칠 점은 프레임을 그리는 Sprite에게도 간다).
입력: docs/GDD.md (특히 03 디자인 컨셉), docs/ASSET_LIST.md, data/원본리소스_DB.json, data/concept/ 컨셉 아트
출력: output/design_out/ 의 디자인 파일(PNG, WAV)과 design_manifest.json. 형식 맞춤은 Publisher가 맡는다.
"""
from __future__ import annotations

import shutil
import time
from concurrent.futures import ThreadPoolExecutor

from .contract import check_manifest, load_contract
from .designer_animation import AnimationDesignerAgent
from .designer_sound import SoundDesignerAgent
from .designer_sprite import SpriteDesignerAgent
from .util import Paths, log, read, write_json

TAGS = {"sprite": "[스프라이트]", "animation": "[애니메이션]", "sound": "[사운드]"}


def split_feedback(feedback: str | None) -> dict:
    """QA 고칠 점을 하위 에이전트별로 나눈다. 표시가 없는 줄(머리말·Designer QA 규칙)은 Sprite와 Sounds 모두에게"""
    out = {k: [] for k in TAGS}
    if not feedback:
        return {k: "" for k in TAGS}
    head = []
    for line in feedback.splitlines():
        hit = [k for k, t in TAGS.items() if t in line]
        if not hit:
            head.append(line); continue
        for k in hit:
            out[k].append(line)
        if "animation" in hit:
            out["sprite"].append(line)   # 프레임을 그리는 것은 Sprite
    untagged = [ln for ln in head[2:] if ln.strip()]   # Designer QA 규칙 문제 등 표시 없는 줄
    res = {}
    for k in TAGS:
        body = out[k] + (untagged if k in ("sprite", "sound") else [])
        res[k] = "\n".join(head[:2] + body) if body else ""
    return res


class DesignerAgent:
    name = "designer"

    def __init__(self, llm, paths: Paths, use_resource_db: bool = True):
        self.llm = llm
        self.paths = paths
        self.use_resource_db = use_resource_db
        self.sprite = SpriteDesignerAgent(llm, paths)
        self.animation = AnimationDesignerAgent(llm, paths)
        self.sound = SoundDesignerAgent(llm, paths)

    def _context(self) -> str:
        p = self.paths
        parts = [
            "# 기획서 (GDD)\n" + read(p.docs / "GDD.md"),
            "# 공통 에셋 목록 (ASSET_LIST)\n" + read(p.docs / "ASSET_LIST.md"),
        ]
        db = p.data / "원본리소스_DB.json"
        if self.use_resource_db and db.exists():
            parts.append("# 원본 리소스 데이터베이스 (원본리소스_DB.json)\n" + read(db))
        return "\n\n".join(parts)

    def run(self, feedback: str | None = None, round_no: int = 1) -> dict:
        """feedback: Designer QA(와 Sprite·Animation·Sounds QA)가 돌려준 고칠 점 (2번째 차례부터)."""
        t0 = time.time()
        out = self.paths.design_out
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        ctx = self._context()
        contract = load_contract(self.paths.docs / "ASSET_LIST.md")
        fb = split_feedback(feedback)

        with ThreadPoolExecutor(max_workers=2) as ex:   # Sprite ∥ Sounds
            f_sp = ex.submit(self.sprite.run, out, ctx, contract, fb["sprite"], round_no)
            f_so = ex.submit(self.sound.run, out, ctx, fb["sound"], round_no)
            visual, sounds = f_sp.result(), f_so.result()
        manifest = {"generator": "Designer agent (Sprite · Animation · Sounds)", "sprites": visual["sprites"], "images": visual["images"], "sounds": sounds}
        anim = self.animation.run(out, manifest, contract)   # Sprite 다음: 동작의 프레임 순서·빠르기

        problems = check_manifest(contract, manifest) + anim["notes"]
        manifest["problems"] = problems
        write_json(out / "design_manifest.json", manifest)
        for pr in problems:
            log.warning("[Designer] %s", pr)
        log.info("[Designer] 완료: 스프라이트 %d, 이미지 %d, 사운드 %d, 동작 %d (%.1f초)",
                 len(manifest["sprites"]), len(manifest["images"]), len(manifest["sounds"]), len(anim["animations"]), time.time() - t0)
        return manifest
```

### `stairs_agents/contract.py`

```python
"""docs/ASSET_LIST.md 의 에셋 ID, 변형, 애니메이션 이름을 읽어 세 에이전트가 같은 기준으로 검사하게 한다."""
from __future__ import annotations

import re
from pathlib import Path


def _rows(md: str, header_start: str) -> list[list[str]]:
    """header_start 로 시작하는 표의 본문 행을 돌려준다."""
    lines = md.splitlines()
    out, inside = [], False
    for ln in lines:
        if ln.startswith("| " + header_start):
            inside = True
            continue
        if inside:
            if ln.startswith("|---"):
                continue
            if not ln.startswith("|"):
                break
            out.append([c.strip() for c in ln.strip("|").split("|")])
    return out


def load_contract(asset_list: Path) -> dict:
    md = Path(asset_list).read_text(encoding="utf-8")
    sheets = {}
    for aid, variants, anims, *_ in _rows(md, "에셋 ID | 변형"):
        sheets[aid] = {
            "variants": [v.strip() for v in variants.split(",")],
            "animations": [a.strip() for a in anims.split(",")],
        }
    images = [r[0] for r in _rows(md, "에셋 ID | 내용과")]
    sounds = {r[0]: r[1] == "예" for r in _rows(md, "에셋 ID | 반복")}
    if not sheets or not images or not sounds:
        raise ValueError("ASSET_LIST.md 에서 표를 읽지 못했습니다.")
    return {"sheets": sheets, "images": images, "sounds": sounds}


def check_manifest(contract: dict, manifest: dict) -> list[str]:
    """Designer 매니페스트가 계약을 모두 덮는지 검사하고 문제 목록을 돌려준다."""
    problems = []
    for aid, c in contract["sheets"].items():
        s = manifest.get("sprites", {}).get(aid)
        if not s:
            problems.append(f"스프라이트 없음: {aid}")
            continue
        for v in c["variants"]:
            if v not in s["variants"]:
                problems.append(f"{aid}: 변형 없음 {v}")
        for a in c["animations"]:
            if a not in s["animations"]:
                problems.append(f"{aid}: 애니메이션 없음 {a}")
    for aid in contract["images"]:
        if aid not in manifest.get("images", {}):
            problems.append(f"이미지 없음: {aid}")
    for aid in contract["sounds"]:
        if aid not in manifest.get("sounds", {}):
            problems.append(f"사운드 없음: {aid}")
    return problems
```
