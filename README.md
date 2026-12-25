# infradraw

Architecture diagrams from one YAML file, one picture per environment. Works as a Claude Code skill or as a plain command.

![Web app on Vercel behind Cloudflare, deployed from GitHub](docs/webapp.png)

You write what exists and who sits next to whom. infradraw places the boxes, routes the lines around them, and warns you when a line has no free path.

- **One file, many environments.** Staging and production come from the same YAML, or side by side in one picture.
- **Room for real details.** Domains, IPs and ports on every box.
- **Honest diagrams.** Things that are blocked or not confirmed have their own look.
- **PNG and HTML** output.

## Install

You need [uv](https://docs.astral.sh/uv/) and Google Chrome, Chromium or Edge. Tested on macOS and Linux.

As a Claude Code skill:

```bash
git clone https://github.com/Guutong/infradraw ~/.claude/skills/infradraw
```

Then ask Claude: "draw the architecture of this app, for staging and production".

As a command:

```bash
uv tool install git+https://github.com/Guutong/infradraw
infradraw system.yaml -o out
```

If the browser is not found, set `INFRADRAW_CHROME` to its path.

## Example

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

![Four boxes: user, Cloudflare, Vercel, GitHub](docs/webapp-simple.png)

The picture at the top is [`examples/webapp.yaml`](examples/webapp.yaml), which adds environments, zones and CI/CD. The full YAML reference is in [`SKILL.md`](SKILL.md).

## Commands

```bash
infradraw system.yaml -o out      # draw everything
infradraw system.yaml -e Preview  # one environment
infradraw icons postgres          # search icon names
```

Exit code: 0 clean, 1 drawn with warnings, 2 mistake in the YAML.

## Development

```bash
uv run pytest
```

## Licence

The code is MIT. Icons come from the [diagrams](https://github.com/mingrammer/diagrams) package and are not part of this repository; logos and product names belong to their owners.
