# YAML reference

`title`, `nodes` and `layout` are required. Everything else is optional.

## nodes

```yaml
nodes:
  db:
    icon: onprem/database/postgresql   # search with: infradraw icons <word>
    title: PostgreSQL                  # default: the node id
    text: ["${host}", second line]     # string or list, one line each
    port: TCP 5432
    style: warn                        # warn (yellow, not ready) or bad (red, blocked)
    when: host                         # see "when"
```

## layout

A tree of `row`, `col` and `grid`. Items are node ids or further trees. Every node is placed exactly once.

| Key | Meaning |
|---|---|
| `row` / `col` / `grid` | The items; use exactly one of the three |
| `cols` | Columns of a `grid` (default 2) |
| `gap` | Space between items in pixels |
| `zone` | Draws a frame with this title |
| `id` | Name of the zone for `edges` (default: its title) |
| `color` | blue, green, orange, yellow, red, purple, gray or white |
| `when` | See "when" |

## align

Lists of nodes to keep on one horizontal line.

```yaml
align:
  - [user, web, db]
```

## edges

```yaml
edges:
  - user -> web -> db              # a chain, in the first kind
  - web -> mail: tbc               # another kind
  - build -> cloud: {kind: deploy, label: deploy, when: cicd}
```

Both ends can be a node or a zone. A line to a hidden node is left out.

## kinds

Line types. The first is the default. `label` is the text in the legend; only the kinds in use are listed there.

```yaml
kinds:
  request: {color: blue, label: Request}
  tbc: {color: yellow, dash: true, label: To be confirmed}
```

## envs

One picture per environment. Use a value with `${name}`; `${env}` is the name of the environment, with `_` shown as ` / `.

```yaml
envs:
  Staging:    {host: staging.example.com, cdn: null}
  Production: {host: www.example.com, cdn: cdn.example.com}
  Staging_Production:
    merge: [Staging, Production]     # equal values once, others as "Staging x", "Production y"
    host: example.com                # optional: replaces the merged value
```

## views

File names and extra variables. Without `views`, the name of the YAML file is used.

```yaml
views:
  "app_{env}": {cicd: false}
  "app_cicd_{env}": {cicd: true}
```

## when

Shows a node, zone or edge only if a variable is set and not false. Put `!` in front for the opposite, in quotes. A list means all of them.

```yaml
when: cdn
when: "!cdn"
when: [cicd, cdn]
```

## Quoting

YAML needs quotes around values that start with `*`, `!`, `[`, `{` or `@`, and around values with a comma inside `{...}`.
