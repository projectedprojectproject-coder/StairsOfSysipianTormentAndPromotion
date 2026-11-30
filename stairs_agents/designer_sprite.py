"""Designer › Sprite 에이전트 (스프라이트 시트).

역할: 사람·물건·계단·HUD의 스프라이트 시트와 배경 이미지를 설계하고 PNG로 그린다. 사람은 현실의 사람처럼(머리 하나·목·팔 둘·손 둘·다리 둘),
      물건은 현실의 물건처럼(모양 비율·바닥·받침·색) 그린다. 확인은 Sprite QA(qa_sprite.py)가 한다.
입력: docs/GDD.md, docs/ASSET_LIST.md, data/원본리소스_DB.json, 컨셉 참고 격자(concept.py)
출력: output/design_out/ 의 시트 PNG·배경 PNG, _spec_sprites.json, _spec_images.json
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from . import concept, render
from .util import extract_json, load_prompt, log, write_json


class SpriteDesignerAgent:
    name = "designer"          # 응답 기록·재생 파일 이름 (replay/designer_sprite_*.txt, designer_images.txt)
    role = "Sprite"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, out, ctx: str, contract: dict, feedback: str = "", round_no: int = 1) -> dict:
        sfx = f"_r{round_no}" if round_no > 1 else ""
        fb = ("\n\n" + feedback) if feedback else ""
        system = load_prompt(self.paths, "designer_sprites")
        refs = concept.extract_regions(self.paths.out / "concept_refs")
        if refs:
            log.info("[Designer/Sprite] 컨셉 참고 스프라이트 %d개를 요청에 붙임", len(refs["regions"]))

        def ask_sheet(aid):
            c = contract["sheets"][aid]
            req = (f"이번 요청에서는 sheet '{aid}' 하나만 설계하라. 변형: {', '.join(c['variants'])}. "
                   f"애니메이션: {', '.join(c['animations'])}. 출력 JSON에는 palette와 sheets.{aid}만 넣는다. "
                   "사람은 현실의 사람과 같은 몸(머리 하나, 목, 팔 둘과 손 둘은 어깨에서, 다리 둘)으로, 물건은 현실의 물건과 같은 모양 비율로 그린다.")
            ref = concept.ref_text(refs, aid)
            if ref:
                req = ref + "\n\n" + req
            return aid, extract_json(self.llm.complete(self.name, f"sprite_{aid}{sfx}", system, ctx + "\n\n" + req + fb))

        def ask_images():
            req = "이번 요청에서는 images만 설계하라: " + ", ".join(contract["images"]) + ". 출력 JSON에는 images만 넣는다."
            ref = concept.ref_text(refs, "__images__")
            if ref:
                req = ref + "\n\n" + req
            return extract_json(self.llm.complete(self.name, "images" + sfx, system, ctx + "\n\n" + req + fb))

        log.info("[Designer/Sprite] 스프라이트 %d종과 이미지 설계를 동시에 요청", len(contract["sheets"]))
        with ThreadPoolExecutor(max_workers=8) as ex:
            f_sheets = [ex.submit(ask_sheet, aid) for aid in contract["sheets"]]
            f_images = ex.submit(ask_images)
            sheet_specs = [f.result() for f in f_sheets]
            image_spec = f_images.result()
        write_json(out / "_spec_sprites.json", {aid: sp for aid, sp in sheet_specs})
        write_json(out / "_spec_images.json", image_spec)
        sprites = {aid: render.render_sheet(aid, sp["sheets"][aid], sp.get("palette", {}), out) for aid, sp in sheet_specs}
        images = {aid: render.render_image(aid, spec, out) for aid, spec in image_spec["images"].items()}
        return {"sprites": sprites, "images": images}
