# rejectme

The reasons you would be rejected, before you apply. Paste a job description and a resume, get the reasons a screen would drop you, ranked, each with the sentence in the posting that causes it and the smallest fix that removes it.

**Live page:** https://bytetrooper.github.io/rejectme/

## The problem

Rejection is silent. You send a resume into a portal, hear nothing for three weeks, and never learn which line did it. The reasons are almost always boring and knowable in advance: the posting asked for five years and you have three, it named Kubernetes and your resume never does, it wants someone in Pune and your header says Bengaluru, it wants a degree and your education line is a paragraph about being self taught.

None of that needs an interview to find. It needs the posting read properly, the resume read properly, and the two compared line by line. That is a text problem, not a judgement problem, which is why it can be done deterministically and for free.

## What it does

- Parses a job description into requirements, nice-to-haves, years asked, seniority, degree gate, location, skills and domain.
- Parses a resume into the same vocabulary.
- Runs nine rules over the pair. Each returns a reason, a severity, a fixed penalty, the exact line from the posting, and the smallest fix.
- Scores 100 minus the penalties, and ranks the reasons so the first card is the one that would actually stop you.
- Analyzes a whole directory of postings in one pass and renders the results to a static page.

The three severities:

| Severity | Meaning |
| --- | --- |
| `blocker` | A person stops reading. Years gap of three or more, or a degree gate the resume does not answer. |
| `major` | A filter or a fast reader drops you. A required skill you never mention, a seniority mismatch. |
| `minor` | Friction that decides between two equal candidates. Location, domain language, unquantified bullets. |

## No API key, by design

The rules do the work. There is no model call in the analysis, the score or the page, which is why it runs offline, costs nothing, and gives the same answer twice. That matters when you are comparing twenty postings in one sitting: a tool that answers differently each run is a tool you cannot trust to rank.

An LLM layer exists in `rejectme/llm.py` and is off by default. Run with `--llm` and `REJECTME_LLM_API_KEY` set and it adds one rewritten sentence per finding. Without the key it raises rather than silently falling back, because a tool that quietly changes behaviour depending on the environment is worse than one that refuses.

## The nine rules

| Rule | Fires when |
| --- | --- |
| `years_gap` | The posting asks for more years than the resume states. Three or more is a blocker. |
| `years_not_stated` | The posting asks for years and the resume never totals them. |
| `required_skill_missing` | A skill in the requirements never appears in the resume. |
| `nice_skill_missing` | Preferred skills absent, aggregated into one finding. |
| `seniority_gap` | The title says senior, staff or lead and the resume titles do not. |
| `education_gate` | A degree is required and the resume does not state one. |
| `location_friction` | The posting wants presence in a city the resume does not mention. |
| `domain_gap` | The posting's domain never appears in the resume. |
| `unquantified_resume` | Fewer than 30 percent of bullets carry a number. |

Two details that took care, because a rules engine that is confidently wrong is worse than no engine:

- **A range asks for its low end.** "2-5 years" is a two year gate. Reading it as five would tell a qualified candidate to skip a posting they fit.
- **Seniority comes from the title, then from the years.** A posting that says "you will mentor senior engineers" is not a senior posting. Scanning the body for the word is how a rule earns a reputation for being wrong.

## In the browser

[docs/playground.html](https://bytetrooper.github.io/rejectme/playground.html) is the same nine rules running in the page, no server and no key. Paste a posting, paste a resume, and the reasons appear ranked with the line that causes each one. Nothing leaves the browser: there is no request in that file.

The Python is the reference implementation and the one under test. The browser page is a port of `rejectme/rules.py` over the same lexicon subset, and a test asserts that every rule id in the Python source appears in the port, so the two cannot drift apart silently.

## Run it in one command

```bash
python3 -m rejectme all
```

That reads every posting in `fixtures/jds/`, scores it against `fixtures/resume.txt`, writes `docs/results.json` and renders `docs/index.html`. Python 3.10 or newer, standard library only, no install step.

One posting, human readable:

```bash
python3 -m rejectme analyze --jd fixtures/jds/100ms-ai-agents.txt --resume fixtures/resume.txt
```

Machine readable:

```bash
python3 -m rejectme analyze --json --jd my-jd.txt --resume my-resume.txt
```

## What is real here

The five postings are real, fetched from public job boards on 19 December 2026, and the URLs are recorded in `fixtures/jds/index.json`. Two of them are from Harshith's own application pipeline (Loop AI and 100ms), the other three are live postings at companies of the same shape, used to prove the rules generalise rather than fit one posting.

Every quote in the output is a real line from the posting, with its line number. Nothing is generated.

## Where the market numbers come from

`docs/market.html` renders from `docs/market.json`, which is real hirist MCP output pulled once with `run_sql`
over jobs and job_skills, active jobs only. The key was passed in an environment variable at pull time and is
not in this repo, any page, or any commit. Jobs, skills and salaries are real; company names in that dataset
are fictional.

## What is mocked

- **The resume is a fixture.** `fixtures/resume.txt` is built from a real career profile so the demo compares against something honest. It is not the PDF he sends to employers.
- **Resume parsing is section-agnostic.** It reads skills and years from the whole document rather than a strict schema. A resume with unusual headings still works, and the tests cover the common shapes, but a scanned PDF would need text extraction first, which this does not do.
- **The LLM layer is untested against a live provider.** It is off by default and the tests only assert that it refuses without a key.
- **Nine rules is not a complete model of a hiring screen.** It covers the mechanical reasons. A human rejection for culture, timing or a role already filled is invisible to this and always will be.

## Tests

```bash
python3 -m unittest discover -s tests
```

58 tests, standard library `unittest`, no network. They cover the text parsing (including ranges, en dashes and salary lines that must not be read as experience), the JD parser, the resume parser, every rule including the severity thresholds, determinism on all five real postings, the render step and the CLI end to end.

## Layout

```
rejectme/
  lexicon.py   skills, domains, cities and their aliases
  text.py      sentence, bullet, quote and years helpers
  jd.py        parse a posting into requirements, years, seniority, gates
  resume.py    parse a resume into the same vocabulary
  rules.py     the nine rules, each with its penalty and its fix
  engine.py    analyze one posting, rank the reasons, score it
  llm.py       the optional layer, off by default
  render.py    render a batch to one static page
  cli.py       analyze, batch, render, all
fixtures/      five real postings and one resume
docs/          generated results.json, index.html, and the playground page (GitHub Pages)
tests/         58 tests, no network
```

## License

MIT. See `LICENSE`.

## The screen and the funnel

`docs/join.html` is the join that neither repo could do alone: rejectme's nine rules run over a real hirist
posting's own description, then the funnel that posting actually produced. A 31 on the screen beside 1,805
applications and none of them opened is a posting that collected resumes and never looked. Both numbers come
from committed data, pulled once with `get_job` and `run_sql`. Rebuild it with `python3 tools/build_join.py`.
