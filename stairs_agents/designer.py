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
               고칠 점(QA · 사람 검토)은 해당 에셋 설명에 붙어 그 에셋만 다시 만든다. 결과는 replay_pixellab/에 저장된다.
"""
from __future__ import annotations

import shutil
import time
from concurrent.futures import ThreadPoolExecutor

import json

from .contract import check_manifest, load_contract
from .llm import LLMError
from .pixellab import PixelLab, PixelLabError
from .pixellab_plan import apply_feedback, default_plan
from .designer_animation import AnimationDesignerAgent
from .designer_sound import SoundDesignerAgent
from .designer_sprite import SpriteDesignerAgent
from .util import Paths, extract_json, load_prompt, log, read, write_json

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
        """PixelLab 설계표: Claude가 기본 설계표를 고쳐 쓰고, 응답이 없으면 기본 설계표. 고칠 점은 에셋 설명에 붙인다"""
        base = default_plan(contract)
        plan = base
        try:
            sfx = f"_r{round_no}" if round_no > 1 else ""
            user = (ctx + "\n\n# 기본 설계표\n" + json.dumps(base, ensure_ascii=False, indent=1)
                    + ("\n\n" + feedback if feedback else "") + "\n\n위 출력 형식으로 설계표 전체를 내라.")
            got = extract_json(self.llm.complete(self.name, "pixellab_plan" + sfx, load_prompt(self.paths, "designer_pixellab"), user))
            if set(got.get("sheets", {})) >= set(base["sheets"]) and set(got.get("sounds", {})) >= set(base["sounds"]):
                plan = got
                log.info("[Designer] PixelLab 설계표: Claude가 씀")
        except (LLMError, ValueError, AttributeError) as e:
            log.info("[Designer] PixelLab 설계표: 기본 설계표를 씀 (%s)", str(e)[:80])
        plan, applied = apply_feedback(plan, feedback)
        if applied:
            log.info("[Designer] 고칠 점을 붙인 에셋 %d개: %s", len(applied), ", ".join(applied[:12]))
        return plan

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
        manifest = {"generator": "Designer agent (Sprite · Animation · Sounds) via PixelLab", "art": "pixellab", "pixel_scale": 2,
                    "sprites": sprites, "images": visual["images"], "sounds": sounds, "pixellab": pl.summary()}
        if sound_fallback:
            manifest["sound_fallback"] = sound_fallback
        anim = self.animation.run(out, manifest, contract)
        problems = check_manifest(contract, manifest) + anim["notes"]
        manifest["problems"] = problems
        write_json(out / "design_manifest.json", manifest)
        for pr in problems:
            log.warning("[Designer] %s", pr)
        log.info("[Designer] PixelLab으로 완료: 스프라이트 %d, 이미지 %d, 사운드 %d (%s, %.1f초)",
                 len(sprites), len(manifest["images"]), len(sounds), pl.summary(), time.time() - t0)
        return manifest
