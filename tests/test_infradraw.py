from pathlib import Path

import pytest

from infradraw import cli, spec

APP = Path(__file__).parent.parent / "examples/webapp.yaml"


def ids(d):
    return {(e["from"], e["to"]) for e in d["edges"]}


def app(env, cicd=False):
    return spec.resolve(spec.load(APP), env, {"cicd": cicd})


def test_when_hides_node_and_its_edges():
    pre, prod = app("Preview"), app("Production")
    assert "cloudflare" not in pre["nodes"] and ("user", "web") in ids(pre)
    assert ids(prod) >= {("user", "cloudflare"), ("cloudflare", "web")} and ("user", "web") not in ids(prod)


def test_hidden_zone_removes_its_nodes_and_edges():
    assert "github" not in app("Production")["nodes"]
    assert ("deploy", "vercel") in ids(app("Production", True))


def test_merge_shows_both_values():
    n = app("Preview_Production")["nodes"]
    assert n["db"]["text"] == "Preview preview branch\nProduction main branch"
    assert n["cloudflare"]["text"].endswith("Production www.example.com")


@pytest.mark.parametrize("change, message", [
    (lambda s: s["edges"].append("user -> nope"), "nope"),
    (lambda s: s["nodes"]["user"].update(text="${typo}"), "typo"),
    (lambda s: s["nodes"].update(lost={"title": "Lost"}), "not in layout"),
    (lambda s: s["nodes"]["user"].update(colour="red"), "colour"),
    (lambda s: s["layout"].update(gap="1px"), "whole number"),
])
def test_mistakes_are_reported(change, message):
    s = spec.load(APP)
    change(s)
    with pytest.raises(spec.SpecError, match=message):
        spec.resolve(s, "Preview", {"cicd": False})


def test_render(tmp_path, capsys):
    assert cli.main([str(APP), "-o", str(tmp_path)]) == 0, capsys.readouterr().out
    assert len(list(tmp_path.glob("*.png"))) == 6
