# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown>=3.6"]
# ///
"""Build the documentation site into _site/. Pictures and reference come from the repo, so they stay current."""
import html
import re
import shutil
import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"

shutil.rmtree(OUT, ignore_errors=True)
(OUT / "img").mkdir(parents=True)
for name in ("webapp", "webapp-simple"):
    subprocess.run(["uv", "run", "--project", ROOT, "infradraw", ROOT / f"examples/{name}.yaml", "-o", OUT / "img"], check=True)
for f in (OUT / "img").glob("*.html"):
    f.unlink()

md = (ROOT / "docs/reference.md").read_text(encoding="utf-8").split("\n", 1)[1]
ref = markdown.markdown(md, extensions=["fenced_code", "tables", "toc"], extension_configs={"toc": {"slugify": lambda v, s: "ref-" + v.lower()}})
ref = ref.replace("<h2", "<h3").replace("</h2>", "</h3>").replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
nav = "".join(f'<a class="sub" href="#{i}">{t}</a>' for i, t in re.findall(r'<h3 id="([^"]+)">(.*?)</h3>', ref))

page = (ROOT / "site/template.html").read_text(encoding="utf-8")
for key, value in {"REFERENCE": ref, "REFNAV": nav,
                   "SIMPLE": html.escape((ROOT / "examples/webapp-simple.yaml").read_text(encoding="utf-8").strip())}.items():
    page = page.replace("{{" + key + "}}", value)
left = re.findall(r"\{\{[A-Z]+\}\}", page)
missing = [s for s in re.findall(r'src="(img/[^"]+)"', page) if not (OUT / s).is_file()]
missing += [n for e in ("Preview", "Production", "Preview_Production") for c in ("", "cicd_")
            if not (OUT / "img" / (n := f"webapp_{c}{e}.png")).is_file()]
if left or missing:
    raise SystemExit(f"site build failed: placeholders {left}, missing pictures {missing}")
(OUT / "index.html").write_text(page, encoding="utf-8")
print(OUT / "index.html")
