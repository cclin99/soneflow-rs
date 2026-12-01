#!/usr/bin/env python3
"""Produce JSONL inventories from Rust libtest binaries or executed pytest JUnit.

rust --out FILE [--platform LABEL] --step LABEL -- <cargo test arguments>
pytest-junit --out FILE [--platform LABEL] --step LABEL <junit.xml>
Rust builds with the identical cargo arguments plus --no-run --message-format=json.
It lists each compiler-artifact test executable and its ignored subset. It never
runs annexb_validator. Python consumes execution results, including skip/xfail.
Python test identities retain class/nested-class paths joined by :: before the
function name. The case field stores the full parameter suffix, starting with
"[", or "" for a non-parameterized execution. Rust records omit case; consumers
treat an absent case as "". Each execution remains a separate row so any skipped
case can fail the contract check.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent


def run(command):
    result = subprocess.run(command, check=True, stdout=subprocess.PIPE, text=True, encoding='utf-8')
    return result.stdout


def names(output):
    result = []
    for line in output.splitlines():
        if line.endswith(': test'):
            result.append(line[:-6])
        elif line.strip() and not line.endswith(': benchmark'):
            raise ValueError(f'unexpected libtest listing: {line!r}')
    return result


def rust_records(arguments, platform_label, step, root=ROOT):
    if not arguments:
        raise ValueError('cargo test arguments are required')
    if any('annexb' in arg or 'golden' in arg for arg in arguments):
        raise ValueError('restricted test target requested')
    split = arguments.index('--') if '--' in arguments else len(arguments)
    command = ['cargo', 'test', *arguments[:split], '--no-run', '--message-format=json', *arguments[split:]]
    artifacts = []
    for line in run(command).splitlines():
        item = json.loads(line)
        if item.get('reason') != 'compiler-artifact' or not item.get('profile', {}).get('test') or not item.get('executable'):
            continue
        target = item['target']
        if 'annexb' in target['name'] or 'golden' in target['name']:
            raise ValueError('restricted test artifact: ' + target['name'])
        src = Path(target['src_path']).resolve().relative_to(root.resolve()).as_posix()
        pair = (item['executable'], src)
        if pair not in artifacts:
            artifacts.append(pair)
    if not artifacts:
        raise ValueError('cargo produced no test executables')
    rows = []
    for executable, src in artifacts:
        collected = names(run([executable, '--list', '--format', 'terse']))
        ignored = set(names(run([executable, '--ignored', '--list', '--format', 'terse'])))
        if not ignored.issubset(collected):
            raise ValueError('ignored tests absent from full list: ' + executable)
        rows.extend(dict(src=src, test=name, ignored=name in ignored, platform=platform_label, step=step) for name in collected)
    return rows


def pytest_records(file, platform_label, step):
    tree = ET.parse(file)
    rows = []
    for case in tree.iter('testcase'):
        classname = case.get('classname', '')
        # Pytest xunit2 omits file; CI executes tests/test_*.py modules.
        components = classname.split('.')
        if len(components) < 2 or components[0] != 'tests' or not components[1].startswith('test_'):
            raise ValueError('unrecognized pytest classname: ' + classname)
        name = case.get('name', '')
        if not name:
            raise ValueError('pytest testcase has no name')
        function, bracket, parameters = name.partition('[')
        test = '::'.join([*components[2:], function])
        rows.append(dict(src='soneflow-py/tests/' + components[1] + '.py',
                         test=test, case=bracket + parameters, ignored=case.find('skipped') is not None,
                         platform=platform_label, step=step))
    if not rows:
        raise ValueError('JUnit contains no testcases')
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    subs = parser.add_subparsers(dest='kind', required=True)
    for kind in ('rust', 'pytest-junit'):
        sub = subs.add_parser(kind)
        sub.add_argument('--out', type=Path, required=True)
        sub.add_argument('--platform', default=os.environ.get('TEST_LIST_PLATFORM', platform.system() + '-' + platform.machine()))
        sub.add_argument('--step', required=True)
        sub.add_argument('arguments', nargs=argparse.REMAINDER) if kind == 'rust' else sub.add_argument('junit', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.kind == 'rust':
            arguments = args.arguments[1:] if args.arguments[:1] == ['--'] else args.arguments
            rows = rust_records(arguments, args.platform, args.step)
        else:
            rows = pytest_records(args.junit, args.platform, args.step)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(''.join(json.dumps(row) + '\n' for row in rows), encoding='utf-8', newline='\n')
    except (OSError, ValueError, subprocess.CalledProcessError, ET.ParseError) as error:
        print(f'list_tests: {error}', file=sys.stderr)
        return 1
    print(f'list_tests: {len(rows)} tests -> {args.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
