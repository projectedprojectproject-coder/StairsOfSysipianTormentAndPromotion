"""Designer 설계표 사슬(prompt chaining + 코드 관문)과 Planner 나란히 짜기(LLM Parallelization) — 가짜 LLM, 네트워크 없음."""
import json
import threading
import time
from pathlib import Path

from stairs_agents import pixellab_plan as pp
from stairs_agents.contract import load_contract
from stairs_agents.designer import DesignerAgent
from stairs_agents.llm import LLMError
from stairs_agents.planner import LANES, PlannerAgent, concat_drafts, fix_order
from stairs_agents.util import Paths

ROOT = Path(__file__).resolve().parents[1]


def j(obj):
    return "<json>" + json.dumps(obj, ensure_ascii=False) + "</json>"


class FakeLLM:
    """step 이름으로 답을 고른다. 부른 순서와 받은 글을 남긴다"""

    def __init__(self, answers):
        self.answers, self.calls, self.lock = answers, [], threading.Lock()

    def complete(self, agent, step, system, user, images=None):
        with self.lock:
            self.calls.append((step, user, time.time()))
        a = self.answers.get(step)
        if a is None:
            raise LLMError(f"no answer for {step}")
        if callable(a):
            return a(user)
        return a


# ---------------------------------------------------------------- Designer 사슬
def english_plan(base):
    p = json.loads(json.dumps(base))
    for sh in p["sheets"].values():
        sh["description"] = ("office worker, " + pp.PERSON) if sh["kind"] == "character" else "flat 2D office object, no text"
        for a in sh["animations"].values():
            for k in ("action", "description"):
                if isinstance(a.get(k), str):
                    a[k] = "moving"
    for im in p["images"].values():
        im["description"] = "flat 2D office background, no text"
    for so in p["sounds"].values():
        so["prompt" if so["kind"] != "music" else "style"] = "bright retro sound"
    return p


def test_designer_chain_notes_then_plan_then_gate_fix():
    paths = Paths(root=ROOT, out=ROOT / "output")
    base = pp.default_plan(load_contract(ROOT / "docs" / "ASSET_LIST.md"))
    plan = english_plan(base)
    plan["sheets"]["projectiles"]["description"] = "isometric 3D desk phone with a text label"   # 관문에 걸릴 것
    llm = FakeLLM({
        "pixellab_notes_r2": j({"notes": {"rival": ["single-colour red #A13D3D business suit"], "projectiles": ["completely flat 2D, no depth"]}}),
        "pixellab_plan_r2": j(plan),
        "pixellab_fix_r2_1": j({"sheet:projectiles": {**plan["sheets"]["projectiles"], "description": "flat 2D side view desk phone, no depth, no text"}}),
    })
    fb = "# 고칠 점\n- [high] [스프라이트] rival: 컨셉의 빨간 정장이 아님\n- [high] [스프라이트] projectiles: 전화기가 너무 입체적임"
    out = DesignerAgent(llm, paths, art="pixellab").plan("ctx", load_contract(ROOT / "docs" / "ASSET_LIST.md"), fb, 2)
    steps = [c[0] for c in llm.calls]
    assert steps == ["pixellab_notes_r2", "pixellab_plan_r2", "pixellab_fix_r2_1"]
    plan_user = llm.calls[1][1]
    assert "single-colour red" in plan_user and "빨간 정장" not in plan_user      # 2단계는 고칠 점 원문 대신 영어 지시를 받는다
    assert "sheet:projectiles" in llm.calls[2][1] and "sheet:rival" not in llm.calls[2][1]   # 걸린 에셋만 고쳐 쓰기
    assert pp.gate_plan(out) == {}
    texts = [sh["description"] for sh in out["sheets"].values()] + [im["description"] for im in out["images"].values()]
    assert not any("Fix:" in t or pp.HANGUL.search(t) for t in texts)   # 변형 키(사원·대리 …)는 이름이라 괜찮다


def test_designer_chain_without_claude_uses_default_plan():
    paths = Paths(root=ROOT, out=ROOT / "output")
    out = DesignerAgent(FakeLLM({}), paths, art="pixellab").plan("ctx", load_contract(ROOT / "docs" / "ASSET_LIST.md"),
                                                                  "- [high] [스프라이트] rival: 빨간 정장이 아님", 2)
    assert "빨간" not in json.dumps(out, ensure_ascii=False)


def test_gate_catches_depth_text_and_missing_faceless_but_allows_negation():
    p = {"sheets": {"phone": {"kind": "object", "description": "isometric phone with a text label", "animations": {}},
                    "ok": {"kind": "object", "description": "flat phone, no perspective, no 3D shading, no text", "animations": {}},
                    "rival": {"kind": "character", "description": "man in red suit", "animations": {}}},
         "images": {"logo": {"description": "game logo with title text"}}, "sounds": {}}
    probs = pp.gate_plan(p)
    assert set(probs) == {"sheet:phone", "sheet:rival"}
    assert any("깊이" in x for x in probs["sheet:phone"]) and any("글자" in x for x in probs["sheet:phone"])
    assert any("민얼굴" in x for x in probs["sheet:rival"])


# ---------------------------------------------------------------- Planner 나란히 짜기
def task(i, agent, deps=(), title=None):
    return {"id": i, "agent": agent, "title": title or f"{agent} 일", "detail": "기획서 그대로", "done_when": "sprite_qa 통과",
            "depends_on": list(deps), "touches": ["art_quality" if agent.startswith("designer") else "qa"]}


def planner_paths(tmp):
    root = Path(tmp)
    (root / "docs").mkdir(); (root / "prompts").mkdir()
    for f in ("GDD.md", "ASSET_LIST.md"):
        (root / "docs" / f).write_text((ROOT / "docs" / f).read_text(encoding="utf-8"), encoding="utf-8")
    (root / "prompts" / "planner.md").write_text((ROOT / "prompts" / "planner.md").read_text(encoding="utf-8"), encoding="utf-8")
    return Paths(root=root, out=root / "output")


def test_planner_drafts_lanes_in_parallel_then_merges(tmp_path):
    def slow(obj):
        def f(user):
            time.sleep(0.3)
            return j(obj)
        return f
    drafts = {"lane_mechanics": slow({"goal": "g", "tasks": []}),
              "lane_designer": slow({"goal": "g", "tasks": [task("designer-1", "designer_sprite"), task("designer-2", "designer_animation"),
                                                             task("designer-9", "developer")]}),   # 영역 밖 일은 버린다
              "lane_developer": slow({"goal": "g", "tasks": [task("developer-1", "developer", title="버그 고침")]}),
              "lane_publish_qa": slow({"goal": "g", "tasks": [task("publish_qa-1", "publisher"), task("publish_qa-2", "qa")]})}
    merged = {"goal": "합친 계획", "tasks": [task("T1", "designer_sprite"), task("T2", "designer_animation"), task("T3", "developer", title="버그 고침"),
                                          task("T4", "publisher", deps=["T5"]), task("T5", "qa")]}   # 거꾸로 된 순서 → fix_order가 고친다
    seen = {}

    def merge(user):
        seen["user"] = user
        return j(merged)
    llm = FakeLLM({**drafts, "merge": merge})
    t0 = time.time()
    plan = PlannerAgent(llm, planner_paths(tmp_path)).run(request="민얼굴")
    lane_calls = [c for c in llm.calls if c[0].startswith("lane_")]
    assert sorted(c[0] for c in lane_calls) == sorted(f"lane_{k}" for k in LANES)
    starts = [c[2] for c in lane_calls]
    assert max(starts) - min(starts) < 0.25                    # 넷이 동시에 시작 (하나씩이면 0.3초씩 벌어진다)
    assert llm.calls[-1][0] == "merge" and "designer-9" not in seen["user"]
    by = {t["id"]: t for t in plan["tasks"]}
    assert plan["how"] == "parallel"
    assert by["T4"]["depends_on"] == ["T1", "T2", "T3"] and by["T5"]["depends_on"] == ["T4"] and by["T2"]["depends_on"] == ["T1"]


def test_planner_falls_back_to_single_call_and_concat(tmp_path):
    llm = FakeLLM({"plan": j({"goal": "g", "tasks": [task("T1", "designer_sprite")]})})
    plan = PlannerAgent(llm, planner_paths(tmp_path)).run()
    assert plan["how"] == "single" and [t["id"] for t in plan["tasks"]] == ["T1"]
    got = concat_drafts({"designer": {"goal": "a", "tasks": [task("designer-1", "designer_sprite"), task("designer-2", "designer_animation", ["designer-1"])]},
                         "publish_qa": {"goal": "b", "tasks": [task("publish_qa-1", "qa")]}})
    assert [t["id"] for t in got["tasks"]] == ["T1", "T2", "T3"] and got["tasks"][1]["depends_on"] == ["T1"]


def test_fix_order_breaks_cycle_between_publisher_and_qa():
    plan = fix_order({"tasks": [task("T11", "qa", ["T12"]), task("T12", "publisher", ["T11"]), task("T3", "designer_sprite")]})
    by = {t["id"]: t for t in plan["tasks"]}
    assert by["T12"]["depends_on"] == ["T3"] and by["T11"]["depends_on"] == ["T12"]


def test_planner_and_designer_are_langgraph_graphs(tmp_path):
    from langgraph.graph.state import CompiledStateGraph
    pg = PlannerAgent(FakeLLM({}), planner_paths(tmp_path)).graph()
    dg = DesignerAgent(FakeLLM({}), Paths(root=ROOT, out=ROOT / "output"), art="pixellab").plan_graph()
    assert isinstance(pg, CompiledStateGraph) and isinstance(dg, CompiledStateGraph)
    assert {"lane", "collect", "merge", "single", "order"} <= set(pg.get_graph().nodes)
    assert {"notes", "write", "gate", "fix", "clean"} <= set(dg.get_graph().nodes)


def test_designer_gate_loop_stops_after_two_fixes():
    paths = Paths(root=ROOT, out=ROOT / "output")
    contract = load_contract(ROOT / "docs" / "ASSET_LIST.md")
    plan = english_plan(pp.default_plan(contract))
    plan["sheets"]["projectiles"]["description"] = "isometric phone"
    still_bad = j({"sheet:projectiles": {**plan["sheets"]["projectiles"], "description": "isometric phone again"}})
    llm = FakeLLM({"pixellab_plan": j(plan), "pixellab_fix_1": still_bad, "pixellab_fix_2": still_bad, "pixellab_fix_3": still_bad})
    DesignerAgent(llm, paths, art="pixellab").plan("ctx", contract, None, 1)
    assert [c[0] for c in llm.calls] == ["pixellab_plan", "pixellab_fix_1", "pixellab_fix_2"]


def test_reference_image_becomes_pixellab_init_image(tmp_path):
    from PIL import Image
    from stairs_agents.designer_sprite import SpriteDesignerAgent
    (tmp_path / "data" / "reference").mkdir(parents=True)
    Image.new("RGBA", (48, 48), (90, 95, 102, 255)).save(tmp_path / "data" / "reference" / "projectiles_phone.png")
    sp = SpriteDesignerAgent(None, Paths(root=tmp_path, out=tmp_path / "out"))
    assert sp.reference("projectiles", "phone", 48, 48).size == (48, 48)
    assert sp.reference("projectiles", "coffee", 48, 48) is None


# ---------------------------------------------------------------- 디자인 통일 · 파생 그림 · 승인된 에셋 얼리기
def test_recolour_changes_suit_but_not_head():
    from PIL import Image
    from stairs_agents.recolour import recolour
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    for y in range(4, 14):
        for x in range(12, 20):
            img.putpixel((x, y), (214, 150, 110, 255))      # 피부 (머리)
    for y in range(14, 44):
        for x in range(11, 21):
            img.putpixel((x, y), (96, 100, 110, 255))       # 회색 정장
    out = recolour(img, 32, 48, (161, 61, 61))
    r, g, b, _ = out.getpixel((15, 30))
    assert r > g + 40 and r > b + 40                       # 정장은 빨강으로
    assert out.getpixel((15, 8)) == (214, 150, 110, 255)   # 머리는 그대로


class FakePL:
    def __init__(self):
        self.calls = []

    def character(self, key, d, w, h):
        from PIL import Image
        self.calls.append(("character", key)); return f"cid_{key}", Image.new("RGBA", (w, h), (96, 100, 110, 255))

    def image(self, key, d, w, h, no_background=True, seed=1, view="side", init_image=None):
        from PIL import Image
        self.calls.append(("image", key, init_image is not None)); return Image.new("RGBA", (w, h), (120, 80, 40, 255))


def test_same_body_and_derived_briefcase(tmp_path):
    from stairs_agents.designer_sprite import SpriteDesignerAgent
    plan = pp.default_plan(load_contract(ROOT / "docs" / "ASSET_LIST.md"))
    pl = FakePL()
    got = SpriteDesignerAgent(None, Paths(root=tmp_path, out=tmp_path / "out")).run_pixellab(tmp_path, plan, pl)
    chars = [c[1] for c in pl.calls if c[0] == "character"]
    assert chars and all(k.startswith("player_") for k in chars)               # 경쟁 사원 · 행인은 캐릭터를 새로 만들지 않는다
    assert got["base"]["rival"]["default"]["character_id"] == "cid_player_사원"
    assert got["base"]["commuter"]["default"]["character_id"] == "cid_player_사원"
    opened = [c for c in pl.calls if c[0] == "image" and c[1] == "projectiles_default_suitcase_open"]
    assert opened == [("image", "projectiles_default_suitcase_open", True)]     # 닫힌 서류가방 그림에서
    keys = [c[1] for c in pl.calls]
    assert keys.index("projectiles_default_suitcase") < keys.index("projectiles_default_suitcase_open")


def test_approved_assets_are_frozen(tmp_path):
    plan = english_plan(pp.default_plan(load_contract(ROOT / "docs" / "ASSET_LIST.md")))
    (tmp_path / "data" / "approved").mkdir(parents=True)
    keep = {"sheets": {"sticky": {**plan["sheets"]["sticky"], "description": "APPROVED sticky"}},
            "anims": {"projectiles.phone": {"animation": {"description": "APPROVED phone", "frames": 1, "fps": 1, "action": None},
                                            "sheet_description": "APPROVED projectiles"}}}
    (tmp_path / "data" / "approved" / "plan.json").write_text(json.dumps(keep), encoding="utf-8")
    d = DesignerAgent(FakeLLM({}), Paths(root=tmp_path, out=tmp_path / "out"), art="pixellab")
    out = d.approved(json.loads(json.dumps(plan)))
    assert out["sheets"]["sticky"]["description"] == "APPROVED sticky"
    assert out["sheets"]["projectiles"]["animations"]["phone"]["description"] == "APPROVED phone"
    assert out["sheets"]["projectiles"]["description"] == "APPROVED projectiles"
    assert out["sheets"]["props"] == plan["sheets"]["props"]


# ---------------------------------------------------------------- 마무리: 승인된 파일 · 예전 크기 · 장애물 움직임
def test_finish_assets_approved_fit_and_spin(tmp_path):
    from PIL import Image
    from stairs_agents import finish_assets as fa
    root, out = tmp_path / "root", tmp_path / "out"
    (root / "data" / "approved" / "files").mkdir(parents=True); out.mkdir()
    Image.new("RGBA", (100, 30), (200, 0, 0, 255)).save(root / "data" / "approved" / "files" / "logo.png")
    ref = root / "data" / "reference" / "pre_pixellab"; ref.mkdir(parents=True)
    old = Image.new("RGBA", (176, 48), (0, 0, 0, 0))
    for x in range(44, 132):
        for y in range(0, 48):
            old.putpixel((x, y), (120, 150, 80, 255))         # 예전 계단: 칸 가운데 절반
    old.save(ref / "stairs.png")
    (ref / "sprite_definition.json").write_text(json.dumps({"sprites": {"stairs": {"file": "stairs.png", "frame_w": 176, "frame_h": 48,
        "variants": {"zone1": 0}, "animations": {"tile": {"frames": [0]}}}}}), encoding="utf-8")
    Image.new("RGBA", (88, 24), (90, 95, 102, 255)).save(out / "stairs.png")   # 새 계단: 칸 전체
    proj = Image.new("RGBA", (48, 24), (0, 0, 0, 0))
    for x in range(4, 10):
        for y in range(2, 20):
            proj.putpixel((x, y), (255, 255, 255, 255))
    proj.save(out / "projectiles.png")
    man = {"images": {"logo": {"file": "logo.png", "w": 320, "h": 96}}, "sounds": {},
           "sprites": {"stairs": {"file": "stairs.png", "frame_w": 88, "frame_h": 24, "variants": {"zone1": 0}, "animations": {"tile": {"frames": [0], "fps": 1}}},
                       "projectiles": {"file": "projectiles.png", "frame_w": 24, "frame_h": 24, "variants": {"default": 0},
                                       "animations": {"phone": {"frames": [0], "fps": 1}, "suitcase_open": {"frames": [1], "fps": 1}}}}}
    fa.finish(root, out, man)
    assert man["images"]["logo"]["w"] == 100 and (out / "logo.png").exists()
    bb = Image.open(out / "stairs.png").getchannel("A").getbbox()
    assert bb[0] >= 20 and bb[2] <= 68                          # 가운데 절반으로 줄었다
    assert man["sprites"]["projectiles"]["animations"]["phone"]["frames"] == [0, 2]
    assert man["sprites"]["projectiles"]["animations"]["suitcase_open"]["frames"] == [1]
    assert Image.open(out / "projectiles.png").width == 72


def test_ratio_qa_measures_heads_and_size_against_reference(tmp_path):
    from PIL import Image
    from stairs_agents.qa_ratio import RatioQAAgent, heads_tall
    # 머리 8px · 목 2px 좁음 · 몸 32px → 키가 머리의 약 5배
    fig = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    for y in range(6, 14):
        for x in range(12, 20): fig.putpixel((x, y), (214, 150, 110, 255))
    for y in range(14, 16):
        for x in range(15, 17): fig.putpixel((x, y), (214, 150, 110, 255))
    for y in range(16, 46):
        for x in range(10, 22): fig.putpixel((x, y), (90, 95, 102, 255))
    assert 4.0 <= heads_tall(fig) <= 5.5
    root = tmp_path; out = root / "output"; (out / "design_out").mkdir(parents=True)
    ref = root / "data" / "reference" / "pre_pixellab"; ref.mkdir(parents=True)
    big = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    for y in range(4, 44):
        for x in range(4, 44): big.putpixel((x, y), (255, 255, 255, 255))
    big.save(ref / "projectiles.png")
    (ref / "sprite_definition.json").write_text(json.dumps({"sprites": {"projectiles": {"file": "projectiles.png", "frame_w": 48, "frame_h": 48,
        "variants": {"default": 0}, "animations": {"phone": {"frames": [0]}}}}}), encoding="utf-8")
    small = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    for y in range(9, 15):
        for x in range(9, 15): small.putpixel((x, y), (255, 255, 255, 255))   # 이전보다 훨씬 작다
    small.save(out / "design_out" / "projectiles.png")
    (out / "design_out" / "design_manifest.json").write_text(json.dumps({"sprites": {"projectiles": {"file": "projectiles.png", "frame_w": 24, "frame_h": 24,
        "variants": {"default": 0}, "animations": {"phone": {"frames": [0], "fps": 1}}}}}), encoding="utf-8")
    r = RatioQAAgent(None, Paths(root=root, out=out)).run()
    assert r["verdict"] == "fail" and any("projectiles" in i["asset"] and "작음" in i["problem"] for i in r["issues"])


def test_publisher_fill_density_alias_and_reference(tmp_path):
    from PIL import Image
    from stairs_agents.publisher_fill import fill
    root = tmp_path; assets = root / "output" / "build" / "assets"; assets.mkdir(parents=True)
    ref = root / "data" / "reference" / "pre_pixellab"; ref.mkdir(parents=True)
    Image.new("RGBA", (64, 64), (1, 2, 3, 255)).save(ref / "obstacles.png")
    (ref / "sfx_cue_chair.ogg").write_bytes(b"x"); (ref / "sfx_cue_chair.mp3").write_bytes(b"x")
    (ref / "sprite_definition.json").write_text(json.dumps({"sprites": {"obstacles": {"file": "obstacles.png", "frame_w": 64, "frame_h": 64,
        "variants": {"chair": 0}, "animations": {"roll": {"frames": [0]}}}}, "images": {},
        "sounds": {"sfx_cue_chair": {"files": {"ogg": "sfx_cue_chair.ogg", "mp3": "sfx_cue_chair.mp3"}}}}), encoding="utf-8")
    Image.new("RGBA", (64, 48), (9, 9, 9, 255)).save(assets / "player.png")
    resolved = {"sprites": {"player": {"file": "player.png", "frame_w": 32, "frame_h": 48, "variants": {"사원": 0},
                                       "animations": {"step": {"frames": [0], "fps": 8}, "parry_left": {"frames": [1], "fps": 1}}}},
                "images": {}, "sounds": {}}
    definition = {"pixel_scale": 4, "assets_dir": "assets", "sprites": {"player": {"animations": ["step", "climb_r", "parry_hit_left2"]},
                                                                       "obstacles": {}}, "images": {}, "sounds": {"sfx_cue_chair": {}}}
    out = fill(Paths(root=root, out=root / "output"), resolved, {"pixel_scale": 2}, definition, {})
    p = out["sprites"]["player"]
    assert (p["frame_w"], p["frame_h"]) == (64, 96) and Image.open(assets / "player.png").size == (128, 96)
    assert p["animations"]["climb_r"]["frames"] == [0] and p["animations"]["parry_hit_left2"]["frames"] == [1]
    assert out["sprites"]["obstacles"]["file"] == "obstacles.png" and (assets / "obstacles.png").exists()
    assert out["sounds"]["sfx_cue_chair"]["loop"] is False


def test_checker_qa_tasks_run_first_final_qa_runs_last():
    plan = fix_order({"tasks": [task("T1", "qa", ["T9"], title="애니메이션 검사기 오탐 정리"), task("T2", "designer_animation", ["T1"]),
                                task("T9", "publisher"), task("T10", "qa", title="최종 전체 QA")]})
    by = {t["id"]: t for t in plan["tasks"]}
    assert by["T1"]["depends_on"] == [] and by["T2"]["depends_on"] == ["T1"]
    assert by["T10"]["depends_on"] == ["T9"]


def test_designer_failure_goes_to_design_review_not_planner(tmp_path):
    from stairs_agents import graph

    class Boom:
        def run(self, **kw):
            raise RuntimeError("PixelLab 502 blank")
    ctx = graph.Context(FakeLLM({}), Paths(root=ROOT, out=tmp_path / "output"), make_designer=lambda: Boom())
    s = graph.node_design(ctx, {"run_id": "t", "design": {"round": 1}, "log": []})
    assert "PixelLab 502" in s["design"]["error"]
    s = graph.node_design_qa(ctx, s)
    assert s["design"]["verdict"] == "fail" and "Designer가 끝나지 못함" in s["design"]["issues"][0]["problem"]
    s = graph.node_human_review(ctx, s, {"결정": "고쳐서 다시 만들기"})
    assert s["design"]["route"] == "revise" and graph.CONDITIONAL["human_review"][1]["revise"] == "design"


def test_design_reference_lookup_and_review_images(tmp_path):
    from stairs_agents.design_reference import char_east, review_images
    from stairs_agents.designer_sprite import SpriteDesignerAgent
    sp = SpriteDesignerAgent(None, Paths(root=ROOT, out=tmp_path))
    assert sp.reference("stairs", "cracked", 176, 48, "zone4").size == (176, 48)      # 구역마다 PR #5 계단
    assert sp.reference("projectiles", "monitor", 48, 48).size == (48, 48)
    e = char_east(ROOT, "player", "과장"); assert e is not None and e.size == (32, 48)
    imgs = review_images(ROOT, tmp_path / "view")
    assert any("ref_characters" in p for p in imgs) and any("ref_mood_" in p for p in imgs)


def test_approved_frames_paste_into_sheet(tmp_path):
    from PIL import Image
    from stairs_agents.finish_assets import approved_frames
    root, out = tmp_path / "r", tmp_path / "o"; (root / "data" / "approved" / "frames").mkdir(parents=True); out.mkdir()
    Image.new("RGBA", (88, 24), (10, 200, 10, 255)).save(root / "data" / "approved" / "frames" / "stairs_zone2_riser.png")
    Image.new("RGBA", (176, 48), (0, 0, 0, 0)).save(out / "stairs.png")
    sp = {"stairs": {"file": "stairs.png", "frame_w": 88, "frame_h": 24, "variants": {"zone1": 0, "zone2": 1},
                     "animations": {"tile": {"frames": [0]}, "riser": {"frames": [1]}}}}
    assert approved_frames(root, out, sp) == ["stairs.zone2.riser"]
    im = Image.open(out / "stairs.png")
    assert im.getpixel((100, 30)) == (10, 200, 10, 255) and im.getpixel((10, 5))[3] == 0
