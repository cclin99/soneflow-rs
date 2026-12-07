#!/usr/bin/env python3
r"""Check the hand-written test lists in .github/workflows/ci.yml.

CI names its test targets one by one (a bare `cargo test` silently skips a
test whose required-features are off), so a new test file runs in CI only if
someone adds it to the lists. This gate fails when a test file is in neither
a CI list nor the local-only list below, and when the lists disagree.

    python tools/ci_test_lists.py --check   # exit 1 on a violation, 2 if ci.yml cannot be read as expected
    python tools/ci_test_lists.py           # print the lists it found

Rules:

R1  Every soneflow/tests/*.rs (not the common/ or fixtures/ subdirectories)
    is in a CI list or in LOCAL_ONLY_RUST, not both.
R2  A test with required-features = ["internals"] in soneflow/Cargo.toml
    appears only in `cargo test --features internals` steps (or in coverage
    commands that pass --features internals); a test without it does not
    appear in an internals step.
R3  In the `test` job, the integration, internals and hash-gate run lists
    equal the lists of their `list_tests.py rust` collect steps. The
    annexb_validator and `--example cli` steps are not compared.
R4  The coverage lists of `coverage-aarch64` and `arch` (every
    `cargo llvm-cov ... --test <name>` in the step, merged) are equal, and
    equal integration + internals + hash-gate + annexb_validator of `test`.
R5  Every LOCAL_ONLY_RUST entry exists and is in no CI list.
R6  Every tools/test_*.py is in the merged `python -m unittest` commands of
    the `tools` job.
R7  Every soneflow-py/tests/test_*.py is in the `py` job's pytest command or
    in LOCAL_ONLY_PY (which must exist and not be in the pytest command).

A list that names one file twice also fails.

Only the plain forms ci.yml uses are read; anything else is a parse error
(exit 2), never a pass, so that a test cannot count as run when CI would not
run it. A step counts when it holds a test command (`cargo test --test`,
`cargo llvm-cov --test`, `python -m unittest`, `"$VP" -m pytest`,
`python ../tools/list_tests.py rust`); such a command must start with its
program. In the workflow and checked jobs (test, coverage-aarch64, arch,
tools, py):

- no leading tab indentation is allowed; top-level keys are unique plain keys
  from TOP_KEYS (`jobs:` alone on its line), and every non-comment line at
  indent <= 2 inside `jobs:` is a unique plain 2-space job key;
- each checked job's keys are unique and take one fixed form (JOB_VALUES,
  JOB_BLOCKS): `runs-on:` and `needs:` a value on the key's line, `needs:`
  only checked jobs (a skipped job it needs would skip it); `env:`,
  `defaults:` and `strategy:` stand alone on their line (no flow `{...}`,
  anchor or alias) over a block with unique sub-keys whose every line matches
  a listed form: env names from JOB_ENV, defaults only `run:` with `shell:
  bash` and the job's own `working-directory:` (JOB_WORKDIR: `soneflow` for
  `test`, `soneflow-py` for `py`, none for others), strategy only
  `fail-fast:` and a `matrix:` of `os: [...]` (no include or exclude);
- each counted step's keys are unique plain keys from STEP_KEYS (`name`,
  `run`), with `name:` a single-line plain value (so no `if:`,
  `continue-on-error:`, `shell:`, `env:`, `working-directory:` or duplicate
  `run:`, and no quoted, escaped, flow-style or merge keys);
- every command in a counted step must itself be a counted command of that
  step's kind — no non-counted setup, cleanup or auxiliary commands (such as
  `python -c`, `cargo test --lib`, `pip install`, `python -m venv`,
  `cargo llvm-cov clean` or `report`) are permitted in a counted step. The
  only non-test line allowed is the `py` job's single leading POSIX
  interpreter-choice line (`if [ -x <p1> ]; then <V>=<p1>; else <V>=<p2>; fi`
  with the `-x` path equal to `<p1>` and both paths matching PY_PATH_RE),
  which executes no external program; `-m pytest` then runs from a path
  matching PY_PATH_RE or from the variable set on that line;
- no shell operators (`;`, `&&`, `||`, `|`, `&`, `<`, `>`, parentheses),
  `$(...)` or backticks, and no `#` after a command; a whole comment line in
  a literal (`|`) block (outside a `\` continuation) is skipped, as the shell
  skips it. A folded (`>`) block is one paragraph with even indentation (a `#`
  line in it would join the command), a plain value does not continue on the
  next line, and a `\` continuation in a literal block must end the raw line
  with a single backslash;
- a counted `cargo test` takes only `--test <name>` and `--features
  internals`; a counted `cargo llvm-cov` also `--no-report`, `--release`,
  `--lib` and `-p soneflow` (CARGO_ARGS). After `--` only `--nocapture`, or
  `--skip csv_` for annexb_validator (HARNESS_ARGS): no `--no-run`, name
  filters, `--skip`, `--exact` or the like;
- a `list_tests.py rust` collect command takes only `../tools/list_tests.py`,
  `--out <path>`, `--platform ${{ matrix.os }}`, `--step <name>`, and `--`
  followed by `--lib` or valid `cargo test` arguments;
- `python -m unittest` takes only `-v` and at least one tools/test_*.py;
  `-m pytest` only `-v`, `-rP`, `--junitxml=<plain-path>` and at least one
  tests/test_*.py.

Known limit: steps that run no counted test command (including setup and
report steps such as venv creation, `pip install`, `cargo llvm-cov clean`,
and `cargo llvm-cov report`) are not read, so one of them could still change
the workspace or environment (for example PATH through $GITHUB_PATH) for a
later counted step. The gate catches lists that miss a test file and any
construct in the workflow top level, checked jobs, or counted steps that keeps
a listed test from running; it does not defend against a non-counted step
altering the environment.

ci.yml is read as text with the standard library only: the `tools` job has no
YAML parser installed.
"""
from __future__ import annotations

import argparse
import re
import shlex
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CI_YML = Path(".github/workflows/ci.yml")

DATA_REASON = "reads data/ (gitignored; see the comment above the integration tests in ci.yml)"

# soneflow/tests/<name>.rs that CI does not run, with the reason.
LOCAL_ONLY_RUST: dict[str, str] = {
    "annexb": DATA_REASON,
    "golden_core": DATA_REASON,
    "golden_dsp": DATA_REASON,
    "golden_zwst": DATA_REASON,
    "golden_zwtv": DATA_REASON,
    "stream_golden": DATA_REASON,
}

# soneflow-py/tests/<name> that CI does not run, with the reason.
LOCAL_ONLY_PY: dict[str, str] = {
    "test_parity_mosqito.py": "needs a local MoSQITo install and data/annexb",
}

COLLECTED_STEPS = ("integration", "internals", "hash-gate")
JOB_RE = re.compile(r"^  ([A-Za-z0-9_-]+):\s*$")
# A Python interpreter named literally: python, python3, python3.11, a path to
# one, with or without .exe.
PY_PATH_RE = re.compile(r"(?:[\w.-]+/)*python(?:3(?:\.\d+)?)?(?:\.exe)?")
# A shell variable used as the program ("$VP" in the py job).
VAR_RE = re.compile(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?")
# The py job's one-line choice of the venv interpreter (pure POSIX test +
# variable assignment; executes no external program).
IF_ASSIGN_RE = re.compile(r"if \[ -x (\S+) \]; then ([A-Za-z_]\w*)=(\S+); else ([A-Za-z_]\w*)=(\S+); fi")
KEY_RE = re.compile(r"([a-z][a-z0-9-]*):(?:\s|$)")
TOP_KEYS = {"name", "on", "jobs"}
CHECKED_JOBS = ("test", "coverage-aarch64", "arch", "tools", "py")
JOB_ENV = ("HASH_GATE_DUMP_ONLY", "REQUIRE_AVX2", "REQUIRE_NEON")
JOB_WORKDIR = {"test": "soneflow", "py": "soneflow-py"}
# The keys of a checked job. A key in JOB_VALUES has its value on its own line,
# in the one form given. A key in JOB_BLOCKS is alone on its line (no flow
# `{...}`, anchor or alias) and its value is the block below it: each line of
# the block, by depth below the key (two spaces a level), matches one of the
# forms listed for that depth. `steps:` is read by split_steps.
JOB_VALUES = {
    "runs-on": re.compile(r"runs-on: (?:[\w.-]+|\$\{\{ matrix\.os \}\})"),
    "needs": re.compile(r"needs: (?:([\w-]+)|\[([\w-]+(?:, [\w-]+)*)\])"),
}
JOB_BLOCKS = {
    "env": {1: [re.compile(rf"(?:{'|'.join(JOB_ENV)}): [^\s{{\[&*!|>].*")]},
    "defaults": {1: [re.compile(r"run:")],
                 2: [re.compile(r"working-directory: [\w./-]+"), re.compile(r"shell: bash")]},
    "strategy": {1: [re.compile(r"fail-fast: (?:true|false)"), re.compile(r"matrix:")],
                 2: [re.compile(r"os: \[[\w.-]+(?:, [\w.-]+)*\]")]},
    "steps": {},
}
JOB_KEYS = set(JOB_VALUES) | set(JOB_BLOCKS)
STEP_KEYS = {"name", "run"}
PLAIN_SCALAR_BAD_PREFIX = ("|", ">", "{", "[", "&", "*", "!")
# The arguments a counted cargo command may take besides `--test <name>`
# (flag -> None, or the values it may take), and what may follow `--`: any
# other argument could keep a listed test from running (`--no-run`, a name
# filter, `--skip`, `--exact`, ...).
CARGO_ARGS = {
    "test": {"--features": {"internals"}},
    "llvm-cov": {"--no-report": None, "--release": None, "--lib": None,
                 "-p": {"soneflow"}, "--features": {"internals"}},
}
TEST_NAME_RE = re.compile(r"[a-z0-9_]+")
HARNESS_ARGS = {("annexb_validator",): [["--skip", "csv_"]]}  # tests -> the only forms allowed
HARNESS_DEFAULT = [[], ["--nocapture"]]
OPERATOR_CHARS = "();<>|&"
UNITTEST_FILE_RE = re.compile(r"tools/test_[A-Za-z0-9_]+\.py")
PYTEST_FILE_RE = re.compile(r"tests/test_[A-Za-z0-9_]+\.py")
JUNITXML_RE = re.compile(r"--junitxml=[\w./-]+")
PLAIN_PATH_RE = re.compile(r"[\w./-]+")
STEP_SLUG_RE = re.compile(r"[a-z0-9-]+")
MODULE_RULES = {  # module -> (positional pattern, exact flags, regex flags)
    "unittest": (UNITTEST_FILE_RE, {"-v"}, ()),
    "pytest": (PYTEST_FILE_RE, {"-v", "-rP"}, (JUNITXML_RE,)),
}
BLOCK_INDICATORS = {">", ">-", ">+", "|", "|-", "|+"}


class CiParseError(ValueError):
    """ci.yml does not have the jobs or steps this gate expects."""


@dataclass
class Command:
    tokens: list[str]
    text: str = ""
    irregular: str = ""  # why its YAML form is not a plain one, if it is not

    @property
    def cargo_args(self) -> list[str]:
        """Arguments before the first `--` (cargo's own)."""
        return self.tokens[: self.tokens.index("--")] if "--" in self.tokens else self.tokens

    @property
    def harness_args(self) -> list[str]:
        return self.tokens[self.tokens.index("--") + 1 :] if "--" in self.tokens else []


@dataclass
class Lists:
    runs: dict[str, list[str]] = field(default_factory=dict)  # test job: integration/internals/hash-gate/annexb_validator
    collects: dict[str, list[str]] = field(default_factory=dict)
    coverage: dict[str, list[str]] = field(default_factory=dict)  # job -> merged --test list
    unittest: list[str] = field(default_factory=list)
    pytest: list[str] = field(default_factory=list)
    feature_uses: list[tuple[str, bool, list[str]]] = field(default_factory=list)  # (where, internals?, tests)


def check_top_level(text: str) -> None:
    seen: set[str] = set()
    for lineno, line in enumerate(text.splitlines(), 1):
        lead = line[: len(line) - len(line.lstrip(" \t"))]
        if "\t" in lead:
            raise CiParseError(f"line {lineno}: tab indentation is not read")
        if not line.strip() or line.startswith((" ", "#")):
            continue
        m = KEY_RE.match(line)
        if not m or m.group(1) not in TOP_KEYS:
            raise CiParseError(f"top-level line {line!r}: only plain keys {sorted(TOP_KEYS)} are read")
        key = m.group(1)
        if key in seen:
            raise CiParseError(f"top-level key `{key}` appears more than once")
        if key == "jobs" and line.rstrip() != "jobs:":
            raise CiParseError(f"top-level line {line!r}: `jobs:` must stand alone on its line")
        seen.add(key)


def split_jobs(text: str) -> dict[str, list[str]]:
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.rstrip() == "jobs:")
    except StopIteration:
        raise CiParseError("no top-level `jobs:` key") from None
    jobs: dict[str, list[str]] = {}
    current = None
    for line in lines[start + 1 :]:
        if line and not line.startswith(" ") and not line.startswith("#"):
            break  # next top-level key
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            if current is not None:
                jobs[current].append(line)
            continue
        if indent(line) <= 2:
            m = JOB_RE.match(line)
            if not m:
                raise CiParseError(f"jobs block: line {line!r} is not a plain 2-space job key")
            current = m.group(1)
            if current in jobs:
                raise CiParseError(f"job `{current}` is defined twice")
            jobs[current] = []
        elif current is not None:
            jobs[current].append(line)
        else:
            raise CiParseError(f"jobs block: indented line {line!r} appears before any job key")
    return jobs


def indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def split_steps(job: str, lines: list[str], base: int) -> list[list[str]]:
    try:
        at = next(i for i, line in enumerate(lines) if indent(line) == base and line.strip() == "steps:")
    except StopIteration:
        raise CiParseError(f"job `{job}` has no `steps:`") from None
    steps: list[list[str]] = []
    item = None
    for line in lines[at + 1 :]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            if steps:
                steps[-1].append(line)  # comments never end a block scalar early
            continue
        ind = indent(line)
        if ind <= base:
            break
        if item is None:
            if not stripped.startswith("- "):
                raise CiParseError(f"job `{job}`: step list line {stripped!r} must start with `- `")
            item = ind
            steps.append([line[:item] + "  " + line[item + 2 :]])
        elif ind < item:
            raise CiParseError(f"job `{job}`: unexpected indentation inside `steps:` at {stripped!r}")
        elif ind == item:
            if not stripped.startswith("- "):
                raise CiParseError(f"job `{job}`: step item line {stripped!r} must start with `- `")
            steps.append([line[:item] + "  " + line[item + 2 :]])
        else:
            steps[-1].append(line)
    return steps


def command(text: str, irregular: str = "") -> Command:
    try:
        return Command(shlex.split(text), text, irregular)
    except ValueError as exc:
        raise CiParseError(f"cannot split shell command {text!r}: {exc}") from None


def step_commands(step: list[str]) -> list[Command]:
    """The shell commands of a step's `run:` value, one per logical line."""
    key_indent = indent(step[0])
    run_indices = [
        i for i, line in enumerate(step)
        if indent(line) == key_indent and (m := KEY_RE.match(line.strip())) and m.group(1) == "run"
    ]
    if not run_indices:
        return []
    if len(run_indices) > 1:
        raise CiParseError(f"step {step_name(step)!r}: duplicate `run:` key")
    i = run_indices[0]
    value = step[i].strip()[len("run:") :].strip()
    raw = []
    for line in step[i + 1 :]:
        if line.strip() and indent(line) <= key_indent:
            break
        raw.append(line)
    while raw and not raw[-1].strip():
        raw.pop()
    if value not in BLOCK_INDICATORS:
        irregular = "the value continues on the next line" if raw else ""
        if not irregular and value and value[0] in PLAIN_SCALAR_BAD_PREFIX:
            irregular = f"non-plain scalar starting with {value[0]!r}"
        return [command(value, irregular)] if value else []
    body = [line.strip() for line in raw]
    if value.startswith(">"):
        irregular = ""
        if any(not part for part in body):
            irregular = "the folded block has a blank line, which keeps a line break"
        elif len({indent(line) for line in raw}) > 1:
            irregular = "the folded block is unevenly indented, which keeps a line break"
        joined = " ".join(part for part in body if part)
        return [command(joined, irregular)] if joined else []
    commands: list[Command] = []
    pending = ""
    for raw_line in raw:
        part = raw_line.strip()
        if not pending and (not part or part.startswith("#")):
            continue
        raw_clean = raw_line.rstrip("\r\n")
        if raw_clean.endswith("\\") and not raw_clean.endswith("\\\\"):
            pending += part[:-1] + " "
            continue
        commands.append(command(pending + part))
        pending = ""
    if pending:
        commands.append(command(pending, "dangling backslash at end of literal block"))
    return commands


def test_names(args: list[str]) -> list[str]:
    names = []
    for i, arg in enumerate(args):
        if arg == "--test" and i + 1 < len(args):
            names.append(args[i + 1])
        elif arg.startswith("--test="):
            names.append(arg[len("--test=") :])
    return names


def has_internals(args: list[str]) -> bool:
    for i, arg in enumerate(args):
        if arg == "--all-features":
            return True
        value = None
        if arg in ("--features", "-F") and i + 1 < len(args):
            value = args[i + 1]
        elif arg.startswith("--features="):
            value = arg[len("--features=") :]
        if value is not None and "internals" in re.split(r"[ ,]+", value):
            return True
    return False


def is_cargo(cmd: Command, sub: str) -> bool:
    return cmd.tokens[:2] == ["cargo", sub]


def module_args(cmd: Command, module: str) -> list[str] | None:
    """Positional arguments of `<python> -m <module> ...`; None if the command
    does not mention `-m <module>`. A command that mentions it anywhere else
    (behind `echo`, after `&&`, ...) cannot be told to run it: parse error."""
    t = cmd.tokens
    if not any(t[i] == "-m" and t[i + 1] == module for i in range(len(t) - 1)):
        return None
    if len(t) >= 3 and is_python(t[0]) and t[1:3] == ["-m", module]:
        pattern, flags, regex_flags = MODULE_RULES[module]
        for arg in t[3:]:
            if not (pattern.fullmatch(arg) or arg in flags or any(rf.fullmatch(arg) for rf in regex_flags)):
                raise CiParseError(f"{' '.join(t)!r}: `{arg}` is not a test file ({pattern.pattern}) "
                                   f"or a known option of `-m {module}`")
        files = [a for a in t[3:] if pattern.fullmatch(a)]
        if not files:
            raise CiParseError(f"{' '.join(t)!r}: `-m {module}` lists no test files")
        return files
    raise CiParseError(f"cannot tell whether {' '.join(t)!r} runs `{module}`: "
                       f"write it as `python -m {module} ...` at the start of its own line")


def is_collect(cmd: Command) -> bool:
    """`<python> .../list_tests.py rust ...`; parse error if list_tests.py is
    only mentioned."""
    t = cmd.tokens
    if not any(Path(a).name == "list_tests.py" for a in t):
        return False
    if len(t) >= 3 and is_python(t[0]) and Path(t[1]).name == "list_tests.py":
        return t[2] == "rust"
    raise CiParseError(f"cannot tell whether {' '.join(t)!r} runs list_tests.py: "
                       "write it as `python .../list_tests.py ...` at the start of its own line")


def require_collect_args(cmd: Command) -> tuple[str, list[str]]:
    """Validate a `list_tests.py rust` collect command and return `(step, tests)`."""
    t = cmd.tokens
    where = f"test job: {' '.join(t)!r}"
    if len(t) < 4 or not PY_PATH_RE.fullmatch(t[0]) or t[1] != "../tools/list_tests.py" or t[2] != "rust":
        raise CiParseError(f"{where}: collect command must start with `python ../tools/list_tests.py rust`")
    if "--" not in t[3:]:
        raise CiParseError(f"{where}: collect command must separate cargo arguments with `--`")
    sep = t.index("--", 3)
    before, after = t[3:sep], t[sep + 1 :]
    seen: set[str] = set()
    step = None
    i = 0
    while i < len(before):
        arg = before[i]
        if arg == "--out" and i + 1 < len(before) and PLAIN_PATH_RE.fullmatch(before[i + 1]) and arg not in seen:
            seen.add(arg)
            i += 2
        elif arg == "--step" and i + 1 < len(before) and STEP_SLUG_RE.fullmatch(before[i + 1]) and arg not in seen:
            seen.add(arg)
            step = before[i + 1]
            i += 2
        elif arg == "--platform" and before[i + 1 : i + 4] == ["${{", "matrix.os", "}}"] and arg not in seen:
            seen.add(arg)
            i += 4
        else:
            raise CiParseError(f"{where}: `{arg}` is not a known collect option (`--out`, `--platform`, `--step`)")
    if step is None:
        raise CiParseError(f"{where}: a list_tests.py rust step has no --step")
    if after == ["--lib"]:
        return step, []
    cargo_cmd = Command(["cargo", "test", *after], " ".join(["cargo", "test", *after]))
    names = test_names(cargo_cmd.cargo_args)
    if not names:
        raise CiParseError(f"{where}: collect cargo arguments must be `--lib` or list `--test <name>`")
    require_cargo_args("test", cargo_cmd, "test")
    return step, names


def is_python(token: str) -> bool:
    return bool(PY_PATH_RE.fullmatch(token) or VAR_RE.fullmatch(token))


def shell_problem(cmd: Command) -> str:
    """Why a logical line is not one plain command, or "" if it is."""
    if cmd.irregular:
        return cmd.irregular
    if "`" in cmd.text or "$(" in cmd.text:
        return "command substitution"
    lexer = shlex.shlex(cmd.text, posix=True, punctuation_chars=OPERATOR_CHARS)
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        tokens = list(lexer)
    except ValueError as exc:
        return f"cannot split it: {exc}"
    for token in tokens:
        if token and all(c in OPERATOR_CHARS for c in token):
            return f"shell operator `{token}`"
        if token.startswith("#"):
            return "a `#` comment"
    return ""


def step_name(step: list[str]) -> str:
    return step[0].strip()


def require_step_keys(job: str, step: list[str]) -> None:
    """A counted step uses only unique plain keys from STEP_KEYS."""
    key_indent = indent(step[0])
    seen: set[str] = set()
    in_name = False
    for line in step:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        ind = indent(line)
        if ind < key_indent:
            raise CiParseError(f"job `{job}`: unexpected indentation in step {step_name(step)!r} at {stripped!r}")
        if ind > key_indent:
            if in_name:
                raise CiParseError(f"job `{job}`: `name:` must be a single-line value (step {step_name(step)!r})")
            continue
        m = KEY_RE.match(stripped)
        if not m or m.group(1) not in STEP_KEYS:
            raise CiParseError(f"job `{job}`: a step that runs tests has the key line {stripped!r}; "
                               f"only plain keys {sorted(STEP_KEYS)} are read (step {step_name(step)!r})")
        key = m.group(1)
        if key in seen:
            raise CiParseError(f"job `{job}`: duplicate key `{key}` in step {step_name(step)!r}")
        seen.add(key)
        in_name = key == "name"
        if in_name:
            val = stripped[len("name:") :].strip()
            if not val or val[0] in PLAIN_SCALAR_BAD_PREFIX:
                raise CiParseError(f"job `{job}`: `name:` must be a plain single-line value ({stripped!r})")


def require_job(jobs: dict[str, list[str]], name: str) -> list[list[str]]:
    if name not in jobs:
        raise CiParseError(f"job `{name}` not found")
    lines = jobs[name]
    non_empty = [line for line in lines if line.strip() and not line.strip().startswith("#")]
    if not non_empty:
        raise CiParseError(f"job `{name}` is empty")
    base = indent(non_empty[0])
    if base < 4:
        raise CiParseError(f"job `{name}`: invalid key indentation {base}")
    seen: set[str] = set()
    for at, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        ind = indent(line)
        if ind < base:
            raise CiParseError(f"job `{name}`: unexpected indentation at {stripped!r}")
        if ind != base:
            continue
        m = KEY_RE.match(stripped)
        key = m.group(1) if m else None
        if key in seen:
            raise CiParseError(f"job `{name}`: key `{key}` appears more than once")
        if key in JOB_VALUES:
            value = JOB_VALUES[key].fullmatch(stripped)
            if not value:
                raise CiParseError(f"job `{name}`: {stripped!r} is not the form read ({JOB_VALUES[key].pattern})")
            if key == "needs":
                needed = (value.group(1) or value.group(2)).split(", ")
                if any(job not in CHECKED_JOBS for job in needed):
                    raise CiParseError(f"job `{name}`: {stripped!r}; a checked job needs only checked jobs "
                                       f"{list(CHECKED_JOBS)} (a skipped job it needs would skip it)")
            seen.add(key)
        elif key in JOB_BLOCKS and stripped == f"{key}:":
            seen.add(key)
            require_block(name, key, lines, at)
        else:
            raise CiParseError(f"job `{name}` has the key line {stripped!r}; only the plain forms of "
                               f"{sorted(JOB_KEYS)} are read")
    return split_steps(name, lines, base)


def require_block(job: str, key: str, lines: list[str], at: int) -> None:
    """Every line of the block below a JOB_BLOCKS key is a unique form listed for its depth."""
    rules = JOB_BLOCKS[key]
    if not rules:
        return
    base = indent(lines[at])
    seen_at_depth: dict[int, set[str]] = {}
    prev_depth = 0
    for line in lines[at + 1 :]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if indent(line) <= base:
            break
        depth, odd = divmod(indent(line) - base, 2)
        if odd or depth == 0 or depth > prev_depth + 1 or not any(form.fullmatch(stripped) for form in rules.get(depth, ())):
            raise CiParseError(f"job `{job}`: the `{key}:` line {stripped!r} is not one of the forms read")
        for deeper in [d for d in seen_at_depth if d > depth]:
            del seen_at_depth[deeper]
        subkey = stripped.split(":", 1)[0]
        bucket = seen_at_depth.setdefault(depth, set())
        if subkey in bucket:
            raise CiParseError(f"job `{job}`: duplicate key `{subkey}` inside `{key}:`")
        bucket.add(subkey)
        if key == "defaults" and subkey == "working-directory":
            actual = stripped.split(":", 1)[1].strip()
            if JOB_WORKDIR.get(job) != actual:
                raise CiParseError(f"job `{job}`: `working-directory: {actual}` is not allowed for this job")
        prev_depth = depth


def require_cargo_args(job: str, cmd: Command, sub: str) -> None:
    """A counted cargo command takes only `--test <name>`, CARGO_ARGS and,
    after `--`, the HARNESS_ARGS of its tests."""
    where = f"job `{job}`: {' '.join(cmd.tokens)!r}"
    args = cmd.cargo_args[2:]
    allowed = CARGO_ARGS[sub]
    i = 0
    while i < len(args):
        arg = args[i]
        value = args[i + 1] if i + 1 < len(args) else None
        if arg == "--test" and value is not None and TEST_NAME_RE.fullmatch(value):
            i += 2
        elif arg in allowed and allowed[arg] is None:
            i += 1
        elif arg in allowed and value in allowed[arg]:
            i += 2
        else:
            raise CiParseError(f"{where}: `{arg}` is not an argument read for `cargo {sub}` with tests "
                               f"(`--test <name>` and {sorted(allowed)})")
    forms = HARNESS_ARGS.get(tuple(test_names(cmd.cargo_args)), HARNESS_DEFAULT)
    if cmd.harness_args not in forms:
        raise CiParseError(f"{where}: after `--` only {' or '.join(repr(' '.join(f)) for f in forms)} "
                           "is read for these tests")


def require_plain_command(job: str, step: list[str], cmd: Command) -> None:
    problem = shell_problem(cmd)
    if problem:
        raise CiParseError(f"job `{job}`, step {step_name(step)!r}: {cmd.text!r}: "
                           f"a step that runs tests holds only plain commands ({problem})")


def is_counted_cargo_test(cmd: Command) -> bool:
    return is_cargo(cmd, "test") and bool(test_names(cmd.cargo_args)) and "--ignored" not in cmd.harness_args


def parse_test_job(steps: list[list[str]], lists: Lists) -> None:
    runs: dict[str, list[str]] = {}
    for step in steps:
        cmds = step_commands(step)
        has_cargo = any(is_counted_cargo_test(c) for c in cmds)
        has_collect = any(is_collect(c) for c in cmds)
        if has_cargo:
            require_step_keys("test", step)
            for cmd in cmds:
                require_plain_command("test", step, cmd)
                if not is_counted_cargo_test(cmd):
                    raise CiParseError(f"job `test`, step {step_name(step)!r}: {cmd.text!r}: "
                                       "a counted cargo test step may hold only counted `cargo test --test` commands")
                require_cargo_args("test", cmd, "test")
                names = test_names(cmd.cargo_args)
                internals = has_internals(cmd.cargo_args)
                lists.feature_uses.append(("test job: cargo test " + " ".join(cmd.cargo_args[2:]), internals, names))
                if internals:
                    kind = "internals"
                elif names == ["hash_gate"]:
                    kind = "hash-gate"
                elif names == ["annexb_validator"]:
                    kind = "annexb_validator"
                else:
                    kind = "integration"
                if kind in runs:
                    raise CiParseError(f"test job: more than one `{kind}` cargo test step")
                runs[kind] = names
        elif has_collect:
            require_step_keys("test", step)
            for cmd in cmds:
                require_plain_command("test", step, cmd)
                if not is_collect(cmd):
                    raise CiParseError(f"job `test`, step {step_name(step)!r}: {cmd.text!r}: "
                                       "a collect step may hold only `list_tests.py rust` commands")
                name, names = require_collect_args(cmd)
                if name in lists.collects:
                    raise CiParseError(f"test job: collect step `{name}` appears twice")
                lists.collects[name] = names
    for kind in (*COLLECTED_STEPS, "annexb_validator"):
        if kind not in runs:
            raise CiParseError(f"test job: no `{kind}` cargo test step found")
    for name in COLLECTED_STEPS:
        if name not in lists.collects:
            raise CiParseError(f"test job: no list_tests.py collect step `--step {name}` found")
    lists.runs = runs


def parse_coverage(job: str, steps: list[list[str]], lists: Lists) -> None:
    found = []
    for step in steps:
        cmds = step_commands(step)
        if any(is_cargo(c, "llvm-cov") and test_names(c.cargo_args) for c in cmds):
            require_step_keys(job, step)
            for cmd in cmds:
                require_plain_command(job, step, cmd)
                if not (is_cargo(cmd, "llvm-cov") and test_names(cmd.cargo_args)):
                    raise CiParseError(f"job `{job}`, step {step_name(step)!r}: {cmd.text!r}: "
                                       "a counted coverage step may hold only counted `cargo llvm-cov --test` commands")
                require_cargo_args(job, cmd, "llvm-cov")
            found.append(cmds)
    if len(found) != 1:
        raise CiParseError(f"job `{job}`: expected one step with `cargo llvm-cov ... --test`, found {len(found)}")
    merged = []
    for cmd in found[0]:
        names = test_names(cmd.cargo_args)
        merged += names
        lists.feature_uses.append((f"{job}: cargo llvm-cov", has_internals(cmd.cargo_args), names))
    lists.coverage[job] = merged


def parse_tools_job(steps: list[list[str]], lists: Lists) -> None:
    for step in steps:
        cmds = step_commands(step)
        if any(module_args(c, "unittest") is not None for c in cmds):
            require_step_keys("tools", step)
            for cmd in cmds:
                require_plain_command("tools", step, cmd)
                args = module_args(cmd, "unittest")
                if args is None or not PY_PATH_RE.fullmatch(cmd.tokens[0]):
                    raise CiParseError(f"job `tools`, step {step_name(step)!r}: {cmd.text!r}: "
                                       "a counted unittest step may hold only `python -m unittest` commands")
                lists.unittest += args
    if not lists.unittest:
        raise CiParseError("job `tools`: no `python -m unittest` command found")


def parse_py_job(steps: list[list[str]], lists: Lists) -> None:
    pytest = []
    for step in steps:
        cmds = step_commands(step)
        if any(module_args(c, "pytest") is not None for c in cmds):
            require_step_keys("py", step)
            interpreters: set[str] = set()
            seen_pytest = False
            for cmd in cmds:
                where = f"job `py`, step {step_name(step)!r}: {cmd.text!r}"
                m = IF_ASSIGN_RE.fullmatch(cmd.text.strip())
                if m and not cmd.irregular:
                    cond, var1, path1, var2, path2 = m.groups()
                    if seen_pytest or interpreters:
                        raise CiParseError(f"{where}: interpreter choice may appear only once, before pytest")
                    if var1 != var2 or cond != path1 or not (PY_PATH_RE.fullmatch(path1) and PY_PATH_RE.fullmatch(path2)):
                        raise CiParseError(f"{where}: may only test and set one variable to a Python interpreter")
                    interpreters.add(var1)
                    continue
                require_plain_command("py", step, cmd)
                args = module_args(cmd, "pytest")
                if args is None:
                    raise CiParseError(f"{where}: a counted pytest step may hold only the interpreter choice "
                                       "and the `-m pytest` command")
                first = cmd.tokens[0]
                var = VAR_RE.fullmatch(first)
                if not (PY_PATH_RE.fullmatch(first) or (var and var.group(1) in interpreters)):
                    raise CiParseError(f"{where}: interpreter `{first}` is not a Python path or variable set earlier in the step")
                seen_pytest = True
                pytest.append(args)
    if len(pytest) != 1:
        raise CiParseError(f"job `py`: expected one `-m pytest` command, found {len(pytest)}")
    lists.pytest = [Path(a).name for a in pytest[0] if a.endswith(".py")]


def parse_ci(text: str) -> Lists:
    check_top_level(text)
    jobs = split_jobs(text)
    lists = Lists()
    parse_test_job(require_job(jobs, "test"), lists)
    for job in ("coverage-aarch64", "arch"):
        parse_coverage(job, require_job(jobs, job), lists)
    parse_tools_job(require_job(jobs, "tools"), lists)
    parse_py_job(require_job(jobs, "py"), lists)
    return lists


def required_internals(root: Path) -> set[str]:
    with open(root / "soneflow" / "Cargo.toml", "rb") as f:
        manifest = tomllib.load(f)
    return {t["name"] for t in manifest.get("test", []) if "internals" in t.get("required-features", [])}


def duplicates(where: str, items: list[str]) -> list[str]:
    seen, out = set(), []
    for item in items:
        if item in seen and item not in out:
            out.append(item)
        seen.add(item)
    return [f"duplicate: {where} lists `{item}` more than once" for item in out]


def check(root: Path, lists: Lists) -> list[str]:
    errors: list[str] = []
    for kind, names in lists.runs.items():
        errors += duplicates(f"test job `{kind}` run", names)
    for kind, names in lists.collects.items():
        errors += duplicates(f"test job `{kind}` collect step", names)
    for job, names in lists.coverage.items():
        errors += duplicates(f"`{job}` coverage", names)
    errors += duplicates("tools job unittest", lists.unittest)
    errors += duplicates("py job pytest", lists.pytest)

    ci = {n for names in lists.runs.values() for n in names}
    ci |= {n for names in lists.coverage.values() for n in names}
    test_dir = root / "soneflow" / "tests"
    files = sorted(p.stem for p in test_dir.glob("*.rs"))
    for name in files:
        if name not in ci and name not in LOCAL_ONLY_RUST:
            errors.append(f"R1: soneflow/tests/{name}.rs is in no CI list and not in LOCAL_ONLY_RUST "
                          "(tools/ci_test_lists.py); list it in ci.yml or add it there with a reason")
        elif name in ci and name in LOCAL_ONLY_RUST:
            errors.append(f"R1: soneflow/tests/{name}.rs is both in a CI list and in LOCAL_ONLY_RUST")

    required = required_internals(root)
    for where, internals, names in lists.feature_uses:
        for name in names:
            if name in required and not internals:
                errors.append(f"R2: `{name}` has required-features internals but is listed without "
                              f"--features internals ({where})")
            if name not in required and internals and where.startswith("test job"):
                errors.append(f"R2: `{name}` has no required-features internals but is in the internals list ({where})")

    for kind in COLLECTED_STEPS:
        run, collect = set(lists.runs[kind]), set(lists.collects[kind])
        if run != collect:
            errors.append(f"R3: test job `{kind}`: run and collect lists differ; only in run: "
                          f"{sorted(run - collect)}, only in collect: {sorted(collect - run)}")

    expected = {n for kind in (*COLLECTED_STEPS, "annexb_validator") for n in lists.runs[kind]}
    for job, names in lists.coverage.items():
        got = set(names)
        if got != expected:
            errors.append(f"R4: `{job}` coverage list differs from the test job; missing: "
                          f"{sorted(expected - got)}, extra: {sorted(got - expected)}")

    for name in LOCAL_ONLY_RUST:
        if not (test_dir / f"{name}.rs").is_file():
            errors.append(f"R5: LOCAL_ONLY_RUST entry `{name}` has no soneflow/tests/{name}.rs")
        if name in ci:
            errors.append(f"R5: LOCAL_ONLY_RUST entry `{name}` is in a CI list")

    listed = {Path(a).as_posix() for a in lists.unittest}
    for path in sorted((root / "tools").glob("test_*.py")):
        rel = f"tools/{path.name}"
        if rel not in listed:
            errors.append(f"R6: {rel} is in no `python -m unittest` command of the tools job")

    py_tests = root / "soneflow-py" / "tests"
    for path in sorted(py_tests.glob("test_*.py")):
        if path.name not in lists.pytest and path.name not in LOCAL_ONLY_PY:
            errors.append(f"R7: soneflow-py/tests/{path.name} is in neither the py job's pytest command "
                          "nor LOCAL_ONLY_PY (tools/ci_test_lists.py)")
    for name in LOCAL_ONLY_PY:
        if not (py_tests / name).is_file():
            errors.append(f"R7: LOCAL_ONLY_PY entry `{name}` has no soneflow-py/tests/{name}")
        if name in lists.pytest:
            errors.append(f"R7: LOCAL_ONLY_PY entry `{name}` is in the pytest command")
    return errors


def summary(lists: Lists) -> list[str]:
    rows = [f"test/{kind}: {len(names)}" for kind, names in lists.runs.items()]
    rows += [f"{job} coverage: {len(names)}" for job, names in lists.coverage.items()]
    rows += [f"local-only rust: {len(LOCAL_ONLY_RUST)}",
             f"tools unittest: {len(lists.unittest)}",
             f"py pytest: {len(lists.pytest)}, local-only: {len(LOCAL_ONLY_PY)}"]
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail on any violation")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root (default: parent of tools/)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        lists = parse_ci((root / CI_YML).read_text(encoding="utf-8"))
    except (OSError, CiParseError) as exc:
        print(f"ci_test_lists: cannot read {CI_YML.as_posix()} as expected: {exc}")
        return 2
    if not args.check:
        for kind, names in lists.runs.items():
            print(f"test/{kind}: {' '.join(names)}")
        for job, names in lists.coverage.items():
            print(f"{job} coverage: {' '.join(names)}")
        print(f"tools unittest: {' '.join(lists.unittest)}")
        print(f"py pytest: {' '.join(lists.pytest)}")
        return 0
    errors = check(root, lists)
    for error in errors:
        print(error)
    if errors:
        print(f"ci_test_lists: {len(errors)} problem(s)")
        return 1
    print("ci_test_lists: ok")
    for row in summary(lists):
        print("  " + row)
    return 0


if __name__ == "__main__":
    sys.exit(main())
