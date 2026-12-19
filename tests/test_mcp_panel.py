import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "docs", "playground.html")


class TestOddsPanel(unittest.TestCase):
    def setUp(self):
        self.html = open(PAGE, encoding="utf-8").read()

    def test_token_is_never_persisted(self):
        for bad in ("localStorage", "sessionStorage", "document.cookie", "indexedDB"):
            self.assertNotIn(bad, self.html, f"the page must not persist the key, found {bad}")

    def test_token_field_is_masked(self):
        self.assertIn('id="mcp-token"', self.html)
        self.assertIn('type="password"', self.html)

    def test_panel_calls_the_documented_tool(self):
        self.assertIn("search_jobs", self.html)
        self.assertIn("notifications/initialized", self.html)

    def test_panel_offers_the_proxy_fallback(self):
        self.assertIn("mcp-proxy", self.html)
        self.assertIn("127.0.0.1:8766", self.html)

    def test_proxy_module_serves_this_page(self):
        from rejectme import mcp_proxy
        self.assertTrue(os.path.isfile(os.path.join(mcp_proxy.DOCS_DIR, "playground.html")))

    def test_skills_come_from_the_pasted_posting(self):
        self.assertIn("parseJd(jd", self.html)


if __name__ == "__main__":
    unittest.main()
