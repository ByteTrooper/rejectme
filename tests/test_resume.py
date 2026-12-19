import unittest

from rejectme import resume

SAMPLE = """Test Person
Bengaluru, India

SUMMARY
Engineer with 4 years of Python.
- Cut latency by 40 percent.
- Ran 200 concurrent calls.
- Built a RAG pipeline.
- Owned the Postgres schema.

SKILLS
Python, FastAPI, Postgres, Docker

EDUCATION
B.Tech, Computer Science
"""


class TestResume(unittest.TestCase):
    def setUp(self):
        self.r = resume.parse(SAMPLE)

    def test_years(self):
        self.assertEqual(self.r["years"], 4)

    def test_skills(self):
        for s in ("python", "fastapi", "postgres", "docker"):
            self.assertIn(s, self.r["skills"])

    def test_degree(self):
        self.assertTrue(self.r["degree"])

    def test_quantified_share(self):
        self.assertEqual(self.r["quantified_share"], 0.5)

    def test_cities(self):
        self.assertIn("bengaluru", self.r["cities"])

    def test_bullets_without_numbers_are_counted(self):
        r = resume.parse("X\nSUMMARY\n- built things\n- did work\n- shipped stuff\n- wrote code\n")
        self.assertEqual(r["quantified_bullets"], 0)
        self.assertEqual(r["bullet_count"], 4)


if __name__ == "__main__":
    unittest.main()
