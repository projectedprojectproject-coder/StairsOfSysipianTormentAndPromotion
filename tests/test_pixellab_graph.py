"""PixelLab으로 다시 만들기 · LangGraph 꼴 그래프 · 사람 검토(Human in the loop) · n8n 워크플로 시험 (가짜 PixelLab 서버, API 키 없이)"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import pixellab_mock  # noqa: E402

from stairs_agents import graph  # noqa: E402
from stairs_agents.contract import load_contract  # noqa: E402
from stairs_agents.designer import DesignerAgent  # noqa: E402
from stairs_agents.llm import ReplayClient  # noqa: E402
from stairs_agents.pixellab import PixelLab, PixelLabError  # noqa: E402
from stairs_agents.pixellab_plan import apply_feedback, default_plan  # noqa: E402
from stairs_agents.util import Paths  # noqa: E402


@pytest.fixture(scope="module")
def mock():
    srv, url = pixellab_mock.start(0)
    yield url
    srv.shutdown()


def designer(tmp, url, cache, offline=False):
    paths = Paths(out=tmp)
    llm = ReplayClient(ROOT / "replay_api")
    pl = PixelLab(token=None if offline else "test", base_url=url, cache_dir=cache, offline=offline)
    return paths, llm, pl, DesignerAgent(llm, paths, art="pixellab", pixellab=pl)


def test_pixellab_designer_makes_every_asset_and_reuses_cache(tmp_path, mock):
    paths, llm, pl, d = designer(tmp_path / "out", mock, tmp_path / "cache")
    man = d.run()
    c = load_contract(ROOT / "docs" / "ASSET_LIST.md")
    assert man["problems"] == [] and man["art"] == "pixellab"
    # 에셋 목록의 것 + 컷신 그림(cs_*, PixelLab 이전 그림을 시작 그림으로 다시 그림)
    assert {k for k in man["sprites"] if not k.startswith("cs_") and k != "staff"} == set(c["sheets"]) and set(man["sounds"]) == set(c["sounds"])   # staff: 승인된 파일(data/approved/files/staff.json)
    assert {k for k in man["images"] if not k.startswith("cs_")} == set(c["images"])
    assert {"cs_hero", "cs_paper", "cs_hand"} <= set(man["sprites"]) and "cs_ceo_room" in man["images"]
    assert man["sprites"]["cs_hero"].get("native_density") is True
    p = man["sprites"]["player"]
    assert set(p["variants"]) == {"사원", "대리", "과장", "간부", "CEO"} and len(p["animations"]["step"]["frames"]) == 4
    assert (paths.design_out / "player.png").exists() and (paths.design_out / "sfx_hit.wav").exists()
    assert pl.jobs > 100
    # 같은 설계표는 저장된 것을 다시 쓴다 (토큰 없이도)
    _, _, pl2, d2 = designer(tmp_path / "out2", mock, tmp_path / "cache", offline=True)
    d2.run()
    assert pl2.jobs == 0 and pl2.hits == pl.jobs
    # 재생 모드인데 저장된 것이 없으면 크레딧을 쓰지 않고 멈춘다
    _, _, _, d3 = designer(tmp_path / "out3", mock, tmp_path / "empty", offline=True)
    with pytest.raises(PixelLabError):
        d3.run()


def test_feedback_goes_to_the_named_asset_only():
    plan = default_plan(load_contract(ROOT / "docs" / "ASSET_LIST.md"))
    fb = ("# QA\n설명\n- [high] [스프라이트] player 사원: 머리가 둘\n- [mid] [애니메이션] rival walk#2: 무릎이 거꾸로\n"
          "- [high] [사운드] sfx_hit: 음악에 묻힘\n- [low] bg_zone1: 너무 어두움\n- [mid] [애니메이션] rival leave: 미끄러짐")
    new, applied = apply_feedback(plan, fb)
    assert applied == ["player", "rival.walk", "sfx_hit", "bg_zone1", "rival.walk"]
    assert "Fix:" in new["sheets"]["player"]["description"] and "Fix:" not in new["sheets"]["rival"]["description"]
    assert new["sheets"]["rival"]["animations"]["walk"]["action"].count("Fix:") == 2   # leave는 walk를 뒤집은 것
    assert "Fix:" in new["sounds"]["sfx_hit"]["prompt"] and "Fix:" not in new["sounds"]["sfx_step"]["prompt"]


def test_human_feedback_and_unknown_decision():
    d = {"round": 1, "qa_feedback": "# x\ny\n- [mid] [사운드] sfx_step: 작음"}
    route, fb = graph.human_feedback(d, {"결정": "고쳐서 다시 만들기", "스프라이트 고칠 점": "player: 머리가 큼\n\n- props: 화분 잎이 아래",
                                          "QA 고칠 점도 함께 보내기": "예"})
    assert route == "revise"
    assert "- [high] [스프라이트] player: 머리가 큼" in fb and "- [high] [스프라이트] props: 화분 잎이 아래" in fb and "sfx_step" in fb
    assert graph.human_feedback(d, {"결정": "승인"})[0] == "approve"
    with pytest.raises(ValueError):   # 읽지 못한 결정을 승인으로 치지 않는다
        graph.human_feedback(d, {"결정": "??"})


def test_graph_design_loop_with_human_in_the_loop(tmp_path, mock):
    paths, llm, pl, _ = designer(tmp_path / "out", mock, tmp_path / "cache")
    ctx = graph.Context(llm, paths, lambda: DesignerAgent(llm, paths, art="pixellab", pixellab=pl))
    asked = []
    answers = [{"결정": "고쳐서 다시 만들기", "스프라이트 고칠 점": "commuter: 서류가방이 너무 작음", "사운드 고칠 점": "sfx_hit: 묻힘",
                "QA 고칠 점도 함께 보내기": "아니오"}, {"결정": "승인"}]

    def human(s):
        asked.append((s["design"]["round"], s["design"]["verdict"], "review_html" in s["design"]))
        return answers.pop(0)
    jobs = []   # 사람 검토 때마다 그때까지의 PixelLab 요청 수
    st = graph.run(ctx, {"max_rounds": 3, "publisher_test": False}, human=lambda s: (jobs.append(pl.jobs), human(s))[1])
    assert st["result"] == "done" and [h["decision"] for h in st["design"]["history"]] == ["revise", "approve"]
    assert [a[0] for a in asked] == [1, 2] and all(a[2] for a in asked)
    # 고칠 점 원문(한국어)은 PixelLab 설명에 붙이지 않는다 — Claude가 영어로 풀어 쓴다.
    # 이 시험은 Claude 설계표가 없는 기본 설계표라 설명이 그대로이고, 저장된 것을 다시 써서 새 요청이 없다
    assert jobs[1] - jobs[0] == 0
    assert (paths.out / "graph_runs" / f"{st['run_id']}.json").exists()


def test_graph_stop_and_round_cap(tmp_path, mock):
    paths, llm, pl, _ = designer(tmp_path / "out", mock, tmp_path / "cache")
    ctx = graph.Context(llm, paths, lambda: DesignerAgent(llm, paths, art="pixellab", pixellab=pl))
    st = graph.run(ctx, {"max_rounds": 1, "publisher_test": False}, human=lambda s: {"결정": "고쳐서 다시 만들기", "스프라이트 고칠 점": "player: x"})
    assert st["result"] == "stopped" and "최대 1번" in st["design"]["stop_reason"] and "publisher" not in st


def test_n8n_workflow_matches_graph():
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "n8n" / "build_workflow.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    wf = json.loads((ROOT / "tools" / "n8n" / "stairs_design_loop.json").read_text(encoding="utf-8"))
    by = {n["name"]: n for n in wf["nodes"]}
    wait = next(n for n in wf["nodes"] if n["type"] == "n8n-nodes-base.wait")
    assert wait["parameters"]["resume"] == "form"
    labels = [f["fieldLabel"] for f in wait["parameters"]["formFields"]["values"]]
    assert set(graph.FORM.values()) <= set(labels)
    opts = next(f for f in wait["parameters"]["formFields"]["values"] if f["fieldLabel"] == graph.FORM["decision"])["fieldOptions"]["values"]
    assert [o["option"] for o in opts] == list(graph.DECISIONS)
    con = wf["connections"]
    designer_node = next(n for n in by if n.startswith("Designer ("))
    # 사람의 결정: 승인 → 합류, 고쳐서 다시 → Designer (루프), 중단 → 끝
    assert [o[0]["node"] for o in con["사람의 결정"]["main"]] == ["합류 (JOIN)", designer_node, "중단 (finish)"]
    assert [o[0]["node"] for o in con["개발 판정"]["main"]] == ["합류 (JOIN)", "Developer"]
    assert con["사람에게 알림"]["main"][0][0]["node"] == wait["name"]
    for n in wf["nodes"]:
        if n["type"] == "n8n-nodes-base.httpRequest" and "/node/" in n["parameters"]["url"]:
            assert n["parameters"]["url"].rsplit("/", 1)[1] in graph.NODES
