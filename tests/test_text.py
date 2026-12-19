import unittest

from rejectme.text import find_quote, has_digits, strip_bullet, years_required


class TestYears(unittest.TestCase):
    def test_plain_plus(self):
        self.assertEqual(years_required("5+ years of Python"), 5)

    def test_range_uses_the_low_end(self):
        self.assertEqual(years_required("2-5 years experience"), 2)

    def test_range_with_en_dash(self):
        self.assertEqual(years_required("2\u20135 years experience"), 2)

    def test_range_with_to(self):
        self.assertEqual(years_required("3 to 6 years"), 3)

    def test_decimal_years(self):
        self.assertEqual(years_required("2.8 years in production"), 2.8)

    def test_salary_line_is_ignored(self):
        self.assertIsNone(years_required("\u20b920,00,000 - \u20b950,00,000 a year"))

    def test_missing(self):
        self.assertIsNone(years_required("no figure here"))

    def test_largest_of_several(self):
        self.assertEqual(years_required("2 years in one team, 6 years overall"), 6)


class TestQuotes(unittest.TestCase):
    def test_quote_returns_the_line_number(self):
        text = "line one\nWe require strong Python skills.\nline three"
        n, q = find_quote(text, ["python"])
        self.assertEqual(n, 2)
        self.assertIn("Python", q)

    def test_missing_needle(self):
        self.assertEqual(find_quote("nothing here", ["kubernetes"]), (None, None))

    def test_long_quote_is_cut_on_a_word(self):
        text = "- " + "word " * 100
        n, q = find_quote(text, ["word"], max_len=60)
        self.assertLessEqual(len(q), 63)
        self.assertTrue(q.endswith("..."))

    def test_bullet_stripping(self):
        self.assertEqual(strip_bullet("- Python"), "Python")
        self.assertEqual(strip_bullet("* Python"), "Python")
        self.assertEqual(strip_bullet("2. Python"), "Python")

    def test_has_digits(self):
        self.assertTrue(has_digits("p95 1.2s"))
        self.assertFalse(has_digits("no numbers"))


if __name__ == "__main__":
    unittest.main()
