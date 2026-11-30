#!/usr/bin/env python3
"""Module-level dependency graph and cycle check for one Rust crate.

Every `crate::`, `super::`, `self::` and child-relative path (in `use` items
and inline, with any whitespace around `::`) is resolved to the deepest module
that exists. Comments, string and char literals and test-only code are ignored: modules
under `#[cfg(test)]` or `#[cfg(all(test, ...))]` (inline or declared `mod x;`),
and items, statements, fields and parameters under such an attribute. Inline modules
(`mod x { ... }`, nested to any depth) are modules of their own. A parent
that only *declares* a child (`mod x;`) is containment, not a dependency; a
parent that *uses* a child's items, or a child that uses its parent's, is.
Strongly connected components with more than one module are reported as
cycles.

Not followed, reported as `unsupported` instead of passing silently: a
`#[path = ...]` attribute on a module, and `mod x;` without `x.rs` or
`x/mod.rs` where Rust would look for it.

`cargo coupling` reports "no circular dependencies" for parent/child and
crate-facade cycles, so this is the architecture gate for those.

    python tools/module_graph.py soneflow/src    # exit 1 on a cycle or unsupported
    python tools/module_graph.py soneflow/src --dot graph.dot

Text-based: paths built by macros are not seen.
"""
import re
import sys
from pathlib import Path


from rust_source import (
    module_of, blank_comments_and_literals, strip_comments,
    blank_test_items, strip_tests, split_modules, test_files,
    _PATH_ATTR, _under_any,
)


def expand_use_groups(text: str) -> list:
    """Return every path written in the text, with `use a::{b, c::d}` expanded."""
    text = re.sub(r"\s*::\s*", "::", text)
    paths = []
    for m in re.finditer(r"\buse\s+([^;]+);", text):
        tree = re.sub(r"\s+as\s+\w+", "", m.group(1))  # `use a::b as c` -> a::b
        paths += _expand(re.sub(r"\s+", "", tree))
    body = re.sub(r"\buse\s+[^;]+;", "", text)
    paths += re.findall(r"(?<![:\w])([a-z_]\w*(?:::\w+)+)", body)
    return paths


def _expand(tree: str) -> list:
    i = tree.find("{")
    if i < 0:
        return [tree]
    prefix, inner = tree[:i], tree[i + 1:tree.rfind("}")]
    parts, depth, cur = [], 0, ""
    for ch in inner:
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
            continue
        depth += {"{": 1, "}": -1}.get(ch, 0)
        cur += ch
    parts.append(cur)
    return [p for part in parts if part for p in _expand(prefix + part)]


def resolve(path: str, here: tuple, modules: set):
    segs = path.split("::")
    if segs[0] == "crate":
        base, segs = (), segs[1:]
    elif segs[0] in ("super", "self"):
        base = here
        while segs and segs[0] in ("super", "self"):
            if segs[0] == "super":
                base = base[:-1]
            segs = segs[1:]
    elif here + (segs[0],) in modules:  # 2018-edition relative path to a child
        base = here
    else:
        return None
    best = base
    for k in range(1, len(segs) + 1):
        cand = base + tuple(segs[:k])
        if cand in modules:
            best = cand
        else:
            break
    return best


def tarjan(graph: dict) -> list:
    index, low, stack, on, sccs, n = {}, {}, [], set(), [], [0]

    def visit(v):
        index[v] = low[v] = n[0]
        n[0] += 1
        stack.append(v)
        on.add(v)
        for w in graph.get(v, ()):
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in graph:
        if v not in index:
            visit(v)
    return sccs


def name(m: tuple) -> str:
    return "crate" + "".join("::" + p for p in m)


def analyse(src: Path) -> tuple:
    """Return (modules, graph, unsupported): every non-test module as a path
    tuple, its dependency set, and the module declarations that are not
    followed (`#[path]`, or no file where Rust would look)."""
    files = sorted(src.rglob("*.rs"))
    texts, tests, unsupported = {}, [], []
    for f in files:
        here = module_of(src, f)
        clean = blank_comments_and_literals(f.read_text(encoding="utf-8"))
        found = split_modules(clean, here)
        for m, t in found.texts.items():
            texts[m] = texts.get(m, "") + t
        tests += found.tests
        rel = f.relative_to(src).as_posix()
        for parent, child, line, attrs in found.decls:
            where = f"{rel}:{line}: mod {child} in {name(parent)}"
            if _PATH_ATTR.search(attrs):
                unsupported.append(f"{where}: #[path] is not followed")
                continue
            folder = src.joinpath(*parent)
            if not ((folder / f"{child}.rs").is_file() or (folder / child / "mod.rs").is_file()):
                unsupported.append(f"{where}: no {child}.rs or {child}/mod.rs")
    modules = {m for m in texts if not _under_any(m, tests)}
    graph = {m: set() for m in modules}
    for here in modules:
        for p in expand_use_groups(blank_test_items(texts[here])):
            target = resolve(p, here, modules)
            if target is not None and target != here:
                graph[here].add(target)
    return modules, graph, sorted(unsupported)


def build_graph(src: Path) -> tuple:
    """Return (modules, graph): every module as a path tuple and its dependency set."""
    modules, graph, _ = analyse(src)
    return modules, graph


def main():
    src = Path(sys.argv[1])
    modules, graph, unsupported = analyse(src)
    print(f"modules: {len(modules)}  edges: {sum(len(v) for v in graph.values())}")
    for m in sorted(graph):
        if graph[m]:
            print(f"  {name(m)} -> " + ", ".join(sorted(name(t) for t in graph[m])))
    cycles = [c for c in tarjan(graph) if len(c) > 1]
    print(f"\ncycles (strongly connected components > 1): {len(cycles)}")
    for c in cycles:
        print("  {" + ", ".join(sorted(name(m) for m in c)) + "}")
    if unsupported:
        print(f"\nunsupported module declarations: {len(unsupported)}")
        for u in unsupported:
            print(f"  {u}")
    if "--dot" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--dot") + 1])
        lines = ["digraph modules {", "  rankdir=LR;"]
        for m in sorted(graph):
            for t in sorted(graph[m]):
                lines.append(f'  "{name(m)}" -> "{name(t)}";')
        out.write_text("\n".join(lines + ["}"]) + "\n", encoding="utf-8")
    sys.exit(1 if cycles or unsupported else 0)


if __name__ == "__main__":
    main()
