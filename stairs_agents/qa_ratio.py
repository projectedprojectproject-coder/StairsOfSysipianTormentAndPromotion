"""Ratio QA 에이전트 (Designer 결과의 게임 속 비율 확인, 사람이 정함 2026-12-02).

봄:
  1. 사람의 머리:몸 비율 — 금기(사람이 정함 2026-12-02): PR #5 디자인 참고 시트의 비율. 사람마다 참고 시트의 옆모습을 같은 방법으로 재서
     ±REF_TOL 안인지 본다 (참고가 없으면 HEADS 범위).
     프레임마다 실루엣 위쪽에서 가장 좁은 줄(목)까지를 머리로 잰다.
  2. 게임 속 크기 — 게임은 같은 시트의 프레임을 늘 같은 자리·크기로 그리므로, 프레임 안에서 그림이 차지하는 비율이 곧 화면 속 크기다.
     계단 · 장애물 · 소품 · 사람이 PixelLab 이전 그림(data/reference/pre_pixellab)과 비교해 너무 크거나 작지 않은지.
  3. 주인공과의 비율 — 물건의 화면 높이 ÷ 주인공 키가 PixelLab 이전 그림의 같은 비율과 맞는지 (물건끼리의 크기 관계).
규칙만으로 판정한다 (Claude를 부르지 않는다). 고칠 점은 [스프라이트] 표시로 Designer › Sprite에게 간다.
출력: output/qa_out/ratio_qa.md, .json
"""
from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

from .qa import QAReport, save

REFERENCE = ("data", "reference", "pre_pixellab")
PEOPLE = ("player", "rival", "commuter")
HEADS = (3.0, 5.0)          # 참고 시트가 없을 때의 키 ÷ 머리 범위
REF_TOL = 0.6               # 참고 시트의 비율과 이만큼 안이면 통과 (잴 때 생기는 오차)
TARGET_HEADS = 3.5   # 참고 시트가 없을 때의 목표 (PR #5 디자인 참고 ≈ 3.5등신)
SIZE_TOL = (0.20, 0.40)     # PixelLab 이전과의 크기 차이: 20% 넘으면 mid, 40% 넘으면 high
SHEETS = ("player", "rival", "commuter", "stairs", "projectiles", "sticky", "warning", "props")


def _frames(sheet, sp: dict):
    """(변형, 동작, 프레임 그림) 목록"""
    fw, fh = sp["frame_w"], sp["frame_h"]
    for v, row in sp["variants"].items():
        for an, a in sp["animations"].items():
            for c in a.get("frames", []):
                yield v, an, sheet.crop((c * fw, row * fh, (c + 1) * fw, (row + 1) * fh))


def rel_size(img) -> tuple[float, float] | None:
    """프레임 안에서 그림이 차지하는 너비 · 높이 비율 (0~1)"""
    bb = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    if not bb:
        return None
    return (bb[2] - bb[0]) / img.width, (bb[3] - bb[1]) / img.height


def heads_tall(img) -> float | None:
    """키 ÷ 머리 높이. 머리 = 실루엣 맨 위부터 목(위쪽 12~45% 사이에서 가장 좁은 줄)까지"""
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    bb = a.getbbox()
    if not bb:
        return None
    top, bot = bb[1], bb[3]; h = bot - top
    if h < 12:
        return None
    px = a.load()
    widths = []
    for y in range(top, bot):
        xs = [x for x in range(img.width) if px[x, y]]
        widths.append(max(xs) - min(xs) + 1 if xs else 0)
    lo, hi = int(h * 0.12), max(int(h * 0.12) + 1, int(h * 0.45))
    head_w = max(widths[:lo + 1] or [0])
    neck = min(range(lo, hi), key=lambda i: (widths[i], i))
    if widths[neck] >= head_w:          # 목이 안 보이면 (머리와 어깨가 붙음) 재지 않는다
        return None
    return h / max(1, neck)


def _load(path: Path):
    from PIL import Image
    return Image.open(path).convert("RGBA")


class RatioQAAgent:
    name = "qa_ratio"

    def __init__(self, llm, paths):
        self.llm, self.paths = llm, paths

    def run(self, round_no: int = 1, assets=None) -> dict:
        t0 = time.time(); rep = QAReport("ratio"); p = self.paths
        man_path = p.design_out / "design_manifest.json"
        if not man_path.exists():
            rep.check("결과물", False, "design_manifest.json 없음", "high", fix="Designer를 먼저 실행한다")
            return save(p, rep, "Ratio QA 보고서", t0)
        man = json.loads(man_path.read_text(encoding="utf-8"))["sprites"]
        ref_dir = p.root.joinpath(*REFERENCE)
        ref = json.loads((ref_dir / "sprite_definition.json").read_text(encoding="utf-8"))["sprites"] if (ref_dir / "sprite_definition.json").exists() else {}

        # 1. 머리:몸
        for aid in PEOPLE:
            sp = man.get(aid)
            if not sp or not (p.design_out / sp["file"]).exists():
                continue
            vals = [x for _, _, f in _frames(_load(p.design_out / sp["file"]), sp) if (x := heads_tall(f))]
            if not vals:
                rep.check(f"{aid} 머리:몸", False, "목을 찾지 못해 머리:몸 비율을 잴 수 없음", "mid", f"[스프라이트] {aid}",
                          "머리와 몸 사이에 목이 보이게 그린다")
                continue
            med = statistics.median(vals); rep.metrics[f"{aid} 키(머리 수)"] = round(med, 2)
            from .design_reference import char_east   # 금기: PR #5 디자인 참고 시트의 비율 (같은 방법으로 잰 값)
            east = char_east(p.root, aid)
            rh = heads_tall(east) if east is not None else None
            if rh:
                rep.metrics[f"{aid} 디자인 참고 키(머리 수)"] = round(rh, 2)
                lo, hi, target, why = rh - REF_TOL, rh + REF_TOL, rh, f"PR #5 디자인 참고 {rh:.1f}등신 ±{REF_TOL}"
            else:
                lo, hi, target, why = HEADS[0], HEADS[1], TARGET_HEADS, f"허용 {HEADS[0]}~{HEADS[1]}등신"
            ok = lo <= med <= hi
            rep.check(f"{aid} 머리:몸", ok, f"키가 머리의 {med:.1f}배 (머리 1 : 몸 {med - 1:.1f}) — 목표 {why}",
                      "high", f"[스프라이트] {aid}",
                      f"{'머리를 작게, 몸통과 다리를 길게' if med < lo else '머리를 조금 크게, 몸을 짧게'} 그려 키를 머리의 {target:.1f}배로 맞춘다 (디자인 참고 시트처럼)")

        # 2. PixelLab 이전과의 게임 속 크기 · 3. 주인공과의 비율
        sizes, ref_sizes = {}, {}
        for aid in SHEETS:
            sp, rp = man.get(aid), ref.get(aid)
            if not sp or not (p.design_out / sp["file"]).exists():
                continue
            new_img = _load(p.design_out / sp["file"])
            ref_img = _load(ref_dir / rp["file"]) if rp and (ref_dir / rp["file"]).exists() else None
            for an in sp["animations"]:
                ns = [s for v, a, f in _frames(new_img, sp) if a == an and (s := rel_size(f))]
                rs = [s for v, a, f in _frames(ref_img, rp) if a == an and (s := rel_size(f))] if ref_img is not None and an in rp["animations"] else []
                if not ns:
                    continue
                nw, nh = statistics.median(s[0] for s in ns), statistics.median(s[1] for s in ns)
                sizes[(aid, an)] = (nw * sp["frame_w"] / max(1, sp["frame_w"]), nh * sp["frame_h"])   # 높이는 새 프레임 픽셀
                if not rs:
                    continue
                rw, rh = statistics.median(s[0] for s in rs), statistics.median(s[1] for s in rs)
                ref_sizes[(aid, an)] = rh * rp["frame_h"]
                for dim, n, r in (("너비", nw, rw), ("높이", nh, rh)):
                    d = n / r - 1 if r else 0
                    sev = "high" if abs(d) > SIZE_TOL[1] else "mid"
                    rep.check(f"{aid}.{an} {dim}", abs(d) <= SIZE_TOL[0],
                              f"게임 속 {dim}가 PixelLab 이전보다 {abs(d):.0%} {'큼' if d > 0 else '작음'} (프레임의 {n:.0%}, 이전 {r:.0%})",
                              sev, f"[스프라이트] {aid}", f"{aid}.{an}을 프레임의 {r:.0%} {dim}로 맞춘다 (PixelLab 이전 그림과 같은 크기)")
        # 주인공 키와의 비율 (화면 속 높이는 프레임 높이 ÷ 밀도로 같은 단위: 새 시트 2배, 이전 4배)
        new_px, ref_px = 2, 4
        hero = sizes.get(("player", "idle")); hero_ref = ref_sizes.get(("player", "idle"))
        if hero and hero_ref:
            for (aid, an), (_, h) in sizes.items():
                if aid == "player" or (aid, an) not in ref_sizes:
                    continue
                now = (h / new_px) / (hero[1] / new_px); before = (ref_sizes[(aid, an)] / ref_px) / (hero_ref / ref_px)
                d = now / before - 1 if before else 0
                rep.check(f"{aid}.{an} : 주인공", abs(d) <= SIZE_TOL[0],
                          f"주인공 키에 대한 높이 비율 {now:.2f} (PixelLab 이전 {before:.2f}, {abs(d):.0%} {'큼' if d > 0 else '작음'})",
                          "high" if abs(d) > SIZE_TOL[1] else "mid", f"[스프라이트] {aid}",
                          f"주인공 키의 {before:.2f}배 높이가 되게 {aid}.{an}의 크기를 맞춘다")
        return save(p, rep, "Ratio QA 보고서", t0)
