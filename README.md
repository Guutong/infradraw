<div align="center">

# infradraw

**Architecture diagrams from one YAML file, one picture per environment.**

[![test](https://github.com/Guutong/infradraw/actions/workflows/test.yml/badge.svg)](https://github.com/Guutong/infradraw/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)

[Documentation](https://guutong.github.io/infradraw/) · [Quick start](#quick-start) · [How it works](#how-it-works) · [YAML reference](docs/reference.md) · [Contributing](CONTRIBUTING.md)

![A web app on Vercel behind Cloudflare, deployed from GitHub](docs/webapp.png)

</div>

You describe what exists and what sits next to what. infradraw places the boxes, routes the lines around them, and warns you when a line has no free path. Use it as a [Claude Code](https://claude.com/claude-code) skill, or as a command on its own.

## Features

- **One file, many environments.** Draw staging and production from the same YAML, or both in one picture.
- **Room for real details.** Domains, IP addresses and ports on every box.
- **Shows what is not ready.** Blocked and unconfirmed parts have their own look.
- **Icons included.** AWS, GCP, Azure, Kubernetes, on-premises and SaaS, from the [diagrams](https://github.com/mingrammer/diagrams) package.
- **PNG and HTML output.** The HTML page is a single file with nothing to load.
- **Runs on your machine.** The renderer makes no network or AI calls.

## Quick start

### Requirements

- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Google Chrome, Chromium or Microsoft Edge
- macOS or Linux. Windows is not tested yet.

### With Claude Code

```bash
git clone https://github.com/Guutong/infradraw ~/.claude/skills/infradraw
```

Start Claude Code and ask in your own words:

> Draw the architecture of this app, for staging and production.

Claude writes the YAML, renders it and checks the picture. To change something later, ask again or edit the YAML.

### On the command line

```bash
uv tool install git+https://github.com/Guutong/infradraw
```

Save this as `app.yaml`:

```yaml
title: Web app
nodes:
  user:       {icon: onprem/client/user, title: User}
  cloudflare: {icon: saas/cdn/cloudflare, title: Cloudflare, text: "DNS, CDN, WAF"}
  vercel:     {icon: programming/framework/vercel, title: Vercel, text: Next.js app}
  github:     {icon: onprem/vcs/github, title: GitHub, text: push to main}
layout:
  row:
    - user
    - cloudflare
    - col: [vercel, github]
align:
  - [user, cloudflare, vercel]
edges:
  - user -> cloudflare -> vercel
  - github -> vercel
```

Draw it:

```bash
infradraw app.yaml -o out
```

<img src="docs/webapp-simple.png" width="560" alt="User to Cloudflare to Vercel, with GitHub below Vercel">

## How it works

| Part of the file | What it says |
|---|---|
| `nodes` | The boxes: icon, title, details, port |
| `layout` | Who sits next to whom, as nested `row`, `col` and `grid` |
| `edges` | The lines, such as `user -> web -> db` |
| `envs` | Values that differ per environment |
| `views` | Several pictures from one file, for example with and without CI/CD |

There are no coordinates to maintain. Change an address in one place and every picture follows.

### Several environments

```yaml
envs:
  Preview:    {host: "*.vercel.app", db: preview branch}
  Production: {host: www.example.com, db: main branch}
  Preview_Production: {merge: [Preview, Production]}
```

`${host}` in a node takes the value of the environment being drawn. `merge` puts both values in one picture:

![Preview and Production in one picture](docs/webapp-merged.png)

The complete file is [`examples/webapp.yaml`](examples/webapp.yaml).

## Commands

| Command | Result |
|---|---|
| `infradraw app.yaml` | Draw every picture into `out/` |
| `infradraw app.yaml -o docs` | Choose the folder |
| `infradraw app.yaml -e Production` | One environment only |
| `infradraw icons postgres` | Search icon names |

| Exit code | Meaning |
|---|---|
| 0 | Drawn, no warnings |
| 1 | Drawn, with warnings to look at |
| 2 | Not drawn: mistake in the YAML, or no browser found |

## Troubleshooting

- **Chrome not found.** Set `INFRADRAW_CHROME` to the path of the browser.
- **`no free path`.** The boxes are too close together. Remove a small `gap`, or move one of the boxes.
- **`no icon`.** The message suggests close names. Search with `infradraw icons <word>`.

## Contributing

Bug reports, ideas and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). For security problems, see [SECURITY.md](SECURITY.md).

## Acknowledgements

Thanks to [diagrams](https://github.com/mingrammer/diagrams) by mingrammer and its contributors. infradraw uses the icon set that ships with that package.

infradraw is an independent project. It is not affiliated with or endorsed by diagrams, or by the companies whose logos appear in the icons.

## License

[MIT](LICENSE). Icons come from the diagrams package and are not part of this repository. Product names and logos belong to their owners.
