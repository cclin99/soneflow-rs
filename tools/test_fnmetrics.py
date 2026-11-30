"""BDD tests for tools/fnmetrics.py (the per-function CC / ploc gate).

rust-code-analysis-cli is replaced by a stub that writes its JSON layout, so
these tests need neither the CLI nor a Rust build.
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import fnmetrics  # noqa: E402

LIB_RS = """\
pub fn product(x: u32) -> u32 {
    x + 1
}

#[cfg(test)]
mod tests {
    #[test]
    fn big_test() {
        assert_eq!(super::product(1), 2);
    }
}
"""


def function(name, start, end, cc, ploc):
    return {
        "kind": "function", "name": name, "start_line": start, "end_line": end,
        "metrics": {
            "loc": {"sloc": end - start + 1, "ploc": ploc, "lloc": ploc},
            "cyclomatic": {"sum": cc}, "cognitive": {"sum": 0},
            "nargs": {"total": 1}, "nexits": {"sum": 1},
        },
        "spaces": [],
    }


class CheckGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        for crate in fnmetrics.CRATES:
            (self.repo / crate / "src").mkdir(parents=True)
        (self.repo / "soneflow" / "src" / "lib.rs").write_text(LIB_RS, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, functions, *args):
        def fake_rca(repo, out):
            target = out / "soneflow" / "src" / "lib.rs.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps({"kind": "unit", "spaces": functions}), encoding="utf-8")

        argv = ["fnmetrics.py", "--repo", str(self.repo), *args]
        out = io.StringIO()
        with mock.patch.object(fnmetrics, "run_rca", fake_rca), mock.patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = fnmetrics.main()
        return code, out.getvalue()

    def test_product_function_over_cc_fails_the_check(self):
        """Given a product function with CC 16, when --check runs, then it exits 1 and names the function."""
        code, out = self.run_tool([function("product", 1, 3, cc=16, ploc=3)], "--check")
        self.assertEqual(code, 1)
        self.assertIn("over limits (cc > 15 or ploc > 80): 1", out)
        self.assertIn("soneflow/src/lib.rs:1 product", out)

    def test_product_function_over_ploc_fails_the_check(self):
        """Given a product function with 81 ploc, when --check runs, then it exits 1."""
        code, _ = self.run_tool([function("product", 1, 3, cc=2, ploc=81)], "--check")
        self.assertEqual(code, 1)

    def test_functions_at_the_limits_pass(self):
        """Given a product function at exactly CC 15 and 80 ploc, when --check runs, then it exits 0."""
        code, out = self.run_tool([function("product", 1, 3, cc=15, ploc=80)], "--check")
        self.assertEqual(code, 0)
        self.assertIn("over limits (cc > 15 or ploc > 80): 0", out)

    def test_test_functions_do_not_count(self):
        """Given an oversized function inside #[cfg(test)] mod tests, when --check runs, then it exits 0."""
        rows = [function("product", 1, 3, cc=2, ploc=3), function("big_test", 8, 10, cc=40, ploc=200)]
        code, out = self.run_tool(rows, "--check")
        self.assertEqual(code, 0)
        self.assertIn("functions 2  product 1  test 1", out)

    def test_without_check_an_excess_is_reported_but_exit_is_zero(self):
        """Given a product function over the limits, when run without --check, then it is listed and exits 0."""
        code, out = self.run_tool([function("product", 1, 3, cc=16, ploc=3)])
        self.assertEqual(code, 0)
        self.assertIn("over limits (cc > 15 or ploc > 80): 1", out)

    def test_no_analyser_output_is_an_error(self):
        """Given the analyser writes nothing, when --check runs, then it exits 2 instead of passing."""
        argv = ["fnmetrics.py", "--repo", str(self.repo), "--check"]
        with mock.patch.object(fnmetrics, "run_rca", lambda repo, out: None), \
                mock.patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(fnmetrics.main(), 2)


class ClassifierDefects(unittest.TestCase):
    def classify(self, text, lines, rel="lib.rs"):
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            path = repo / "soneflow/src" / rel
            path.parent.mkdir(parents=True)
            path.write_text(text, encoding="utf-8")
            rows = [dict(file=f"soneflow/src/{rel}", start=line) for line in lines]
            fnmetrics.mark_tests(repo, rows)
            return [r["test"] for r in rows]

    def test_b1_multiline_attribute_between_cfg_and_module(self):
        text = '#[cfg(test)]\n#[cfg_attr(\n feature = "x", allow(dead_code)\n)]\nmod t {\nfn helper() {}\n}\n'
        self.assertEqual(self.classify(text, [6]), [True])

    def test_b2_test_impl_methods(self):
        self.assertEqual(self.classify('#[cfg(test)]\nimpl Thing {\nfn helper() {}\n}\n', [3]), [True])

    def test_b3_closure_inside_test_function(self):
        text = '#[cfg(test)]\nfn helper() {\nlet callback = || {};\n}\n'
        self.assertEqual(self.classify(text, [2, 3]), [True, True])

    def test_b4_literal_braces_cannot_swallow_product(self):
        for literal in ['"{"', 'r##"{"##', '"x" /* { */']:
            with self.subTest(literal=literal):
                text = 'mod wrapper {\n#[cfg(test)]\nmod t {\nfn helper() { let s = ' + literal + '; }\n}\nfn product() {}\n}\n'
                self.assertEqual(self.classify(text, [4, 6]), [True, False])

    def test_declared_test_modules_include_descendants(self):
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            src = repo / 'soneflow/src'
            (src / 'support').mkdir(parents=True)
            (src / 'lib.rs').write_text('#[cfg(all(unix, test))]\nmod support;\n', encoding='utf-8')
            (src / 'support/mod.rs').write_text('mod nested;\n', encoding='utf-8')
            (src / 'support/nested.rs').write_text('fn helper() {}\n', encoding='utf-8')
            rows = [dict(file='soneflow/src/support/nested.rs', start=1)]
            fnmetrics.mark_tests(repo, rows)
            self.assertTrue(rows[0]['test'])

    def test_mixed_product_test_line_is_not_exempt(self):
        self.assertEqual(self.classify('#[test] fn test() {} fn product() {}\n', [1]), [False])

    def test_b5_test_utils_is_product(self):
        self.assertEqual(self.classify('#[cfg(test_utils)]\nfn product() {}\n', [2]), [False])

    def test_b5_doc_test_attribute_is_product(self):
        self.assertEqual(self.classify('/// example: #[test]\nfn product() {}\n', [2]), [False])

    def test_b5_test_named_paths_are_product(self):
        for rel in ['tests.rs', 'x_tests.rs', 'tests/helper.rs']:
            with self.subTest(rel=rel):
                self.assertEqual(self.classify('fn product() {}\n', [1], rel), [False])

    def test_test_attribute_and_nested_external_modules(self):
        self.assertEqual(self.classify('#[test]\nfn helper() {\nlet f = || {};\n}\n', [2, 3]), [True, True])


class AnalyzerCompleteness(CheckGate):
    def test_b17_nonzero_analyzer_reports_crate_and_exit(self):
        result = mock.Mock(returncode=7, stdout='', stderr='parse failed: broken.rs')
        with mock.patch.object(fnmetrics.subprocess, 'run', return_value=result):
            with self.assertRaisesRegex(ValueError, 'soneflow/src: analyzer exit 7'):
                fnmetrics.run_rca(self.repo, self.repo / 'out')

    def test_b17_zero_exit_with_parse_error_is_failure(self):
        result = mock.Mock(returncode=0, stdout='', stderr='error parsing broken.rs')
        with mock.patch.object(fnmetrics.subprocess, 'run', return_value=result):
            with self.assertRaisesRegex(ValueError, 'broken.rs'):
                fnmetrics.run_rca(self.repo, self.repo / 'out')

    def test_b17_one_missing_json_fails_and_names_file(self):
        (self.repo / 'soneflow/src/missing.rs').write_text('fn broken(', encoding='utf-8')
        code, out = self.run_tool([function('product', 1, 3, 1, 3)], '--check')
        self.assertEqual(code, 2)
        self.assertIn('soneflow/src/missing.rs', out)

    def test_b17_unexpected_json_fails_and_names_file(self):
        (self.repo / 'soneflow/src/lib.rs').unlink()
        code, out = self.run_tool([function('product', 1, 3, 1, 3)], '--check')
        self.assertEqual(code, 2)
        self.assertIn('soneflow/src/lib.rs', out)


if __name__ == "__main__":
    unittest.main()
