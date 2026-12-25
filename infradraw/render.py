"""Resolved spec -> one self-contained HTML page. The browser does layout and line routing."""
import base64
import difflib
import html
import json
from functools import lru_cache
from pathlib import Path

import diagrams

from .spec import SpecError

HERE = Path(__file__).parent
ICONS = next(p for p in (Path(diagrams.__file__).parent / "resources",
                         Path(diagrams.__file__).parent.parent / "resources") if p.is_dir())
COLORS = {"blue": "#1a73e8", "green": "#34a853", "orange": "#fa7b17", "yellow": "#f9ab00",
          "red": "#d93025", "purple": "#a142f4", "gray": "#80868b"}
FILLS = {"blue": "#eaf1fd", "green": "#e6f4ea", "orange": "#fff8ef", "yellow": "#fef7e0",
         "red": "#fce8e6", "purple": "#f5ebfe", "gray": "#f1f3f4", "white": "#ffffff"}


def icon_names():
    return sorted(str(p.relative_to(ICONS))[:-4] for p in ICONS.rglob("*.png"))


@lru_cache(None)
def icon(name):
    p = ICONS / f"{name}.png"
    if not p.is_file():
        near = difflib.get_close_matches(name, icon_names(), 3, 0.4)
        raise SpecError(f"no icon '{name}'" + (f"; close: {', '.join(near)}" if near else ""))
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


def esc(s):
    return html.escape(s).replace("\n", "<br>")


def color(name):
    if name not in COLORS:
        raise SpecError(f"unknown color '{name}' (have: {', '.join(COLORS)})")
    return COLORS[name]


def card(nid, n):
    style = n.get("style", "")
    if style not in ("", "warn", "bad"):
        raise SpecError(f"node '{nid}': style must be warn or bad")
    img = f'<img src="{icon(n["icon"])}">' if "icon" in n else ""
    span = f'<span>{esc(n["text"])}</span>' if n.get("text") else ""
    port = f'<em>{esc(n["port"])}</em>' if n.get("port") else ""
    return f'<div class="card {style}" data-id="{esc(nid)}">{img}<div><b>{esc(n["title"])}</b>{span}{port}</div></div>'


def box(t, nodes):
    if "node" in t:
        return card(t["node"], nodes[t["node"]])
    css = f'gap:{t["gap"]}px;' if t["gap"] is not None else ""
    if t["kind"] == "grid":
        css += f'grid-template-columns:repeat({t["cols"]},auto);'
    inner = f'<div class="{t["kind"]}" style="{css}">{"".join(box(k, nodes) for k in t["kids"])}</div>'
    if "zone" not in t:
        return inner
    if t["color"] not in FILLS:
        raise SpecError(f"zone '{t['id']}': unknown color '{t['color']}' (have: {', '.join(FILLS)})")
    border = COLORS.get(t["color"], "#9aa0a6")
    return (f'<div class="zone" data-id="{esc(t["id"])}" style="background:{FILLS[t["color"]]};border-color:{border}">'
            f'<h3>{esc(t["zone"])}</h3>{inner}</div>')


def page(d):
    kinds = {k: {"color": color(v.get("color", "blue")), "dash": bool(v.get("dash"))} for k, v in d["kinds"].items()}
    used = {e["kind"] for e in d["edges"]}
    legend = "".join(
        f'<span><svg width="54" height="10"><path d="M0 5H54" stroke="{kinds[k]["color"]}" stroke-width="3"'
        f'{" stroke-dasharray=\"9 7\"" if kinds[k]["dash"] else ""}/></svg>{esc(v["label"])}</span>'
        for k, v in d["kinds"].items() if k in used and v.get("label"))
    data = json.dumps({"edges": d["edges"], "kinds": kinds, "align": d["align"]}).replace("</", "<\\/")
    badge = f'<div class="badge">{esc(d["badge"])}</div>' if d["badge"] else ""
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{esc(d["title"])} {esc(d["badge"])}</title>'
            f'<style>{(HERE / "page.css").read_text()}</style></head><body><main>'
            f'<header><h1>{esc(d["title"])}</h1>{badge}</header><div class="legend">{legend}</div>'
            f'<div id="root">{box(d["tree"], d["nodes"])}</div><svg id="wires"></svg></main>'
            f'<script>onerror=(m,u,l,c)=>{{document.body.dataset.error=`${{m}} (${{l}}:${{c}})`}};const DATA={data};{(HERE / "route.js").read_text()}</script></body></html>')
