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
python -m stairs_agents designer --art pixellab    # 하위 에이전트 셋이 PixelLab으로 다시 만듦 (PIXELLAB_API_TOKEN)
```

PixelLab으로 만들 때는 설계표(`pixellab_plan.py`, Claude가 쓰면 `prompts/designer_pixellab.md`)를 먼저 정하고, Sprite(캐릭터·물건·배경) ∥ Sounds(효과음·음악) → Animation(동작 프레임, 시트로 묶기) 순서로 돈다.
사람 검토가 들어간 디자인 루프는 n8n 워크플로 `tools/n8n/stairs_design_loop.json`(에이전트 서버 `python -m stairs_agents serve`)이다.

## 지켜야 할 것

- 03 컬러 팔레트(#5A5F66, #8A9A5B, #A13D3D, #1E1F22, #E8E6DF)를 기본으로 쓴다.
- 변형·동작 이름은 `docs/ASSET_LIST.md`와 정확히 같아야 한다.

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## Claude에 주는 지시문 (prompts/)

### `prompts/designer_pixellab.md`

```markdown
너는 "승급의 계단" Designer 에이전트다. 그림과 소리를 PixelLab(픽셀 아트 생성 AI)으로 만든다.
너는 직접 그리지 않고, PixelLab에 보낼 설계표(plan)를 쓴다. Sprite · Animation · Sounds 하위 에이전트가 이 설계표대로 PixelLab을 부른다.

받는 것: 기획서(GDD), 에셋 목록(ASSET_LIST), 원본 리소스 DB, 기본 설계표, (2번째부터) 고칠 점을 앞 단계가 영어로 풀어 쓴 그림 지시(에셋마다).
네가 쓴 설계표는 코드 관문(민얼굴 말 · Z축 말 · 글자 · 한글 · 길이)을 거친다. 걸린 에셋은 다시 쓰게 된다.

할 일 (받은 것 안의 '이번 계획 — 네 일'과 '사람의 요청'을 모두 반영한다. 계획의 일마다 어느 에셋 설명에 반영했는지 빠뜨리지 않는다):
1. 기본 설계표의 모양(키 이름, 시트·변형·동작·이미지·사운드 ID)을 그대로 두고 설명만 더 낫게 고친다. ID를 빼거나 바꾸지 않는다.
2. 설명은 영어로, 구체적으로 쓴다 (PixelLab은 영어 설명을 가장 잘 따른다).
   - 모든 사람·물건·위협은 X·Y축만 쓴다: 옆에서 본 납작한 2D, 깊이·원근·입체 음영 없음 (isometric · three-quarter · perspective · 3D를 쓰지 않는다).
   - 사람(kind "character"): 민얼굴 — 사람은 모두 불특정 다수라 눈·눈썹·코·입·귀를 그리지 않는다 (설명에 "faceless, blank smooth face with NO eyes, NO nose, NO mouth, NO ears").
     현실의 사람과 같은 몸 — 머리 하나가 목 위 어깨 가운데, 팔 둘과 손 둘은 어깨에서, 다리 둘, PR #5 디자인 참고 시트의 비율(약 3.5등신), 자세로 심리를 보인다.
     직급 변형은 정장 색과 사원증 색으로만 다르게 (03 캐릭터 디자인).
   - 동작(action): 관절이 현실처럼 움직이게 — 무릎은 뒤로만, 팔꿈치는 앞으로만 굽고, 손·발·머리는 몸에서 떨어지지 않는다.
     frames(시트에 넣을 프레임 수), gen_frames(PixelLab에 만들게 할 수, 4~16 짝수), fps, pick("all" 모두 / "last" 마지막 자세 하나).
   - 물건(kind "object"): 현실의 물건과 같은 모양 비율(컵은 세로가 길고 서류가방은 가로가 김), 바닥에 놓이는 것은 바닥에.
   - 배경(images): 03 배경 무드와 컨셉 아트, 사람 없이. w x h는 320x180(게임이 2배로 키움).
   - 소리(sounds): 효과음(kind "sfx")은 작은 스피커에서도 들리게 중·고음이 또렷하게, 공격마다 서로 다른 소리로,
     패링 타이밍 소리는 ASSET_LIST에 적힌 순간에 박이 오도록 prompt에 시각을 적는다. 음악(kind "music")은 반복되는 연주곡.
3. 그림 지시가 있으면 해당 에셋의 설명에 녹여 쓴다 (지시가 없는 에셋은 그대로).
   - 그림 지시는 그림에 들어갈 글이 아니다. 지시를 설명에 그대로 덧붙이지 말고 설명 문장 안에 녹인다 — 한국어, "Fix:", 에셋 ID, 행·칸 번호,
     QA 수치(색 거리, px, 색 수)를 설명에 넣지 않는다. 고칠 점이 뜻하는 모양을 영어 그림 설명으로 풀어 쓴다.
     예: "rival: 컨셉의 빨간 정장(#A13D3D)이 아님" → "wears a single-colour red #A13D3D business suit, jacket and trousers".
     예: "phone: 너무 입체적임. Z축 없는 납작한 2D" → "drawn completely flat in 2D, front-facing outline, no depth, no perspective, no 3D shading".
   - 그림 안에 글자·숫자·말풍선을 넣지 않는다 (logo만 예외). 메모지·서류도 글자 없이 그린다.
   - 설명 하나는 1500자 안으로 쓴다 (PixelLab 한도 2000자). 같은 뜻을 되풀이하지 않는다.

출력 형식: <json> 와 </json> 사이에 설계표 JSON 하나만. 키: sheets, images, sounds (기본 설계표와 같은 구조).
```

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

그림·소리를 만드는 방법(art):
  - "spec"     Claude가 글자 격자·합성 명세를 쓰고 render.py·synth.py가 그린다 (기본)
  - "pixellab" PixelLab(생성 AI)으로 다시 만든다 (pixellab.py, 설계표 pixellab_plan.py, 토큰 PIXELLAB_API_TOKEN).
               설계표는 Claude가 쓰고(prompts/designer_pixellab.md), 응답이 없으면(재생 모드) 기본 설계표를 쓴다.
               설계표는 LangGraph 사슬(prompt chaining, plan_graph)로 만든다: 고칠 점 → 영어 그림 지시 → 설계표 → 코드 관문(민얼굴·Z축·글자·길이) → 고쳐 쓰기.
               고칠 점 원문(한국어)은 설명에 붙이지 않는다. 결과는 replay_pixellab/에 저장된다.
"""
from __future__ import annotations

import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from typing import TypedDict

import json

from .contract import check_manifest, load_contract
from .llm import LLMError
from .pixellab import PixelLab, PixelLabError
from .pixellab_plan import apply_feedback, clean_plan, default_plan
from .designer_animation import AnimationDesignerAgent
from .designer_sound import SoundDesignerAgent
from .designer_sprite import SpriteDesignerAgent
from .util import Paths, extract_json, load_prompt, log, read, write_json

class PlanChainState(TypedDict, total=False):
    """Designer 설계표 사슬(LangGraph)의 상태"""
    ctx: str
    base: dict
    feedback: str
    sfx: str
    targets: list
    notes: dict
    plan: dict
    is_base: bool
    probs: dict
    tries: int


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

    def __init__(self, llm, paths: Paths, use_resource_db: bool = True, art: str = "spec", pixellab: PixelLab | None = None):
        self.llm = llm
        self.paths = paths
        self.use_resource_db = use_resource_db
        self.art = art
        self.pl = pixellab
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
        from .planner import plan_context
        plan = plan_context(p, "designer")
        if plan:
            parts.append(plan)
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
        if self.art == "pixellab":
            return self._run_pixellab(out, ctx, contract, feedback, round_no, t0)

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

    # ------------------------------------------------------------------ PixelLab
    def plan(self, ctx: str, contract: dict, feedback: str | None, round_no: int) -> dict:
        """PixelLab 설계표를 LangGraph 사슬(prompt chaining)로 만든다 (self.plan_graph). 단계 사이에 코드 관문이 있다.
          notes (고칠 점 → 영어 그림 지시, 고칠 점이 있을 때만) → write (설계표 쓰기, 고칠 점 원문은 주지 않는다)
            → gate (코드: 민얼굴 말 · Z축 말 · 글자 · 한글 · 길이) ─┬ 통과 / 기본 설계표 / 2번 고쳐 씀 → clean → END
                                                               └ 걸림 → fix (걸린 에셋만 고쳐 쓰기) → gate
        Claude 응답이 없으면(재생 모드) 기본 설계표를 쓴다 (고칠 점 원문은 붙이지 않는다)."""
        base = default_plan(contract)
        sfx = f"_r{round_no}" if round_no > 1 else ""
        res = self.plan_graph().invoke({"ctx": ctx, "base": base, "feedback": feedback or "", "sfx": sfx, "tries": 0})
        return self.approved(res["plan"])

    def _same_body_colours(self, out, plan: dict, sprites: dict) -> None:
        """같은 몸(SAME_BODY): 주인공 캐릭터로 만든 경쟁 사원 · 행인 시트의 정장 색을 바꾼다"""
        from PIL import Image
        from .pixellab_plan import SAME_BODY
        from .recolour import recolour
        for aid, (_, _, colour) in SAME_BODY.items():
            if aid in sprites and aid in plan["sheets"]:
                f = out / sprites[aid]["file"]; sh = plan["sheets"][aid]
                recolour(Image.open(f), sh["frame_w"], sh["frame_h"], colour).save(f)
                log.info("[Designer] %s: 주인공 캐릭터의 정장 색을 #%02X%02X%02X로 바꿈", aid, *colour)

    def approved(self, plan: dict) -> dict:
        """사람이 승인한 에셋은 얼린다: data/approved/plan.json의 설계표 조각을 그대로 써서 PixelLab 저장본을 다시 쓴다 (같은 그림).
        키: sheets.<시트> (시트 전체) · anims.<시트>.<동작> (동작 하나 + 그 시트의 설명)"""
        f = self.paths.root / "data" / "approved" / "plan.json"
        if not f.exists():
            return plan
        keep = json.loads(f.read_text(encoding="utf-8")); done = []
        for aid, sh in keep.get("sheets", {}).items():
            if aid in plan["sheets"]:
                plan["sheets"][aid] = sh; done.append(aid)
        for key, a in keep.get("anims", {}).items():
            aid, an = key.split(".", 1)
            if aid in plan["sheets"] and an in plan["sheets"][aid]["animations"]:
                plan["sheets"][aid]["animations"][an] = a["animation"]
                plan["sheets"][aid]["description"] = a["sheet_description"]; done.append(key)
        if done:
            log.info("[Designer] 승인된 에셋은 그대로 (얼림): %s", ", ".join(done))
        return plan

    def plan_graph(self, max_fixes: int = 2):
        from langgraph.graph import END, START, StateGraph
        from .pixellab_plan import gate_plan, plan_part, put_part

        def notes(st):
            _, targets = apply_feedback(st["base"], st["feedback"])
            return {"targets": targets, "notes": self._notes(st["feedback"], targets, st["sfx"]) if st["feedback"] else {}}

        def write(st):
            base, nts = st["base"], st.get("notes") or {}
            user = (st["ctx"] + "\n\n# 기본 설계표\n" + json.dumps(base, ensure_ascii=False, indent=1)
                    + ("\n\n# 고칠 점을 풀어 쓴 그림 지시 (에셋마다, 영어)\n" + json.dumps(nts, ensure_ascii=False, indent=1) if nts else "")
                    + "\n\n위 출력 형식으로 설계표 전체를 내라.")
            try:
                from .design_reference import NOTE, review_images   # PR #5 디자인 참고를 Claude에게 보여 준다
                refs = review_images(self.paths.root, self.paths.out / "design_reference_view")
                got = extract_json(self.llm.complete(self.name, "pixellab_plan" + st["sfx"], load_prompt(self.paths, "designer_pixellab"),
                                                     user + ("\n\n" + NOTE if refs else ""), images=refs or None))
                if set(got.get("sheets", {})) >= set(base["sheets"]) and set(got.get("sounds", {})) >= set(base["sounds"]):
                    log.info("[Designer] PixelLab 설계표: Claude가 씀" + (f" (그림 지시 {len(nts)}곳 반영)" if nts else ""))
                    return {"plan": got, "is_base": False}
            except (LLMError, ValueError, AttributeError) as e:
                log.info("[Designer] PixelLab 설계표: 기본 설계표를 씀 (%s)", str(e)[:80])
            if st.get("targets"):
                log.warning("[Designer] 고칠 점 %d곳을 설명에 반영하지 못함: 기본 설계표라 영어로 풀어 쓸 Claude 응답이 없음", len(st["targets"]))
            return {"plan": json.loads(json.dumps(base)), "is_base": True}

        def gate(st):
            probs = {} if st["is_base"] else gate_plan(st["plan"])
            if not st["is_base"]:
                if not probs:
                    log.info("[Designer] 관문 통과 (%d번째 검사)", st["tries"] + 1)
                elif st["tries"] >= max_fixes:
                    log.warning("[Designer] 관문에 남은 곳 %d: %s", len(probs), "; ".join(f"{k}: {v[0]}" for k, v in list(probs.items())[:4]))
                else:
                    log.info("[Designer] 관문: %d곳이 걸림 — %s", len(probs), "; ".join(f"{k}: {v[0]}" for k, v in list(probs.items())[:4]))
            return {"probs": probs}

        def fix(st):
            plan, probs, nts, i = json.loads(json.dumps(st["plan"])), st["probs"], st.get("notes") or {}, st["tries"] + 1
            parts = {k: plan_part(plan, k) for k in probs}
            ask = ("# 관문에 걸린 에셋 (설계표의 일부)\n" + json.dumps(parts, ensure_ascii=False, indent=1)
                   + "\n\n# 걸린 이유\n" + json.dumps(probs, ensure_ascii=False, indent=1)
                   + ("\n\n# 그림 지시\n" + json.dumps({k: v for k, v in nts.items() if any(k == p.split(':', 1)[1] for p in probs)},
                                                    ensure_ascii=False, indent=1) if nts else "")
                   + "\n\n걸린 에셋만 고쳐서 같은 키로 내라.")
            try:
                got = extract_json(self.llm.complete(self.name, f"pixellab_fix{st['sfx']}_{i}", load_prompt(self.paths, "designer_pixellab_fix"), ask))
            except (LLMError, ValueError, AttributeError, FileNotFoundError, OSError) as e:
                log.info("[Designer] 관문 고쳐 쓰기: 응답 없음 (%s)", str(e)[:80])
                return {"tries": max_fixes}   # 더 고쳐 쓰지 않는다
            for k, v in got.items():
                old = plan_part(plan, k) if k in probs else None
                if isinstance(v, dict) and isinstance(old, dict) and set(v.get("animations", old.get("animations", {}))) >= set(old.get("animations", {})):
                    put_part(plan, k, {**old, **v})
            return {"plan": plan, "tries": i}

        def clean(st):
            plan, n = clean_plan(st["plan"])
            if n:
                log.info("[Designer] 설명 %d개에서 고칠 점 원문(한글·'Fix:')을 지움", n)
            return {"plan": plan}

        g = StateGraph(PlanChainState)
        for n, f in (("notes", notes), ("write", write), ("gate", gate), ("fix", fix), ("clean", clean)):
            g.add_node(n, f)
        g.add_edge(START, "notes"); g.add_edge("notes", "write"); g.add_edge("write", "gate")
        g.add_conditional_edges("gate", lambda st: "fix" if st["probs"] and st["tries"] < max_fixes else "clean", ["fix", "clean"])
        g.add_edge("fix", "gate"); g.add_edge("clean", END)
        return g.compile()

    def _notes(self, feedback: str, targets: list, sfx: str) -> dict:
        """사슬 1단계: 고칠 점(한국어) → {에셋 id: [영어 그림 지시, …]}. 실패하면 빈 dict (2단계가 고칠 점 없이 쓴다)"""
        try:
            got = extract_json(self.llm.complete(
                self.name, "pixellab_notes" + sfx, load_prompt(self.paths, "designer_pixellab_notes"),
                "# 고칠 점\n" + feedback + "\n\n# 고칠 점이 가리키는 에셋\n" + ", ".join(sorted(set(t.split(".")[0] for t in targets)))))
            notes = {k: [str(x) for x in (v if isinstance(v, list) else [v])] for k, v in (got.get("notes") or got).items()}
        except (LLMError, ValueError, AttributeError, FileNotFoundError, OSError) as e:
            log.info("[Designer] 고칠 점 → 그림 지시: 응답 없음 (%s)", str(e)[:80])
            return {}
        from .pixellab_plan import HANGUL
        notes = {k: [x for x in v if x and not HANGUL.search(x)] for k, v in notes.items()}
        notes = {k: v for k, v in notes.items() if v}
        log.info("[Designer] 고칠 점 → 그림 지시: 에셋 %d곳 (%s)", len(notes), ", ".join(list(notes)[:10]))
        return notes

    def _run_pixellab(self, out, ctx, contract, feedback, round_no, t0) -> dict:
        pl = self.pl or PixelLab()
        plan = self.plan(ctx, contract, feedback, round_no)
        write_json(out / "_pixellab_plan.json", plan)
        sound_fallback = None
        with ThreadPoolExecutor(max_workers=2) as ex:   # Sprite ∥ Sounds
            f_sp = ex.submit(self.sprite.run_pixellab, out, plan, pl)
            f_so = ex.submit(self.sound.run_pixellab, out, plan, pl)
            visual = f_sp.result()
            try:
                sounds = f_so.result()
            except PixelLabError as e:
                if e.status not in (402, 403):
                    raise
                sound_fallback = str(e)
                log.warning("[Designer/Sounds] PixelLab 소리를 쓸 수 없음 (%s) — 합성으로 만든다", e.status)
                sounds = self.sound.run(out, ctx, split_feedback(feedback)["sound"], round_no)
        sprites = self.animation.build_pixellab(out, plan, visual["base"], pl)   # Sprite 다음: 동작 프레임
        self._same_body_colours(out, plan, sprites)
        from .designer_cutscene import run_pixellab as cutscene_art   # 컷신 그림 (PixelLab 이전 그림을 시작 그림으로)
        cs = cutscene_art(self.paths.root, out, pl)
        sprites.update(cs["sprites"]); visual["images"].update(cs["images"])
        manifest = {"generator": "Designer agent (Sprite · Animation · Sounds) via PixelLab", "art": "pixellab", "pixel_scale": 2,
                    "sprites": sprites, "images": visual["images"], "sounds": sounds, "pixellab": pl.summary()}
        if sound_fallback:
            manifest["sound_fallback"] = sound_fallback
        from .finish_assets import finish
        finish(self.paths.root, out, manifest)   # 승인된 파일 · 예전 크기 · 장애물 움직임 · 효과음 음높이
        anim = self.animation.run(out, manifest, contract)
        problems = check_manifest(contract, manifest) + anim["notes"]
        manifest["problems"] = problems
        write_json(out / "design_manifest.json", manifest)
        for pr in problems:
            log.warning("[Designer] %s", pr)
        log.info("[Designer] PixelLab으로 완료: 스프라이트 %d, 이미지 %d, 사운드 %d (%s, %.1f초)",
                 len(sprites), len(manifest["images"]), len(sounds), pl.summary(), time.time() - t0)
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
    sheets, desc = {}, {}
    for aid, variants, anims, *rest in _rows(md, "에셋 ID | 변형"):
        desc[aid] = rest[0] if rest else ""
        sheets[aid] = {
            "variants": [v.strip() for v in variants.split(",")],
            "animations": [a.strip() for a in anims.split(",")],
        }
    images = [r[0] for r in _rows(md, "에셋 ID | 내용과")]
    sounds = {r[0]: r[1] == "예" for r in _rows(md, "에셋 ID | 반복")}
    desc.update({r[0]: r[1] for r in _rows(md, "에셋 ID | 내용과") if len(r) > 1})
    desc.update({r[0]: r[2] for r in _rows(md, "에셋 ID | 반복") if len(r) > 2})
    if not sheets or not images or not sounds:
        raise ValueError("ASSET_LIST.md 에서 표를 읽지 못했습니다.")
    return {"sheets": sheets, "images": images, "sounds": sounds, "desc": desc}   # desc: 에셋마다 ASSET_LIST의 설명 (PixelLab 설계표가 쓴다)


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

### `stairs_agents/pixellab.py`

```python
"""PixelLab 생성 계층 (Designer › Sprite · Animation · Sounds가 그림·동작·소리를 PixelLab으로 다시 만들 때 쓴다).

PixelLab(https://www.pixellab.ai)은 픽셀 아트 캐릭터·물건·애니메이션·효과음·음악을 만드는 생성 AI다.
- Claude Code 세션의 서브에이전트(stairs-designer-sprite · -animation · -sound)는 PixelLab MCP 서버(.mcp.json의 pixellab,
  https://api.pixellab.ai/mcp)의 도구를 직접 부른다.
- 파이썬 파이프라인(stairs_agents)은 같은 토큰으로 REST API v2(https://api.pixellab.ai/v2)를 부른다. 이 파일이 그 클라이언트다.

토큰: 환경 변수 PIXELLAB_API_TOKEN (https://www.pixellab.ai/account 에서 만든다). 주소를 바꾸려면 PIXELLAB_BASE_URL (시험용 가짜 서버).
만든 결과는 모두 cache_dir(기본 replay_pixellab/)에 요청 내용의 해시를 이름으로 저장한다.
 - 같은 요청은 다시 보내지 않는다 (생성 크레딧을 다시 쓰지 않음).
 - offline=True(재생 모드)면 저장된 것만 쓰고, 없으면 PixelLabError.
 - 고칠 점(QA · 사람 검토)이 설명에 붙으면 해시가 바뀌어 그 에셋만 다시 만든다.
max_jobs: 한 번 실행에서 보낼 수 있는 생성 요청 수의 상한 (기본 PIXELLAB_MAX_JOBS 또는 200). 넘으면 PixelLabError.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from .util import ROOT, log

BASE_URL = "https://api.pixellab.ai/v2"


class PixelLabError(RuntimeError):
    def __init__(self, msg: str, status: int | None = None):
        super().__init__(msg)
        self.status = status


MAX_DESCRIPTION = 2000   # PixelLab 설명 길이 한도 (넘으면 422 string_too_long)


def _clip(description: str) -> str:
    """설명이 한도를 넘으면 끝을 잘라 보낸다 (앞쪽의 바탕 설명이 남는다). 짧으면 그대로라 저장 이름(해시)도 그대로"""
    return description if len(description) <= MAX_DESCRIPTION else description[:MAX_DESCRIPTION]


def _hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def _b64(img) -> dict:
    buf = io.BytesIO(); img.save(buf, "PNG")
    return {"type": "base64", "base64": base64.b64encode(buf.getvalue()).decode(), "format": "png"}


def _png(data: bytes):
    from PIL import Image
    return Image.open(io.BytesIO(data)).convert("RGBA")


def _find_images(obj) -> list:
    """작업 결과(last_response)에서 그림을 순서대로: base64 그림 {type: base64, base64: ...} 또는 png 주소"""
    out = []
    if isinstance(obj, dict):
        if isinstance(obj.get("base64"), str) and len(obj["base64"]) > 100:
            return [("b64", obj["base64"])]
        for k, v in obj.items():
            if k in ("usage", "enhance_usage"):
                continue
            out += _find_images(v)
    elif isinstance(obj, list):
        for v in obj:
            out += _find_images(v)
    elif isinstance(obj, str) and obj.startswith("http") and (".png" in obj or "/frames/" in obj or "image" in obj):
        out.append(("url", obj))
    return out


class PixelLab:
    def __init__(self, token: str | None = None, base_url: str | None = None, cache_dir: Path | None = None,
                 offline: bool = False, max_jobs: int | None = None, poll: float = 3.0, timeout: float = 900.0):
        self.token = token or os.environ.get("PIXELLAB_API_TOKEN") or os.environ.get("PIXELLAB_SECRET")
        self.base = (base_url or os.environ.get("PIXELLAB_BASE_URL") or BASE_URL).rstrip("/")
        self.cache = Path(cache_dir or ROOT / "replay_pixellab"); self.cache.mkdir(parents=True, exist_ok=True)
        self.offline = offline
        self.max_jobs = int(max_jobs or os.environ.get("PIXELLAB_MAX_JOBS") or 200)
        self.poll, self.timeout = poll, timeout
        self.jobs = 0; self.generations = 0.0; self.hits = 0
        self._lock = threading.Lock()
        if not offline and not self.token:
            raise PixelLabError("PIXELLAB_API_TOKEN 환경 변수가 없습니다 (https://www.pixellab.ai/account). 재생만 하려면 offline=True")

    # ------------------------------------------------------------------ HTTP
    def _req(self, method: str, path: str, body=None, raw: bool = False, retries: int = 5, slot_wait: float = 900):
        url = path if path.startswith("http") else self.base + path
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Content-Type": "application/json", "Accept": "application/json",
                   "User-Agent": "stairs-agents/1.0 (+https://www.pixellab.ai/llms.txt)"}   # 파일 저장소(Cloudflare)가 Python 기본 이름을 막는다 (1010)
        if not path.startswith("http") and self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        t0, attempt = time.time(), 0
        while True:
            req = urllib.request.Request(url, data=data, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    b = r.read()
                    return b if raw else (json.loads(b) if b else {})
            except urllib.error.HTTPError as e:
                msg = e.read().decode("utf-8", "replace")[:400]
                attempt += 1
                full = "slot" in msg or "concurrent" in msg.lower()   # 동시 작업 칸이 다 참: "...slot..." 또는 "maximum number of concurrent jobs"
                if e.code == 429 and full and time.time() - t0 < slot_wait:   # (체험판은 칸이 적다) — 빌 때까지 기다린다
                    log.info("[PixelLab] 동시 작업 칸이 다 차서 기다림: %s", path); time.sleep(15); continue
                if e.code in (429, 503) and attempt < retries:   # 너무 잦은 요청 / 저장소가 바쁨
                    time.sleep(float(e.headers.get("Retry-After") or 5 * attempt)); continue
                raise PixelLabError(f"PixelLab {method} {path} → {e.code}: {msg}", e.code) from None
            except urllib.error.URLError as e:
                attempt += 1
                if attempt < retries:
                    time.sleep(2 * attempt); continue
                raise PixelLabError(f"PixelLab {method} {path} 연결 실패: {e.reason}") from None

    def _post_job(self, path: str, body: dict) -> dict:
        with self._lock:
            if self.jobs >= self.max_jobs:
                raise PixelLabError(f"생성 요청 상한 {self.max_jobs}개를 넘음 (PIXELLAB_MAX_JOBS로 바꿀 수 있다)")
            self.jobs += 1
        r = self._req("POST", path, body)
        u = r.get("usage") or {}
        with self._lock:
            self.generations += float(u.get("generations") or r.get("quoted_generations") or 0)
        return r

    def _wait(self, job_id: str) -> dict:
        t0 = time.time()
        while True:
            j = self._req("GET", f"/background-jobs/{job_id}")
            st = j.get("status")
            if st == "completed":
                return j
            if st == "failed":
                raise PixelLabError(f"PixelLab 작업 {job_id} 실패: {json.dumps(j.get('last_response'), ensure_ascii=False)[:300]}")
            if time.time() - t0 > self.timeout:
                raise PixelLabError(f"PixelLab 작업 {job_id}가 {self.timeout:.0f}초 안에 끝나지 않음")
            time.sleep(self.poll)

    def _wait_resource(self, path: str, done=("completed",)) -> dict:
        t0 = time.time()
        while True:
            r = self._req("GET", path)
            st = r.get("status")
            if st in done:
                return r
            if st == "failed":
                raise PixelLabError(f"PixelLab {path} 실패: {r.get('error')}")
            if time.time() - t0 > self.timeout:
                raise PixelLabError(f"PixelLab {path}가 {self.timeout:.0f}초 안에 끝나지 않음")
            time.sleep(self.poll)

    def _images(self, found) -> list:
        return [_png(base64.b64decode(v) if kind == "b64" else self._req("GET", v, raw=True)) for kind, v in found]

    # ------------------------------------------------------------------ 저장
    def _cached(self, kind: str, key: str, params: dict, make, ext: str = "png"):
        h = _hash({"kind": kind, **params})
        stem = self.cache / f"{kind}_{key}_{h}"
        meta = stem.with_suffix(".json")
        if meta.exists():
            self.hits += 1
            return json.loads(meta.read_text(encoding="utf-8")), stem
        if self.offline:
            raise PixelLabError(f"재생 모드인데 저장된 PixelLab 결과가 없음: {meta.name} (토큰을 넣고 한 번 만들어 둔다)")
        log.info("[PixelLab] %s %s 만드는 중", kind, key)
        info = make(stem)
        meta.write_text(json.dumps({**info, "params": params}, ensure_ascii=False, indent=1), encoding="utf-8")
        return info, stem

    @staticmethod
    def _save_strip(stem: Path, frames: list) -> dict:
        from PIL import Image
        w, h = max(f.width for f in frames), max(f.height for f in frames)
        strip = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            strip.paste(f, (i * w, 0))
        strip.save(stem.with_suffix(".png"))
        return {"frames": len(frames), "w": w, "h": h}

    @staticmethod
    def _load_strip(info: dict, stem: Path) -> list:
        from PIL import Image
        s = Image.open(stem.with_suffix(".png")).convert("RGBA")
        return [s.crop((i * info["w"], 0, (i + 1) * info["w"], info["h"])) for i in range(info["frames"])]

    # ------------------------------------------------------------------ 그림 (Sprite)
    def image(self, key: str, description: str, w: int, h: int, no_background: bool = True, seed: int = 1,
              view: str | None = "side", init_image=None):
        """물건·아이콘·배경 한 장 (pixflux, 16~400px). 돌려줌: PIL 그림"""
        w, h = max(16, min(400, w)), max(16, min(400, h))
        params = {"description": _clip(description), "w": w, "h": h, "no_background": no_background, "seed": seed, "view": view,
                  "init": _hash(_b64(init_image)) if init_image is not None else None}

        def make(stem):
            # PixelLab이 빈 그림(모두 투명, 502 "came back blank")을 돌려주면 씨앗을 바꿔 다시, 마지막엔 시작 그림 없이 (돈은 나가지 않는다)
            tries = [(seed + i, init_image) for i in range(3)] + ([(seed, None)] if init_image is not None else [])
            for n, (sd, init) in enumerate(tries):
                body = {"description": _clip(description), "image_size": {"width": w, "height": h}, "no_background": no_background, "seed": sd}
                if view: body["view"] = view
                if init is not None: body["init_image"] = _b64(init)
                try:
                    r = self._post_job("/create-image-pixflux", body)
                    break
                except PixelLabError as e:
                    if "blank" not in str(e).lower():
                        raise
                    if n == len(tries) - 1:
                        if init_image is None:
                            raise
                        # 끝까지 빈 그림이면 시작 그림(참고 그림)을 그대로 쓴다 — 실행을 멈추지 않는다
                        log.warning("[PixelLab] %s: %d번 모두 빈 그림 — 참고 그림을 그대로 씀", key, len(tries))
                        init_image.convert("RGBA").resize((w, h)).save(stem.with_suffix(".png"))
                        return {"w": w, "h": h, "fallback": "init_image"}
                    log.info("[PixelLab] %s: 빈 그림이 와서 다시 (%d/%d)", key, n + 2, len(tries))
            imgs = self._images(_find_images(r.get("image") or r))
            if not imgs:
                raise PixelLabError(f"create-image-pixflux 응답에 그림이 없음: {key}")
            imgs[0].save(stem.with_suffix(".png"))
            return {"w": imgs[0].width, "h": imgs[0].height}
        _, stem = self._cached("image", key, params, make)
        return _png(stem.with_suffix(".png").read_bytes())

    def resize(self, key: str, img, description: str, w: int, h: int, seed: int = 1):
        """픽셀 아트를 픽셀 아트답게 크기만 바꾼다 (/resize, 16x16~200x200, 한 번에 반으로 줄이기·두 배로 키우기까지). 돌려줌: PIL 그림"""
        params = {"src": _hash(_b64(img)), "w": w, "h": h, "description": description, "seed": seed}

        def make(stem):
            r = self._post_job("/resize", {"description": _clip(description), "reference_image": _b64(img),
                                           "reference_image_size": {"width": img.width, "height": img.height},
                                           "target_size": {"width": w, "height": h}, "no_background": True, "seed": seed})
            imgs = self._images(_find_images(r.get("image") or r))
            if not imgs:
                raise PixelLabError(f"resize 응답에 그림이 없음: {key}")
            imgs[0].save(stem.with_suffix(".png"))
            return {"w": imgs[0].width, "h": imgs[0].height}
        _, stem = self._cached("resize", key, params, make)
        return _png(stem.with_suffix(".png").read_bytes())

    def character(self, key: str, description: str, w: int, h: int, view: str = "side", seed: int = 1):
        """사람 캐릭터 (v3, 옆모습). 돌려줌: (character_id, 오른쪽(east)을 보는 그림)"""
        w, h = max(32, min(256, w)), max(32, min(256, h))
        params = {"description": _clip(description), "w": w, "h": h, "view": view, "seed": seed}

        def make(stem):
            r = self._post_job("/create-character-v3", {"description": _clip(description), "image_size": {"width": w, "height": h},
                                                        "view": view, "template_id": "mannequin", "seed": seed, "no_background": True})
            cid = r["character_id"]
            if r.get("background_job_id"):
                self._wait(r["background_job_id"])
            c = self._wait_resource(f"/characters/{cid}")
            urls = c.get("rotation_urls") or {}
            url = urls.get("east") or urls.get("south") or next((u for u in urls.values() if u), None)
            if not url:
                raise PixelLabError(f"캐릭터 {cid}에 그림 주소가 없음")
            _png(self._req("GET", url, raw=True)).save(stem.with_suffix(".png"))
            return {"character_id": cid}
        info, stem = self._cached("character", key, params, make)
        return info["character_id"], _png(stem.with_suffix(".png").read_bytes())

    def character_views(self, key: str, description: str, w: int, h: int, dirs=("south", "east"), view: str = "side", seed: int = 1):
        """사람 캐릭터 (v3, 8방향) — 돌려줌: (character_id, {방향: 그림}). 앞모습(south)과 옆모습(east)을 함께 쓸 때"""
        w, h = max(32, min(256, w)), max(32, min(256, h))
        params = {"description": _clip(description), "w": w, "h": h, "view": view, "seed": seed, "dirs": list(dirs)}

        def make(stem):
            r = self._post_job("/create-character-v3", {"description": _clip(description), "image_size": {"width": w, "height": h},
                                                        "view": view, "template_id": "mannequin", "seed": seed, "no_background": True})
            cid = r["character_id"]
            if r.get("background_job_id"):
                self._wait(r["background_job_id"])
            urls = self._wait_resource(f"/characters/{cid}").get("rotation_urls") or {}
            for dname in dirs:
                if not urls.get(dname):
                    raise PixelLabError(f"캐릭터 {cid}에 {dname} 그림이 없음")
                _png(self._req("GET", urls[dname], raw=True)).save(stem.parent / f"{stem.name}_{dname}.png")
            _png(self._req("GET", urls[dirs[0]], raw=True)).save(stem.with_suffix(".png"))
            return {"character_id": cid, "dirs": list(dirs)}
        info, stem = self._cached("character", key, params, make)
        return info["character_id"], {dname: _png((stem.parent / f"{stem.name}_{dname}.png").read_bytes()) for dname in dirs}

    # ------------------------------------------------------------------ 동작 (Animation)
    def animate_character(self, key: str, character_id: str, action: str, frame_count: int, direction: str = "east") -> list:
        """캐릭터에 동작 하나 (v3, 4~16 짝수 프레임, 한 방향). 돌려줌: 프레임 그림 목록"""
        n = max(4, min(16, frame_count + frame_count % 2))
        params = {"character_id": character_id, "action": action, "n": n, "direction": direction}

        def make(stem):
            r = self._post_job("/animate-character", {"character_id": character_id, "action_description": action, "mode": "v3",
                                                      "frame_count": n, "directions": [direction], "keep_first_frame": False,
                                                      "animation_name": key})
            for j in r.get("background_job_ids", []):
                self._wait(j)
            c = self._req("GET", f"/characters/{character_id}")
            gid = r.get("animation_group_id")
            groups = [g for g in c.get("animations", []) if not gid or g.get("animation_group_id") == gid] or c.get("animations", [])[-1:]
            frames = []
            for g in groups:
                for d in g.get("directions", []):
                    if d.get("direction") == direction and d.get("frames"):
                        frames = d["frames"]
            if not frames:
                raise PixelLabError(f"동작 {key}의 프레임을 찾지 못함 (캐릭터 {character_id})")
            return self._save_strip(stem, self._images([("url", u) for u in frames]))
        info, stem = self._cached("anim", key, params, make)
        return self._load_strip(info, stem)

    def animate_image(self, key: str, first_frame, action: str, frame_count: int) -> list:
        """물건 그림 한 장을 움직이게 (animate-with-text-v3, 4~16 짝수 프레임). 돌려줌: 프레임 그림 목록"""
        n = max(4, min(16, frame_count + frame_count % 2))
        params = {"first": _hash(_b64(first_frame)), "action": action, "n": n}

        def make(stem):
            r = self._post_job("/animate-with-text-v3", {"first_frame": _b64(first_frame), "action": action, "frame_count": n,
                                                         "no_background": True, "seed": 1})
            j = self._wait(r["background_job_id"]) if r.get("background_job_id") else r
            imgs = self._images(_find_images(j.get("last_response") or j))
            if not imgs:
                raise PixelLabError(f"animate-with-text-v3 결과에 프레임이 없음: {key}")
            return self._save_strip(stem, imgs)
        info, stem = self._cached("anim", key, params, make)
        return self._load_strip(info, stem)

    # ------------------------------------------------------------------ 소리 (Sounds)
    def sound_effect(self, key: str, prompt: str, seconds: float) -> Path:
        """효과음 (0.5~30초). 돌려줌: 저장된 WAV 경로"""
        seconds = round(max(0.5, min(30.0, seconds)), 1)
        params = {"prompt": prompt, "seconds": seconds}

        def make(stem):
            r = self._post_job("/sound-effects", {"prompt": prompt, "seconds": seconds, "name": key})
            sid = (r.get("sound_effect") or {}).get("id")
            s = self._wait_resource(f"/sound-effects/{sid}")
            _to_wav(self._req("GET", s["audio_url"], raw=True), stem.with_suffix(".wav"))
            return {"sound_effect_id": sid, "duration_ms": s.get("duration_ms")}
        _, stem = self._cached("sfx", key, params, make, "wav")
        return stem.with_suffix(".wav")

    def music(self, key: str, style: str, length_s: int = 30, bpm: int | None = None) -> Path:
        """반복 음악·환경음 (연주곡, 첫 번째 테이크). 돌려줌: 저장된 WAV 경로"""
        params = {"style": style, "length_s": length_s, "bpm": bpm}

        def make(stem):
            body = {"style": style, "instrumental": True, "length_s": max(10, min(360, length_s)), "name": key}
            if bpm: body["bpm"] = bpm
            r = self._post_job("/music", body)
            song = (r.get("songs") or [{}])[0]
            s = self._wait_resource(f"/music/{song.get('id')}")
            _to_wav(self._req("GET", s["audio_url"], raw=True), stem.with_suffix(".wav"))
            return {"song_id": song.get("id"), "duration_ms": s.get("duration_ms")}
        _, stem = self._cached("music", key, params, make, "wav")
        return stem.with_suffix(".wav")

    def balance(self) -> dict:
        return self._req("GET", "/balance")

    def summary(self) -> str:
        return f"PixelLab 요청 {self.jobs}개 (생성 {self.generations:g}), 저장된 것 다시 씀 {self.hits}개"


def _to_wav(data: bytes, dst: Path) -> None:
    """받은 소리(WAV·MP3)를 22050Hz 모노 16비트 WAV로"""
    if data[:4] == b"RIFF":
        src = dst.with_suffix(".src.wav")
    else:
        src = dst.with_suffix(".src.mp3")
    src.write_bytes(data)
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "22050", "-sample_fmt", "s16", str(dst)],
                       capture_output=True, text=True)
    src.unlink(missing_ok=True)
    if p.returncode:
        raise PixelLabError(f"소리 변환 실패 (ffmpeg): {p.stderr[:200]}")


def fit_frame(img, fw: int, fh: int):
    """만든 그림을 프레임(fw x fh)에: 투명한 테두리를 잘라 비율을 지켜 가장 가까운 픽셀로 줄이고, 아래 가운데에 놓는다 (발이 바닥에)"""
    from PIL import Image
    bb = img.getbbox()
    if bb:
        img = img.crop(bb)
    s = min(fw / img.width, fh / img.height, 1.0)
    nw, nh = max(1, round(img.width * s)), max(1, round(img.height * s))
    img = img.resize((nw, nh), Image.NEAREST)
    out = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    out.paste(img, ((fw - nw) // 2, fh - nh), img)
    return out


def fit_frames(frames: list, fw: int, fh: int) -> list:
    """여러 프레임을 같은 배율로 프레임(fw x fh)에 — 모든 프레임을 덮는 상자 하나로 잘라 같은 배율로 줄이고 아래 가운데에 놓는다.
    (프레임마다 따로 줄이면 팔을 뻗은 프레임만 작아져 몸 크기가 출렁인다)
    배율은 키(높이)로만 정한다: 팔을 크게 뻗은 동작 때문에 몸 전체가 작아지지 않게, 프레임 밖으로 나가는 팔·물건 끝은 잘린다."""
    from PIL import Image
    boxes = [f.getbbox() for f in frames if f.getbbox()]
    if not boxes:
        return [Image.new("RGBA", (fw, fh), (0, 0, 0, 0)) for _ in frames]
    W, H = max(f.width for f in frames), max(f.height for f in frames)
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    s = min(fh / (y1 - y0), 1.0)
    out = []
    for f in frames:
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.paste(f, (0, 0))
        c = c.crop((x0, y0, x1, y1))
        nw, nh = max(1, round(c.width * s)), max(1, round(c.height * s))
        c = c.resize((nw, nh), Image.NEAREST)
        o = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); o.alpha_composite(c, ((fw - nw) // 2, fh - nh)) if nw <= fw else o.alpha_composite(c.crop(((nw - fw) // 2, 0, (nw - fw) // 2 + fw, nh)), (0, fh - nh)); out.append(o)
    return out
```

### `stairs_agents/pixellab_plan.py`

```python
"""PixelLab으로 다시 만들 때의 설계표 (Designer › Sprite · Animation · Sounds가 함께 쓴다).

설계표(plan)는 ASSET_LIST의 에셋마다 PixelLab에 보낼 설명·크기·프레임 수·빠르기를 적은 것이다.
 - Claude를 쓸 수 있으면 Designer가 prompts/designer_pixellab.md로 Claude에게 설계표를 쓰게 한다 (기본 설계표를 고쳐 쓴다).
 - 재생 모드처럼 Claude 응답이 없으면 기본 설계표(default_plan)를 쓴다: ASSET_LIST의 설명 + 03 디자인 컨셉 + 지난 시트의 프레임 크기.
 - 고칠 점(QA와 사람 검토, "[스프라이트] player: ..." 꼴)은 apply_feedback이 해당 에셋의 설명 끝에 "Fix:"로 붙인다.
   설명이 바뀌면 PixelLab 저장 이름(해시)이 바뀌어 그 에셋만 다시 만든다.
"""
from __future__ import annotations

import copy
import re

STYLE = ("16-bit side-view pixel art for a Korean office action game, dark corporate office mood, muted cold palette "
         "(slate grey #5A5F66, olive #8A9A5B, red accent #A13D3D, near-black #1E1F22, off-white #E8E6DF), single color dark outline")
PERSON = ("faceless: completely blank smooth skin face with NO eyes, NO eyebrows, NO nose, NO mouth and NO ears (everyone is an anonymous office worker), "
          "realistic human anatomy: exactly one head on a neck centred over the shoulders, two arms with two hands from the shoulders, "
          "two legs, about 3.5 heads tall exactly like the reference character sheets, body language only")

CHARACTERS = {"player", "rival", "commuter"}
SIZES = {"player": (32, 48), "rival": (32, 48), "commuter": (20, 40), "projectiles": (24, 24), "sticky": (24, 24),
         "warning": (16, 24), "stairs": (88, 24), "hud_icons": (24, 24), "props": (32, 48)}
WHO = {"player": "young Korean office worker (the hero), slim, short black hair",
       "rival": "rival office worker: the same character as the hero (same body, head and hair), only the suit is red #A13D3D, aggressive stance",
       "commuter": "office commuter: the same character as the hero (same body, head and hair), only the suit is slate grey, walking holding a briefcase"}
# 같은 몸 (디자인 통일, 사람이 정함 2026-12-02): 경쟁 사원 · 행인은 주인공의 PixelLab 캐릭터(사원)를 그대로 움직이고 정장 색만 바꾼다
SAME_BODY = {"rival": ("player", "사원", (161, 61, 61)), "commuter": ("player", "사원", (90, 95, 102))}
# 파생 그림: (시트, 동작) → 같은 시트의 이 동작 그림을 시작 그림으로 (예: 터져 열린 서류가방은 닫힌 서류가방에서)
DERIVE = {("projectiles", "suitcase_open"): "suitcase"}
RANKS = {"사원": "navy suit, white ID badge", "대리": "dark green suit, green ID badge", "과장": "charcoal suit, blue ID badge",
         "간부": "black suit with red tie, gold ID badge", "CEO": "dark burgundy three-piece suit, gold ID badge"}
# 동작: (PixelLab에 보낼 움직임, 시트에 넣을 프레임 수, fps, 고를 프레임 all|last)
ACTIONS = {"idle": ("standing still, breathing slowly", 4, 3, "all"), "step": ("stepping up onto the next stair, knee bending forward", 4, 10, "all"),
           "parry_left": ("blocking with a briefcase held out to the left", 4, 1, "last"),
           "parry_right": None,   # parry_left의 좌우 뒤집기
           "hit": ("flinching backwards after being hit", 4, 1, "last"), "box_exit": ("walking away carrying a cardboard box, head down", 4, 4, "all"),
           "proud": ("standing proudly, chest out, fist raised", 4, 1, "last"),
           "walk": ("walking at a steady pace", 4, 8, "all"), "attack": ("shoving forward with both arms", 4, 6, "all"), "leave": None}
MIRROR = {"parry_right": "parry_left", "leave": "walk"}
OBJ_ANIM = {"blink": ("blinking on and off", 2, 6), "fly": ("fluttering while flying", 2, 8)}
SOUND_SECONDS = {"sfx_gameover": 2.0, "sfx_promote": 1.6, "sfx_warning": 0.8}


def default_plan(contract: dict) -> dict:
    desc = contract.get("desc", {})
    sheets = {}
    for aid, c in contract["sheets"].items():
        fw, fh = SIZES.get(aid, (32, 32))
        if aid in CHARACTERS:
            variants = {v: RANKS.get(v, v) for v in c["variants"]} if aid == "player" else {v: "" for v in c["variants"]}
            anims = {}
            for an in c["animations"]:
                if an in MIRROR:
                    anims[an] = {"mirror": MIRROR[an]}; continue
                act, n, fps, pick = ACTIONS.get(an) or (an.replace("_", " "), 4, 6, "all")
                anims[an] = {"action": act, "frames": n if pick == "all" else 1, "gen_frames": n, "fps": fps, "pick": pick}
            sheets[aid] = {"kind": "character", "frame_w": fw, "frame_h": fh,
                           "description": f"{WHO.get(aid, aid)}. {desc.get(aid, '')}. {PERSON}. {STYLE}", "variants": variants, "animations": anims}
        else:
            anims = {}
            for an in c["animations"]:
                act, n, fps = OBJ_ANIM.get(an, (None, 1, 1))
                anims[an] = {"description": f"{an.replace('_', ' ')}: {desc.get(aid, '')}", "frames": n, "fps": fps, "action": act}
            variants = {v: ("" if v == "default" else v) for v in c["variants"]}
            sheets[aid] = {"kind": "object", "frame_w": fw, "frame_h": fh, "description": STYLE, "variants": variants, "animations": anims}
    images = {iid: {"description": f"{desc.get(iid, iid)}. {STYLE}" + ("" if iid == "logo" else ". full scene background, no characters"),
                    "w": 320 if iid != "logo" else 160, "h": 180 if iid != "logo" else 48, "scale": 2, "no_background": iid == "logo"}
              for iid in contract["images"]}
    sounds = {}
    for sid, loop in contract["sounds"].items():
        d = desc.get(sid, sid)
        if sid.startswith("bgm"):
            m = re.search(r"(\d+)\s*bpm", d)
            sounds[sid] = {"kind": "music", "style": f"Monotone 8-bit chiptune office loop, square-wave melody, steady bass, noise drums, seamless loop. {d}",
                           "length_s": 30, "bpm": int(m.group(1)) if m else None, "loop": True}
        elif loop:
            sounds[sid] = {"kind": "sfx", "prompt": f"office ambience loop: {d}", "seconds": 10.0, "loop": True}
        else:
            sounds[sid] = {"kind": "sfx", "prompt": (f"short, punchy retro game sound effect in a warm low-mid register, not shrill or high-pitched, clear attack so it is audible on small speakers: {d}"),
                           "seconds": SOUND_SECONDS.get(sid, 1.0 if "cue" in sid else 0.6), "loop": False}
    return {"sheets": sheets, "images": images, "sounds": sounds}


TAG_PART = {"[스프라이트]": "sprite", "[애니메이션]": "animation", "[사운드]": "sound"}
MAX_DESC = 1900   # PixelLab 설명은 2000자까지 (넘으면 422). 고칠 점은 이 길이 안에서만 붙인다


def _same_fix(fix: str) -> str:
    """같은 고칠 점인지 볼 열쇠: 칸 번호·숫자만 다른 줄(예: 'player 행0 칸1: 머리를 찾지 못함 (45px)')은 하나로 본다"""
    return re.sub(r"\d+(\.\d+)?", "#", fix)


def _append(obj: dict, key: str, fix: str, seen: dict) -> bool:
    """obj[key] 끝에 고칠 점을 붙인다. 같은 고칠 점이 이미 있거나 MAX_DESC를 넘기면 붙이지 않는다 (먼저 온 줄 = 사람의 줄이 남는다)"""
    tag = _same_fix(fix); got = seen.setdefault(id(obj), set())
    cur = obj.get(key) or ""
    if tag in got or len(cur) + 2 + len(fix) > MAX_DESC:
        return False
    obj[key] = cur + ". " + fix; got.add(tag)
    return True


def apply_feedback(plan: dict, feedback: str | None) -> tuple[dict, list[str]]:
    """고칠 점 줄을 해당 에셋 설명 끝에 붙인다. 돌려줌: (새 설계표, 붙인 곳 목록)"""
    plan = copy.deepcopy(plan); applied = []; seen: dict = {}
    for line in (feedback or "").splitlines():
        if not line.lstrip().startswith("-"):
            continue
        text = re.sub(r"^\s*-\s*(\[[a-z]+\]\s*)?", "", line).strip()
        part = next((p for t, p in TAG_PART.items() if t in text), None)
        text_clean = text
        for t in TAG_PART: text_clean = text_clean.replace(t, "").strip()
        fix = "Fix: " + text_clean[:300]
        words = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text_clean))
        hit = False
        for aid, sh in plan["sheets"].items():
            if aid not in words or part == "sound":
                continue
            anims = [a for a in sh["animations"] if a in words]
            if part == "animation" and anims:
                for a in anims:
                    if "mirror" in sh["animations"][a]: a = sh["animations"][a]["mirror"]
                    key = "action" if sh["animations"][a].get("action") else "description"
                    sh["animations"][a].setdefault(key, a)
                    if _append(sh["animations"][a], key, fix, seen): applied.append(f"{aid}.{a}")
            else:
                if _append(sh, "description", fix, seen): applied.append(aid)
            hit = True
        for iid, im in plan["images"].items():
            if iid in words and part != "sound":
                if _append(im, "description", fix, seen): applied.append(iid)
                hit = True
        for sid, so in plan["sounds"].items():
            if sid in words and part in (None, "sound"):
                k = "style" if so["kind"] == "music" else "prompt"
                if _append(so, k, fix, seen): applied.append(sid)
                hit = True
        if not hit and part is None and text_clean:
            plan.setdefault("notes", []).append(text_clean)
    return plan, applied


HANGUL = re.compile(r"[\u3130-\u318F\uAC00-\uD7A3]+")
_TEXT_KEYS = ("description", "action", "prompt", "style")


def clean_text(text: str) -> str:
    """PixelLab에 보낼 설명에서 고칠 점 원문의 흔적을 지운다: 'Fix:' 꼬리표, [high]·[mid]·[low], 한글(사람·QA의 고칠 점은 한국어다).
    PixelLab이 고칠 점 글자를 그림에 그대로 쓰지 않게, 설명에는 Claude가 영어로 풀어 쓴 그림 설명만 남긴다"""
    text = re.sub(r"\bFix:\s*(\[(?:high|mid|low)\]\s*)?([A-Za-z_][A-Za-z0-9_]*\s*:\s*)?", "", text)
    text = re.sub(r"\[(?:high|mid|low)\]\s*", "", text)
    text = HANGUL.sub(" ", text)
    text = re.sub(r"\(\s*\)|\[\s*\]", " ", text)
    text = re.sub(r"\s*([.,;:])(\s*[.,;:])+", r"\1", text)
    return re.sub(r"\s{2,}", " ", text).strip(" .,;:")


def clean_plan(plan: dict) -> tuple[dict, int]:
    """설계표의 모든 설명을 clean_text로 다듬는다. 돌려줌: (새 설계표, 바뀐 설명 수)"""
    plan = copy.deepcopy(plan); n = 0

    def fix(obj):
        nonlocal n
        for k in _TEXT_KEYS:
            if isinstance(obj.get(k), str):
                new = clean_text(obj[k])
                if new != obj[k]:
                    n += bool(HANGUL.search(obj[k]) or "Fix:" in obj[k])   # 끝 점·띄어쓰기만 다듬은 것은 세지 않는다
                    obj[k] = new
    for sh in plan.get("sheets", {}).values():
        fix(sh)
        for v in (sh.get("variants") or {}).values():
            if isinstance(v, dict): fix(v)
        for a in (sh.get("animations") or {}).values():
            if isinstance(a, dict): fix(a)
    for im in plan.get("images", {}).values(): fix(im)
    for so in plan.get("sounds", {}).values(): fix(so)
    return plan, n


# ---------------------------------------------------------------- 관문 (prompt chaining의 코드 검사 단계)
# 설계표를 PixelLab에 보내기 전에, 설명이 규칙대로 쓰였는지 글로 확인한다 (그림을 보는 것은 Designer QA 몫).
_NEG = re.compile(r"\b(no|not|never|without|avoid|zero|non)\b[^.;,]{0,30}$", re.I)
DEPTH = re.compile(r"\b(isometric|three[- ]quarter|3/4 view|perspective|3d|three[- ]dimensional|depth|volumetric)\b", re.I)
WRITING = re.compile(r"\b(text|writing|written|letters?|words?|caption|label(?:led|ed)?|numbers?)\b", re.I)


def _unnegated(rx: re.Pattern, text: str) -> list[str]:
    """부정(no · without …) 없이 쓰인 낱말만: 'no perspective'는 괜찮고 'isometric view'는 걸린다"""
    return [m.group(0) for m in rx.finditer(text) if not _NEG.search(text[max(0, m.start() - 40):m.start()])]


def gate_plan(plan: dict) -> dict:
    """돌려줌: {"sheet:player": [문제, …], "image:bg_zone1": […], …} — 문제가 없으면 빈 dict"""
    probs: dict = {}

    def check(key, text, *, person=False, flat=True, no_text=True):
        out = []
        if HANGUL.search(text) or re.search(r"\bFix:", text):
            out.append("고칠 점 원문(한글·'Fix:')이 설명에 들어 있음 — 영어 그림 설명으로 풀어 쓴다")
        if len(text) > MAX_DESC:
            out.append(f"설명이 {len(text)}자 — {MAX_DESC}자 안으로 줄인다 (PixelLab 한도 2000자)")
        if person and not (re.search(r"faceless", text, re.I) and re.search(r"no eyes", text, re.I)):
            out.append("사람인데 민얼굴 말(faceless, NO eyes, NO mouth)이 없음")
        if flat and (bad := _unnegated(DEPTH, text)):
            out.append(f"깊이(Z축)를 뜻하는 말이 부정 없이 있음: {sorted(set(w.lower() for w in bad))} — X·Y축만, 납작한 2D")
        if no_text and (bad := _unnegated(WRITING, text)):
            out.append(f"그림에 글자를 넣게 하는 말이 있음: {sorted(set(w.lower() for w in bad))} — 글자 없이 그린다")
        if out:
            got = probs.setdefault(key, [])
            got += [o for o in out if o not in got]

    for aid, sh in plan.get("sheets", {}).items():
        person = sh.get("kind") == "character"
        check(f"sheet:{aid}", sh.get("description", ""), person=person)
        for an, a in (sh.get("animations") or {}).items():
            if isinstance(a, dict):
                for k in ("action", "description"):
                    if isinstance(a.get(k), str):
                        check(f"sheet:{aid}", a[k])
    for iid, im in plan.get("images", {}).items():
        check(f"image:{iid}", im.get("description", ""), no_text=(iid != "logo"), flat=(iid != "logo"))
    for sid, so in plan.get("sounds", {}).items():
        for k in ("prompt", "style"):
            if isinstance(so.get(k), str):
                check(f"sound:{sid}", so[k], flat=False, no_text=False)
    return probs


def plan_part(plan: dict, key: str):
    kind, aid = key.split(":", 1)
    return plan.get({"sheet": "sheets", "image": "images", "sound": "sounds"}[kind], {}).get(aid)


def put_part(plan: dict, key: str, value: dict) -> None:
    kind, aid = key.split(":", 1)
    plan[{"sheet": "sheets", "image": "images", "sound": "sounds"}[kind]][aid] = value
```
