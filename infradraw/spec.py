"""Read the YAML and resolve it for one environment and one view."""
import re
import yaml


class SpecError(Exception):
    pass


def load(path):
    with open(path, encoding="utf-8") as f:
        spec = yaml.safe_load(f)
    if not isinstance(spec, dict):
        raise SpecError("the file must be a YAML mapping")
    for key in ("title", "nodes", "layout"):
        if key not in spec:
            raise SpecError(f"missing '{key}:'")
    return spec


def text(v):
    return "\n".join(map(str, v)) if isinstance(v, list) else str(v)


def resolve_env(envs, name):
    """Return the variables of an env. `merge: [A, B]` combines two envs."""
    if name not in envs:
        raise SpecError(f"unknown env '{name}' (have: {', '.join(envs)})")
    own = dict(envs[name] or {})
    parts = own.pop("merge", None)
    if not parts:
        return own
    src = {p: resolve_env(envs, p) for p in parts}
    out = {}
    for k in dict.fromkeys(k for v in src.values() for k in v):
        vals = {p: v.get(k) for p, v in src.items()}
        if all(v == vals[parts[0]] for v in vals.values()):
            out[k] = vals[parts[0]]
        else:
            out[k] = "\n".join(f"{p} {text(v)}" for p, v in vals.items() if v not in (None, "", False))
    out.update(own)
    return out


def subst(s, env, where):
    def rep(m):
        if m[1] not in env:
            raise SpecError(f"{where}: unknown variable ${{{m[1]}}}")
        if env[m[1]] is None:
            raise SpecError(f"{where}: ${{{m[1]}}} is empty here; add `when: {m[1]}`")
        return text(env[m[1]])
    return re.sub(r"\$\{(\w+)\}", rep, text(s))


def visible(item, env):
    conds = item.get("when", [])
    for c in conds if isinstance(conds, list) else [conds]:
        neg = c.startswith("!")
        name = c.lstrip("!")
        if name not in env:
            raise SpecError(f"when: unknown variable '{name}'")
        if bool(env[name]) == neg:
            return False
    return True


def resolve(spec, env_name, view_vars):
    env = {"env": env_name.replace("_", " / "), **resolve_env(spec.get("envs") or {"": {}}, env_name), **view_vars}
    nodes = {}
    for nid, n in spec["nodes"].items():
        if not visible(n, env):
            continue
        where = f"node '{nid}'"
        bad = set(n) - {"icon", "title", "text", "port", "style", "when"}
        if bad:
            raise SpecError(f"{where}: unknown key {', '.join(sorted(bad))}")
        nodes[nid] = {k: subst(n[k], env, where) for k in ("icon", "title", "text", "port", "style") if k in n}
        nodes[nid].setdefault("title", nid)

    zones, placed = {}, []

    def walk(item):
        if isinstance(item, str):
            if item not in spec["nodes"]:
                raise SpecError(f"layout: unknown node '{item}'")
            if item in placed:
                raise SpecError(f"layout: '{item}' is placed twice")
            placed.append(item)
            return {"node": item} if item in nodes else None
        if not visible(item, env):
            # still counts as placed, so that hiding a group is not an error
            for k in ("row", "col", "grid"):
                for c in item.get(k, []):
                    walk(c)
            for n in all_node_ids(item):
                nodes.pop(n, None)
            for z in all_zone_ids(item):
                zones.pop(z, None)
            return None
        kind = [k for k in ("row", "col", "grid") if k in item]
        if len(kind) != 1:
            raise SpecError(f"layout: need exactly one of row/col/grid in {item}")
        for k in ("gap", "cols"):
            if k in item and not isinstance(item[k], int):
                raise SpecError(f"layout: {k} must be a whole number, not '{item[k]}'")
        kids = [k for k in map(walk, item[kind[0]]) if k]
        if not kids:
            return None
        out = {"kind": kind[0], "kids": kids, "gap": item.get("gap"), "cols": item.get("cols", 2)}
        if "zone" in item:
            zid = item.get("id", item["zone"])
            if zid in spec["nodes"] or zid in zones:
                raise SpecError(f"zone id '{zid}' is used twice")
            zones[zid] = True
            out.update(id=zid, zone=subst(item["zone"], env, "zone"), color=item.get("color", "gray"))
        return out

    tree = walk(spec["layout"])
    lost = [n for n in nodes if n not in placed]
    if lost:
        raise SpecError(f"nodes not in layout: {', '.join(lost)}")

    kinds = spec.get("kinds") or {"default": {"color": "blue"}}
    all_ids = set(spec["nodes"]) | all_zone_ids(spec["layout"])
    edges = []
    for e in spec.get("edges", []):
        (path, opt), = e.items() if isinstance(e, dict) else ((e, None),)
        opt = {"kind": opt} if isinstance(opt, str) else dict(opt or {})
        ends = [p.strip() for p in path.split("->")]
        if len(ends) < 2:
            raise SpecError(f"edge '{path}': write it as 'a -> b'")
        for p in ends:
            if p not in all_ids:
                raise SpecError(f"edge '{path}': unknown node or zone '{p}'")
        kind = opt.get("kind", next(iter(kinds)))
        if kind not in kinds:
            raise SpecError(f"edge '{path}': unknown kind '{kind}'")
        if not visible(opt, env):
            continue
        for a, b in zip(ends, ends[1:]):
            if all(p in nodes or p in zones for p in (a, b)):
                edges.append({"from": a, "to": b, "kind": kind,
                              "label": subst(opt.get("label", ""), env, f"edge '{path}'")})
    return {"title": subst(spec["title"], env, "title"), "badge": env["env"], "nodes": nodes, "tree": tree,
            "edges": edges, "kinds": kinds, "align": spec.get("align", [])}


def all_node_ids(item):
    if isinstance(item, str):
        return {item}
    return set().union(*(all_node_ids(c) for k in ("row", "col", "grid") for c in item.get(k, [])))


def all_zone_ids(item):
    if isinstance(item, str):
        return set()
    ids = {item.get("id", item["zone"])} if "zone" in item else set()
    for k in ("row", "col", "grid"):
        for c in item.get(k, []):
            ids |= all_zone_ids(c)
    return ids
