"""Parse a job description into the things a screen actually checks."""

import re

from . import lexicon
from .text import is_bullet, lines, normalize, strip_bullet, years_required

REQUIREMENT_HEADINGS = ("requir", "qualif", "must have", "what you", "skills", "you have",
                        "you'll need", "you will need", "experience", "responsibilit")
NICE_HEADINGS = ("nice to have", "bonus", "preferred", "good to have", "plus if", "added advantage")
NEGATIONS = ("not required", "not mandatory", "no degree", "degree is not", "doesn't require",
             "does not require", "need not", "optional")


def _heading(line):
    s = strip_bullet(line).lower()
    return len(s) < 90 and (s.endswith(":") or s.isupper() or s.istitle() or len(s.split()) <= 6)


def parse(text, title=None, url=None, company=None):
    raw_lines = lines(text)
    in_requirements = False
    in_nice = False
    requirement_lines = []
    nice_lines = []

    for line in raw_lines:
        if not line.strip():
            continue
        low = line.lower()
        if _heading(line):
            if any(h in low for h in NICE_HEADINGS):
                in_nice, in_requirements = True, False
                continue
            if any(h in low for h in REQUIREMENT_HEADINGS):
                in_requirements, in_nice = True, False
                continue
        target = None
        if in_nice:
            target = nice_lines
        elif in_requirements:
            target = requirement_lines
        elif is_bullet(line):
            target = requirement_lines
        if target is not None:
            s = normalize(strip_bullet(line))
            if s:
                target.append(s)

    if not requirement_lines:
        requirement_lines = [normalize(l) for l in raw_lines if l.strip()][:40]

    body = "\n".join(requirement_lines)
    nice = "\n".join(nice_lines)
    everything = "\n".join(raw_lines)

    req_skills = lexicon.find_skills(body)
    nice_skills = [s for s in lexicon.find_skills(nice) if s not in req_skills]

    low = everything.lower()
    negated = any(n in low for n in NEGATIONS)
    degree_words = [d for d in lexicon.DEGREE_WORDS if d in low]
    degree_required = bool(degree_words) and not negated

    seniority, seniority_word = _seniority(title or _guess_title(raw_lines), years_required(everything))

    on_site = any(w in low for w in ("on-site", "onsite", "in office", "in-office", "hybrid", "work from office"))
    remote = "remote" in low
    cities = lexicon.find_cities(everything)

    return {
        "title": title or _guess_title(raw_lines),
        "company": company or "",
        "url": url or "",
        "requirement_lines": requirement_lines,
        "nice_lines": nice_lines,
        "skills_required": req_skills,
        "skills_nice": nice_skills,
        "skills_any": lexicon.find_skills(everything),
        "years": years_required(everything),
        "seniority": seniority,
        "seniority_word": seniority_word,
        "degree_required": degree_required,
        "degree_negated": negated and bool(degree_words),
        "on_site": on_site,
        "remote": remote,
        "cities": cities,
        "domains": lexicon.find_domains(everything),
    }


def _seniority(title, years):
    """Level from the title first, then from the years asked for. Body text is not trusted for this.

    A posting that says "you will mentor senior engineers" is not a senior posting, and
    scanning the whole body for the word is how a rules engine earns a reputation for
    being confidently wrong.
    """
    low = " " + title.lower() + " "
    for word, level in lexicon.SENIORITY:
        if level > 0 and re.search(r"\b" + re.escape(word.strip()), low):
            return level, word.strip()
    if years and years >= 8:
        return 3, "staff"
    if years and years >= 5:
        return 2, "senior"
    return 0, ""


def _guess_title(raw_lines):
    for line in raw_lines:
        if line.strip():
            return normalize(line)[:120]
    return ""
