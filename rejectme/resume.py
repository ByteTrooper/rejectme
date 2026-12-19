"""Parse a resume into the same vocabulary, so the rules can compare like with like."""

import re

from . import lexicon
from .text import has_digits, is_bullet, lines, normalize, strip_bullet, years_required

TITLE_WORDS = ("engineer", "developer", "scientist", "analyst", "architect", "consultant",
               "lead", "manager", "intern")


def parse(text):
    raw_lines = lines(text)
    bullets = [strip_bullet(l) for l in raw_lines if is_bullet(l)]
    body = "\n".join(raw_lines)
    low = body.lower()

    stated_years = years_required(body)
    seniority = 0
    for word, level in lexicon.SENIORITY:
        if re.search(r"\b" + re.escape(word.strip()), low) and level > seniority:
            seniority = level

    degree = any(d in low for d in lexicon.DEGREE_WORDS) or bool(
        re.search(r"\b(b\.?tech|b\.?e\.?|bachelor|b\.?sc|m\.?tech|master)\b", low))

    quantified = [b for b in bullets if has_digits(b)]
    titles = [normalize(l) for l in raw_lines if any(w in l.lower() for w in TITLE_WORDS)
              and len(l) < 120][:8]

    return {
        "name": normalize(raw_lines[0]) if raw_lines else "",
        "years": stated_years,
        "skills": lexicon.find_skills(body),
        "domains": lexicon.find_domains(body),
        "seniority": seniority,
        "degree": degree,
        "cities": lexicon.find_cities(body),
        "bullet_count": len(bullets),
        "quantified_bullets": len(quantified),
        "quantified_share": round(len(quantified) / len(bullets), 2) if bullets else 0.0,
        "titles": titles,
        "mentions_remote": "remote" in low,
    }
