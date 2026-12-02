"""리팩토링 하네스 시험: python -m unittest tests.test_refactor"""
import shutil
import tempfile
import unittest
from pathlib import Path

from stairs_agents import codegen_metrics as cm
from stairs_agents.util import ROOT, Paths

MINI = ROOT / "tests" / "fixtures" / "mini_game"
LONG_FN = "function updateBig() {\n" + "\n".join(f"  run.x += {i % 2};" for i in range(90)) + "\n}\n"
HOOK = "window.__stairs = { ready: true, screen: 'title', floor: 1 };\n"

try:
    import playwright  # noqa: F401
    HAS_BROWSER = True
except ImportError:
    HAS_BROWSER = False


class MetricsTest(unittest.TestCase):
    def test_long_function_and_magic(self):
        r = cm.measure(HOOK + LONG_FN + "function updateX(){ a = 3 * 7 + 9 / 4; }\n")
        rules = {(i["rule"], i["target"]) for i in r["issues"]}
        self.assertIn(("C3", "updateBig"), rules)
        self.assertIn(("C2", "updateX"), rules)

    def test_forbidden_and_hook(self):
        r = cm.measure("fetch('x');\n")
        self.assertTrue(any(i["rule"] == "C1" for i in r["issues"]))
        self.assertTrue(any(i["rule"] == "C7" for i in r["issues"]))

    def test_strings_and_comments_ignored(self):
        r = cm.measure(HOOK + "function updateY(){ log('fetch( 1 2 3 4'); /* eval( 5 6 7 */ }\n")
        self.assertEqual([i for i in r["issues"] if i["rule"] in ("C1", "C2")], [])

    def test_compare_flags_worse(self):
        before = cm.measure(HOOK + "function f(){}\n")
        after = cm.measure("window.__stairs = { ready: true };\n" + LONG_FN)
        probs = " ".join(p["problem"] for p in cm.compare(before, after))
        self.assertIn("시험 훅 키가 사라짐", probs)
        self.assertIn("벌점이 늘었다", probs)

    def test_current_game_measures(self):
        r = cm.measure((ROOT / "demo_api" / "game.js").read_text(encoding="utf-8"))
        self.assertGreater(r["metrics"]["functions"], 50)
        self.assertIn("score", r["metrics"]["hookKeys"])


@unittest.skipUnless(HAS_BROWSER, "playwright 없음")
class RefactorQATest(unittest.TestCase):
    """후보가 동작을 바꾸면 되돌리고, 같으면 쓴다."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.target = self.tmp / "mini"
        shutil.copytree(MINI, self.target)
        self.paths = Paths(out=self.tmp / "out")
        self.orig = (self.target / "game.js").read_text(encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _qa(self, candidate: str):
        from stairs_agents.refactor import RefactorQAAgent
        d = self.paths.out / "refactor"
        (d / "before").mkdir(parents=True)
        (d / "candidate").mkdir()
        (d / "before" / "game.js").write_text(self.orig, encoding="utf-8")
        (d / "candidate" / "game.js").write_text(candidate, encoding="utf-8")
        return RefactorQAAgent(self.paths, self.target, scenarios=["idle"]).run()

    def test_behavior_change_is_reverted(self):
        rep = self._qa(self.orig.replace("dayStep: 0.02", "dayStep: 0.03"))
        self.assertEqual(rep["verdict"], "reverted")
        self.assertEqual((self.target / "game.js").read_text(encoding="utf-8"), self.orig)

    def test_same_behavior_is_accepted(self):
        cand = self.orig.replace("function updatePlay(dt) {", "// 리팩토링: 이름만 정리\nfunction updatePlay(dt) {")
        rep = self._qa(cand)
        self.assertEqual(rep["verdict"], "pass")
        self.assertEqual((self.target / "game.js").read_text(encoding="utf-8"), cand)


if __name__ == "__main__":
    unittest.main()
