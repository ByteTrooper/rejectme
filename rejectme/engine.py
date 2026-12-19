"""Analyze one application and rank the reasons it would be rejected."""

from . import jd as jd_mod
from . import resume as resume_mod
from . import rules

BANDS = [
    (80, "the screen is probably not your problem"),
    (60, "the screen is the risk, not the interview"),
    (40, "you would likely be filtered before a person reads it"),
    (0, "this one is a long shot"),
]


def band(score):
    for floor, label in BANDS:
        if score >= floor:
            return label
    return BANDS[-1][1]


def analyze(jd_text, resume_text, title=None, url=None, company=None, explain=None):
    jd = jd_mod.parse(jd_text, title=title, url=url, company=company)
    resume = resume_mod.parse(resume_text)
    findings = rules.run(jd, resume, jd_text)

    score = max(0, 100 - sum(f.penalty for f in findings))
    covered = [s for s in jd["skills_required"] if s in resume["skills"]]
    missing = [s for s in jd["skills_required"] if s not in resume["skills"]]

    result = {
        "jd": {k: jd[k] for k in ("title", "company", "url", "years", "seniority",
                                  "seniority_word", "degree_required", "remote", "on_site",
                                  "cities", "domains")},
        "resume": {k: resume[k] for k in ("name", "years", "degree", "seniority", "cities",
                                          "domains", "bullet_count", "quantified_share")},
        "score": score,
        "band": band(score),
        "findings": [f.as_dict() for f in findings],
        "coverage": {
            "required": jd["skills_required"],
            "covered": covered,
            "missing": missing,
            "coverage_pct": round(100.0 * len(covered) / len(jd["skills_required"]), 1)
            if jd["skills_required"] else 0.0,
        },
    }

    if explain is not None:
        result["explanation"] = explain(result, jd_text, resume_text)
    return result
