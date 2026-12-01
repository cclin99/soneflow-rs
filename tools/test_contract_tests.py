"""Unit tests for tools/contract_tests.py (contract table -> test names)."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contract_tests  # noqa: E402

RUST = """\
#[test]
fn chunking_is_invariant() {}

#[test]
#[cfg(all())]
fn slow_but_listed() {}

fn helper_not_a_test() {}
"""

PY = """\
def test_flags_nan():
    pass


def helper():
    pass
"""


def table(*refs: str) -> str:
    rows = "\n".join(f"| promise {i} | `{r}` |" for i, r in enumerate(refs))
    return "# Contracts\n\n| promise | tests |\n|---|---|\n" + rows + "\n"


class ContractTestsBehavior(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "crate" / "tests").mkdir(parents=True)
        (self.root / "crate" / "tests" / "stream.rs").write_text(RUST, encoding="utf-8")
        (self.root / "soneflow-py/tests").mkdir(parents=True)
        (self.root / "soneflow-py/tests" / "test_stream.py").write_text(PY, encoding="utf-8")

        self.lists = self.root / "lists"
        self.lists.mkdir()
        self.write_records([
            record("crate/tests/stream.rs", "chunking_is_invariant"),
            record("crate/tests/stream.rs", "slow_but_listed"),
            record("soneflow-py/tests/test_stream.py", "test_flags_nan"),
        ])

    def write_records(self, records):
        (self.lists / "tests.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def run_check(self, en: str, zh: str) -> tuple[int, str]:
        (self.root / "C.md").write_text(en, encoding="utf-8")
        (self.root / "C.zh-TW.md").write_text(zh, encoding="utf-8")
        out = io.StringIO()
        with redirect_stdout(out):
            code = contract_tests.main(
                ["--root", str(self.root), "--doc", str(self.root / "C.md"), "--lists", str(self.lists)]
            )
        return code, out.getvalue()

    def test_listed_tests_that_exist_pass(self):
        """Given Rust (with an extra attribute) and Python tests that exist, then the check passes."""
        doc = table(
            "crate/tests/stream.rs::chunking_is_invariant",
            "crate/tests/stream.rs::slow_but_listed",
            "soneflow-py/tests/test_stream.py::test_flags_nan",
        )
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 0, out)
        self.assertIn("3 tests", out)

    def test_a_missing_test_name_fails(self):
        """Given a listed name with no test function, then the check fails and names it."""
        doc = table("crate/tests/stream.rs::renamed_away")
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 1)
        self.assertIn("crate/tests/stream.rs::renamed_away", out)

    def test_a_helper_that_is_not_a_test_fails(self):
        """Given a listed Rust fn without #[test] or a Python def without test_, then the check fails."""
        doc = table("crate/tests/stream.rs::helper_not_a_test", "soneflow-py/tests/test_stream.py::helper")
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 1)
        self.assertIn("helper_not_a_test", out)
        self.assertIn("soneflow-py/tests/test_stream.py::helper", out)

    def test_a_missing_file_fails(self):
        """Given a reference to a file that does not exist, then the check fails."""
        doc = table("crate/tests/gone.rs::chunking_is_invariant")
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 1)
        self.assertIn("gone.rs", out)

    def test_language_versions_must_list_the_same_tests(self):
        """Given an English table with a test the Chinese table lacks, then the check fails."""
        en = table("crate/tests/stream.rs::chunking_is_invariant", "soneflow-py/tests/test_stream.py::test_flags_nan")
        zh = table("crate/tests/stream.rs::chunking_is_invariant")
        code, out = self.run_check(en, zh)
        self.assertEqual(code, 1)
        self.assertIn("soneflow-py/tests/test_stream.py::test_flags_nan", out)

    def test_a_document_without_references_fails(self):
        """Given a table with no test references, then the check fails instead of passing empty."""
        doc = "# Contracts\n\nNothing here.\n"
        code, _ = self.run_check(doc, doc)
        self.assertEqual(code, 2)



def record(src, test, ignored=False, platform="windows", step="lib"):
    return dict(src=src, test=test, ignored=ignored, platform=platform, step=step)


# The same sources are used by the old missing() comparison in the red evidence.
FIXTURES = {
    "rust_comment": ("crate/tests/fixture.rs", "case", "/* #[test] fn case() {} */", []),
    "rust_string": ("crate/tests/fixture.rs", "case", 'const S: &str = "#[test] fn case() {}";', []),
    "rust_cfg": ("crate/tests/fixture.rs", "case", "#[cfg(any())] mod hidden { #[test] fn case() {} }", []),
    "rust_ignore": ("crate/tests/fixture.rs", "case", "#[test] #[ignore] fn case() {}", [True]),
    "python_docstring": ("soneflow-py/tests/fixture.py", "test_case", '\"\"\"\ndef test_case(): pass\n\"\"\"', []),
    "python_nested": ("soneflow-py/tests/fixture.py", "test_case", "def outer():\n    def test_case(): pass", []),
    "python_false": ("soneflow-py/tests/fixture.py", "test_case", "if False:\n    def test_case(): pass", []),
    "python_skip": ("soneflow-py/tests/fixture.py", "test_case", "import pytest\n@pytest.mark.skip\ndef test_case(): pass", [True]),
    "rust_doc_comment": ("crate/tests/fixture.rs", "case", "#[test]\n/// Documentation\nfn case() {}", [False]),
    "rust_pub_crate": ("crate/tests/fixture.rs", "case", "#[test] pub(crate) fn case() {}", [False]),
}


class CollectedContracts(ContractTestsBehavior):
    def fixture_check(self, key):
        src, name, source, ignored = FIXTURES[key]
        (self.root / src).write_text(source, encoding="utf-8")
        self.write_records([record(src, name, flag) for flag in ignored])
        doc = table(src + "::" + name)
        code, output = self.run_check(doc, doc)
        self.assertEqual(code, 0 if ignored == [False] else 1, output)
        if ignored != [False]:
            self.assertIn(src + "::" + name, output)

    def test_rust_comment(self): self.fixture_check("rust_comment")
    def test_rust_string(self): self.fixture_check("rust_string")
    def test_rust_cfg(self): self.fixture_check("rust_cfg")
    def test_rust_ignore(self): self.fixture_check("rust_ignore")
    def test_python_docstring(self): self.fixture_check("python_docstring")
    def test_python_nested(self): self.fixture_check("python_nested")
    def test_python_false(self): self.fixture_check("python_false")
    def test_python_skip(self): self.fixture_check("python_skip")
    def test_rust_doc_comment(self): self.fixture_check("rust_doc_comment")
    def test_rust_pub_crate(self): self.fixture_check("rust_pub_crate")

    def test_ambiguous_within_platform_step(self):
        self.write_records([record("crate/tests/stream.rs", "a::case"), record("crate/tests/stream.rs", "b::case")])
        doc = table("crate/tests/stream.rs::case")
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 1)
        self.assertIn("ambiguous", out)
        self.assertIn("windows/lib", out)

    def test_parametrized_cases_are_one_test(self):
        src = "soneflow-py/tests/test_stream.py"
        for name in ("test_x", "TestA::test_x", "TestA::TestNested::test_x"):
            with self.subTest(name=name):
                self.write_records([dict(record(src, name, step="pytest"), case=case)
                                    for case in ("[one]", "[two]", "[three]")])
                doc = table(src + "::test_x")
                code, out = self.run_check(doc, doc)
                self.assertEqual(code, 0, out)
                self.assertIn("matched 1/1", out)
                self.assertNotIn("ambiguous", out)

    def test_any_parametrized_case_skipped_fails(self):
        src = "soneflow-py/tests/test_stream.py"
        for skipped in range(3):
            for platform in ("windows", "linux"):
                with self.subTest(skipped=skipped, platform=platform):
                    rows = [dict(record(src, "test_x", step="pytest"), case="[ok]")]
                    rows += [dict(record(src, "test_x", ignored=i == skipped,
                                         platform=platform, step="pytest"), case=f"[{i}]")
                             for i in range(3)]
                    self.write_records(rows)
                    doc = table(src + "::test_x")
                    code, out = self.run_check(doc, doc)
                    self.assertEqual(code, 1, out)
                    self.assertIn("ignored/skipped in " + platform + "/pytest", out)
                    self.assertNotIn("ambiguous", out)

    def test_same_method_in_two_classes_is_ambiguous(self):
        src = "soneflow-py/tests/test_stream.py"
        self.write_records([record(src, name, step="pytest")
                            for name in ("TestA::test_x", "TestB::test_x")])
        doc = table(src + "::test_x")
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 1, out)
        self.assertIn("ambiguous in windows/pytest: TestA::test_x, TestB::test_x", out)

    def test_module_function_and_class_method_are_ambiguous(self):
        src = "soneflow-py/tests/test_stream.py"
        self.write_records([record(src, name, step="pytest")
                            for name in ("test_x", "TestA::test_x")])
        doc = table(src + "::test_x")
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 1, out)
        self.assertIn("ambiguous in windows/pytest", out)
        self.assertIn("TestA::test_x", out)

    def test_duplicate_rust_identity_is_not_ambiguous(self):
        row = record("crate/tests/stream.rs", "nested::case")
        self.write_records([row, dict(row, case="")])
        doc = table("crate/tests/stream.rs::case")
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 0, out)

    def test_multiple_platforms_and_steps_are_valid(self):
        self.write_records([record("crate/tests/stream.rs", "case", platform=p, step=s) for p in ("windows", "linux") for s in ("default", "internals")])
        doc = table("crate/tests/stream.rs::case")
        self.assertEqual(self.run_check(doc, doc)[0], 0)

    def test_ignored_on_any_platform_fails(self):
        self.write_records([record("crate/tests/stream.rs", "case"), record("crate/tests/stream.rs", "case", True, "linux")])
        doc = table("crate/tests/stream.rs::case")
        code, out = self.run_check(doc, doc)
        self.assertEqual(code, 1)
        self.assertIn("linux/lib", out)
        self.assertIn("ignored", out)

    def test_library_nested_modules_and_mod_rs(self):
        self.write_records([record("crate/src/lib.rs", "a::b::tests::case"), record("crate/src/lib.rs", "tests::root_case")])
        doc = table("crate/src/a/b.rs::case", "crate/src/a/b/mod.rs::case", "crate/src/lib.rs::root_case")
        self.assertEqual(self.run_check(doc, doc)[0], 0)

    def test_wrong_source_or_module_does_not_match(self):
        self.write_records([record("crate/src/lib.rs", "wrong::case"), record("other/tests/stream.rs", "case")])
        doc = table("crate/src/right.rs::case", "crate/tests/stream.rs::case")
        self.assertEqual(self.run_check(doc, doc)[0], 1)

    def test_malformed_reference_is_rejected(self):
        with self.assertRaises(ValueError):
            contract_tests.references(table("crate/tests/stream.rs::case()"))

    def test_lists_are_required(self):
        doc = table("crate/tests/stream.rs::chunking_is_invariant")
        (self.root / "C.md").write_text(doc)
        (self.root / "C.zh-TW.md").write_text(doc)
        with self.assertRaises(SystemExit) as error:
            contract_tests.main(["--root", str(self.root), "--doc", str(self.root / "C.md")])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
