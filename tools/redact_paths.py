#!/usr/bin/env python3
"""Replace workstation-specific filesystem paths in text files with placeholders.

Audit and verification reports are written outside this repository and quote
command lines with absolute paths. Before they are committed, run this script
on the files (or directories) so that the placeholders below replace the
identifying prefixes. Single, double and quadruple backslashes, forward
slashes, Git Bash (`/d/...`) and WSL (`/mnt/d/...`) drives are handled.
Also covered: UNC host/share prefixes, driveless Windows Users profiles,
POSIX home and Users profiles (except runner), hyphen-encoded drive/Users
prefixes, and file URLs with a literal or percent-encoded colon (%3A).
Filesystem paths inside or immediately after URLs are still redacted.
Ordinary URLs (including GitHub user URLs), GitHub handles and regex escapes
are left alone by the path rules' boundaries, not by exempting whole URLs.
UNC and rooted profile rules do not start after a placeholder's closing '>'
or an existing path component; escaped suffixes remain unchanged on later runs.
UNC also excludes a whole host shaped like an escape when the share starts
with an escape shape: n r t b f v a e 0, quotes, backslash, x plus two hex
digits, u plus four, or U plus eight (case-sensitive escape letters).
This preserves consecutive escapes in JSON/logs, but misses real UNC paths
whose host and share both have those shapes. Either shape alone is not exempt.
Profile names may contain spaces. Without a following path separator we
conservatively consume through the next quote, markup delimiter or line end;
this can remove adjacent prose rather than leak part of a name.

A directory is enumerated regardless of suffix (including files without one).
Files under SKIP_DIRS are listed on stderr with the directory exclusion reason
and counted as skipped, without reading their contents.
BOM-marked UTF-8 and UTF-16LE/BE are decoded first. Without a BOM, an even
byte count of at least four with >=60% NUL bytes on one parity and <=10% on
the other is tried as UTF-16 (odd NULs: LE; even NULs: BE), then UTF-8.
Encoding, BOM and line endings are preserved. This heuristic can mistake
binary data with the same alternating NUL distribution for UTF-16 and can
miss non-ASCII-heavy BOM-less UTF-16. Sparse NULs in valid UTF-8 remain text
(interrupted logs); NUL alone is not a binary-file exclusion.
Undecodable files (including unsupported UTF-32 BOMs) are never changed;
they are listed on stderr, counted as skipped, and need a manual check.

    python tools/redact_paths.py docs/verification/<folder>
    python tools/redact_paths.py --check --strict docs

Use --strict for delivery/CI: exit 2 if any file was skipped, or exit 1 if
--check finds remaining paths (takes priority over skips). Without --strict,
skips are still reported but do not themselves cause a nonzero exit status.

The placeholder vocabulary is fixed so that different rounds stay comparable:

    <AUDIT_PYTHON>  interpreter bundled with the auditor's tooling
    <AUDIT_HOME>    the auditor's working directory root
    <USER_HOME>     any other path under the auditor's user profile
    <REPO>          this repository's working copy
    <PANEL_REPO>    the iso532-rs-panel working copy
    <WORK_DIR>      another directory at a drive root whose name starts with
                    a repository name (archives, audit clones, worktrees)
    <UNC_SHARE>     a UNC host and share, keeping the path below that share

Only these locations are known. A path anywhere else on the workstation is not
recognised: read the delivery for such paths as well.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Ordered: longer / more specific prefixes first. Patterns are regexes over a
# "normalised" path spelling where the separator is matched by SEP.
SEP = r"(?:\\{4}|\\{2}|\\|/)"
DRIVE = r"(?<!\w)[A-Za-z](?::|%3a)"
# Spaces are legal in profile names. Stop at structural delimiters, not spaces.
PROFILE = r'''[^\\/\r\n\t"'<>`|]+'''
# A separator after '>' belongs to a redacted prefix, not a new root.
# Reject path components and separators too, so an escaped separator cannot
# backtrack into a shorter UNC/rooted match partway through the same path.
ROOTED = r"(?<![\w./\\:>\-])"
# Only a complete escape-shaped host AND an escape-shaped share prefix are
# exempt. Consume the full separator run in the lookahead: backtracking to a
# shorter separator must not mistake a remaining backslash for a share escape.
ESCAPE_SHAPE = r'''(?:[nrtbfvae0"'\\]|x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8})'''
UNC_SEPARATOR = r"(?:\\{4}|\\{2}|\\)(?!\\)"
# Working-copy names this repository has had: ISO532 until 2026-11-24, then
# iso532-1; a clone of either GitHub repository defaults to its repo name.
REPO_NAMES = r"(?:ISO532|iso532-1|iso532-1-rs|soneflow-rs)"
# Any other drive-root directory named after the project: `ISO532-<suffix>`,
# `soneflow-<suffix>`. The rules for the exact names above come first.
WORK_DIR_NAME = r"(?:iso532|soneflow)[\w.-]*"
# A drive in forward-slash spelling: Git Bash / MSYS `/d`, WSL `/mnt/d`.
POSIX_DRIVE = r"(?<![\w.-])(?:/mnt)?/[a-z]"
RULES: list[tuple[str, str]] = [
    # Profile paths are matched case-insensitively: shells and tools also print `c:\users\...`.
    (
        rf"(?i){DRIVE}{SEP}Users{SEP}{PROFILE}{SEP}\.cache{SEP}codex-runtimes{SEP}[^\\/\s\"']+{SEP}dependencies{SEP}python{SEP}python\.exe",
        "<AUDIT_PYTHON>",
    ),
    (rf"(?i){DRIVE}{SEP}Users{SEP}{PROFILE}{SEP}Documents{SEP}Codex", "<AUDIT_HOME>"),
    (rf"(?i){DRIVE}{SEP}Users{SEP}{PROFILE}", "<USER_HOME>"),
    (rf"(?i){POSIX_DRIVE}/Users/{PROFILE}", "<USER_HOME>"),
    # repository paths are matched case-insensitively (shell output may print `d:\iso532`)
    (rf"(?i){DRIVE}{SEP}iso532-rs-panel", "<PANEL_REPO>"),
    (rf"(?i){DRIVE}{SEP}iso532-panel", "<PANEL_REPO>"),
    (rf"(?i){DRIVE}{SEP}{REPO_NAMES}(?![\w-])", "<REPO>"),
    # Git Bash / MSYS and WSL drive spellings (`/d/ISO532`, `/mnt/d/ISO532`), as printed by shell scripts
    (rf"(?i){POSIX_DRIVE}/iso532-rs-panel(?![\w-])", "<PANEL_REPO>"),
    (rf"(?i){POSIX_DRIVE}/iso532-panel(?![\w-])", "<PANEL_REPO>"),
    (rf"(?i){POSIX_DRIVE}/{REPO_NAMES}(?![\w-])", "<REPO>"),
    # what the exact names above left: sibling directories named after the project
    (rf"(?i){DRIVE}{SEP}{WORK_DIR_NAME}", "<WORK_DIR>"),
    (rf"(?i){POSIX_DRIVE}/{WORK_DIR_NAME}", "<WORK_DIR>"),
    # Rooted profiles precede UNC so a JSON-escaped driveless profile is not
    # interpreted as a server named Users. A device prefix's '?' is not a host.
    (rf"(?i){ROOTED}\\{{1,4}}Users{SEP}{PROFILE}", "<USER_HOME>"),
    (rf"(?i){ROOTED}/(?:home|Users)/(?!runner(?=[/\s\"'<>`|]|$)){PROFILE}", "<USER_HOME>"),
    (r'''(?i)(?<!\w)[A-Za-z]--Users-[^\-\\/\r\n\t"'<>`|]+''', "<USER_HOME>"),
    (rf'''{ROOTED}(?:\\{{8}}|\\{{4}}|\\{{2}})(?!{ESCAPE_SHAPE}{UNC_SEPARATOR}{ESCAPE_SHAPE})[\w.-]+(?:\\{{4}}|\\{{2}}|\\)[^\\/:*?"'<>|\r\n\t`]+''', "<UNC_SHARE>"),
]
COMPILED = [(re.compile(p), r) for p, r in RULES]
# build products and vendored trees are never committed; skip them when a directory is given
SKIP_DIRS = {"target", ".venv", ".git", "node_modules", "mosqito-1.2.1", "__pycache__"}


def redact_text(text: str) -> tuple[str, int]:
    # Scan the whole text: URL punctuation must not hide a filesystem path.
    count = 0
    for pattern, repl in COMPILED:
        text, n = pattern.subn(repl, text)
        count += n
    return text, count


def iter_files(paths: list[str]):
    for p in paths:
        path = Path(p)
        if path.is_dir():
            for f in sorted(path.rglob("*")):
                if f.is_file():
                    excluded = SKIP_DIRS.intersection((path.name, *f.relative_to(path).parts[:-1]))
                    yield f, sorted(excluded)
        elif path.is_file():
            yield path, sorted(SKIP_DIRS.intersection(path.parts[:-1]))
        else:
            sys.exit(f"not found: {path}")


def read_text(f: Path) -> tuple[str, str, bytes] | None:
    """Return text, encoding and BOM, or None for unsupported/invalid bytes."""
    data = f.read_bytes()
    if data.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        return None
    for bom, encoding in ((b"\xef\xbb\xbf", "utf-8"),
                          (b"\xff\xfe", "utf-16-le"),
                          (b"\xfe\xff", "utf-16-be")):
        if data.startswith(bom):
            try:
                return data[len(bom):].decode(encoding), encoding, bom
            except UnicodeDecodeError:
                return None
    # ASCII-heavy UTF-16 has NULs on the high-byte side. Require a strong
    # asymmetric signal, so a few NULs in an interrupted UTF-8 log stay UTF-8.
    if len(data) >= 4 and len(data) % 2 == 0:
        pairs = len(data) // 2
        even = data[0::2].count(0) / pairs
        odd = data[1::2].count(0) / pairs
        encoding = ("utf-16-le" if odd >= 0.6 and even <= 0.1 else
                    "utf-16-be" if even >= 0.6 and odd <= 0.1 else None)
        if encoding:
            try:
                return data.decode(encoding), encoding, b""
            except UnicodeDecodeError:
                pass
    try:
        return data.decode("utf-8"), "utf-8", b""
    except UnicodeDecodeError:
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--check", action="store_true", help="report remaining identifying paths, change nothing")
    ap.add_argument("--strict", action="store_true", help="exit 2 when any file was skipped (unless --check finds paths: exit 1)")
    args = ap.parse_args(argv)

    remaining = 0
    changed = 0
    skipped = 0
    for f, excluded in iter_files(args.paths):
        if excluded:
            skipped += 1
            print(f"{f}: SKIP_DIRS ({', '.join(excluded)}), skipped (inspect manually)", file=sys.stderr)
            continue
        decoded = read_text(f)
        if decoded is None:
            skipped += 1
            print(f"{f}: not UTF-8, skipped (inspect manually); no supported UTF-16 decoding", file=sys.stderr)
            continue
        text, encoding, bom = decoded
        new, n = redact_text(text)
        if n == 0:
            continue
        if args.check:
            remaining += n
            print(f"{f}: {n} identifying path(s) remain")
        else:
            f.write_bytes(bom + new.encode(encoding))
            changed += 1
            print(f"{f}: {n} replaced")
    skip_note = f"{skipped} file(s) skipped (inspect manually)"
    if args.check:
        if remaining:
            print(f"{remaining} identifying path(s) remain" + (f"; {skip_note}" if skipped else ""))
            return 1
        print(f"0 identifying path(s) remain; {skip_note}" if skipped else "clean")
    else:
        print(f"{changed} file(s) changed" + (f", {skipped} skipped (inspect manually)" if skipped else ""))
    return 2 if args.strict and skipped else 0


if __name__ == "__main__":
    raise SystemExit(main())
