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
