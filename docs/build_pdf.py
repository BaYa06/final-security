"""Build the report and slides PDFs with Google Chrome (no LaTeX/pandoc needed).

Usage:
    .venv/bin/python docs/build_pdf.py                  # both, TeamName MQTT
    .venv/bin/python docs/build_pdf.py report --team X  # only the report
    .venv/bin/python docs/build_pdf.py --final          # refuse if TODO/DRAFT is left
Output: submission/CAD_MiniProject_P13_<TeamName>_{Report,Slides}.pdf (not in git)
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = ROOT / "submission"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Course rules: 11-12 pt, A4; serif body reads better in print
REPORT_CSS = """
@page { size: A4; margin: 2.2cm 2cm; }
body { font-family: "Times New Roman", Times, serif; font-size: 11pt; line-height: 1.35; }
h1 { font-size: 20pt; text-align: center; margin-top: 30%; }
h2 { font-size: 14pt; margin-top: 1.2em; }
h3 { font-size: 12pt; }
.title-page { text-align: center; page-break-after: always; }
.title-page p { text-align: center; }
p { text-align: justify; margin: 0.4em 0; }
table { border-collapse: collapse; font-size: 9.5pt; margin: 0.6em auto; }
th, td { border: 1px solid #999; padding: 2px 6px; }
img { display: block; max-width: 62%; margin: 0.6em auto 0.2em; }
/* two figures side by side: <div class="figrow" markdown="1"> in report.md */
.figrow { display: flex; gap: 0.5cm; align-items: flex-start; }
.figrow p { flex: 1; margin: 0; }
.figrow img { max-width: 100%; }
blockquote { border-left: 4px solid #e0a000; background: #fff6dd; margin: 0.5em 0; padding: 0.2em 0.8em;
             font-family: Helvetica, Arial, sans-serif; font-size: 9pt; }
code { font-size: 9.5pt; }
.caption { text-align: center; font-size: 9.5pt; margin-bottom: 0.8em; }
"""


def chrome_pdf(html_path, pdf_path):
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                   check=True, capture_output=True)
    # Rough page count from the PDF objects, to check the 8-12 page limit
    pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf_path.read_bytes()))
    print(f"{pdf_path.relative_to(ROOT)}: {pages} pages")


def check_final(text, name):
    # HTML comments hold the instructions that mention TODO/DRAFT themselves; skip them
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    left =[line.strip() for line in text.splitlines() if "TODO" in line or "DRAFT" in line]
    if left:
        sys.exit(f"{name}: {len(left)} TODO/DRAFT line(s) left, first: {left[0][:100]}")


def build_report(team, final):
    text = (DOCS / "report.md").read_text(encoding="utf-8")
    if final:
        check_final(text, "report.md")
    # md_in_html: markdown inside <div class="title-page">
    body = markdown.markdown(text, extensions=["tables", "md_in_html"])
    # Image alt text -> visible numbered caption under the figure
    n = 0
    def caption(m):
        nonlocal n
        n += 1
        return f'{m.group(0)}<div class="caption">Fig. {n}. {m.group(1)}</div>'
    body = re.sub(r'<img alt="([^"]*)"[^>]*>', caption, body)
    # <base> makes ../results/figures/*.png resolve relative to docs/
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><base href="{DOCS.as_uri()}/">'
            f"<style>{REPORT_CSS}</style></head><body>{body}</body></html>")
    html_path = OUT / "report.html"
    html_path.write_text(html, encoding="utf-8")
    chrome_pdf(html_path, OUT / f"CAD_MiniProject_P13_{team}_Report.pdf")


def build_slides(team, final):
    src = DOCS / "slides.html"
    if final:
        check_final(src.read_text(encoding="utf-8"), "slides.html")
    chrome_pdf(src, OUT / f"CAD_MiniProject_P13_{team}_Slides.pdf")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", nargs="?", choices=["report", "slides", "both"], default="both")
    p.add_argument("--team", default="MQTT")
    p.add_argument("--final", action="store_true")
    a = p.parse_args()
    OUT.mkdir(exist_ok=True)
    if a.what in ("report", "both"):
        build_report(a.team, a.final)
    if a.what in ("slides", "both"):
        build_slides(a.team, a.final)


if __name__ == "__main__":
    main()
