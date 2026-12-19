"""Render the batch analysis to one static page."""

import json
import os

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")


def render(results, template_path=None):
    with open(template_path or TEMPLATE, encoding="utf-8") as f:
        html = f.read()
    payload = json.dumps(results, ensure_ascii=False).replace("</", "<\\/")
    return html.replace("__RESULTS_JSON__", payload)


def render_to_file(results, out_path, template_path=None):
    html = render(results, template_path)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path
