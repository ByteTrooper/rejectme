import json
import os
import tempfile
import unittest

from rejectme import render
from rejectme.cli import main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestRender(unittest.TestCase):
    def setUp(self):
        self.results = json.load(open(os.path.join(ROOT, "docs", "results.json"), encoding="utf-8"))
        self.html = render.render(self.results)

    def test_placeholder_replaced(self):
        self.assertNotIn("__RESULTS_JSON__", self.html)

    def test_no_network_dependency(self):
        self.assertNotRegex(self.html, r'<script[^>]+src="http')

    def test_data_is_embedded(self):
        self.assertIn('id="results"', self.html)
        self.assertIn(self.results["jobs"][0]["jd"]["company"], self.html)

    def test_script_tag_in_data_cannot_break_out(self):
        r = json.loads(json.dumps(self.results))
        r["jobs"][0]["findings"][0]["title"] = "</script><script>alert(1)</script>"
        self.assertNotIn("</script><script>alert(1)", render.render(r))


class TestCli(unittest.TestCase):
    def test_analyze_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "r.json")
            import contextlib, io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(["analyze", "--json", "--jd", os.path.join(ROOT, "fixtures", "jds", "loop-ai-sde2.txt"),
                           "--resume", os.path.join(ROOT, "fixtures", "resume.txt")])
            self.assertEqual(rc, 0)
            doc = json.loads(buf.getvalue())
            self.assertIn("findings", doc)

    def test_batch_then_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            results = os.path.join(tmp, "results.json")
            page = os.path.join(tmp, "index.html")
            self.assertEqual(main(["batch", "--dir", os.path.join(ROOT, "fixtures", "jds"),
                                   "--resume", os.path.join(ROOT, "fixtures", "resume.txt"),
                                   "--out", results]), 0)
            self.assertEqual(main(["render", "--results", results, "--out", page]), 0)
            self.assertTrue(os.path.getsize(page) > 5000)


if __name__ == "__main__":
    unittest.main()
