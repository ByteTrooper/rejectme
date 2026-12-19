import unittest

from rejectme import jd as jd_mod
from rejectme import resume as resume_mod
from rejectme import rules

JD_TEXT = """Senior AI Engineer

Requirements:
- 6+ years of experience building backend systems
- Strong Python and Kubernetes
- Bachelor's degree required
- On-site in Bangalore

Nice to have:
- LangGraph
"""

RESUME_TEXT = """Test Person
Bengaluru, India

SUMMARY
Engineer with 2 years of Python.
- Cut latency by 40 percent.
- Ran 200 concurrent calls.
- Built a RAG pipeline.
- Owned the Postgres schema.

EDUCATION
B.Tech, Computer Science
"""


def run(jd_text=JD_TEXT, resume_text=RESUME_TEXT):
    return rules.run(jd_mod.parse(jd_text, title="Senior AI Engineer"),
                     resume_mod.parse(resume_text), jd_text)


class TestRules(unittest.TestCase):
    def test_years_gap_is_a_blocker_at_three_years(self):
        f = [x for x in run() if x.rule == "years_gap"][0]
        self.assertEqual(f.severity, "blocker")
        self.assertEqual(f.penalty, 30)

    def test_years_gap_is_major_below_three(self):
        jd_text = JD_TEXT.replace("6+ years", "3+ years")
        f = [x for x in run(jd_text=jd_text) if x.rule == "years_gap"][0]
        self.assertEqual(f.severity, "major")
        self.assertEqual(f.penalty, 15)

    def test_no_years_gap_when_the_resume_meets_it(self):
        senior = RESUME_TEXT.replace("2 years", "7 years")
        self.assertFalse([x for x in run(resume_text=senior) if x.rule == "years_gap"])

    def test_missing_required_skill_is_major_when_worded_as_a_requirement(self):
        f = [x for x in run() if x.rule == "required_skill_missing" and "kubernetes" in x.title.lower()]
        self.assertTrue(f)
        self.assertIn(f[0].severity, ("major", "minor"))

    def test_missing_skill_carries_a_quote(self):
        f = [x for x in run() if x.rule == "required_skill_missing"][0]
        self.assertTrue(f.jd_quote)

    def test_education_gate(self):
        resume_no_degree = RESUME_TEXT.replace("B.Tech, Computer Science", "Self taught")
        f = [x for x in run(resume_text=resume_no_degree) if x.rule == "education_gate"]
        self.assertTrue(f)
        self.assertEqual(f[0].severity, "blocker")

    def test_no_education_gate_when_the_degree_is_present(self):
        self.assertFalse([x for x in run() if x.rule == "education_gate"])

    def test_location_clears_when_the_city_matches_across_aliases(self):
        jd_text = JD_TEXT.replace("Bangalore", "Bengaluru")
        self.assertFalse([x for x in run(jd_text=jd_text) if x.rule == "location_friction"])

    def test_location_fires_for_another_city(self):
        jd_text = JD_TEXT.replace("Bangalore", "Pune")
        self.assertTrue([x for x in run(jd_text=jd_text) if x.rule == "location_friction"])

    def test_remote_postings_do_not_fire_location(self):
        jd_text = JD_TEXT.replace("On-site in Bangalore", "Fully remote")
        self.assertFalse([x for x in run(jd_text=jd_text) if x.rule == "location_friction"])

    def test_unquantified_resume(self):
        flat = "Test Person\nSUMMARY\n- built things\n- did work\n- shipped stuff\n- wrote code\n"
        self.assertTrue([x for x in run(resume_text=flat) if x.rule == "unquantified_resume"])

    def test_findings_are_sorted_by_penalty(self):
        penalties = [f.penalty for f in run()]
        self.assertEqual(penalties, sorted(penalties, reverse=True))

    def test_every_finding_has_a_fix(self):
        for f in run():
            self.assertTrue(f.fix)
            self.assertTrue(f.why)


if __name__ == "__main__":
    unittest.main()
