"""Build docs/join.html from docs/join.json.

The join itself: rejectme's own nine rules run over a real hirist posting's
description, then the funnel that posting actually produced. Two numbers, one
screen. Run with `python3 tools/build_join.py`.
"""

import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def esc(s):
    return html.escape(str(s if s is not None else ""))


CARD = """
    <div class="card">
      <div class="left">
        <div class="k">rejectme score</div>
        <div class="score {cls}">{score}<small>/100</small></div>
        <div class="band">{band}</div>
      </div>
      <div class="right">
        <div class="title">{title}</div>
        <div class="co">{company} / {cities} / {low} to {high} LPA</div>
        <div class="line"><b>{applied:,}</b> applied, <b>{opened:,}</b> were opened, <b>{short:,}</b> shortlisted, <b>{untouched:,}</b> never touched.</div>
        <div class="why">Top reason on this resume: {reason}</div>
      </div>
    </div>
"""


def main():
    data = json.loads((ROOT / "docs" / "join.json").read_text())
    cards = []
    for j in data["jobs"]:
        cls = "good" if j["score"] >= 80 else "mid" if j["score"] >= 60 else "bad"
        cards.append(CARD.format(
            cls=cls, score=j["score"], band=esc(j["band"]), title=esc(j["title"]),
            company=esc(j["company"]), cities=esc(j["cities"]),
            low=esc(j["band_lpa"][0]), high=esc(j["band_lpa"][1]),
            applied=j["applied"], opened=j["opened"], short=j["shortlisted"],
            untouched=j["untouched"], reason=esc(j["top_reason"]),
        ))
    html_out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>rejectme: the screen and the funnel</title>
<style>
  :root {{ --bg:#0b0d10; --panel:#12161b; --line:#232a33; --text:#e6edf3; --muted:#8b96a5;
          --green:#3fb950; --amber:#d29922; --red:#f85149; --accent:#58a6ff; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--text);
         font:15px/1.6 ui-sans-serif,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }}
  .wrap {{ max-width:960px; margin:0 auto; padding:44px 22px 80px; }}
  .eyebrow {{ font:600 12px/1 ui-monospace,Menlo,monospace; letter-spacing:.16em;
             text-transform:uppercase; color:var(--accent); }}
  h1 {{ font-size:32px; line-height:1.15; margin:14px 0 8px; letter-spacing:-.02em; }}
  p {{ margin:0 0 10px; }}
  a {{ color:var(--accent); text-decoration:none; }} a:hover {{ text-decoration:underline; }}
  .sub {{ color:var(--muted); max-width:720px; }}
  .prov {{ border:1px solid #1b3557; background:#0f1c2e; color:#a9c7e8; border-radius:10px;
          padding:10px 14px; font:12px/1.6 ui-monospace,Menlo,monospace; margin:16px 0 22px; }}
  .card {{ display:grid; grid-template-columns:150px 1fr; gap:18px; align-items:center;
          border:1px solid var(--line); background:var(--panel); border-radius:12px;
          padding:16px 18px; margin-bottom:10px; }}
  .k {{ font:600 10px/1.4 ui-monospace,Menlo,monospace; letter-spacing:.1em;
       text-transform:uppercase; color:var(--muted); }}
  .score {{ font:700 34px/1 ui-monospace,Menlo,monospace; margin-top:4px; }}
  .score small {{ font-size:12px; color:var(--muted); font-weight:400; }}
  .score.good {{ color:var(--green); }} .score.mid {{ color:var(--amber); }} .score.bad {{ color:var(--red); }}
  .band {{ font:11px/1.5 ui-monospace,Menlo,monospace; color:#6f7b8a; margin-top:6px; }}
  .title {{ font-weight:600; font-size:16px; }}
  .co {{ color:var(--muted); font-size:12px; margin-top:2px; }}
  .line {{ margin-top:8px; font-size:14px; }}
  .line b {{ font-family:ui-monospace,Menlo,monospace; }}
  .why {{ color:#7f8b99; font-size:12px; margin-top:6px; }}
  footer {{ margin-top:40px; padding-top:18px; border-top:1px solid var(--line);
           font:12px/1.7 ui-monospace,Menlo,monospace; color:#6f7b8a; }}
  @media (max-width:700px) {{ .card {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="eyebrow">rejectme / the screen and the funnel</div>
  <h1>What the screen says, and what actually happened.</h1>
  <p class="sub">For eight real hirist postings: the score this resume would get from the nine rules, and the fate of everyone who applied to that same posting. The left number is a prediction about one resume. The right numbers are what the employer did.</p>
  <div class="prov">Real hirist MCP data, pulled {esc(data['pulled_at'])} with <code>get_job</code> for the descriptions and <code>run_sql</code> for the application outcomes. Scores computed by <code>rejectme/engine.py</code> against <code>{esc(data['resume'])}</code>. Committed as <code>docs/join.json</code>. Jobs, skills, salaries and application outcomes are real; company names are fictional in that dataset.</div>
  {"".join(cards)}
  <p class="sub" style="margin-top:18px">Read the two extremes. A 31 with 1,805 applications and none of them opened is a posting that collected resumes and never looked. A 94 with 1,367 applications, 621 opened and 2 shortlisted is a posting that read people and still barely moved. A score is a guess about you; the funnel is what the market did to everyone.</p>
  <footer>
    <a href="index.html">The five postings</a> / <a href="market.html">The market</a> / <a href="playground.html">Paste a posting</a> / <a href="https://bytetrooper.github.io/builds/">All builds</a>
    <br>Built by <a href="https://github.com/ByteTrooper/rejectme">rejectme</a>.
  </footer>
</div>
</body>
</html>
"""
    (ROOT / "docs" / "join.html").write_text(html_out)
    print("wrote docs/join.html", len(html_out), "bytes")


if __name__ == "__main__":
    main()
