"""PixelLab 설명이 2000자 한도를 넘지 않는지: 고칠 점이 많아도 (같은 줄은 한 번만, 사람의 줄이 먼저) — 네트워크 없음."""
from stairs_agents import pixellab, pixellab_plan as pp


def plan():
    return {"sheets": {"player": {"kind": "person", "description": "hero. " + "x" * 1200,
                                  "variants": {}, "animations": {"idle": {"description": "idle"}}}},
            "images": {}, "sounds": {}}


def test_many_fixes_stay_under_limit_and_dedupe():
    lines = ["- [high] [스프라이트] player: 사람이 적은 고칠 점, 머리를 다시 그린다"]
    lines += [f"- [high] [스프라이트] player 행0 칸{i}: 머리를 찾지 못함 (실루엣 위쪽에 덩어리가 없음, {40 + i}px)" for i in range(30)]
    lines += [f"- [mid] [스프라이트] player: 다른 문제 {chr(65 + i)} " + "y" * 80 for i in range(20)]
    new, applied = pp.apply_feedback(plan(), "\n".join(lines))
    d = new["sheets"]["player"]["description"]
    assert len(d) <= pp.MAX_DESC
    assert "사람이 적은 고칠 점" in d                 # 먼저 온 사람의 줄은 남는다
    assert d.count("머리를 찾지 못함") == 1            # 칸 번호만 다른 줄은 한 번만


def test_clip_only_long_descriptions():
    assert pixellab._clip("short") == "short"
    assert len(pixellab._clip("z" * 5000)) == pixellab.MAX_DESCRIPTION


def test_notes_are_not_pasted_into_prompts():
    p = {"sheets": {"rival": {"kind": "character", "description": "rival worker. Fix: [high] rival: 빨간 정장이 아님 (#A13D3D). red suit",
                              "variants": {}, "animations": {"idle": {"action": "stand. Fix: 머리를 다시 그린다"}}}},
         "images": {"logo": {"description": "game logo"}}, "sounds": {}}
    new, n = pp.clean_plan(p)
    d = new["sheets"]["rival"]["description"]
    assert "Fix:" not in d and not pp.HANGUL.search(d) and "red suit" in d and "#A13D3D" in d
    assert new["sheets"]["rival"]["animations"]["idle"]["action"] == "stand"
    assert new["images"]["logo"]["description"] == "game logo" and n == 2
