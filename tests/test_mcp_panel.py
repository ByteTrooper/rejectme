import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestMarketPage(unittest.TestCase):
    def setUp(self):
        self.html = open(os.path.join(ROOT, "docs", "market.html"), encoding="utf-8").read()

    def test_page_is_self_contained(self):
        self.assertNotRegex(self.html, r'<script[^>]+src="http')

    def test_page_holds_no_key_field(self):
        self.assertNotIn('type="password"', self.html)
        for bad in ("localStorage", "sessionStorage", "document.cookie"):
            self.assertNotIn(bad, self.html)

    def test_page_states_provenance(self):
        self.assertIn("Real hirist MCP data", self.html)

    def test_data_file_covers_all_five_postings(self):
        data = json.load(open(os.path.join(ROOT, "docs", "market.json"), encoding="utf-8"))
        self.assertEqual(len(data["market"]), 5)
        for slug, row in data["market"].items():
            self.assertTrue(row["jobs_any_skill"] > 0, slug)
            self.assertTrue(row["skills"])

    def test_playground_links_to_the_market(self):
        pg = open(os.path.join(ROOT, "docs", "playground.html"), encoding="utf-8").read()
        self.assertIn("market.html", pg)
        self.assertNotIn('id="mcp-token"', pg)


class TestNoKeyInRepo(unittest.TestCase):
    def test_no_bearer_token_anywhere(self):
        import re
        pattern = re.compile(r"tg_[A-Za-z0-9]{20,}")
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
            for name in filenames:
                path = os.path.join(dirpath, name)
                try:
                    text = open(path, encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                self.assertIsNone(pattern.search(text), f"a token appears in {path}")


if __name__ == "__main__":
    unittest.main()


class TestJoin(unittest.TestCase):
    def test_join_data_is_real_and_complete(self):
        data = json.load(open(os.path.join(ROOT, "docs", "join.json"), encoding="utf-8"))
        self.assertEqual(len(data["jobs"]), 8)
        for j in data["jobs"]:
            self.assertTrue(0 <= j["score"] <= 100, j["title"])
            self.assertGreater(j["applied"], 0, j["title"])
            self.assertEqual(j["opened"] + j["untouched"], j["applied"], j["title"])

    def test_join_page_renders_and_has_no_key(self):
        html = open(os.path.join(ROOT, "docs", "join.html"), encoding="utf-8").read()
        self.assertIn("rejectme score", html)
        self.assertNotIn('type="password"', html)
        self.assertNotRegex(html, r'<script[^>]+src="http')

    def test_join_page_is_reproducible(self):
        import subprocess, sys
        before = open(os.path.join(ROOT, "docs", "join.html"), encoding="utf-8").read()
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_join.py")], cwd=ROOT, check=True, capture_output=True)
        after = open(os.path.join(ROOT, "docs", "join.html"), encoding="utf-8").read()
        self.assertEqual(before, after)
