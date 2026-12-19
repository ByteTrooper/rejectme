import unittest

from rejectme import jd

SAMPLE = """Senior AI Engineer

About the role
We are building agent systems for healthcare customers.

Requirements:
- 5+ years of experience in backend engineering
- Strong Python and FastAPI
- Experience with Kubernetes in production
- Bachelor's degree in computer science

Nice to have:
- LangGraph
- Experience with voice agents
"""


class TestJd(unittest.TestCase):
    def setUp(self):
        self.p = jd.parse(SAMPLE, title="Senior AI Engineer")

    def test_requirements_are_collected(self):
        self.assertTrue(any("Python" in l for l in self.p["requirement_lines"]))

    def test_nice_to_have_is_separated(self):
        self.assertTrue(any("LangGraph" in l for l in self.p["nice_lines"]))
        self.assertNotIn("langgraph", self.p["skills_required"])

    def test_years(self):
        self.assertEqual(self.p["years"], 5)

    def test_seniority_from_the_title(self):
        self.assertEqual(self.p["seniority"], 2)
        self.assertEqual(self.p["seniority_word"], "senior")

    def test_seniority_is_not_taken_from_body_text(self):
        p = jd.parse("Software Engineer\nYou will mentor senior engineers.", title="Software Engineer")
        self.assertEqual(p["seniority"], 0)

    def test_seniority_from_years_when_title_is_flat(self):
        p = jd.parse("AI Engineer\n- 6+ years of experience", title="AI Engineer")
        self.assertEqual(p["seniority"], 2)

    def test_degree_required(self):
        self.assertTrue(self.p["degree_required"])

    def test_degree_not_required_is_negated(self):
        p = jd.parse("Engineer\n- Degree is not required\n- Python", title="Engineer")
        self.assertFalse(p["degree_required"])

    def test_domains(self):
        self.assertIn("healthcare", self.p["domains"])

    def test_city_aliases(self):
        p = jd.parse("Engineer\n- On-site in Bangalore", title="Engineer")
        self.assertEqual(p["cities"], ["bengaluru"])
        self.assertTrue(p["on_site"])


if __name__ == "__main__":
    unittest.main()
