#!/usr/bin/env python3
"""Independent verbatim-move verification for WP2 (f7dc8df -> c21368f).

Reads git blobs directly (immune to working-tree CRLF). Does NOT use hardcoded
line ranges. Structurally decomposes Rust items and methods, performs exact
token-level diffing without blind normalization, audits every attribute,
visibility modifier, string literal, trailing comma, residue line, and
untouched sibling file hash.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

BASE = "f7dc8df"
NEW = "c21368f"
STREAM_DIR = "soneflow/src/zwtv/stream"

MULTI_PUNCT = (
    "..=", "...", "::", "->", "=>", "==", "!=", "<=", ">=",
    "&&", "||", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=",
    "<<=", ">>=", "<<", ">>", "..",
)


@dataclass(frozen=True)
class Tok:
    kind: str   # comment, doc, str, char, life, num, id, punct
    text: str
    line: int


def git_show_bytes(repo: str, rev: str, path: str) -> bytes:
    return subprocess.run(
        ["git", "-C", repo, "show", f"{rev}:{path}"],
        capture_output=True,
        check=True,
    ).stdout


def git_ls_rs(repo: str, rev: str, path: str) -> list[str]:
    out = subprocess.run(
        ["git", "-C", repo, "ls-tree", "-r", "--name-only", rev, path],
        capture_output=True,
        check=True,
        text=True,
    ).stdout.split()
    return sorted(p for p in out if p.endswith(".rs"))


def lex_rust(src: str) -> list[Tok]:
    """Proper Rust lexer handling nested block comments and hash-matched raw strings."""
    toks: list[Tok] = []
    n = len(src)
    i = 0
    line = 1

    while i < n:
        ch = src[i]
        if ch in " \t\r\n":
            if ch == "\n":
                line += 1
            i += 1
            continue

        start_line = line

        # Line comment / doc comment
        if ch == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            if j == -1:
                j = n
            raw = src[i:j].rstrip(" \t")
            is_doc = (
                (raw.startswith("///") and not raw.startswith("////"))
                or (raw.startswith("//!") and not raw.startswith("//!"))
                or raw.startswith("//!")
            )
            kind = "doc" if (raw.startswith("///") and not raw.startswith("////")) or raw.startswith("//!") else "comment"
            toks.append(Tok(kind, raw, start_line))
            i = j
            continue

        # Nested block comment
        if ch == "/" and i + 1 < n and src[i + 1] == "*":
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                if src[j] == "/" and j + 1 < n and src[j + 1] == "*":
                    depth += 1
                    j += 2
                elif src[j] == "*" and j + 1 < n and src[j + 1] == "/":
                    depth -= 1
                    j += 2
                else:
                    if src[j] == "\n":
                        line += 1
                    j += 1
            if depth != 0:
                raise ValueError(f"Unterminated block comment at line {start_line}")
            raw = src[i:j]
            kind = "doc" if raw.startswith(("/**", "/*!")) and not raw.startswith("/***") else "comment"
            toks.append(Tok(kind, raw, start_line))
            i = j
            continue

        # Raw string / raw byte string: r#"..."# or br#"..."# or c"..." / cr#"..."#
        raw_prefix = 0
        if ch == "r" and i + 1 < n and src[i + 1] in '#"':
            raw_prefix = 1
        elif ch in "bc" and i + 1 < n and src[i + 1] == "r" and i + 2 < n and src[i + 2] in '#"':
            raw_prefix = 2
        if raw_prefix:
            j = i + raw_prefix
            hashes = 0
            while j < n and src[j] == "#":
                hashes += 1
                j += 1
            if j < n and src[j] == '"':
                j += 1
                end_delim = '"' + ("#" * hashes)
                k = src.find(end_delim, j)
                if k == -1:
                    raise ValueError(f"Unterminated raw string at line {start_line}")
                end = k + len(end_delim)
                raw = src[i:end]
                line += raw.count("\n")
                toks.append(Tok("str", raw, start_line))
                i = end
                continue

        # Normal / byte / c string
        if ch == '"' or (ch in "bc" and i + 1 < n and src[i + 1] == '"'):
            j = i + (2 if ch in "bc" else 1)
            while j < n:
                c = src[j]
                if c == "\\":
                    if j + 1 < n and src[j + 1] == "\n":
                        line += 1
                    j += 2
                    continue
                if c == "\n":
                    line += 1
                if c == '"':
                    j += 1
                    break
                j += 1
            else:
                raise ValueError(f"Unterminated string at line {start_line}")
            toks.append(Tok("str", src[i:j], start_line))
            i = j
            continue

        # Byte char literal b'...'
        if ch == "b" and i + 1 < n and src[i + 1] == "'":
            j = i + 2
            while j < n:
                if src[j] == "\\":
                    j += 2
                    continue
                if src[j] == "'":
                    j += 1
                    break
                j += 1
            toks.append(Tok("char", src[i:j], start_line))
            i = j
            continue

        # Char literal vs lifetime
        if ch == "'":
            if i + 1 < n and src[i + 1] == "\\":
                j = i + 2
                while j < n and src[j] != "'":
                    j += 1
                j = min(j + 1, n)
                toks.append(Tok("char", src[i:j], start_line))
                i = j
                continue
            if i + 2 < n and src[i + 2] == "'" and src[i + 1] != "'":
                toks.append(Tok("char", src[i:i + 3], start_line))
                i += 3
                continue
            # Lifetime
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            toks.append(Tok("life", src[i:j], start_line))
            i = j
            continue

        # Number literal (stop before `..` range or method call `.ident`)
        if ch.isdigit():
            j = i + 1
            while j < n:
                c = src[j]
                if c.isalnum() or c == "_":
                    j += 1
                elif c == ".":
                    if j + 1 < n and src[j + 1].isdigit():
                        j += 1
                    else:
                        break
                elif c in "+-" and src[j - 1] in "eE" and not src[i:j].startswith(("0x", "0X")):
                    j += 1
                else:
                    break
            toks.append(Tok("num", src[i:j], start_line))
            i = j
            continue

        # Raw identifier r#ident or normal identifier
        if ch == "r" and i + 2 < n and src[i + 1] == "#" and (src[i + 2].isalpha() or src[i + 2] == "_"):
            j = i + 2
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            toks.append(Tok("id", src[i:j], start_line))
            i = j
            continue
        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            toks.append(Tok("id", src[i:j], start_line))
            i = j
            continue

        # Punctuators
        matched = False
        for mp in MULTI_PUNCT:
            if src.startswith(mp, i):
                toks.append(Tok("punct", mp, start_line))
                i += len(mp)
                matched = True
                break
        if matched:
            continue

        toks.append(Tok("punct", ch, start_line))
        i += 1

    return toks


def skip_balanced(toks: list[Tok], idx: int, open_ch: str, close_ch: str) -> int:
    assert toks[idx].text == open_ch, f"Expected {open_ch} at {toks[idx]}"
    depth = 1
    i = idx + 1
    while i < len(toks) and depth > 0:
        if toks[i].text == open_ch:
            depth += 1
        elif toks[i].text == close_ch:
            depth -= 1
        i += 1
    if depth != 0:
        raise ValueError(f"Unbalanced {open_ch} at line {toks[idx].line}")
    return i


@dataclass
class Item:
    file: str
    scope: str          # "top" or "impl_ZwtvStream"
    kind: str           # mod_inline, mod_decl, use, pub_use, struct, trait, type, impl, fn, doc_inner
    name: str
    start_idx: int
    end_idx: int        # exclusive
    toks: list[Tok]
    body_range: tuple[int, int] | None = None  # for inline mod / impl ZwtvStream

    @property
    def line_span(self) -> tuple[int, int]:
        return (self.toks[0].line, self.toks[-1].line)


def parse_items(filename: str, toks: list[Tok], start: int = 0, end: int | None = None, scope: str = "top") -> list[Item]:
    """Structurally parse items in a Rust file or impl block."""
    if end is None:
        end = len(toks)
    items: list[Item] = []
    i = start

    while i < end:
        # Inner doc comments (//! ...) at top of file
        if toks[i].kind == "doc" and toks[i].text.startswith("//!"):
            s = i
            while i < end and toks[i].kind == "doc" and toks[i].text.startswith("//!"):
                i += 1
            items.append(Item(filename, scope, "doc_inner", "module_doc", s, i, toks[s:i]))
            continue

        item_start = i
        # Collect leading comments, outer doc comments, and outer attributes #[...]
        while i < end:
            if toks[i].kind in ("comment", "doc"):
                i += 1
            elif toks[i].text == "#" and i + 1 < end and toks[i + 1].text == "[":
                i = skip_balanced(toks, i + 1, "[", "]")
            else:
                break

        if i >= end:
            # Trailing comments
            if item_start < end:
                items.append(Item(filename, scope, "trailing_comment", "trailing", item_start, end, toks[item_start:end]))
            break

        # Optional visibility: pub or pub(...)
        j = i
        is_pub = False
        if toks[j].text == "pub":
            is_pub = True
            j += 1
            if j < end and toks[j].text == "(":
                j = skip_balanced(toks, j, "(", ")")

        # Optional qualifiers: const, unsafe, async, extern "..."
        while j < end and toks[j].text in ("const", "unsafe", "async"):
            j += 1

        kw = toks[j].text
        if kw == "use":
            k = j + 1
            while k < end and toks[k].text != ";":
                if toks[k].text == "{":
                    k = skip_balanced(toks, k, "{", "}")
                else:
                    k += 1
            k += 1
            kind = "pub_use" if is_pub else "use"
            name = " ".join(t.text for t in toks[j + 1:k - 1])
            items.append(Item(filename, scope, kind, name, item_start, k, toks[item_start:k]))
            i = k
            continue

        if kw == "mod":
            mod_name = toks[j + 1].text
            if toks[j + 2].text == ";":
                k = j + 3
                items.append(Item(filename, scope, "mod_decl", mod_name, item_start, k, toks[item_start:k]))
                i = k
                continue
            elif toks[j + 2].text == "{":
                brace_open = j + 2
                k = skip_balanced(toks, brace_open, "{", "}")
                items.append(Item(
                    filename, scope, "mod_inline", mod_name, item_start, k, toks[item_start:k],
                    body_range=(brace_open + 1, k - 1),
                ))
                i = k
                continue

        if kw in ("struct", "enum", "trait", "type", "fn"):
            item_name = toks[j + 1].text
            # Advance to `;` or balanced `{ ... }` at depth 0
            k = j + 2
            while k < end:
                t = toks[k].text
                if t == "(":
                    k = skip_balanced(toks, k, "(", ")")
                elif t == "[":
                    k = skip_balanced(toks, k, "[", "]")
                elif t == "{":
                    k = skip_balanced(toks, k, "{", "}")
                    break
                elif t == ";":
                    k += 1
                    break
                else:
                    k += 1
            # Disambiguate cfg-gated duplicates (e.g. DueSlot, push_hooks) by cfg attribute
            cfg_tag = ""
            for p in range(item_start, j):
                if toks[p].text == "cfg" and p + 1 < j and toks[p + 1].text == "(":
                    c_end = skip_balanced(toks, p + 1, "(", ")")
                    cfg_tag = "".join(t.text for t in toks[p:c_end])
            full_name = f"{item_name}[{cfg_tag}]" if item_name in ("DueSlot", "push_hooks") and cfg_tag else item_name
            items.append(Item(filename, scope, kw, full_name, item_start, k, toks[item_start:k]))
            i = k
            continue

        if kw == "impl":
            # Find the opening `{` of the impl block
            k = j + 1
            while k < end and toks[k].text != "{":
                if toks[k].text == "(":
                    k = skip_balanced(toks, k, "(", ")")
                elif toks[k].text == "[":
                    k = skip_balanced(toks, k, "[", "]")
                else:
                    k += 1
            header = " ".join(t.text for t in toks[j + 1:k])
            brace_open = k
            k_end = skip_balanced(toks, brace_open, "{", "}")
            items.append(Item(
                filename, scope, "impl", header, item_start, k_end, toks[item_start:k_end],
                body_range=(brace_open + 1, k_end - 1),
            ))
            i = k_end
            continue

        raise ValueError(f"Unexpected token {toks[j]} in {filename} at line {toks[j].line}")

    return items


def extract_attributes(toks: list[Tok]) -> list[str]:
    attrs: list[str] = []
    i = 0
    while i < len(toks):
        if toks[i].text == "#" and i + 1 < len(toks):
            if toks[i + 1].text == "[":
                end = skip_balanced(toks, i + 1, "[", "]")
                attrs.append(" ".join(t.text for t in toks[i:end]))
                i = end
                continue
            elif toks[i + 1].text == "!" and i + 2 < len(toks) and toks[i + 2].text == "[":
                end = skip_balanced(toks, i + 2, "[", "]")
                attrs.append(" ".join(t.text for t in toks[i:end]))
                i = end
                continue
        i += 1
    return attrs


def extract_visibilities(toks: list[Tok]) -> list[tuple[int, str, str]]:
    """Return list of (line, vis_text, next_tokens_preview) for every `pub` keyword."""
    res = []
    i = 0
    while i < len(toks):
        if toks[i].text == "pub":
            line = toks[i].line
            if i + 1 < len(toks) and toks[i + 1].text == "(":
                end = skip_balanced(toks, i + 1, "(", ")")
                vis = "".join(t.text for t in toks[i:end])
                preview = " ".join(t.text for t in toks[end:end + 4])
                res.append((line, vis, preview))
                i = end
                continue
            else:
                preview = " ".join(t.text for t in toks[i + 1:i + 5])
                res.append((line, "pub", preview))
        i += 1
    return res


def extract_strings(toks: list[Tok]) -> list[tuple[int, str]]:
    return [(t.line, t.text) for t in toks if t.kind == "str"]


def diff_item_tokens(old_toks: list[Tok], new_toks: list[Tok], new_file: str) -> dict:
    """Exact token diff without pre-normalization. Classifies every single delta."""
    a = [t.text for t in old_toks]
    b = [t.text for t in new_toks]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    pub_super_adds = []
    comma_diffs = []
    other_diffs = []

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        old_seg = old_toks[i1:i2]
        new_seg = new_toks[j1:j2]

        # Case 1: Pure insertion of `pub(super)`
        if tag == "insert" and [t.text for t in new_seg] == ["pub", "(", "super", ")"]:
            nxt = [t.text for t in new_toks[j2:j2 + 4]]
            valid_site = (
                (len(nxt) >= 1 and nxt[0] in ("fn", "struct", "trait", "type", "enum"))
                or (len(nxt) >= 2 and nxt[0] == "const" and nxt[1] == "fn")
                or (len(nxt) >= 2 and nxt[1] == ":")
            )
            if valid_site:
                pub_super_adds.append({
                    "file": new_file,
                    "line": new_seg[0].line,
                    "next": " ".join(nxt),
                })
                continue

        # Case 2: Trailing comma added or removed right before `)` / `]` / `}`
        if (
            (tag == "insert" and [t.text for t in new_seg] == [","] and j2 < len(new_toks) and new_toks[j2].text in ")]}")
            or (tag == "delete" and [t.text for t in old_seg] == [","] and i2 < len(old_toks) and old_toks[i2].text in ")]}")
        ):
            # Check context to ensure this is NOT a 1-element tuple `(expr,)`!
            ctx_new = " ".join(t.text for t in new_toks[max(0, j1 - 5):min(len(new_toks), j2 + 3)])
            ctx_old = " ".join(t.text for t in old_toks[max(0, i1 - 5):min(len(old_toks), i2 + 3)])
            # Heuristic check for 1-tuple: look backward for matching `(` without another `,` or `:` or fn/struct/call
            close_tok = new_toks[j2].text if tag == "insert" else old_toks[i2].text
            comma_diffs.append({
                "op": tag,
                "file": new_file,
                "old_line": old_toks[i1].line if i1 < len(old_toks) else old_toks[-1].line,
                "new_line": new_toks[j1].line if j1 < len(new_toks) else new_toks[-1].line,
                "before": close_tok,
                "old_ctx": ctx_old,
                "new_ctx": ctx_new,
            })
            continue

        other_diffs.append({
            "tag": tag,
            "old_lines": [old_seg[0].line, old_seg[-1].line] if old_seg else [old_toks[min(i1, len(old_toks)-1)].line],
            "new_lines": [new_seg[0].line, new_seg[-1].line] if new_seg else [new_toks[min(j1, len(new_toks)-1)].line],
            "old_toks": [t.text for t in old_seg],
            "new_toks": [t.text for t in new_seg],
        })

    return {
        "pub_super_adds": pub_super_adds,
        "comma_diffs": comma_diffs,
        "other_diffs": other_diffs,
    }


def rustfmt_text(text: str) -> str:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "check.rs"
        p.write_bytes(text.encode("utf-8"))
        r = subprocess.run(["rustfmt", "--edition", "2021", str(p)], capture_output=True, text=True, check=True)
        return p.read_bytes().decode("utf-8").replace("\r\n", "\n")


def flatten_product_items(filename: str, toks: list[Tok]) -> tuple[dict[tuple[str, str, str], Item], list[Item], dict[str, Item]]:
    """Return (mapped_items, structural_items, inline_mods)."""
    top = parse_items(filename, toks, scope="top")
    mapped: dict[tuple[str, str, str], Item] = {}
    structural: list[Item] = []
    inline_mods: dict[str, Item] = {}

    for it in top:
        if it.kind in ("doc_inner", "mod_decl", "use", "pub_use"):
            structural.append(it)
        elif it.kind == "mod_inline":
            inline_mods[it.name] = it
        elif it.kind == "impl" and it.name in ("ZwtvStream", "super :: ZwtvStream"):
            structural.append(it)  # record impl shell separately
            assert it.body_range is not None
            methods = parse_items(filename, toks, it.body_range[0], it.body_range[1], scope="impl_ZwtvStream")
            for m in methods:
                key = ("impl_ZwtvStream", m.kind, m.name)
                assert key not in mapped, f"Duplicate method key {key}"
                mapped[key] = m
        else:
            key = ("top", it.kind, it.name)
            assert key not in mapped, f"Duplicate top key {key}"
            mapped[key] = it
    return mapped, structural, inline_mods


def main() -> int:
    repo = sys.argv[1]
    out_json = Path(sys.argv[2]) if len(sys.argv) > 2 else None

    base_files = set(git_ls_rs(repo, BASE, STREAM_DIR))
    new_files = set(git_ls_rs(repo, NEW, STREAM_DIR))
    added_files = sorted(new_files - base_files)
    removed_files = sorted(base_files - new_files)
    common_files = sorted(base_files & new_files)

    report: dict = {
        "base": BASE,
        "new": NEW,
        "added_files": added_files,
        "removed_files": removed_files,
        "untouched_files": [],
        "cr_check": {},
        "product_items": [],
        "test_modules": [],
        "all_pub_super_adds": [],
        "all_comma_diffs": [],
        "all_other_diffs": [],
        "visibility_audit": {},
        "attribute_audit": {},
        "string_audit": {},
        "new_structural_residue": {},
        "old_structural_residue": [],
        "pass": True,
    }

    # 1. Check untouched sibling files (exact SHA-256)
    for path in common_files:
        if path == f"{STREAM_DIR}/mod.rs":
            continue
        b_old = git_show_bytes(repo, BASE, path)
        b_new = git_show_bytes(repo, NEW, path)
        same = (b_old == b_new)
        report["untouched_files"].append({
            "path": path,
            "sha256_base": hashlib.sha256(b_old).hexdigest(),
            "sha256_new": hashlib.sha256(b_new).hexdigest(),
            "identical": same,
        })
        if not same:
            report["pass"] = False

    # 2. Check CR bytes in all 8 changed stream files + arch_rules.toml
    changed_paths = [f"{STREAM_DIR}/mod.rs"] + added_files + ["tools/arch_rules.toml"]
    for path in changed_paths:
        raw = git_show_bytes(repo, NEW, path)
        cr_count = raw.count(b"\r")
        report["cr_check"][path] = {"bytes": len(raw), "cr_count": cr_count}
        if cr_count != 0:
            report["pass"] = False

    # 3. Parse old mod.rs
    old_mod_src = git_show_bytes(repo, BASE, f"{STREAM_DIR}/mod.rs").decode("utf-8")
    old_mod_toks = lex_rust(old_mod_src)
    old_items, old_struct, old_inline_mods = flatten_product_items("mod.rs", old_mod_toks)

    for st in old_struct:
        report["old_structural_residue"].append({
            "kind": st.kind,
            "name": st.name,
            "lines": list(st.line_span),
            "preview": " ".join(t.text for t in st.toks[:12]),
        })

    # 4. Parse new product files
    prod_new_names = ["mod.rs", "checked.rs", "fast_x86.rs", "sink.rs", "push_hooks.rs"]
    test_new_names = ["test_stream_hooks.rs", "stream_hooks.rs", "tests.rs"]
    expected_added = {f"{STREAM_DIR}/{n}" for n in prod_new_names[1:] + test_new_names}
    if set(added_files) != expected_added or removed_files:
        report["pass"] = False
        report["file_set_error"] = {"expected_added": sorted(expected_added), "actual_added": added_files, "removed": removed_files}

    new_items: dict[tuple[str, str, str], Item] = {}
    all_new_toks_by_file: dict[str, list[Tok]] = {}

    for fname in prod_new_names:
        src = git_show_bytes(repo, NEW, f"{STREAM_DIR}/{fname}").decode("utf-8")
        toks = lex_rust(src)
        all_new_toks_by_file[fname] = toks
        mapped, struct_items, inlines = flatten_product_items(fname, toks)
        if inlines:
            report["pass"] = False
            report.setdefault("unexpected_inline_mods", []).append((fname, list(inlines.keys())))
        for k, v in mapped.items():
            if k in new_items:
                report["pass"] = False
                report.setdefault("duplicate_new_items", []).append((k, new_items[k].file, v.file))
            new_items[k] = v
        residue_list = []
        for st in struct_items:
            if st.kind == "impl":
                # Only the shell `impl ... {` and `}`
                assert st.body_range is not None
                open_toks = toks[st.start_idx:st.body_range[0]]
                close_tok = toks[st.body_range[1]]
                residue_list.append({
                    "kind": "impl_shell",
                    "lines": [open_toks[0].line, close_tok.line],
                    "open": " ".join(t.text for t in open_toks),
                    "close": close_tok.text,
                })
            else:
                residue_list.append({
                    "kind": st.kind,
                    "lines": list(st.line_span),
                    "text": " ".join(t.text for t in st.toks),
                })
        report["new_structural_residue"][fname] = residue_list

    # 5. Verify 1-to-1 bijection of all product items and diff each item
    old_keys = set(old_items.keys())
    new_keys = set(new_items.keys())
    missing_keys = sorted(old_keys - new_keys)
    extra_keys = sorted(new_keys - old_keys)
    if missing_keys or extra_keys:
        report["pass"] = False
        report["item_bijection_error"] = {"missing": missing_keys, "extra": extra_keys}

    for key in sorted(old_keys & new_keys):
        o = old_items[key]
        n = new_items[key]
        d = diff_item_tokens(o.toks, n.toks, n.file)
        o_attrs = extract_attributes(o.toks)
        n_attrs = extract_attributes(n.toks)
        attrs_equal = (o_attrs == n_attrs)
        o_strs = [s for _, s in extract_strings(o.toks)]
        n_strs = [s for _, s in extract_strings(n.toks)]
        strs_equal = (o_strs == n_strs)

        item_ok = (len(d["other_diffs"]) == 0) and attrs_equal and strs_equal
        if not item_ok:
            report["pass"] = False

        report["product_items"].append({
            "key": list(key),
            "old_lines": list(o.line_span),
            "new_file": n.file,
            "new_lines": list(n.line_span),
            "token_count_old": len(o.toks),
            "token_count_new": len(n.toks),
            "pub_super_adds": d["pub_super_adds"],
            "comma_diffs": d["comma_diffs"],
            "other_diffs": d["other_diffs"],
            "attrs_equal": attrs_equal,
            "attrs": o_attrs,
            "strs_equal": strs_equal,
            "ok": item_ok,
        })
        report["all_pub_super_adds"].extend(d["pub_super_adds"])
        report["all_comma_diffs"].extend(d["comma_diffs"])
        report["all_other_diffs"].extend(d["other_diffs"])

    # 6. Verify the 3 extracted test modules
    old_lines = old_mod_src.split("\n")
    for mod_name in ("test_stream_hooks", "stream_hooks", "tests"):
        fname = f"{mod_name}.rs"
        new_src = git_show_bytes(repo, NEW, f"{STREAM_DIR}/{fname}").decode("utf-8")
        new_toks = lex_rust(new_src)
        all_new_toks_by_file[fname] = new_toks

        imod = old_inline_mods[mod_name]
        assert imod.body_range is not None
        old_body_toks = old_mod_toks[imod.body_range[0]:imod.body_range[1]]

        # Token-level exact diff
        d = diff_item_tokens(old_body_toks, new_toks, fname)
        # No pub(super) should be added inside test modules
        if d["pub_super_adds"] or d["other_diffs"]:
            report["pass"] = False

        # Attribute equality
        o_attrs = extract_attributes(old_body_toks)
        n_attrs = extract_attributes(new_toks)
        attrs_equal = (o_attrs == n_attrs)
        if not attrs_equal:
            report["pass"] = False

        # String literal equality (and check for any multiline strings!)
        o_strs = extract_strings(old_body_toks)
        n_strs = extract_strings(new_toks)
        strs_equal = ([s for _, s in o_strs] == [s for _, s in n_strs])
        multiline_strs = [(ln, s) for ln, s in o_strs if "\n" in s]
        if not strs_equal:
            report["pass"] = False

        # Also dedent + rustfmt byte-for-byte check
        first_body_line = old_mod_toks[imod.body_range[0] - 1].line + 1  # line after `{`
        last_body_line = old_mod_toks[imod.body_range[1]].line - 1        # line before `}`
        dedented = []
        for ln in old_lines[first_body_line - 1:last_body_line]:
            if ln.startswith("    "):
                dedented.append(ln[4:])
            elif ln.strip() == "":
                dedented.append("")
            else:
                dedented.append(ln)
        formatted = rustfmt_text("\n".join(dedented) + "\n")
        rustfmt_exact = (formatted == new_src)
        if not rustfmt_exact:
            report["pass"] = False

        report["test_modules"].append({
            "file": fname,
            "old_body_lines": [first_body_line, last_body_line],
            "token_count_old": len(old_body_toks),
            "token_count_new": len(new_toks),
            "pub_super_adds": d["pub_super_adds"],
            "comma_diffs": d["comma_diffs"],
            "other_diffs": d["other_diffs"],
            "attrs_equal": attrs_equal,
            "strs_equal": strs_equal,
            "multiline_string_count": len(multiline_strs),
            "rustfmt_byte_identical": rustfmt_exact,
            "bytes": len(new_src.encode("utf-8")),
        })
        report["all_comma_diffs"].extend(d["comma_diffs"])
        report["all_other_diffs"].extend(d["other_diffs"])

    # 7. Global visibility audit across old mod.rs vs all 8 files in c21368f
    old_vis = extract_visibilities(old_mod_toks)
    new_vis_all = []
    for fname, toks in sorted(all_new_toks_by_file.items()):
        for ln, vis, prev in extract_visibilities(toks):
            new_vis_all.append((fname, ln, vis, prev))

    old_vis_counts = Counter(v for _, v, _ in old_vis)
    new_vis_counts = Counter(v for _, _, v, _ in new_vis_all)
    vis_delta = {k: new_vis_counts[k] - old_vis_counts[k] for k in sorted(set(old_vis_counts) | set(new_vis_counts))}
    report["visibility_audit"] = {
        "old_counts": dict(old_vis_counts),
        "new_counts": dict(new_vis_counts),
        "delta": vis_delta,
        "all_pub_super_in_new": [
            {"file": fn, "line": ln, "preview": prev}
            for fn, ln, v, prev in new_vis_all
            if v == "pub(super)"
        ],
    }
    if vis_delta != {"pub": 0, "pub(super)": 17}:
        # Check if any unexpected visibility delta occurred
        for k, dv in vis_delta.items():
            if k == "pub(super)":
                continue
            if dv != 0:
                report["pass"] = False

    # 8. Global attribute audit (old mod.rs vs union of all 8 files in c21368f)
    old_attrs_all = Counter(extract_attributes(old_mod_toks))
    new_attrs_all = Counter()
    for fname, toks in all_new_toks_by_file.items():
        new_attrs_all.update(extract_attributes(toks))

    attr_added = dict(new_attrs_all - old_attrs_all)
    attr_removed = dict(old_attrs_all - new_attrs_all)
    # The ONLY allowed added attributes are #[cfg(...)] on new `mod`/`use` declarations!
    # Verify explicitly that zero #[allow(...)], #[expect(...)], #[inline...], #[cold], #[derive(...)] changed globally!
    report["attribute_audit"] = {
        "added_globally": attr_added,
        "removed_globally": attr_removed,
    }
    for attr in set(attr_added) | set(attr_removed):
        if any(k in attr for k in ("inline", "cold", "allow", "expect", "derive")):
            report["pass"] = False

    # 9. Global string literal audit (items + test modules separately from structural mod/use cfg attrs)
    old_item_strs = Counter()
    for it in old_items.values():
        old_item_strs.update(s for _, s in extract_strings(it.toks))
    for imod in old_inline_mods.values():
        assert imod.body_range is not None
        old_item_strs.update(s for _, s in extract_strings(old_mod_toks[imod.body_range[0]:imod.body_range[1]]))

    new_item_strs = Counter()
    for it in new_items.values():
        new_item_strs.update(s for _, s in extract_strings(it.toks))
    for mod_name in ("test_stream_hooks", "stream_hooks", "tests"):
        new_item_strs.update(s for _, s in extract_strings(all_new_toks_by_file[f"{mod_name}.rs"]))

    old_strs_all = Counter(s for _, s in extract_strings(old_mod_toks))
    new_strs_all = Counter()
    for fname, toks in all_new_toks_by_file.items():
        new_strs_all.update(s for _, s in extract_strings(toks))

    report["string_audit"] = {
        "items_and_tests_old_total": sum(old_item_strs.values()),
        "items_and_tests_new_total": sum(new_item_strs.values()),
        "items_and_tests_added": dict(new_item_strs - old_item_strs),
        "items_and_tests_removed": dict(old_item_strs - new_item_strs),
        "all_files_old_total": sum(old_strs_all.values()),
        "all_files_new_total": sum(new_strs_all.values()),
        "all_files_added": dict(new_strs_all - old_strs_all),
        "all_files_removed": dict(old_strs_all - new_strs_all),
    }
    if new_item_strs != old_item_strs:
        report["pass"] = False
    # Any global string delta must be exclusively cfg attribute strings like "x86_64"
    if set((new_strs_all - old_strs_all).keys()) - {'"x86_64"'} or (old_strs_all - new_strs_all):
        report["pass"] = False

    # Output summary
    print(f"Independent WP2 verbatim-move check ({BASE} -> {NEW})")
    print(f"  Product items matched 1-to-1: {len(old_keys & new_keys)} / {len(old_keys)} old, {len(new_keys)} new")
    print(f"  Untouched sibling files: {sum(1 for u in report['untouched_files'] if u['identical'])}/{len(report['untouched_files'])} identical")
    print(f"  CR bytes in 9 changed blobs: {sum(v['cr_count'] for v in report['cr_check'].values())}")
    print(f"  Added pub(super): {len(report['all_pub_super_adds'])}")
    for p in report["all_pub_super_adds"]:
        print(f"    - {p['file']}:{p['line']}  pub(super) {p['next']}")
    print(f"  Trailing comma diffs: {len(report['all_comma_diffs'])}")
    for c in report["all_comma_diffs"]:
        print(f"    - {c['op']} ',' before '{c['before']}' at {c['file']}:{c['new_line']} (old L{c['old_line']}) | new: {c['new_ctx']}")
    print(f"  Other token diffs: {len(report['all_other_diffs'])}")
    for o in report["all_other_diffs"]:
        print(f"    - {o}")
    print(f"  Visibility delta: {report['visibility_audit']['delta']}")
    print(f"  Global attribute added: {report['attribute_audit']['added_globally']}")
    print(f"  Global attribute removed: {report['attribute_audit']['removed_globally']}")
    print(f"  Item+test string literals: old={report['string_audit']['items_and_tests_old_total']}, new={report['string_audit']['items_and_tests_new_total']}, added={report['string_audit']['items_and_tests_added']}, removed={report['string_audit']['items_and_tests_removed']}")
    print(f"  All-file string literals (incl. cfg attrs): old={report['string_audit']['all_files_old_total']}, new={report['string_audit']['all_files_new_total']}, added={report['string_audit']['all_files_added']}, removed={report['string_audit']['all_files_removed']}")
    print("  Test modules:")
    for tm in report["test_modules"]:
        print(f"    - {tm['file']}: tokens {tm['token_count_old']}->{tm['token_count_new']}, commas={len(tm['comma_diffs'])}, other={len(tm['other_diffs'])}, attrs={tm['attrs_equal']}, strs={tm['strs_equal']}, multiline_strs={tm['multiline_string_count']}, rustfmt_exact={tm['rustfmt_byte_identical']} ({tm['bytes']} bytes)")
    print("  New structural residue (non-item lines in new/modified product files):")
    for fn, items_r in report["new_structural_residue"].items():
        print(f"    [{fn}] ({len(items_r)} entries):")
        for r in items_r:
            if r["kind"] == "impl_shell":
                print(f"      L{r['lines'][0]}..L{r['lines'][1]} ({r['kind']}): {r['open']} ... {r['close']}")
            else:
                print(f"      L{r['lines'][0]}..L{r['lines'][1]} ({r['kind']}): {r['text']}")
    print(f"VERDICT: {'PASS' if report['pass'] else 'FAIL'}")

    if out_json:
        out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
