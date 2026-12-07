"""BDD tests for tools/ci_test_lists.py (the hand-written CI test-list gate).

Each case builds a small fake repository in a temporary directory: a reduced
.github/workflows/ci.yml with the same job and step shapes as the real one,
soneflow/Cargo.toml, and empty test files. Nothing here reads data/.
"""

import contextlib
import importlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))

CI_YML = """\
name: CI

on:
  push:
    branches: [main]

jobs:
  test:
    strategy:
      matrix:
        os: [ubuntu-latest]
    runs-on: ${{ matrix.os }}
    defaults:
      run:
        working-directory: soneflow
    steps:
      - uses: actions/checkout@v6
      - run: cargo test --lib
      - name: collect lib tests
        run: >
          python ../tools/list_tests.py rust --out ../test-lists/lib.jsonl
          --platform ${{ matrix.os }} --step lib -- --lib
      - run: cargo test --test hash_gate -- --nocapture
      - name: collect hash-gate tests
        run: >
          python ../tools/list_tests.py rust --out ../test-lists/hash-gate.jsonl
          --platform ${{ matrix.os }} --step hash-gate -- --test hash_gate -- --nocapture
      - run: >
          cargo test
          --test alpha
          --test gamma
      - name: collect integration tests
        run: >
          python ../tools/list_tests.py rust --out ../test-lists/integration.jsonl
          --platform ${{ matrix.os }} --step integration -- --test alpha --test gamma
      # Tests of internal stages (required-features = ["internals"]):
      - run: >
          cargo test --features internals
          --test beta
      - name: collect internals tests
        run: >
          python ../tools/list_tests.py rust --out ../test-lists/internals.jsonl
          --platform ${{ matrix.os }} --step internals -- --features internals --test beta
      - run: cargo test --test annexb_validator -- --skip csv_
      - run: cargo test --example cli
      - name: print the hashes
        if: matrix.os == 'ubuntu-latest'
        run: cargo test --test gamma -- --ignored --nocapture

  coverage-aarch64:
    runs-on: ubuntu-24.04-arm
    steps:
      - uses: actions/checkout@v6
      - name: clean coverage workspace
        run: cargo llvm-cov clean --workspace
      - name: coverage of the data-free tests
        run: |
          cargo llvm-cov --no-report --release -p soneflow --features internals --lib \\
            --test alpha --test beta \\
            --test gamma
          # hash_gate on its own with --nocapture.
          cargo llvm-cov --no-report --release -p soneflow --features internals \\
            --test hash_gate -- --nocapture
          cargo llvm-cov --no-report --release -p soneflow --features internals \\
            --test annexb_validator -- --skip csv_
      - name: FFI coverage and lcov report
        run: |
          cargo llvm-cov --no-report --release -p soneflow-ffi
          cargo llvm-cov report --release --lcov --output-path lcov.info

  arch:
    needs: coverage-aarch64
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - run: python tools/fnmetrics.py --check
      - name: clean coverage workspace
        run: cargo llvm-cov clean --workspace
      - name: coverage of the data-free tests
        run: |
          cargo llvm-cov --no-report --release -p soneflow --features internals --lib \\
            --test alpha --test beta --test gamma
          cargo llvm-cov --no-report --release -p soneflow --features internals \\
            --test hash_gate -- --nocapture
          cargo llvm-cov --no-report --release -p soneflow --features internals \\
            --test annexb_validator -- --skip csv_
      - name: FFI coverage and lcov report
        run: |
          cargo llvm-cov --no-report --release -p soneflow-ffi
          cargo llvm-cov report --release --lcov --output-path lcov.info

  tools:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - run: python -m unittest -v tools/test_one.py tools/test_ci_test_lists.py
      - run: python tools/doc_pairs.py --check
      - run: python -m unittest -v tools/test_two.py

  py:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: soneflow-py
        shell: bash
    steps:
      - uses: actions/checkout@v6
      - name: install wheel into clean venv
        run: |
          python -m venv sv
          if [ -x sv/bin/python ]; then VP=sv/bin/python; else VP=sv/Scripts/python.exe; fi
          "$VP" -m pip install --quiet dist/*.whl pytest
      - name: run smoke suite
        run: |
          if [ -x sv/bin/python ]; then VP=sv/bin/python; else VP=sv/Scripts/python.exe; fi
          "$VP" -m pytest tests/test_smoke.py tests/test_stream.py -v -rP --junitxml=../test-lists/pytest.xml

  contracts:
    runs-on: ubuntu-latest
    needs: [test, py]
    steps:
      - uses: actions/checkout@v6
      - run: python tools/contract_tests.py --lists test-lists
"""

LOCAL_RUST = ["annexb", "golden_core", "golden_dsp", "golden_zwst", "golden_zwtv", "stream_golden"]
REQUIRED = ["beta", "golden_core", "golden_dsp", "golden_zwst", "golden_zwtv", "stream_golden"]


def cargo_toml(required):
    blocks = "".join(f'\n[[test]]\nname = "{name}"\nrequired-features = ["internals"]\n' for name in required)
    return '[package]\nname = "soneflow"\nversion = "0.0.0"\n\n[features]\ninternals = []\n' + blocks


class CiTestListGate(unittest.TestCase):
    def setUp(self):
        # Imported here, not at module level, so that every case fails on its
        # own while the tool does not exist yet.
        self.tool = importlib.import_module("ci_test_lists")
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ci = CI_YML
        self.required = list(REQUIRED)
        for name in ["alpha", "beta", "gamma", "hash_gate", "annexb_validator", *LOCAL_RUST]:
            self.touch(f"soneflow/tests/{name}.rs")
        # Helpers in subdirectories are not test targets.
        self.touch("soneflow/tests/common/mod.rs")
        self.touch("soneflow/tests/fixtures/owned/case.rs")
        for name in ["test_one.py", "test_two.py", "test_ci_test_lists.py"]:
            self.touch(f"tools/{name}")
        self.touch("tools/list_tests.py")
        for name in ["conftest.py", "test_smoke.py", "test_stream.py", "test_parity_mosqito.py"]:
            self.touch(f"soneflow-py/tests/{name}")

    def touch(self, rel):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    def mutate(self, old, new, count=1):
        self.assertEqual(self.ci.count(old), count, f"fixture text not found as expected: {old!r}")
        self.ci = self.ci.replace(old, new)

    def run_check(self):
        (self.root / ".github/workflows").mkdir(parents=True, exist_ok=True)
        (self.root / ".github/workflows/ci.yml").write_text(self.ci, encoding="utf-8")
        (self.root / "soneflow/Cargo.toml").write_text(cargo_toml(self.required), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = self.tool.main(["--check", "--root", str(self.root)])
        return code, out.getvalue()

    def assert_fails(self, *needles):
        code, text = self.run_check()
        self.assertNotEqual(code, 0, text)
        for needle in needles:
            self.assertIn(needle, text)
        return text

    def test_fixture_passes(self):
        """Given the consistent fixture, when checked, then it passes with a per-list summary."""
        code, text = self.run_check()
        self.assertEqual(code, 0, text)
        self.assertIn("integration", text)
        self.assertIn("internals", text)

    def test_r1_unlisted_rust_test_fails(self):
        """Given a new soneflow/tests/*.rs in no CI list and not local-only, then R1 fails."""
        self.touch("soneflow/tests/zz_new.rs")
        self.assert_fails("R1", "zz_new")

    def test_r2_required_features_test_outside_internals_fails(self):
        """Given an internals-only test in the integration list, then R2 fails."""
        self.mutate("--test alpha\n          --test gamma", "--test alpha\n          --test gamma\n          --test beta")
        self.mutate("--step integration -- --test alpha --test gamma", "--step integration -- --test alpha --test gamma --test beta")
        self.mutate("cargo test --features internals\n          --test beta", "cargo test --features internals\n          --test gamma")
        self.mutate("--features internals --test beta", "--features internals --test gamma")
        text = self.assert_fails("R2", "beta")
        self.assertIn("gamma", text)

    def test_r2_plain_test_in_internals_fails(self):
        """Given a test without required-features in the internals list, then R2 fails."""
        self.mutate("cargo test --features internals\n          --test beta", "cargo test --features internals\n          --test beta\n          --test alpha")
        self.mutate("--features internals --test beta", "--features internals --test beta --test alpha")
        self.assert_fails("R2", "alpha")

    def test_r3_run_and_collect_lists_differ(self):
        """Given an integration run list that the collect step does not mirror, then R3 fails."""
        self.mutate("--step integration -- --test alpha --test gamma", "--step integration -- --test alpha")
        self.assert_fails("R3", "integration", "gamma")

    def test_r4_coverage_lists_differ(self):
        """Given the arch coverage list missing a test, then R4 fails."""
        self.mutate("--test alpha --test beta --test gamma", "--test alpha --test beta")
        self.assert_fails("R4", "arch", "gamma")

    def test_r5_local_only_entry_missing(self):
        """Given a local-only test whose file is gone, then R5 fails."""
        (self.root / "soneflow/tests/golden_dsp.rs").unlink()
        self.assert_fails("R5", "golden_dsp")

    def test_r5_local_only_entry_in_ci(self):
        """Given a local-only test that a CI list also runs, then R5 fails."""
        self.mutate("--test alpha\n          --test gamma", "--test alpha\n          --test gamma\n          --test annexb")
        self.mutate("--step integration -- --test alpha --test gamma", "--step integration -- --test alpha --test gamma --test annexb")
        self.assert_fails("R5", "annexb")

    def test_r6_unlisted_tool_test_fails(self):
        """Given a new tools/test_*.py in no unittest command, then R6 fails."""
        self.touch("tools/test_three.py")
        self.assert_fails("R6", "test_three.py")

    def test_r7_unlisted_python_test_fails(self):
        """Given a new soneflow-py/tests/test_*.py not in pytest nor local-only, then R7 fails."""
        self.touch("soneflow-py/tests/test_new.py")
        self.assert_fails("R7", "test_new.py")

    def test_missing_job_fails(self):
        """Given a ci.yml without the coverage-aarch64 job, then the check fails and names it."""
        self.mutate("  coverage-aarch64:\n", "  coverage-x86:\n")
        self.assert_fails("coverage-aarch64")

    def test_missing_collect_step_fails(self):
        """Given a ci.yml without the hash-gate collect step, then the check fails and names it."""
        self.mutate("--step hash-gate", "--step hash-gate-renamed")
        self.assert_fails("hash-gate")

    def test_duplicate_entry_in_one_list_fails(self):
        """Given one list naming the same test twice, then the check fails and names it."""
        self.mutate("--test alpha\n          --test gamma", "--test alpha\n          --test alpha\n          --test gamma")
        self.assert_fails("duplicate", "alpha")

    def test_duplicate_tool_test_fails(self):
        """Given the unittest commands naming one file twice, then the check fails and names it."""
        self.mutate("tools/test_two.py", "tools/test_two.py tools/test_one.py")
        self.assert_fails("duplicate", "test_one.py")

    # A command counts as run only if it runs: it starts with the interpreter
    # (`python -m unittest`, `"$VP" -m pytest`, `cargo test`), and neither its
    # step nor its job is conditional or allowed to fail. Anything that only
    # mentions such a command is a parse error (exit 2), never a pass.

    def assert_parse_error(self, *needles):
        code, text = self.run_check()
        self.assertEqual(code, 2, text)
        for needle in needles:
            self.assertIn(needle, text)
        return text

    def test_echoed_unittest_command_is_rejected(self):
        """Given a new tools test named only in an `echo ... -m unittest` line, then the check rejects it."""
        self.touch("tools/test_three.py")
        self.mutate("      - run: python tools/doc_pairs.py --check\n",
                    "      - run: python tools/doc_pairs.py --check\n"
                    "      - run: echo python -m unittest tools/test_three.py\n")
        self.assert_parse_error("unittest", "echo")

    def test_echoed_pytest_command_is_rejected(self):
        """Given the pytest command behind `echo`, then the check rejects it."""
        self.mutate('          "$VP" -m pytest', '          echo "$VP" -m pytest')
        self.assert_parse_error("pytest", "echo")

    def test_echoed_collect_command_is_rejected(self):
        """Given a list_tests.py collect command behind `echo`, then the check rejects it."""
        self.mutate("          python ../tools/list_tests.py rust --out ../test-lists/integration.jsonl",
                    "          echo python ../tools/list_tests.py rust --out ../test-lists/integration.jsonl")
        self.assert_parse_error("list_tests.py", "echo")

    def test_conditional_unittest_step_is_rejected(self):
        """Given a unittest step with an `if:` condition, then the check rejects it."""
        self.mutate("      - run: python -m unittest -v tools/test_two.py\n",
                    "      - if: false\n        run: python -m unittest -v tools/test_two.py\n")
        self.assert_parse_error("if:", "tools")

    def test_pytest_step_allowed_to_fail_is_rejected(self):
        """Given the pytest step with `continue-on-error`, then the check rejects it."""
        self.mutate("      - name: run smoke suite\n",
                    "      - name: run smoke suite\n"
                    "        continue-on-error: true\n")
        self.assert_parse_error("continue-on-error:", "py")

    def test_conditional_cargo_test_step_is_rejected(self):
        """Given the integration cargo test step with an `if:` condition, then the check rejects it."""
        self.mutate("      - run: >\n          cargo test\n          --test alpha",
                    "      - if: false\n        run: >\n          cargo test\n          --test alpha")
        self.assert_parse_error("if:", "test")

    def test_conditional_job_is_rejected(self):
        """Given the tools job with a job-level `if:`, then the check rejects it."""
        self.mutate("  tools:\n    runs-on: ubuntu-latest\n",
                    "  tools:\n    if: false\n    runs-on: ubuntu-latest\n")
        self.assert_parse_error("if:", "tools")

    def test_real_ci_yml_passes(self):
        """Given the repository's own ci.yml, when checked, then it passes."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = self.tool.main(["--check", "--root", str(REPO)])
        self.assertEqual(code, 0, out.getvalue())


# Forms that could count a test as run although CI would not run it (second
# acceptance round: B2 shell boundaries, B3 YAML keys; plus the same class
# found before the third round). The gate accepts only the plain forms ci.yml
# uses, so each of these must be rejected: exit 2, or exit 1 where the form
# simply hides the command from the parser and the rule then reports the
# unlisted file. Each row: (name, [(old, new), ...], files to add, exit codes).
UNITTEST_TWO = "      - run: python -m unittest -v tools/test_two.py\n"
PYTEST_TAIL = "--junitxml=../test-lists/pytest.xml\n"
PYTEST_STEP = "      - name: run smoke suite\n"
PYTEST_LINE = '          "$VP" -m pytest'
PY_IF_LINE = "          if [ -x sv/bin/python ]; then VP=sv/bin/python; else VP=sv/Scripts/python.exe; fi\n"
TOOLS_HEAD = "  tools:\n    runs-on: ubuntu-latest\n"
TEST_MATRIX = "    strategy:\n      matrix:\n        os: [ubuntu-latest]\n"
HASH_RUN = "      - run: cargo test --test hash_gate -- --nocapture\n"
ANNEX_RUN = "      - run: cargo test --test annexb_validator -- --skip csv_\n"
COLLECT_INT = ("      - name: collect integration tests\n"
               "        run: >\n"
               "          python ../tools/list_tests.py rust --out ../test-lists/integration.jsonl\n")
COV_HASH = ("# hash_gate on its own with --nocapture.\n          cargo llvm-cov --no-report --release -p soneflow "
            "--features internals \\\n            --test hash_gate -- --nocapture\n")
COV_GAMMA = "            --test gamma\n          # hash_gate"
COV_FIRST = ("          cargo llvm-cov --no-report --release -p soneflow --features internals --lib \\\n"
             "            --test alpha --test beta \\\n")
ARCH_NEEDS = "    needs: coverage-aarch64\n"
COV_ARM_HEAD = "  coverage-aarch64:\n    runs-on: ubuntu-24.04-arm\n"
CONTRACTS_TAIL = "      - run: python tools/contract_tests.py --lists test-lists\n"
NEW_TOOL = ["tools/test_three.py"]
NEW_PY = ["soneflow-py/tests/test_new.py"]

BYPASS_CASES = [
    # B2: shell control operators after a valid prefix.
    ("semicolon_after_unittest", [(UNITTEST_TWO, UNITTEST_TWO[:-1] + " ; echo tools/test_three.py\n")], NEW_TOOL, {2}),
    ("and_after_pytest", [(PYTEST_TAIL, PYTEST_TAIL[:-1] + " && echo tests/test_new.py\n")], NEW_PY, {2}),
    ("or_after_cargo_test", [("          --test gamma\n      - name: collect integration",
                              "          --test gamma || true\n      - name: collect integration")], [], {2}),
    ("pipe_after_unittest", [(UNITTEST_TWO, UNITTEST_TWO[:-1] + " | tee log\n")], [], {2}),
    ("command_substitution", [(UNITTEST_TWO, UNITTEST_TWO[:-1] + " $(echo tools/test_three.py)\n")], NEW_TOOL, {2}),
    ("backtick_substitution", [(UNITTEST_TWO, UNITTEST_TWO[:-1] + " `echo tools/test_three.py`\n")], NEW_TOOL, {2}),
    # Rules added for the third round: comments, folded blocks, arguments.
    ("trailing_comment", [(UNITTEST_TWO, UNITTEST_TWO[:-1] + " # tools/test_three.py\n")], NEW_TOOL, {2}),
    ("folded_block_blank_line", [(UNITTEST_TWO, "      - run: >\n          python -m unittest -v tools/test_two.py\n\n"
                                  "          echo tools/test_three.py\n")], NEW_TOOL, {2}),
    ("folded_block_more_indented", [(UNITTEST_TWO, "      - run: >\n          python -m unittest -v tools/test_two.py\n"
                                     "            tools/test_three.py\n")], NEW_TOOL, {2}),
    ("plain_scalar_continuation", [(UNITTEST_TWO, UNITTEST_TWO + "          tools/test_three.py\n")], NEW_TOOL, {2}),
    ("unknown_unittest_argument", [(UNITTEST_TWO, UNITTEST_TWO[:-1] + " $FILES\n")], [], {2}),
    ("unknown_pytest_option", [("-v -rP", "-v -k smoke -rP")], [], {2}),
    # B3: key forms of a step or job that the gate must not misread.
    ("quoted_if_on_step", [(UNITTEST_TWO, UNITTEST_TWO + "      - 'if': false\n"
                            "        run: python -m unittest tools/test_three.py\n")], NEW_TOOL, {2}),
    ("double_quoted_continue_on_error_on_job", [(TOOLS_HEAD, '  tools:\n    "continue-on-error": true\n'
                                                 "    runs-on: ubuntu-latest\n")], [], {2}),
    ("space_before_colon_if_on_job", [(TOOLS_HEAD, "  tools:\n    if : false\n    runs-on: ubuntu-latest\n")], [], {2}),
    ("escaped_if_on_job", [(TOOLS_HEAD, '  tools:\n    "\\u0069f": false\n    runs-on: ubuntu-latest\n')], [], {2}),
    ("flow_mapping_step", [(UNITTEST_TWO, UNITTEST_TWO + "      - {if: false, run: python -m unittest tools/test_three.py}\n")],
     NEW_TOOL, {1, 2}),
    ("merge_key_on_job", [(TOOLS_HEAD, "  tools:\n    <<: *defaults\n    runs-on: ubuntu-latest\n")], [], {2}),
    ("unknown_key_on_step", [(UNITTEST_TWO, "      - timeout-minutes: 5\n        run: python -m unittest -v tools/test_two.py\n")],
     [], {2}),
    # The same class: a shell or environment that changes what the run does.
    ("shell_override_on_step", [(PYTEST_STEP, PYTEST_STEP + "        shell: echo {0}\n")], [], {2}),
    ("default_shell_not_bash", [("        shell: bash\n", "        shell: echo {0}\n")], [], {2}),
    ("top_level_env", [("\njobs:\n", "\nenv:\n  PATH: /tmp\n\njobs:\n")], [], {2}),
    # The same class: other lines of the step keep the test command from running.
    ("exit_before_pytest", [(PYTEST_LINE, "          exit 0\n" + PYTEST_LINE)], [], {2}),
    ("heredoc_around_pytest", [(PYTEST_LINE, "          cat <<EOF\n" + PYTEST_LINE),
                               (PYTEST_TAIL, PYTEST_TAIL + "          EOF\n")], [], {2}),
    ("if_around_pytest", [(PYTEST_LINE, "          if false; then\n" + PYTEST_LINE),
                          (PYTEST_TAIL, PYTEST_TAIL + "          fi\n")], [], {2}),
    ("interpreter_variable_reassigned", [(PYTEST_LINE, "          VP=echo\n" + PYTEST_LINE)], [], {2}),
    # Fourth round: a job key's value written on its own line, and cargo
    # arguments that keep a counted test from running.
    ("defaults_flow_shell", [(TOOLS_HEAD, TOOLS_HEAD + '    defaults: {run: {shell: "echo {0}"}}\n')], [], {2}),
    ("defaults_run_flow_shell", [(TOOLS_HEAD, TOOLS_HEAD + '    defaults:\n      run: {shell: "echo {0}"}\n')],
     [], {2}),
    ("job_env_flow", [(TOOLS_HEAD, TOOLS_HEAD + '    env: {PYTHONOPTIMIZE: "1"}\n')], [], {2}),
    # WP4b: REQUIRE_NEON joins the job env names; any other name is still rejected.
    ("job_env_unlisted_name", [(COV_ARM_HEAD, COV_ARM_HEAD + '    env:\n      REQUIRE_NEON: "1"\n'
                                '      REQUIRE_SVE: "1"\n')], [], {2}),
    ("strategy_flow", [(TEST_MATRIX, "    strategy: {matrix: {os: [ubuntu-latest]}}\n")], [], {2}),
    ("matrix_exclude", [(TEST_MATRIX, TEST_MATRIX + "        exclude:\n          - os: ubuntu-latest\n")], [], {2}),
    ("needs_unchecked_job", [(TOOLS_HEAD, TOOLS_HEAD + "    needs: semver\n")], [], {2}),
    ("cargo_no_run", [(HASH_RUN, HASH_RUN.replace("--test", "--no-run --test"))], [], {2}),
    ("harness_name_filter", [(HASH_RUN, HASH_RUN[:-1] + " no_such_test\n")], [], {2}),
    ("harness_skip_everything", [(HASH_RUN, HASH_RUN.replace("--nocapture", "--skip _"))], [], {2}),
    ("harness_exact", [(HASH_RUN, HASH_RUN[:-1] + " --exact zz\n")], [], {2}),
    ("annexb_extra_skip", [(ANNEX_RUN, ANNEX_RUN[:-1] + " --skip _\n")], [], {2}),
    ("llvm_cov_no_run", [(COV_HASH, COV_HASH.replace("--test hash_gate", "--no-run --test hash_gate"))], [], {2}),
    ("llvm_cov_harness_filter", [(COV_GAMMA, COV_GAMMA.replace("--test gamma", "--test gamma -- zz"))], [], {2}),
    # Fifth round (R4-U1): non-counted commands mixed into a counted step must
    # all be rejected — counted steps hold only their own counted commands.
    ("r4u1_python_c_before_unittest",
     [(UNITTEST_TWO,
       "      - run: |\n"
       "          python -c \"open('tools/test_two.py', 'w').close()\"\n"
       "          python -m unittest -v tools/test_two.py\n")], [], {2}),
    ("r4u1_cargo_runner_before_unittest",
     [(UNITTEST_TWO,
       "      - run: |\n"
       "          cargo test --lib -p soneflow --config 'target.x86_64-unknown-linux-gnu.runner=[\"python\",\"-c\",\"pass\"]'\n"
       "          python -m unittest -v tools/test_two.py\n")], [], {2}),
    ("r4u1_python_c_before_cargo_test",
     [(HASH_RUN,
       "      - run: |\n"
       "          python -c \"open('tests/hash_gate.rs', 'w').close()\"\n"
       "          cargo test --test hash_gate -- --nocapture\n")], [], {2}),
    ("r4u1_cargo_lib_in_cargo_test_step",
     [(HASH_RUN,
       "      - run: |\n"
       "          cargo test --lib\n"
       "          cargo test --test hash_gate -- --nocapture\n")], [], {2}),
    ("r4u1_python_c_before_collect",
     [(COLLECT_INT,
       "      - name: collect integration tests\n"
       "        run: |\n"
       "          python -c \"pass\"\n"
       "          python ../tools/list_tests.py rust --out ../test-lists/integration.jsonl "
       "--platform ${{ matrix.os }} --step integration -- --test alpha --test gamma\n"),
      ("          --platform ${{ matrix.os }} --step integration -- --test alpha --test gamma\n", "")], [], {2}),
    ("r4u1_llvm_cov_clean_in_coverage_step",
     [(COV_FIRST, "          cargo llvm-cov clean --workspace\n" + COV_FIRST)], [], {2}),
    ("r4u1_llvm_cov_ffi_in_coverage_step",
     [(COV_FIRST, "          cargo llvm-cov --no-report --release -p soneflow-ffi\n" + COV_FIRST)], [], {2}),
    ("r4u1_pip_install_in_pytest_step",
     [(PYTEST_LINE, '          "$VP" -m pip install --quiet dist/*.whl pytest\n' + PYTEST_LINE)], [], {2}),
    ("r4u1_venv_in_pytest_step",
     [(PYTEST_LINE, "          python -m venv sv\n" + PYTEST_LINE)], [], {2}),
    ("r4u1_python_c_in_pytest_step",
     [(PYTEST_LINE, '          "$VP" -c "open(\'tests/test_smoke.py\', \'w\').close()"\n' + PYTEST_LINE)], [], {2}),
    ("if_assign_cmd_sub_in_cond",
     [(PYTEST_STEP + "        run: |\n" + PY_IF_LINE,
       PYTEST_STEP + "        run: |\n"
       "          if [ -x $(python) ]; then VP=sv/bin/python; else VP=sv/Scripts/python.exe; fi\n")], [], {2}),
    ("if_assign_in_tools_step",
     [(UNITTEST_TWO,
       "      - run: |\n"
       "          if [ -x sv/bin/python ]; then VP=sv/bin/python; else VP=sv/Scripts/python.exe; fi\n"
       "          python -m unittest -v tools/test_two.py\n")], [], {2}),
    ("if_assign_after_pytest",
     [(PYTEST_TAIL, PYTEST_TAIL + PY_IF_LINE)], [], {2}),
    # Structural YAML-override and argument-hardening cases (same threat scope).
    ("duplicate_top_level_jobs",
     [(CONTRACTS_TAIL, CONTRACTS_TAIL + "\njobs:\n  noop:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ok\n")],
     [], {2}),
    ("quoted_duplicate_job_after_unchecked",
     [(CONTRACTS_TAIL, CONTRACTS_TAIL + '  "tools":\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ok\n')],
     [], {2}),
    ("duplicate_steps_in_job",
     [(UNITTEST_TWO, UNITTEST_TWO + "    steps:\n      - run: echo ok\n")], [], {2}),
    ("duplicate_run_in_step",
     [(UNITTEST_TWO, UNITTEST_TWO + "        run: echo ok\n")], [], {2}),
    ("duplicate_defaults_in_job",
     [("        shell: bash\n",
       "        shell: bash\n    defaults:\n      run:\n        shell: bash\n")], [], {2}),
    ("duplicate_shell_in_defaults",
     [("        shell: bash\n", "        shell: bash\n        shell: bash\n")], [], {2}),
    ("working_directory_on_counted_step",
     [(UNITTEST_TWO, "      - working-directory: /tmp\n        run: python -m unittest -v tools/test_two.py\n")],
     [], {2}),
    ("working_directory_on_tools_job",
     [(TOOLS_HEAD, TOOLS_HEAD + "    defaults:\n      run:\n        working-directory: soneflow\n")], [], {2}),
    ("collect_extra_flag",
     [("--step integration --", "--step integration --bogus --")], [], {2}),
    ("pytest_junitxml_shell_var",
     [("--junitxml=../test-lists/pytest.xml", "--junitxml=$OUT")], [], {2}),
    ("tab_indentation_in_ci",
     [(TOOLS_HEAD, "  tools:\n\truns-on: ubuntu-latest\n")], [], {2}),
    ("bare_dash_step_item",
     [(UNITTEST_TWO, "      -\n        if: false\n        run: python -m unittest -v tools/test_two.py\n")], [], {2}),
]

# Plain forms the gate must keep accepting.
ACCEPTED_CASES = [
    ("job_env_require_neon", [(COV_ARM_HEAD, COV_ARM_HEAD + '    env:\n      HASH_GATE_DUMP_ONLY: "0"\n'
                               '      REQUIRE_NEON: "1"\n')]),
    ("needs_flow_list_of_checked_job", [(ARCH_NEEDS, "    needs: [coverage-aarch64]\n")]),
    ("two_unittest_commands_in_one_step",
     [(UNITTEST_TWO, ""),
      ("      - run: python -m unittest -v tools/test_one.py tools/test_ci_test_lists.py\n",
       "      - run: |\n"
       "          python -m unittest -v tools/test_one.py tools/test_ci_test_lists.py\n"
       "          python -m unittest -v tools/test_two.py\n")]),
]


def _bypass_case(mutations, files, codes):
    def case(self):
        for old, new in mutations:
            self.mutate(old, new)
        for rel in files:
            self.touch(rel)
        code, text = self.run_check()
        self.assertIn(code, codes, text)
    return case


for _name, _mutations, _files, _codes in BYPASS_CASES:
    _test = _bypass_case(_mutations, _files, _codes)
    _test.__doc__ = f"Given the `{_name}` form, then the check rejects it instead of passing."
    setattr(CiTestListGate, f"test_bypass_{_name}", _test)

for _name, _mutations in ACCEPTED_CASES:
    _test = _bypass_case(_mutations, [], {0})
    _test.__doc__ = f"Given the `{_name}` form, then the check still accepts it."
    setattr(CiTestListGate, f"test_accepts_{_name}", _test)


if __name__ == "__main__":
    unittest.main()
