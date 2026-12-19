"""The optional second layer, off by default.

The rules do the work. This adds prose on top, and it is deliberately not part of
the default path: no key, no network, no model, same answer every run.

Enable it with --llm and REJECTME_LLM_API_KEY set. Without the key it raises a
clear error rather than silently falling back, because a demo that quietly changes
behaviour depending on the environment is worse than one that refuses.
"""

import json
import os
import urllib.request

DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_URL = "https://api.openai.com/v1/chat/completions"

PROMPT = (
    "You are a hiring screen. You get a job description, a resume, and a list of "
    "deterministic findings. Do not add new findings. For each finding, rewrite the "
    "explanation in one sentence a candidate would find useful, and keep the fix "
    "concrete. Return JSON: {\"notes\": [{\"rule\": str, \"note\": str}]}."
)


def available():
    return bool(os.environ.get("REJECTME_LLM_API_KEY"))


def explain(result, jd_text, resume_text, model=None, url=None):
    key = os.environ.get("REJECTME_LLM_API_KEY")
    if not key:
        raise RuntimeError(
            "The LLM layer is off by default. Set REJECTME_LLM_API_KEY to use --llm, "
            "or drop the flag and the deterministic findings stand on their own."
        )
    payload = {
        "model": model or os.environ.get("REJECTME_LLM_MODEL", DEFAULT_MODEL),
        "messages": [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": json.dumps({
                "job_description": jd_text[:12000],
                "resume": resume_text[:8000],
                "findings": result["findings"],
            })},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0,
    }
    req = urllib.request.Request(
        url or os.environ.get("REJECTME_LLM_URL", DEFAULT_URL),
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = json.load(resp)
    content = body["choices"][0]["message"]["content"]
    return json.loads(content)
