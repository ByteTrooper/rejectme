"""The rules. Each one names a reason a screen would drop you, and the sentence that causes it.

Penalties are fixed per rule so the ranking is reproducible and arguable. Severity
is the reader-facing label: a blocker is a reason a human would stop reading, a
major is a reason a filter or a fast reader would, a minor is friction.
"""

from dataclasses import dataclass, field, asdict

from .lexicon import label
from .text import find_quote

SEVERITY_ORDER = {"blocker": 0, "major": 1, "minor": 2}


@dataclass
class Finding:
    rule: str
    title: str
    severity: str
    penalty: int
    why: str
    fix: str
    jd_quote: str = ""
    jd_line: int = 0
    resume_evidence: str = ""

    def as_dict(self):
        return asdict(self)


def _quote(jd_text, words):
    return find_quote(jd_text, words)


def years_gap(jd, resume, jd_text):
    need = jd["years"]
    have = resume["years"]
    if not need:
        return None
    line, quote = _quote(jd_text, ["year"])
    if have is None:
        return Finding(
            rule="years_not_stated", title="The JD asks for years and the resume never totals them",
            severity="major", penalty=10,
            why=f"The posting asks for {need:g}+ years. The resume has dated roles but no total, so a "
                "reader has to do arithmetic, and a filter will not.",
            fix=f"Add one line near the top: {need} years or your real total, in the same words the JD uses.",
            jd_quote=quote or "", jd_line=line,
            resume_evidence="No 'N years' figure found anywhere in the resume.",
        )
    gap = need - have
    if gap < 1:
        return None
    severity = "blocker" if gap >= 3 else "major"
    penalty = 30 if gap >= 3 else 15
    return Finding(
        rule="years_gap", title=f"The JD asks for {need}+ years and the resume shows {have}",
        severity=severity, penalty=penalty,
        why=f"A gap of {gap:g} year{'s' if gap != 1 else ''} is the first thing a screen checks and the "
            "cheapest reason to stop reading.",
        fix=(f"Nothing in the wording fixes a {gap:g} year gap. Either apply only to postings that ask for "
             f"{have:g} years or fewer, or lead with the work that predates the counter and let the dates argue."),
        jd_quote=quote or "", jd_line=line,
        resume_evidence=f"Resume states {have} years.",
    )


def missing_required_skills(jd, resume, jd_text):
    out = []
    missing = [s for s in jd["skills_required"] if s not in resume["skills"]]
    for skill in missing[:6]:
        line, quote = _quote(jd_text, [skill] + _aliases(skill))
        must = quote and any(w in quote.lower() for w in ("must", "required", "strong", "solid", "proficien"))
        out.append(Finding(
            rule="required_skill_missing",
            title=f"The JD names {label(skill)} and the resume never does",
            severity="major" if must else "minor",
            penalty=12 if must else 6,
            why=("The posting lists it among requirements. A keyword screen drops the application before "
                 "a person reads it." if not must else
                 "The posting words it as a requirement, which is the version that gets enforced."),
            fix=f"Name {label(skill)} only if you have used it. One line in a role, with what it did, beats a "
                "skills-list entry. If you have not used it, that is the honest answer and this posting "
                "is the wrong one.",
            jd_quote=quote or "", jd_line=line,
            resume_evidence=f"Resume mentions {len(resume['skills'])} of the JD's skills; {label(skill)} is not one.",
        ))
    return out


def _aliases(skill):
    from .lexicon import SKILLS
    return SKILLS.get(skill, [])


def missing_nice_skills(jd, resume, jd_text):
    missing = [s for s in jd["skills_nice"] if s not in resume["skills"]]
    if not missing:
        return None
    return Finding(
        rule="nice_skill_missing", title="Preferred skills the resume does not mention",
        severity="minor", penalty=4,
        why="These are listed as nice to have, so they do not filter you out on their own. They do decide "
            "between two otherwise equal candidates.",
        fix="Add the ones you have. Leave the rest: padding a resume with unheld skills is the failure this "
            "tool exists to catch.",
        jd_quote=f"{len(missing)} preferred skills: " + ", ".join(label(s) for s in missing[:6]),
        resume_evidence="None of them appear in the resume.",
    )


def seniority_gap(jd, resume, jd_text):
    if jd["seniority"] < 2:
        return None
    if resume["seniority"] >= jd["seniority"] - 1:
        return None
    line, quote = _quote(jd_text, [jd["seniority_word"]] if jd["seniority_word"] else ["senior"])
    return Finding(
        rule="seniority_gap", title=f"The posting is {jd['seniority_word'] or 'senior'} and the resume titles are not",
        severity="major", penalty=12,
        why="Title level is the fastest filter there is. If the resume says Engineer and the posting says "
            "Senior, the reader has to decide you are underlevelled before they read a bullet.",
        fix="Either target the non-senior version of the role, or make scope visible in the first line: "
            "systems owned, people unblocked, decisions made. Do not retitle yourself.",
        jd_quote=quote or "", jd_line=line,
        resume_evidence="Titles found: " + (", ".join(resume["titles"][:3]) or "none"),
    )


def education_gate(jd, resume, jd_text):
    if not jd["degree_required"] or resume["degree"]:
        return None
    line, quote = _quote(jd_text, ["degree", "bachelor", "b.tech", "master"])
    return Finding(
        rule="education_gate", title="The JD gates on a degree and the resume does not state one",
        severity="blocker", penalty=20,
        why="Degree requirements are mechanical at the application stage. If the resume does not answer it, "
            "the form answers for you.",
        fix="State the qualification plainly in the education line, or apply where the posting says the "
            "degree is not required.",
        jd_quote=quote or "", jd_line=line,
        resume_evidence="No degree line detected.",
    )


def location_friction(jd, resume, jd_text):
    if jd["remote"] and not jd["on_site"]:
        return None
    if not jd["on_site"] and not jd["cities"]:
        return None
    overlap = [c for c in jd["cities"] if c in resume["cities"]]
    if overlap:
        return None
    line, quote = _quote(jd_text, ["on-site", "onsite", "hybrid", "office", "location"])
    where = ", ".join(jd["cities"][:2]) or "the posted location"
    return Finding(
        rule="location_friction", title=f"The posting wants presence in {where} and the resume does not say you are there",
        severity="minor", penalty=6,
        why="It is not disqualifying, but it is a question the reader has to ask, and unanswered questions "
            "are how applications die quietly.",
        fix="Put the city on the resume header if you are there or willing to move, and say which. One word "
            "removes the question.",
        jd_quote=quote or "", jd_line=line,
        resume_evidence="Cities found in resume: " + (", ".join(resume["cities"]) or "none"),
    )


def domain_gap(jd, resume, jd_text):
    if not jd["domains"]:
        return None
    missing = [d for d in jd["domains"] if d not in resume["domains"]]
    if not missing:
        return None
    return Finding(
        rule="domain_gap", title=f"The JD is in {', '.join(missing[:2])} and the resume never mentions it",
        severity="minor", penalty=4,
        why="Domain language is how a reader decides you will need teaching. It is usually the cheapest gap "
            "to close, and the most often left open.",
        fix="Name the closest domain you have worked in, in the JD's own vocabulary, in the first two lines "
            "of the summary.",
        jd_quote="", resume_evidence="Domains found in resume: " + (", ".join(resume["domains"]) or "none"),
    )


def unquantified_resume(jd, resume, jd_text):
    if resume["bullet_count"] < 4 or resume["quantified_share"] >= 0.3:
        return None
    return Finding(
        rule="unquantified_resume", title="Most bullets carry no number",
        severity="minor", penalty=5,
        why=f"{resume['quantified_bullets']} of {resume['bullet_count']} bullets contain a figure. Without "
            "one, a reader cannot tell a large project from a small one, so they assume small.",
        fix="Add a number to the three bullets that matter most: latency, scale, cost, or count. One number "
            "per bullet is enough.",
        jd_quote="", resume_evidence=f"{resume['quantified_bullets']}/{resume['bullet_count']} bullets quantified.",
    )


def title_mismatch(jd, resume, jd_text):
    jd_title = jd["title"].lower()
    for family in ("machine learning", "data", "frontend", "backend", "devops", "product"):
        if family in jd_title and family not in " ".join(resume["titles"]).lower() \
                and family not in " ".join(resume["skills"]).lower():
            return Finding(
                rule="title_mismatch", title=f"The posting is a {family} role and the resume does not claim that family",
                severity="minor", penalty=5,
                why="Readers match on the family in the title before anything else.",
                fix=f"Use the family's word once, where it is true, in the summary line.",
                jd_quote=jd["title"], resume_evidence="Titles found: " + (", ".join(resume["titles"][:3]) or "none"),
            )
    return None


RULES = [
    years_gap,
    missing_required_skills,
    missing_nice_skills,
    seniority_gap,
    education_gate,
    location_friction,
    domain_gap,
    unquantified_resume,
    title_mismatch,
]


def run(jd, resume, jd_text):
    findings = []
    for rule in RULES:
        result = rule(jd, resume, jd_text)
        if result is None:
            continue
        findings.extend(result if isinstance(result, list) else [result])
    findings.sort(key=lambda f: (-f.penalty, SEVERITY_ORDER.get(f.severity, 9), f.rule))
    return findings
