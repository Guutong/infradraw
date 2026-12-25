# Contributing

Thank you for helping. For anything larger than a small fix, please open an issue first, so we can agree on the approach.

## Set up

You need [uv](https://docs.astral.sh/uv/) and Chrome, Chromium or Edge.

```bash
git clone https://github.com/Guutong/infradraw
cd infradraw
uv run pytest
uv run infradraw examples/webapp.yaml -o out
```

## Where things are

| File | Job |
|---|---|
| `infradraw/spec.py` | Reads the YAML and resolves it for one environment |
| `infradraw/render.py` | Turns the result into an HTML page |
| `infradraw/page.css` | The look |
| `infradraw/route.js` | Aligns boxes, routes lines and checks the result |
| `infradraw/cli.py` | The command, and the calls to the browser |
| `site/` | The documentation site; build it with `uv run site/build.py` |
| `SKILL.md` | What Claude Code reads |

## Pull requests

- Add a test for new behavior.
- Look at the pictures in `out/`. Passing tests do not show whether a diagram is easy to read.
- If the YAML format changes, update `docs/reference.md` and `SKILL.md`.
- Add a line to `CHANGELOG.md`.
- Use invented names and addresses in examples and issues, never those of a real system.

By contributing you agree that your work is released under the [MIT license](LICENSE), and to follow the [code of conduct](CODE_OF_CONDUCT.md).
