"""Planner 규칙: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다."""
import json
import tempfile
import unittest
from pathlib import Path

from stairs_agents import graph
from stairs_agents.llm import ReplayClient
from stairs_agents.plan_rules import FROZEN, check_task, enforce
from stairs_agents.planner import DEFAULT_PLAN, PlannerAgent, figma_script, plan_context
from stairs_agents.util import ROOT, Paths


def task(title, touches=("bugfix",), agent="developer", **kw):
    return {"id": kw.pop("id", "T"), "agent": agent, "title": title, "touches": list(touches), **kw}


class FrozenRules(unittest.TestCase):
    def test_frozen_areas_are_the_three(self):
        self.assertEqual(set(FROZEN), {"gameplay_mechanics", "character_design", "storyboard"})

    def test_touching_frozen_area_is_rejected(self):
        for area in FROZEN:
            self.assertTrue(check_task(task("아무 일", touches=[area])), area)

    def test_changing_words_are_rejected_whatever_the_area(self):
        for t in ["패링 판정 시간을 0.3초로 늘린다", "하트를 5개로 늘림", "장애물 종류를 하나 추가",           # 메카닉
                  "주인공 머리 모양을 바꾼다", "rival 정장 색을 파랑으로 변경", "사람에게 얼굴을 다시 정한다",  # 캐릭터 디자인
                  "엔딩 컷신 순서를 바꾼다", "인트로 자막을 새로 짠다", "줄거리를 바꿔 본다"]:                # 스토리보드
            self.assertTrue(check_task(task(t, touches=["art_quality"])), t)

    def test_following_the_gdd_is_allowed(self):
        for t in ["깨진 막기 프레임을 다시 그린다", "효과음 크기를 줄여 음악과 구별", "컷신 해상도를 키운다",
                  "패링 판정이 기획서와 다른 버그 수정", "QA 검사기 시험 추가"]:
            self.assertEqual(check_task(task(t, touches=["qa"])), [], t)

    def test_unknown_agent_or_area_or_missing_touches(self):
        self.assertTrue(check_task(task("x", agent="writer")))
        self.assertTrue(check_task(task("x", touches=["story"])))
        self.assertTrue(check_task(task("x", touches=[])))

    def test_enforce_moves_rejected_and_drops_their_dependencies(self):
        plan = enforce({"tasks": [task("하트를 5개로 늘린다", id="A"), task("문서 정리", touches=["docs"], id="B", depends_on=["A"])]})
        self.assertEqual([t["id"] for t in plan["tasks"]], ["B"])
        self.assertEqual(plan["tasks"][0]["depends_on"], [])
        self.assertEqual(plan["rejected"][0]["id"], "A")
        self.assertIn("frozen", plan["rules"])

    def test_default_plan_obeys_rules(self):
        self.assertEqual(enforce(json.loads(json.dumps(DEFAULT_PLAN)))["rejected"], [])


class PlannerRun(unittest.TestCase):
    def test_replay_writes_plan_markdown_and_figma_script(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "docs").mkdir()
            for f in ("GDD.md", "ASSET_LIST.md"):
                (root / "docs" / f).write_text((ROOT / "docs" / f).read_text(encoding="utf-8"), encoding="utf-8")
            (root / "prompts").mkdir()
            (root / "prompts" / "planner.md").write_text((ROOT / "prompts" / "planner.md").read_text(encoding="utf-8"), encoding="utf-8")
            rp = root / "replay"; rp.mkdir()
            bad = {"goal": "g", "tasks": [task("하트를 5개로 늘린다", id="A"), task("깨진 프레임 고침", touches=["art_quality"], agent="designer_sprite", id="B")]}
            (rp / "planner_plan.txt").write_text("<json>" + json.dumps(bad, ensure_ascii=False) + "</json>", encoding="utf-8")
            paths = Paths(root=root, out=root / "output")
            plan = PlannerAgent(ReplayClient(rp), paths).run()
            self.assertEqual([t["id"] for t in plan["tasks"]], ["B"])
            self.assertEqual(len(plan["rejected"]), 1)
            md = (root / "docs" / "PLAN.md").read_text(encoding="utf-8")
            self.assertIn("바꿀 수 없는 것", md); self.assertIn("거절한 일", md)
            js = (paths.out / "plan" / "figma_plan.js").read_text(encoding="utf-8")
            self.assertIn("에이전트 계획", js); self.assertNotIn("__DATA__", js)
            ctx = plan_context(paths, "designer")
            self.assertIn("깨진 프레임 고침", ctx); self.assertNotIn("하트를", ctx)
            self.assertIn("게임플레이 메카닉", ctx)

    def test_figma_script_has_rule_box(self):
        self.assertIn("규칙 — 바꿀 수 없는 것", figma_script(enforce(json.loads(json.dumps(DEFAULT_PLAN)))))

    def test_graph_runs_plan_first(self):
        self.assertIn("plan", graph.NODES)
        self.assertIn(("init", "plan"), graph.EDGES)
        self.assertIn(("plan", "mechanics"), graph.EDGES)


if __name__ == "__main__":
    unittest.main()
