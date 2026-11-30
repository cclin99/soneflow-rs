"""Shared lexical Rust test-code classification; no filename heuristics.

Comments and literals are masked before attributes are interpreted.
Source offsets and newlines are preserved. This is not a Rust parser.
"""
import re
from dataclasses import dataclass, field
from pathlib import Path


def module_of(src: Path, f: Path) -> tuple:
    rel = f.relative_to(src).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] in ("lib", "main", "mod"):
        parts = parts[:-1]
    return tuple(parts)


_RAW_OPEN = re.compile(r'b?r(#*)"')


def _blank(s: str) -> str:
    """Spaces for every character of `s` except newlines (keeps line numbers)."""
    return re.sub(r"[^\n]", " ", s)


def blank_comments_and_literals(text: str, literals: bool = True) -> str:
    """Replace comments (and, if `literals`, the contents of string, byte-string,
    raw-string and char literals) with spaces; newlines stay, so offsets and line
    numbers are those of the original text. Lifetimes (`'a`) are kept."""
    out, i, n = [], 0, len(text)

    def keep(open_end, body_end, close_end):
        """Emit delimiters as they are and the literal body blanked (or kept)."""
        body = text[open_end:body_end]
        out.append(text[i:open_end] + (_blank(body) if literals else body) + text[body_end:close_end])
        return close_end

    while i < n:
        c, two = text[i], text[i:i + 2]
        word_start = i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")
        raw = _RAW_OPEN.match(text, i) if word_start and c in "br" else None
        if two == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(_blank(text[i:j]))
            i = j
        elif two == "/*":  # nested block comments
            depth, j = 1, i + 2
            while j < n and depth:
                if text[j:j + 2] == "/*":
                    depth, j = depth + 1, j + 2
                elif text[j:j + 2] == "*/":
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            out.append(_blank(text[i:j]))
            i = j
        elif raw:  # r"..", r#".."#, br".."
            closing = '"' + raw.group(1)
            end = text.find(closing, raw.end())
            end = n if end < 0 else end
            i = keep(raw.end(), end, min(n, end + len(closing)))
        elif c == '"' or (word_start and two == 'b"'):
            start = i + (2 if c == "b" else 1)
            j = start
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            j = min(j, n)
            i = keep(start, j, min(n, j + 1))
        elif c == "'" and text[i + 1:i + 2] == "\\":  # '\n', '\'', '\u{..}'
            j = text.find("'", i + 3)
            j = n if j < 0 else j
            i = keep(i + 1, j, min(n, j + 1))
        elif c == "'" and text[i + 2:i + 3] == "'":  # 'x'
            i = keep(i + 1, i + 2, i + 3)
        else:  # code, including lifetimes ('a)
            out.append(c)
            i += 1
    return "".join(out)


def strip_comments(text: str) -> str:
    """Comments replaced with spaces (literals kept)."""
    return blank_comments_and_literals(text, literals=False)


# attributes (one level of nested brackets), visibility, `mod name` and `{` or `;`
_MOD_ITEM = re.compile(
    r"((?:#!?\[(?:[^\[\]]|\[[^\[\]]*\])*\]\s*)*)"
    r"(?<![\w:])(?:pub\s*(?:\([^)]*\))?\s*)?mod\s+([A-Za-z_]\w*)\s*([{;])"
)
_CFG_OPEN = re.compile(r"#\[\s*cfg\s*\(")
_PATH_ATTR = re.compile(r"#\[\s*path\s*=")


def _close_paren(text: str, open_at: int) -> int:
    """Index one past the `)` matching the `(` at open_at (or len(text))."""
    depth, j = 1, open_at + 1
    while depth and j < len(text):
        depth += {"(": 1, ")": -1}.get(text[j], 0)
        j += 1
    return j


def _split_top(args: str) -> list:
    parts, depth, cur = [], 0, ""
    for ch in args:
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
            continue
        depth += {"(": 1, ")": -1}.get(ch, 0)
        cur += ch
    return parts + [cur]


def _test_only(pred: str) -> bool:
    """True when a cfg predicate can hold only in test builds: `test`, or
    `all(...)` with a test-only argument. `any(test, ...)` and `not(test)` are not."""
    pred = re.sub(r"\s+", "", pred)
    if pred == "test":
        return True
    if pred.startswith("all(") and pred.endswith(")"):
        return any(_test_only(a) for a in _split_top(pred[4:-1]))
    return False


def _test_cfgs(text: str):
    """Yield (start, end) of every outer `#[cfg(<test-only>)]` attribute."""
    for m in _CFG_OPEN.finditer(text):
        if text[m.start() + 1:m.start() + 2] == "!":
            continue
        close = _close_paren(text, m.end() - 1)
        end = re.match(r"\s*\]", text[close:])
        if end and _test_only(text[m.end():close - 1]):
            yield m.start(), close + end.end()


def _test_attributes(clean: str):
    """Test cfgs and actual #[test] attributes, never comments or literals."""
    return sorted([*_test_cfgs(clean),
                   *((m.start(), m.end()) for m in re.finditer(r'#\[\s*test\s*\]', clean))])


def _is_test_cfg(attrs: str) -> bool:
    return any(True for _ in _test_cfgs(attrs))


def test_item_ranges(clean: str) -> list:
    """Blank what a test-only cfg attribute gates outside a test module: the
    attribute, further attributes, and the gated item, statement, field or
    parameter. It ends at a `;` or `,` at depth 0, after a `{...}` block at
    depth 0, or before an unmatched closing bracket. Text-based: in
    `#[cfg(test)] if a { } else { }` only `if a { }` is blanked."""
    ranges, i = [], 0
    for start, j in _test_attributes(clean):
        if start < i:
            continue
        while True:  # further attributes on the same item
            m = re.match(r"\s*#\[", clean[j:])
            if not m:
                break
            depth, k = 1, j + m.end()
            while depth and k < len(clean):
                depth += {"[": 1, "]": -1}.get(clean[k], 0)
                k += 1
            j = k
        depth, angles, k = 0, 0, j
        # Generic commas belong to item signatures / field types, but `<`
        # in a gated statement such as `let x = a < b;` is a comparison.
        signature = re.match(r'\s*(?:(?:pub(?:\([^)]*\))?|async|unsafe|const|default)\s+)*(?:fn|impl|struct|enum|trait|type)\b', clean[j:])
        type_context = bool(signature) or bool(re.match(r'\s*\w+\s*:', clean[j:]))
        while k < len(clean):
            ch = clean[k]
            if ch == '<' and type_context:
                angles += 1
            elif ch == '>' and angles and clean[k - 1:k] != '-':
                angles -= 1
            elif ch in "([":
                depth += 1
            elif ch in ")]" or (ch == "}" and depth == 0):
                if depth == 0:
                    break
                depth -= 1
            elif ch == "{":
                if depth == 0 and angles == 0:
                    k = _matching_brace(clean, k)
                    break
                if angles:
                    k = _matching_brace(clean, k)
                    continue
                depth += 1
            elif ch == "}":
                depth -= 1
            elif ch in ";," and depth == 0 and angles == 0:
                k += 1
                break
            k += 1
        ranges.append((start, k))
        i = k
    return ranges


def _blank_ranges(text: str, ranges: list) -> str:
    out, i = [], 0
    for start, end in ranges:
        out.append(text[i:start] + _blank(text[start:end]))
        i = end
    return ''.join(out) + text[i:]


def blank_test_items(clean: str) -> str:
    """Blank all lexically recognized test items, preserving offsets."""
    return _blank_ranges(clean, test_item_ranges(clean))


def _matching_brace(text: str, open_at: int) -> int:
    depth, j = 1, open_at + 1
    while depth and j < len(text):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        j += 1
    return j  # one past the closing brace


@dataclass
class FileModules:
    """Modules written in one file: own text per module (inline bodies cut out),
    child declarations `mod x;` and the test modules that were dropped."""

    texts: dict = field(default_factory=dict)
    decls: list = field(default_factory=list)  # (parent, name, line, attrs)
    tests: list = field(default_factory=list)  # module paths of cfg(test) modules


def split_modules(clean: str, here: tuple, base_line: int = 1, acc: FileModules = None) -> FileModules:
    """Split comment- and literal-free text into its inline modules (recursive).
    Test modules are dropped; their text is blanked."""
    acc = acc or FileModules()
    own, i = [], 0
    while True:
        m = _MOD_ITEM.search(clean, i)
        if not m:
            own.append(clean[i:])
            break
        attrs, name, kind = m.group(1), m.group(2), m.group(3)
        line = base_line + clean.count("\n", 0, m.start(2))
        is_test = _is_test_cfg(attrs)
        if kind == ";":
            own.append(clean[i:m.end()])
            if is_test:
                acc.tests.append(here + (name,))
            else:
                acc.decls.append((here, name, line, attrs))
            i = m.end()
            continue
        close = _matching_brace(clean, m.end() - 1)
        own.append(clean[i:m.start()] + _blank(clean[m.start():close]))
        if is_test:
            acc.tests.append(here + (name,))
        else:
            child = here + (name,)
            if _PATH_ATTR.search(attrs):
                acc.decls.append((here, name, line, attrs))
            body_line = base_line + clean.count("\n", 0, m.end())
            split_modules(clean[m.end():close - 1], child, body_line, acc)
        i = close
    acc.texts[here] = acc.texts.get(here, "") + "".join(own)
    return acc


def strip_tests(text: str) -> str:
    """Blank test items in original text; preserve product literals/comments."""
    clean = blank_comments_and_literals(text)
    return _blank_ranges(text, test_item_ranges(clean))


class TestClassifier:
    """Classify source files and function start lines from proven test gates."""

    def __init__(self, src: Path):
        self.src = Path(src).resolve()
        self.files = test_files(self.src)
        self.cache = {}

    def is_test_file(self, path: Path) -> bool:
        return Path(path).resolve().relative_to(self.src).as_posix() in self.files

    def is_test(self, path: Path, line: int) -> bool:
        path = Path(path).resolve()
        if self.is_test_file(path):
            return True
        if path not in self.cache:
            clean = blank_comments_and_literals(path.read_text(encoding='utf-8'))
            ranges = test_item_ranges(clean)
            product = _blank_ranges(clean, ranges).splitlines()
            # Mixed product/test lines remain product: line-only metrics cannot
            # safely distinguish functions sharing a physical source line.
            self.cache[path] = {
                n for start, end in ranges
                for n in range(clean.count('\n', 0, start) + 1,
                               clean.count('\n', 0, end - 1) + 2)
                if not product[n - 1].strip()
            }
        return line in self.cache[path]


def _under_any(m: tuple, roots) -> bool:
    return any(m[:len(r)] == r for r in roots)


def test_files(src: Path) -> set:
    """Paths (relative to `src`, posix) of the files that are a `cfg(test)`
    module or lie below one, e.g. `core/x/tests/case.rs` after
    `#[cfg(test)] mod tests;` in `core/x/mod.rs`."""
    files = sorted(src.rglob("*.rs"))
    tests = []
    for f in files:
        clean = blank_comments_and_literals(f.read_text(encoding="utf-8"))
        tests += split_modules(clean, module_of(src, f)).tests
    return {f.relative_to(src).as_posix() for f in files if _under_any(module_of(src, f), tests)}

