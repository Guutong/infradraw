import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

from . import render, spec as sp

CHROMES = [os.environ.get("INFRADRAW_CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
           "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge", "google-chrome", "chromium"]


def chrome(*args):
    exe = next((shutil.which(c) for c in CHROMES if c and shutil.which(c)), None)
    if not exe:
        raise sp.SpecError("Chrome not found; set INFRADRAW_CHROME to its path")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
        r = subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars",
                            "--disable-background-networking", "--no-first-run", f"--user-data-dir={prof}", *args],
                           capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise sp.SpecError(f"Chrome failed: {r.stderr[-400:]}")
    return r.stdout


def draw(resolved, base):
    f = Path(f"{base}.html").resolve()
    f.write_text(render.page(resolved), encoding="utf-8")
    dom = chrome("--window-size=6000,4000", "--dump-dom", f.as_uri())
    m = re.search(r'<body data-result="([^"]*)"', dom)
    if not m:
        why = re.search(r'data-error="([^"]*)"', dom)
        raise sp.SpecError(f"{f.name}: page script failed: {html.unescape(why[1]) if why else 'no message'}")
    res = json.loads(html.unescape(m[1]))
    chrome("--force-device-scale-factor=2", f"--window-size={res['w']},{res['h']}",
           f"--screenshot={f.with_suffix('.png')}", f.as_uri())
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(prog="infradraw", description="Architecture diagrams from one YAML file")
    ap.add_argument("file", help="YAML file, or 'icons' to search icon names")
    ap.add_argument("word", nargs="?", default="", help="with 'icons': text to search for")
    ap.add_argument("-o", "--out", default="out", help="output folder (default: out)")
    ap.add_argument("-e", "--env", action="append", help="only this env (repeatable)")
    a = ap.parse_args(argv)
    if a.file == "icons":
        print("\n".join(n for n in render.icon_names() if a.word.lower() in n))
        return 0
    try:
        s = sp.load(a.file)
        envs = a.env or list(s.get("envs") or {"": {}})
        views = s.get("views") or {Path(a.file).stem + ("_{env}" if s.get("envs") else ""): {}}
        # resolve everything first, so a mistake stops before any file is written
        jobs = [(name.replace("{env}", e), sp.resolve(s, e, v or {})) for name, v in views.items() for e in envs]
        if len({n for n, _ in jobs}) < len(jobs):
            raise sp.SpecError("two diagrams get the same file name; put {env} in the view name")
        Path(a.out).mkdir(parents=True, exist_ok=True)
        warned = False
        for name, d in jobs:
            r = draw(d, Path(a.out) / name)
            print(f"{a.out}/{name}.png  {r['w']}x{r['h']}  {r['lines']} lines, {r['crossings']} crossings")
            for w in r["warnings"]:
                warned = True
                print(f"  WARNING {w}")
        return 1 if warned else 0
    except (sp.SpecError, yaml.YAMLError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
