"""Command line entry point.

    python -m rejectme analyze --jd fixtures/jds/loop-ai-sde2.txt --resume fixtures/resume.txt
    python -m rejectme batch   --dir fixtures/jds --resume fixtures/resume.txt --out docs/results.json
    python -m rejectme render  --results docs/results.json --out docs/index.html
    python -m rejectme all
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from . import engine
from . import llm as llm_mod
from . import render as render_mod


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def cmd_analyze(args):
    explain = None
    if args.llm:
        explain = llm_mod.explain
    result = engine.analyze(
        _read(args.jd), _read(args.resume),
        title=args.title, url=args.url, company=args.company, explain=explain,
    )
    if args.json:
        print(json.dumps(result, indent=1))
        return 0
    print(f"{result['jd']['title'] or os.path.basename(args.jd)}")
    print(f"score {result['score']}/100: {result['band']}")
    print(f"skills: {len(result['coverage']['covered'])} of {len(result['coverage']['required'])} "
          f"required skills present ({result['coverage']['coverage_pct']}%)\n")
    for i, f in enumerate(result["findings"], start=1):
        print(f"{i}. [{f['severity']}] {f['title']}  (-{f['penalty']})")
        print(f"   {f['why']}")
        if f["jd_quote"]:
            where = f" (line {f['jd_line']})" if f["jd_line"] else ""
            print(f"   JD{where}: {f['jd_quote']}")
        print(f"   fix: {f['fix']}\n")
    if not result["findings"]:
        print("No rule fired.")
    return 0


def cmd_batch(args):
    index_path = os.path.join(args.dir, "index.json")
    if os.path.exists(index_path):
        metas = json.load(open(index_path, encoding="utf-8"))
    else:
        metas = [{"slug": os.path.splitext(f)[0], "company": "", "title": os.path.splitext(f)[0],
                  "url": ""} for f in sorted(os.listdir(args.dir)) if f.endswith(".txt")]
    resume = _read(args.resume)
    jobs = []
    for meta in metas:
        path = os.path.join(args.dir, f"{meta['slug']}.txt")
        if not os.path.exists(path):
            continue
        jobs.append(engine.analyze(
            _read(path), resume,
            title=meta.get("title"), url=meta.get("url"), company=meta.get("company"),
        ))
    results = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "resume": {"path": args.resume, "years": jobs[0]["resume"]["years"] if jobs else None},
        "jobs": jobs,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
    print(f"wrote {args.out}: {len(jobs)} postings")
    for j in sorted(jobs, key=lambda x: -x["score"]):
        print(f"  {j['score']:>3}  {j['jd']['company'] or j['jd']['title']:<22} {j['band']}")
    return 0


def cmd_render(args):
    results = json.load(open(args.results, encoding="utf-8"))
    print(f"wrote {render_mod.render_to_file(results, args.out)}")
    return 0


def cmd_mcp_proxy(args):
    from .mcp_proxy import serve
    serve(port=args.port, mcp_url=args.url)
    return 0


def cmd_all(args):
    args.dir = args.dir or "fixtures/jds"
    args.resume = args.resume or "fixtures/resume.txt"
    args.out = args.results or "docs/results.json"
    rc = cmd_batch(args)
    if rc:
        return rc
    args.results = args.out
    args.out = args.page or "docs/index.html"
    return cmd_render(args)


def build_parser():
    p = argparse.ArgumentParser(prog="rejectme",
                                description="The reasons you would be rejected, before you apply.")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analyze", help="analyze one posting against one resume")
    a.add_argument("--jd", required=True)
    a.add_argument("--resume", required=True)
    a.add_argument("--title")
    a.add_argument("--company")
    a.add_argument("--url")
    a.add_argument("--json", action="store_true")
    a.add_argument("--llm", action="store_true", help="add the optional LLM explanation layer")
    a.set_defaults(func=cmd_analyze)

    b = sub.add_parser("batch", help="analyze every posting in a directory")
    b.add_argument("--dir", required=True)
    b.add_argument("--resume", required=True)
    b.add_argument("--out", required=True)
    b.set_defaults(func=cmd_batch)

    r = sub.add_parser("render", help="render a results file to a static page")
    r.add_argument("--results", required=True)
    r.add_argument("--out", required=True)
    r.set_defaults(func=cmd_render)

    px = sub.add_parser("mcp-proxy", help="serve the playground locally and proxy /mcp to hirist")
    px.add_argument("--port", type=int, default=8766)
    px.add_argument("--url")
    px.set_defaults(func=cmd_mcp_proxy)

    al = sub.add_parser("all", help="batch then render")
    al.add_argument("--dir")
    al.add_argument("--resume")
    al.add_argument("--results")
    al.add_argument("--page")
    al.set_defaults(func=cmd_all)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)
