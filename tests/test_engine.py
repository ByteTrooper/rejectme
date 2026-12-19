import json
import os
import unittest

from rejectme import engine, llm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESUME = os.path.join(ROOT, "fixtures", "resume.txt")
JD_DIR = os.path.join(ROOT, "fixtures", "jds")


def read(path):
    return open(path, encoding="utf-8").read()


class TestRealPostings(unittest.TestCase):
    def setUp(self):
        self.metas = json.load(open(os.path.join(JD_DIR, "index.json"), encoding="utf-8"))
        self.resume = read(RESUME)

    def analyze(self, meta):
        return engine.analyze(read(os.path.join(JD_DIR, meta["slug"] + ".txt")), self.resume,
                              title=meta["title"], url=meta["url"], company=meta["company"])

    def test_five_real_postings_are_present(self):
        self.assertEqual(len(self.metas), 5)

    def test_every_posting_analyzes_and_scores_in_range(self):
        for meta in self.metas:
            r = self.analyze(meta)
            self.assertGreaterEqual(r["score"], 0)
            self.assertLessEqual(r["score"], 100)
            self.assertTrue(r["findings"])
            self.assertTrue(r["jd"]["title"])

    def test_analysis_is_deterministic(self):
        a = self.analyze(self.metas[0])
        b = self.analyze(self.metas[0])
        self.assertEqual(a, b)

    def test_score_matches_penalties(self):
        r = self.analyze(self.metas[1])
        self.assertEqual(r["score"], max(0, 100 - sum(f["penalty"] for f in r["findings"])))

    def test_findings_are_ranked(self):
        r = self.analyze(self.metas[2])
        penalties = [f["penalty"] for f in r["findings"]]
        self.assertEqual(penalties, sorted(penalties, reverse=True))

    def test_coverage_counts_are_consistent(self):
        r = self.analyze(self.metas[0])
        c = r["coverage"]
        self.assertEqual(len(c["covered"]) + len(c["missing"]), len(c["required"]))

    def test_bands_are_ordered(self):
        self.assertIn("screen", engine.band(85))
        self.assertIn("risk", engine.band(65))
        self.assertIn("filtered", engine.band(45))
        self.assertIn("long shot", engine.band(10))

    def test_no_explanation_without_the_llm_layer(self):
        self.assertNotIn("explanation", self.analyze(self.metas[0]))


class TestLlmIsOffByDefault(unittest.TestCase):
    def test_not_available_without_a_key(self):
        os.environ.pop("REJECTME_LLM_API_KEY", None)
        self.assertFalse(llm.available())

    def test_explain_raises_without_a_key(self):
        os.environ.pop("REJECTME_LLM_API_KEY", None)
        with self.assertRaises(RuntimeError):
            llm.explain({"findings": []}, "jd", "resume")


if __name__ == "__main__":
    unittest.main()
