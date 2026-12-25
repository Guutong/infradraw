---
name: infradraw
description: Draw architecture, infrastructure, network or CI/CD diagrams (GCP/AWS/on-prem icons, zones, domains, IPs, ports) as PNG and HTML from one YAML file, for one or many environments (SIT/UAT/PRD). Use when the user asks for an architecture diagram, high-level diagram, network or firewall diagram, deployment diagram, "ภาพ architecture", "ขอ diagram", "ภาพ diagram แยก env", or wants to change an existing infradraw YAML (new IP, new box, new env). Not for sequence diagrams, ER diagrams or charts of numbers.
---

# infradraw

You write what exists and who sits next to whom. The renderer places the boxes, routes the lines and checks them. Never write coordinates, and never edit the generated HTML: change the YAML and render again.

## Steps

1. Collect the facts: boxes, domains, IPs, ports, environments, who calls whom. Take them from the user's material. Never invent an IP, port or domain. A thing that is not known or not confirmed is drawn that way (`style: warn` or a dashed `tbc` line), not guessed.
2. If a YAML for this system exists, edit it. Otherwise start from `examples/webapp-simple.yaml` (GitHub, Vercel, Cloudflare in 4 boxes) or `examples/webapp.yaml` (same app with envs, views and CI/CD). Keep the YAML next to the user's documents, not in this skill folder.
3. Find icon names: `uv run --project <skill dir> infradraw icons kafka`
4. Render: `uv run --project <skill dir> infradraw system.yaml -o <folder>` (`-e UAT` for one env). It overwrites files of the same name in that folder.
5. Fix every `WARNING`, then open every PNG that changed and look at it. Exit code 0 = clean, 1 = drawn with warnings, 2 = mistake in the YAML.
6. Tell the user the folder, and what is drawn as unconfirmed. Never put passwords or tokens in a diagram.

## YAML

```yaml
title: Web app
envs:                       # optional; one picture per env
  UAT: {ip: 10.0.1.5, cdn: null}
  PRD: {ip: 10.0.9.5, cdn: cdn.example}
  UAT_PRD: {merge: [UAT, PRD]}      # one picture, values shown as "UAT x / PRD y"; own keys override
views:                      # optional; file name -> extra variables
  "webapp_{env}": {cicd: false}
  "webapp_cicd_{env}": {cicd: true}
kinds:                      # line types; the first is the default; label goes in the legend
  request: {color: blue, label: Request}
  tbc: {color: yellow, dash: true, label: To be confirmed}
nodes:
  api: {icon: programming/framework/vercel, title: API, text: ["${ip}", "second line"], port: HTTPS 443, style: warn, when: "!cdn"}
layout:                     # nested row / col / grid; add `zone:` to draw a frame
  row:
    - user
    - {zone: Vercel, id: vercel, color: blue, grid: [api, db], cols: 2, gap: 16}
align:                      # keep these on one horizontal line
  - [user, api]
edges:
  - user -> api -> db       # chain
  - api -> pay: tbc         # kind
  - build -> vercel: {kind: tbc, label: deploy, when: cicd}
```

- `when: x` shows the item only if variable `x` is set and not false; `"!x"` is the opposite (quote it). It works on nodes, zones and edges. A line to a hidden box disappears by itself.
- `style`: `warn` (yellow dashed, not ready) or `bad` (red dashed, blocked).
- Line and zone colors: blue, green, orange, yellow, red, purple, gray. Zones also white.
- Quote values that start with `*`, `!`, `[` or `{`, and values that contain `, ` inside `{...}`.

## Keeping it easy to read

- Main request path left to right in one `row`, listed in `align`.
- Draw one line to a zone, not one to every box in it.
- Put a box next to the one that calls it; put its helpers under it with `{col: [build, scan]}`.
- Crossings are printed for each picture. If there are more than 2 or 3, move boxes; do not add more colors.
- Above about 35 boxes, split with `views`.
