"""Designer › Sprite 에이전트 (스프라이트 시트).

역할: 사람·물건·계단·HUD의 스프라이트 시트와 배경 이미지를 설계하고 PNG로 그린다. 사람은 현실의 사람처럼(머리 하나·목·팔 둘·손 둘·다리 둘),
      물건은 현실의 물건처럼(모양 비율·바닥·받침·색) 그린다. 확인은 Sprite QA(qa_sprite.py)가 한다.
입력: docs/GDD.md, docs/ASSET_LIST.md, data/원본리소스_DB.json, 컨셉 참고 격자(concept.py)
출력: output/design_out/ 의 시트 PNG·배경 PNG, _spec_sprites.json, _spec_images.json
PixelLab으로 (art="pixellab"): run_pixellab이 설계표(pixellab_plan)대로 사람은 캐릭터(옆모습, 직급마다 하나),
      물건·아이콘은 그림 한 장씩, 배경은 320x180으로 만들어 2배로 키운다. 동작 프레임은 Animation이 이어서 만든다.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from . import concept, render
from .pixellab import fit_frame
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

    # ------------------------------------------------------------------ PixelLab
    def reference(self, aid: str, an: str, w: int, h: int, variant: str | None = None):
        """사람이 고른 참고 그림: data/reference/<시트>_<변형>_<동작>.png, 없으면 <시트>_<동작>.png
        (PR #5 디자인 참고 data/design_reference에서 잘라 둔 것 — 예: stairs_zone2_cracked.png, projectiles_phone.png).
        있으면 PixelLab에 시작 그림(init_image)으로 보내 그 모양을 따르게 한다. 없으면 None"""
        from PIL import Image
        base = self.paths.root / "data" / "reference"
        f = next((c for c in ([base / f"{aid}_{variant}_{an}.png"] if variant else []) + [base / f"{aid}_{an}.png"] if c.exists()), None)
        if f is None:
            return None
        img = Image.open(f).convert("RGBA")
        if img.size != (w, h):
            img = img.resize((w, h), Image.NEAREST)
        log.info("[Designer/Sprite] 참고 그림을 시작 그림으로 씀: %s.%s ← %s", aid, an, f.name)
        return img

    def run_pixellab(self, out, plan: dict, pl) -> dict:
        """설계표대로 PixelLab에서 바탕 그림을 만든다. 돌려줌: {"base": 시트마다 바탕(캐릭터 id·첫 프레임), "images": 배경 매니페스트}"""
        from PIL import Image
        from .pixellab_plan import DERIVE, SAME_BODY
        jobs, later = {}, []
        with ThreadPoolExecutor(max_workers=6) as ex:
            for aid, sh in plan["sheets"].items():
                fw, fh = sh["frame_w"], sh["frame_h"]
                for v, vdesc in sh["variants"].items():
                    if sh["kind"] == "character" and aid in SAME_BODY and SAME_BODY[aid][0] in plan["sheets"]:
                        continue   # 주인공 캐릭터를 그대로 쓴다 (아래)
                    if sh["kind"] == "character":
                        d = sh["description"] + (f". Outfit: {vdesc}" if vdesc else "")
                        jobs[(aid, v, None)] = ex.submit(pl.character, f"{aid}_{v}", d, fw * 2, fh * 2)
                    else:
                        for an, a in sh["animations"].items():
                            d = f"{a['description']}. {('Variant: ' + vdesc + '. ') if vdesc else ''}{sh['description']}"
                            ref = self.reference(aid, an, fw * 2, fh * 2, v)
                            if ref is None and (aid, an) in DERIVE and DERIVE[(aid, an)] in sh["animations"]:
                                later.append((aid, v, an, d)); continue   # 참고 그림이 없으면 같은 물건 그림에서
                            jobs[(aid, v, an)] = ex.submit(pl.image, f"{aid}_{v}_{an}", d, fw * 2, fh * 2, True, 1, "side", ref)
            for iid, im in plan["images"].items():
                jobs[("__image__", iid, None)] = ex.submit(pl.image, iid, im["description"], im["w"], im["h"], im.get("no_background", False), 1, None)
            res = {k: f.result() for k, f in jobs.items()}
        for aid, v, an, d in later:   # 파생 그림: 같은 시트의 다른 그림을 시작 그림으로 (같은 물건으로 보이게)
            sh = plan["sheets"][aid]; src = DERIVE[(aid, an)]
            log.info("[Designer/Sprite] %s.%s ← %s 그림에서 만든다 (같은 물건)", aid, an, src)
            res[(aid, v, an)] = pl.image(f"{aid}_{v}_{an}", d, sh["frame_w"] * 2, sh["frame_h"] * 2, True, 1, "side", res[(aid, v, src)])
        base, images = {}, {}
        for (aid, v, an), r in res.items():
            if aid == "__image__":
                im = plan["images"][v]; img = r.resize((r.width * im.get("scale", 2), r.height * im.get("scale", 2)), Image.NEAREST)
                img.save(out / f"{v}.png"); images[v] = {"file": f"{v}.png", "w": img.width, "h": img.height}
                continue
            sh = plan["sheets"][aid]; b = base.setdefault(aid, {})
            if an is None:
                cid, img = r
                b[v] = {"character_id": cid, "first": fit_frame(img, sh["frame_w"], sh["frame_h"]), "raw": img}
            else:
                b.setdefault(v, {})[an] = {"first": fit_frame(r, sh["frame_w"], sh["frame_h"]), "raw": r}
        for aid, (src, sv, _) in SAME_BODY.items():   # 같은 몸: 주인공 캐릭터 id와 바탕 그림 (정장 색은 시트를 묶은 뒤 바꾼다)
            if aid in plan["sheets"] and src in base and sv in base[src]:
                sh = plan["sheets"][aid]; raw = base[src][sv]["raw"]
                base[aid] = {v: {"character_id": base[src][sv]["character_id"], "first": fit_frame(raw, sh["frame_w"], sh["frame_h"]), "raw": raw}
                             for v in sh["variants"]}
                log.info("[Designer/Sprite] %s: %s(%s) 캐릭터를 그대로 쓴다 (디자인 통일)", aid, src, sv)
        log.info("[Designer/Sprite] PixelLab 바탕 그림: 시트 %d종, 배경 %d장", len(base), len(images))
        return {"base": base, "images": images}
