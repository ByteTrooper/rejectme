"""Small text helpers shared by the JD and resume parsers."""

import re

BULLET = re.compile(r"^\s*(?:[-*\u2022\u00b7\u25cf]|\d+[.)])\s+")


def lines(text):
    return [l.rstrip() for l in text.splitlines()]


def is_bullet(line):
    return bool(BULLET.match(line))


def strip_bullet(line):
    return BULLET.sub("", line).strip()


def sentences(line):
    parts = re.split(r"(?<=[.!?])\s+", line.strip())
    return [p for p in parts if p.strip()]


def normalize(text):
    return re.sub(r"\s+", " ", text).strip()


def find_quote(text, needle_words, max_len=180):
    """Return (line_number, line_text) for the first line mentioning any needle."""
    if not needle_words:
        return None, None
    for i, line in enumerate(lines(text), start=1):
        low = line.lower()
        if any(w.lower() in low for w in needle_words):
            q = normalize(strip_bullet(line))
            if len(q) > max_len:
                q = q[:max_len].rsplit(" ", 1)[0] + "..."
            return i, q
    return None, None


def years_required(text):
    """The largest experience figure stated in the text, or None.

    A range asks for its low end: "2-5 years" is a two year gate, not a five year one.
    Salary lines are skipped, because "20,00,000 a year" is money, not experience.
    """
    found = []
    pattern = (r"(\d{1,2}(?:\.\d)?)\s*(?:\+|plus)?\s*(?:[-–—]|to)?\s*"
               r"(\d{1,2}(?:\.\d)?)?\s*\+?\s*years?")
    money = ("\u20b9", "$", "\u20ac", "\u00a3", "lpa", "per annum", "salary", "ctc", "a year")
    for line in text.lower().splitlines():
        if any(m in line for m in money):
            continue
        for m in re.finditer(pattern, line):
            a = float(m.group(1))
            b = float(m.group(2)) if m.group(2) else a
            found.append(min(a, b))
    if not found:
        return None
    top = max(found)
    return int(top) if top == int(top) else top


def has_digits(text):
    return bool(re.search(r"\d", text))
