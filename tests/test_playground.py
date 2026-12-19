import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "docs", "playground.html")


class TestPlayground(unittest.TestCase):
    def setUp(self):
        self.html = open(PAGE, encoding="utf-8").read()

    def test_page_exists_and_loads_nothing_remote(self):
        self.assertGreater(len(self.html), 8000)
        self.assertNotRegex(self.html, r'<script[^>]+src="http')
        self.assertNotIn("XMLHttpRequest", self.html)

    def test_the_page_makes_no_request_at_all(self):
        # The rules are local. The market numbers live on market.html, pulled once and
        # committed, so this page needs no key and calls nothing.
        self.assertEqual(self.html.count("fetch("), 0)
        self.assertNotIn("hiristTechground/mcp", self.html)

    def test_covers_the_same_rules_as_python(self):
        from rejectme.rules import RULES
        from rejectme import rules as rules_mod
        import inspect
        source = inspect.getsource(rules_mod)
        ids = set(re.findall(r'rule="([a-z_]+)"', source))
        for rid in ids:
            self.assertIn(rid, self.html, f"playground is missing rule {rid}")

    def test_index_links_to_the_playground(self):
        index = open(os.path.join(ROOT, "docs", "index.html"), encoding="utf-8").read()
        self.assertIn("playground.html", index)

    def test_example_is_prefilled(self):
        self.assertIn('id="ex-jd"', self.html)
        self.assertIn('id="ex-cv"', self.html)


if __name__ == "__main__":
    unittest.main()
