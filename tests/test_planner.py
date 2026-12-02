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
                  "player 시트에 눈과 입을 추가한다", "민얼굴을 없앤다",                                         # 캐릭터 디자인 (얼굴)
                  "엔딩 이야기를 바꾼다", "기승전결을 새로 짠다", "줄거리를 바꿔 본다",                          # 스토리보드 (큰 줄기)
                  "순서는 그대로 두고 하트 수를 바꾼다",                                                       # 그대로 두는 절 뒤의 바꾸는 절
                  "20층에 승급 심사를 넣는다", "승급 층을 공격 없는 층으로 만든다", "40층을 쉬어 가는 층으로"]:   # 요청하지 않은 승급 심사 장치
            self.assertTrue(check_task(task(t, touches=["art_quality"])), t)

    def test_cutscenes_can_be_remade_keeping_the_rough_storyline(self):
        for t in ["인트로 컷신의 장면 순서와 자막을 바꾼다", "엔딩 컷신 길이를 줄인다", "컷신 장면 그림을 게임 아트 그림체로 다시 그린다"]:
            self.assertEqual(check_task(task(t, touches=["cutscene"], agent="designer_sprite")), [], t)

    def test_keeping_or_following_a_rule_is_not_a_change(self):
        for t in ["소리만 키우고 패링 판정 타이밍은 바꾸지 않는다", "화면 배치를 다듬는다. 새 위협·장애물을 더하거나 빼지 않는다",
                  "눈·코·입·귀 같은 이목구비 픽셀을 없애고 체형은 그대로 둔다", "사람 시트를 민얼굴 규칙대로 바꾼다",
                  "줄거리는 입사 → 구조조정 통보 → 간부 승급 → 명단 → CEO → 다시 1층을 따른다",
                  "승급 층에는 승급 심사 장치를 넣지 않는다"]:   # '구조조정'의 '조정'은 바꾸는 말이 아니다
            self.assertEqual(check_task(task(t, touches=["art_quality"], agent="designer_sprite")), [], t)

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

    def test_figma_script_has_taboo_box_and_machine_data(self):
        js = figma_script(enforce(json.loads(json.dumps(DEFAULT_PLAN))))
        self.assertIn("금기 — 바꿀 수 없는 것", js); self.assertIn("금기 (Taboos)", js)
        self.assertIn("plan.json (에이전트가 읽는 것)", js)
        self.assertIn("패링 판정 0.20초", js); self.assertIn("민얼굴", js); self.assertIn("기승전결", js)
        self.assertNotIn(".resize(w, 10)", js)   # 높이를 고정해 찌그러뜨리던 것

    def test_reading_from_figma_always_carries_taboos(self):
        from stairs_agents.plan_rules import TABOOS
        from stairs_agents.planner import from_figma, with_taboos
        plan = enforce(json.loads(json.dumps(DEFAULT_PLAN)))
        # 페이지의 계획 데이터에서 금기를 지워도, 사람이 금기를 어기는 일을 넣어도
        data = {k: v for k, v in plan.items() if k not in ("taboos", "allowed", "rules")}
        data["tasks"] = data["tasks"] + [task("하트를 5개로 늘린다", id="T9", done_when="pytest 통과")]
        got = from_figma({"data": json.dumps(data, ensure_ascii=False), "taboos": []})
        self.assertEqual(got["taboos"], TABOOS)
        self.assertNotIn("T9", [t["id"] for t in got["tasks"]]); self.assertIn("T9", [t["id"] for t in got["rejected"]])
        self.assertFalse(got["source"]["taboos_on_page"])
        self.assertTrue(from_figma({"data": json.dumps(data), "taboos": ["x"]})["source"]["taboos_on_page"])
        self.assertEqual(with_taboos({"taboos": {"x": []}})["taboos"], TABOOS)   # 계획에 적힌 금기보다 코드의 금기가 이긴다

    def test_graph_runs_plan_first(self):
        self.assertIn("plan", graph.NODES)
        self.assertIn(("init", "plan"), graph.EDGES)
        self.assertIn(("plan", "plan_qa"), graph.EDGES)


class PlannerQA(unittest.TestCase):
    def report(self, plan, last=None):
        from stairs_agents.qa import QAReport
        from stairs_agents.qa_planner import check_plan
        rep = QAReport("planner"); check_plan(plan, rep, last); return rep

    def test_default_plan_passes(self):
        self.assertEqual(self.report(enforce(json.loads(json.dumps(DEFAULT_PLAN)))).verdict, "pass")

    def test_catches_frozen_cycle_missing_dep_and_order(self):
        plan = {"goal": "g", "tasks": [
            task("하트를 5개로 늘린다", id="A", done_when="pytest 통과"),                                    # 규칙 (사람이 고친 계획도 다시 검사)
            task("프레임 고침", touches=["art_quality"], agent="designer_sprite", id="B", depends_on=["C"], done_when="sprite_qa 통과"),
            task("동작 점검", touches=["animation_quality"], agent="designer_animation", id="C", depends_on=["B"], done_when="anim_qa 통과"),
            task("묶기", touches=["build"], agent="publisher", id="D", depends_on=["Z"], done_when="그냥")]}
        rep = self.report(plan)
        probs = " ".join(i["problem"] for i in rep.issues)
        self.assertEqual(rep.verdict, "fail")
        self.assertIn("하트", probs); self.assertIn("순환", probs); self.assertIn("없는 일", probs); self.assertIn("검사로 확인되지", probs)

    def test_order_publisher_after_designer(self):
        plan = {"goal": "g", "tasks": [task("프레임 고침", touches=["art_quality"], agent="designer_sprite", id="B", done_when="sprite_qa 통과"),
                                       task("묶기", touches=["build"], agent="publisher", id="D", done_when="동작 확인 통과")]}
        rep = self.report(plan)
        self.assertEqual(rep.verdict, "revise")
        self.assertTrue(any("D" == i["asset"] and "먼저 돌 수" in i["problem"] for i in rep.issues))

    def test_last_qa_high_problem_must_be_planned(self):
        plan = enforce(json.loads(json.dumps(DEFAULT_PLAN)))
        # 그 하위 에이전트의 일이 있으면 들어간 것 ([사운드] → T4)
        covered = {"sound": {"issues": [{"severity": "high", "asset": "[사운드] sfx_step (0.08초)", "problem": "묻힘"}]}}
        self.assertEqual(self.report(plan, covered).verdict, "pass")
        # 맡을 일이 없는 문제는 빠진 것
        last = {"screens": {"issues": [{"severity": "high", "asset": "cs_hero", "problem": "컷신 주인공이 잘림"}]}}
        self.assertTrue(any("cs_hero" in i["problem"] for i in self.report(plan, last).issues))
        no_sound = {**plan, "tasks": [t for t in plan["tasks"] if t["id"] != "T4"]}
        self.assertTrue(any("sfx_step" in i["problem"] for i in self.report(no_sound, covered).issues))


class PlanReview(unittest.TestCase):
    """계획 사람 검토 (Human in the loop): 승인 · 고쳐서 다시 짜기 · 중단, 뺄 일"""

    def ctx(self, d):
        root = Path(d)
        (root / "docs").mkdir(); (root / "prompts").mkdir()
        for f in ("GDD.md", "ASSET_LIST.md"):
            (root / "docs" / f).write_text((ROOT / "docs" / f).read_text(encoding="utf-8"), encoding="utf-8")
        for f in ("planner.md", "qa_planner.md"):
            (root / "prompts" / f).write_text((ROOT / "prompts" / f).read_text(encoding="utf-8"), encoding="utf-8")
        (root / "replay").mkdir()
        return graph.Context(ReplayClient(root / "replay"), Paths(root=root, out=root / "output"), make_designer=None)

    def test_feedback_parsing_and_unknown_decision(self):
        route, fb, drop = graph.plan_feedback({"round": 1, "qa_feedback": "# x\n- [mid] T6: 순서"},
                                              {"계획 결정": "고쳐서 다시 짜기", "계획 고칠 점": "T2에 걷기 프레임도", "뺄 일 (id, 쉼표로)": "T4, T6"})
        self.assertEqual((route, drop), ("revise", ["T4", "T6"]))
        self.assertIn("[사람] T2에 걷기 프레임도", fb); self.assertIn("T6: 순서", fb); self.assertIn("규칙", fb)
        with self.assertRaises(ValueError):   # 읽지 못한 결정을 승인으로 치지 않는다
            graph.plan_feedback({}, {"계획 결정": "??"})

    def test_revise_then_stop_never_reaches_mechanics(self):
        with tempfile.TemporaryDirectory() as d:
            ctx = self.ctx(d)
            seen = []
            answers = [{"계획 결정": "고쳐서 다시 짜기", "계획 고칠 점": "T7을 맨 끝에", "뺄 일 (id, 쉼표로)": "T4"}, {"계획 결정": "중단"}]
            st = graph.run(ctx, {"max_rounds": 3}, plan_human=lambda s: (seen.append((s["planning"]["round"], s["planning"]["verdict"])), answers.pop(0))[1])
            self.assertEqual(st["result"], "stopped")
            self.assertEqual([r for r, _ in seen], [1, 2])
            self.assertEqual([h["decision"] for h in st["planning"]["history"]], ["revise", "stop"])
            self.assertNotIn("mechanics", [x["node"] for x in st["log"]])
            plan = json.loads((ctx.paths.out / "plan" / "plan.json").read_text(encoding="utf-8"))
            self.assertNotIn("T4", [t["id"] for t in plan["tasks"]])   # 사람이 뺀 일은 다시 짠 계획에서도 빠진다
            self.assertEqual(plan["dropped"][0]["id"], "T4")

    def test_approve_drops_tasks_and_records_review(self):
        with tempfile.TemporaryDirectory() as d:
            ctx = self.ctx(d)
            s = graph.node_plan_qa(ctx, graph.node_plan(ctx, graph.node_init(ctx, {})))
            self.assertIn("review_html", s["planning"])
            s = graph.node_plan_review(ctx, s, {"계획 결정": "승인", "뺄 일 (id, 쉼표로)": "T4"})
            self.assertEqual(s["planning"]["route"], "approve")
            self.assertEqual(graph.CONDITIONAL["plan_review"][1]["approve"], "mechanics")
            plan = json.loads((ctx.paths.out / "plan" / "plan.json").read_text(encoding="utf-8"))
            self.assertNotIn("T4", [t["id"] for t in plan["tasks"]])
            self.assertNotIn("T4", next(t for t in plan["tasks"] if t["id"] == "T6")["depends_on"])
            self.assertEqual(plan["review"]["decision"], "approve")
            self.assertIn("사람이 뺀 일", (ctx.paths.out / "plan" / "PLAN.md").read_text(encoding="utf-8"))

    def test_plan_review_is_an_interrupt(self):
        self.assertIn("plan_review", graph.INTERRUPTS)
        self.assertIn(("plan", "plan_qa"), graph.EDGES); self.assertIn(("plan_qa", "plan_review"), graph.EDGES)


class RulesBackup(unittest.TestCase):
    """금기와 규칙 백업 파일 (Figma를 못 읽을 때): txt · docx · xlsx"""

    def paths(self, d):
        root = Path(d); (root / "docs").mkdir()
        return Paths(root=root, out=root / "output")

    def test_three_formats_read_back_the_same_taboos(self):
        from stairs_agents.plan_rules import ALLOWED, TABOOS
        from stairs_agents.rules_files import check_rules, read_rules, rules_dir, write_rules
        with tempfile.TemporaryDirectory() as d:
            p = self.paths(d)
            files = write_rules(p)
            self.assertEqual([f.name for f in files], ["RULES.txt", "RULES.docx", "RULES.xlsx"])
            self.assertEqual(rules_dir(p), p.docs / "rules")
            for f in files:
                got = read_rules(f)
                self.assertEqual(got["taboos"], TABOOS, f.name); self.assertEqual(got["allowed"], ALLOWED, f.name)
            self.assertEqual(check_rules(p), [])

    def test_edited_or_missing_backup_is_reported_and_not_trusted(self):
        from stairs_agents.rules_files import backup_text, check_rules, rules_dir, write_rules
        with tempfile.TemporaryDirectory() as d:
            p = self.paths(d); write_rules(p)
            f = rules_dir(p) / "RULES.txt"
            f.write_text(f.read_text(encoding="utf-8").replace("패링 판정 0.20초", "패링 판정 0.50초"), encoding="utf-8")
            (rules_dir(p) / "RULES.xlsx").unlink()
            probs = check_rules(p)
            self.assertTrue(any("RULES.txt" in x and "게임플레이 메카닉" in x for x in probs))
            self.assertTrue(any("RULES.xlsx 없음" in x for x in probs))
            txt = backup_text(p)   # 고친 txt는 건너뛰고 원본과 같은 docx를 읽는다
            self.assertIn("RULES.docx", txt); self.assertIn("0.20초", txt); self.assertNotIn("0.50초", txt)

    def test_agents_get_taboos_even_without_plan_or_figma(self):
        from stairs_agents.rules_files import write_rules
        with tempfile.TemporaryDirectory() as d:
            p = self.paths(d)
            self.assertIn("민얼굴", plan_context(p, "designer"))   # 백업 파일도 없으면 원본에서
            write_rules(p)
            ctx = plan_context(p, "developer")
            self.assertIn("RULES.txt", ctx); self.assertIn("패링 판정 0.20초", ctx); self.assertIn("기승전결", ctx)

    def test_planner_writes_backup_and_planner_qa_checks_it(self):
        from stairs_agents.qa_planner import PlannerQAAgent
        from stairs_agents.rules_files import rules_dir
        with tempfile.TemporaryDirectory() as d:
            ctx = PlanReview().ctx(d)
            PlannerAgent(ctx.llm, ctx.paths).run()
            self.assertTrue((rules_dir(ctx.paths) / "RULES.xlsx").exists())
            rep = PlannerQAAgent(ctx.llm, ctx.paths).run()
            self.assertTrue(next(c for c in rep["checks"] if c["id"] == "금기 백업 파일")["ok"])
            (rules_dir(ctx.paths) / "RULES.docx").unlink()
            rep = PlannerQAAgent(ctx.llm, ctx.paths).run()
            self.assertFalse(next(c for c in rep["checks"] if c["id"] == "금기 백업 파일")["ok"])


if __name__ == "__main__":
    unittest.main()
