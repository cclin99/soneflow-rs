"""Per-function metrics from rust-code-analysis-cli, product code only.

Usage (from the repository root):
    python tools/fnmetrics.py [--out fn.json] [--check] [--max-cc 15] [--max-ploc 80]

Runs `rust-code-analysis-cli -m -O json` over the `src` directories of the
three crates (soneflow, soneflow-ffi, soneflow-py), collects every function
(`kind == "function"`; closures count toward the enclosing function's
cyclomatic `sum`), and marks test code:

- files declared below a test-only module;
- items gated by `#[cfg(test)]`, `cfg(all(..., test, ...))`, or `#[test]`,
  including methods and closures nested inside them.

Classification uses the shared lexical Rust classifier, never filenames.
Missing/unexpected analyzer JSON, parse errors, and analyzer failures are errors.

Metric names follow rust-code-analysis: `cc` is `cyclomatic.sum`, `ploc` is
physical lines of code without comments and blank lines, `sloc` is the full
source span. `--check` exits 1 if any product function exceeds --max-cc or
--max-ploc (0.2.0 completion condition 4; CI runs it after 0.2.0).
"""

import argparse
import json
import pathlib
import re
import subprocess
import sys
import tempfile

CRATES = ("soneflow", "soneflow-ffi", "soneflow-py")
from rust_source import TestClassifier


def run_rca(repo: pathlib.Path, out: pathlib.Path) -> None:
    # Relative input paths: the CLI mirrors them under `out`; absolute
    # Windows paths (drive letters) produce no output files.
    for crate in CRATES:
        result = subprocess.run(
            ["rust-code-analysis-cli", "-m", "-O", "json",
             "-p", f"{crate}/src", "-o", str(out)],
            cwd=repo, capture_output=True, text=True,
        )
        output = result.stdout + result.stderr
        if result.returncode or re.search(r'(?im)^.*\b(?:error|failed|failure)\b', output):
            raise ValueError(f'{crate}/src: analyzer exit {result.returncode}\n{output}')


def walk(node: dict, file: str, rows: list) -> None:
    if node.get("kind") == "function":
        m = node["metrics"]
        nargs = m["nargs"]
        rows.append(dict(
            file=file, name=node["name"],
            start=node["start_line"], end=node["end_line"],
            sloc=m["loc"]["sloc"], ploc=m["loc"]["ploc"], lloc=m["loc"]["lloc"],
            cc=m["cyclomatic"]["sum"], cog=m["cognitive"]["sum"],
            nargs=nargs["total"] if isinstance(nargs.get("total"), (int, float)) else nargs.get("functions", 0),
            nexits=m["nexits"]["sum"],
        ))
    for child in node.get("spaces", []):
        walk(child, file, rows)


def mark_tests(repo: pathlib.Path, rows: list) -> None:
    classifiers = {crate: TestClassifier(repo / crate / "src") for crate in CRATES}
    for row in rows:
        crate = pathlib.PurePosixPath(row["file"]).parts[0]
        row["test"] = classifiers[crate].is_test(repo / row["file"], row["start"])


def collect(repo: pathlib.Path, out: pathlib.Path) -> list:
    """Require a one-to-one mapping between input .rs and analyzer JSON files."""
    expected = {f.relative_to(repo).as_posix()
                for crate in CRATES for f in (repo / crate / 'src').rglob('*.rs')}
    actual = {f.relative_to(out).as_posix()[:-5]: f for f in out.rglob('*.rs.json')}
    errors = [f"missing analyzer JSON: {f}" for f in sorted(expected - actual.keys())]
    errors += [f"unexpected analyzer JSON: {f}" for f in sorted(actual.keys() - expected)]
    rows = []
    for name in sorted(expected & actual.keys()):
        try:
            data = json.loads(actual[name].read_text(encoding='utf-8'))
            if data.get('kind') != 'unit' or not isinstance(data.get('spaces'), list):
                raise ValueError('expected a unit with spaces')
            walk(data, name, rows)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            errors.append(f"invalid analyzer JSON: {name}: {exc}")
    if errors:
        raise ValueError('\n'.join(errors))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".", help="repository root (default: .)")
    ap.add_argument("--out", help="write all rows (product and test) as JSON here")
    ap.add_argument("--check", action="store_true", help="fail on product functions over the limits")
    ap.add_argument("--max-cc", type=float, default=15)
    ap.add_argument("--max-ploc", type=float, default=80)
    ap.add_argument("--top", type=int, default=10, help="rows to list per metric")
    a = ap.parse_args()
    repo = pathlib.Path(a.repo).resolve()

    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            run_rca(repo, tmp)
            rows = collect(repo, tmp)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"rust-code-analysis failed: {exc}")
        return 2
    if not rows:
        print("no functions found: rust-code-analysis-cli produced no output", file=sys.stderr)
        return 2
    mark_tests(repo, rows)
    rows.sort(key=lambda r: (r["file"], r["start"]))
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(rows, indent=0) + "\n", encoding="utf-8")

    prod = [r for r in rows if not r["test"]]
    print(f"functions {len(rows)}  product {len(prod)}  test {len(rows) - len(prod)}")
    for key in ("cc", "ploc"):
        top = sorted(prod, key=lambda r: -r[key])[: a.top]
        print(f"\n== product, highest {key}")
        for r in top:
            print(f"  {r[key]:>5.0f}  {r['file']}:{r['start']} {r['name']}"
                  f"  (cc {r['cc']:.0f}, ploc {r['ploc']:.0f}, sloc {r['sloc']:.0f})")

    over = [r for r in prod if r["cc"] > a.max_cc or r["ploc"] > a.max_ploc]
    print(f"\nover limits (cc > {a.max_cc:g} or ploc > {a.max_ploc:g}): {len(over)}")
    for r in over:
        print(f"  {r['file']}:{r['start']} {r['name']}  cc {r['cc']:.0f}  ploc {r['ploc']:.0f}")
    return 1 if (a.check and over) else 0


if __name__ == "__main__":
    sys.exit(main())
