#!/usr/bin/env python3
"""Check bilingual contract references against actual CI test inventories.

Run: python tools/contract_tests.py --lists <downloaded-artifacts-directory>
Inventories are JSONL from list_tests.py. Each reference must be collected at
least once, unambiguous within every platform/step, and never ignored/skipped.
Within each platform/step, rows are grouped by (src, test); ambiguity means more
than one distinct matching test identity, not multiple parameterized executions.
Python class paths use :: and match by exact name or ::name suffix, like Rust
integration tests. case is an optional string (absent means "", as emitted for
Rust); it does not change test identity. Any ignored/skipped execution in any
group on any platform fails, even if another execution of that test passed.
Source text is deliberately not inspected as evidence of test collection.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path, PurePosixPath
import re
import sys

REPO = Path(__file__).resolve().parent.parent
DEFAULT_DOC = REPO / 'docs/BEHAVIOUR-CONTRACTS.md'
_REF_RE = re.compile(r'([A-Za-z0-9_./-]+\.(?:rs|py))::([A-Za-z_][A-Za-z0-9_]*)')


def references(text):
    refs = set()
    for literal in re.findall(r'`([^`\n]+)`', text):
        if '.rs::' not in literal and '.py::' not in literal:
            continue
        match = _REF_RE.fullmatch(literal)
        if not match:
            raise ValueError(f'malformed reference: `{literal}`')
        refs.add(match.groups())
    return refs


def load_lists(directory):
    files = sorted(directory.rglob('*.jsonl')) if directory.is_dir() else []
    if not files:
        raise ValueError(f'no JSONL test inventories in {directory}')
    records = []
    for file in files:
        count = 0
        for line, text in enumerate(file.read_text(encoding='utf-8').splitlines(), 1):
            try:
                row = json.loads(text)
                if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k] for k in ('src', 'test', 'platform', 'step')) or type(row.get('ignored')) is not bool:
                    raise ValueError('invalid record schema')
                if not isinstance(row.get('case', ''), str):
                    raise ValueError('invalid record schema: case must be a string')
                src = PurePosixPath(row['src'])
                if '\\' in row['src'] or src.is_absolute() or '..' in src.parts or ':' in row['src']:
                    raise ValueError('src must be a repository-relative POSIX path')
            except (ValueError, TypeError) as error:
                raise ValueError(f'{file}:{line}: {error}') from error
            records.append(row)
            count += 1
        print(f'list {file}: {count} tests')
    return records


def matches(path, name, row):
    parts = PurePosixPath(path).parts
    if len(parts) < 3:
        return False
    if parts[1] == 'tests' and path.endswith('.rs'):
        return row['src'] == path and (row['test'] == name or row['test'].endswith('::' + name))
    if parts[0:2] == ('soneflow-py', 'tests') and path.endswith('.py'):
        return row['src'] == path and (row['test'] == name or row['test'].endswith('::' + name))
    if parts[1] == 'src' and path.endswith('.rs'):
        modules = list(parts[2:-1])
        stem = PurePosixPath(path).stem
        if stem not in ('lib', 'mod'):
            modules.append(stem)
        prefix = '::'.join(modules)
        return (row['src'] == parts[0] + '/src/lib.rs'
                and (not prefix or row['test'].startswith(prefix + '::'))
                and (row['test'] == name or row['test'].endswith('::' + name)))
    return False


def problems_for(refs, records):
    problems = []
    matched = 0
    available = ', '.join(sorted({r['platform'] + '/' + r['step'] for r in records})) or '(empty inventories)'
    for path, name in sorted(refs):
        hits = [r for r in records if matches(path, name, r)]
        ref = path + '::' + name
        if not hits:
            problems.append(f'{ref}: missing (source/module/name rule); searched {available}')
            continue
        matched += 1
        groups = defaultdict(lambda: defaultdict(list))
        for hit in hits:
            groups[(hit['platform'], hit['step'])][(hit['src'], hit['test'])].append(hit)
        for (platform, step), identities in sorted(groups.items()):
            where = platform + '/' + step
            tests = sorted({test for src, test in identities})
            if len(tests) > 1:
                problems.append(f'{ref}: ambiguous in {where}: ' + ', '.join(tests))
            if any(r['ignored'] for rows in identities.values() for r in rows):
                problems.append(f'{ref}: ignored/skipped in {where}')
    return matched, problems


def pair_of(doc):
    return doc.with_name(doc.stem + '.zh-TW.md')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--root', type=Path, default=REPO, help='repository root (source is not inspected)')
    parser.add_argument('--doc', type=Path)
    parser.add_argument('--lists', required=True, type=Path)
    args = parser.parse_args(argv)
    doc = args.doc or args.root / 'docs/BEHAVIOUR-CONTRACTS.md'
    try:
        en = references(doc.read_text(encoding='utf-8'))
        zh = references(pair_of(doc).read_text(encoding='utf-8'))
        if not en:
            print(f'contract_tests: no `path::name` references in {doc.name}', file=sys.stderr)
            return 2
        records = load_lists(args.lists)
        matched, problems = problems_for(en | zh, records)
        for ref in sorted(en - zh):
            problems.append(f'{ref[0]}::{ref[1]} (in {doc.name}, not in {pair_of(doc).name})')
        for ref in sorted(zh - en):
            problems.append(f'{ref[0]}::{ref[1]} (in {pair_of(doc).name}, not in {doc.name})')
    except (OSError, ValueError) as error:
        print(f'contract_tests: {error}', file=sys.stderr)
        return 2
    for problem in problems:
        print('- ' + problem)
    print(f'contract_tests: matched {matched}/{len(en | zh)} references')
    if problems:
        print(f'contract_tests: {len(problems)} problem(s)', file=sys.stderr)
        return 1
    print(f'contract_tests: ok ({len(en)} tests)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
