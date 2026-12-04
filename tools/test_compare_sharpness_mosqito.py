"""The decision logic of compare_sharpness_mosqito (T13), on small built arrays.

Runs without MoSQITo and without soneflow, as in the CI `tools` job.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import compare_sharpness_mosqito as cmp


def bound(ref):
    """The end-to-end tolerance, written out independently of the tool."""
    return 1e-3 * abs(ref) + 1e-4


def exact_boundary_pair(sign):
    """A reference, a result exactly on the bound and one a ULP of the bound beyond."""
    for k in range(30):
        for m in (1, 3, 5, 7):
            ref = m * 2.0 ** -k
            past = float(np.nextafter(bound(ref), np.inf))
            test, beyond = ref + sign * bound(ref), ref + sign * past
            if abs(test - ref) == bound(ref) and abs(beyond - ref) == past:
                return ref, test, beyond
    raise AssertionError("no exactly representable boundary pair found")


def e2e(s_test, s_ref, n_test=None, n_ref=None, offset=0):
    s_test = np.asarray(s_test, dtype=np.float64)
    s_ref = np.asarray(s_ref, dtype=np.float64)
    ones = np.ones_like(s_ref)
    n_test = ones if n_test is None else np.asarray(n_test, dtype=np.float64)
    n_ref = ones if n_ref is None else np.asarray(n_ref, dtype=np.float64)
    return cmp.compare_end_to_end(s_test, s_ref, n_test, n_ref, offset=offset)


def formula(s_test, s_ref, n=None):
    s_test = np.asarray(s_test, dtype=np.float64)
    s_ref = np.asarray(s_ref, dtype=np.float64)
    n = np.ones_like(s_ref) if n is None else np.asarray(n, dtype=np.float64)
    return cmp.compare_formula(s_test, s_ref, n)


def all_categories_valid():
    """One valid, in-bound point per category."""
    return [(category, e2e([1.0], [1.0])) for category in cmp.CATEGORIES]


class EndToEnd(unittest.TestCase):

    def test_exactly_on_the_bound_passes_and_one_ulp_more_is_a_violation(self):
        for sign in (1, -1):
            ref, test, beyond = exact_boundary_pair(sign)
            on_bound = e2e([test], [ref])
            self.assertEqual(on_bound["valid_points"], 1)
            self.assertEqual(on_bound["violations"], 0, (sign, ref, test))
            self.assertEqual(on_bound["max_abs_diff"], bound(ref))
            self.assertGreater(abs(beyond - ref), bound(ref))
            self.assertEqual(e2e([beyond], [ref])["violations"], 1, (sign, ref, beyond))

    def test_classification_mismatch_is_counted_alone_and_is_neither_valid_nor_passed(self):
        result = e2e(
            [5.0, 7.0, 1.0, 0.0, 2.0],
            [1.0, 1.0, 1.0, 0.0, 0.0],
            n_test=[0.2, 0.05, 1.0, 0.01, 1.0],
            n_ref=[0.05, 0.2, 1.0, 0.02, 1.0],
        )
        self.assertEqual(result["total_points"], 5)
        self.assertEqual(result["classification_mismatch"], 2)
        self.assertEqual(result["both_at_or_above_floor"], 2)
        self.assertEqual(result["both_below_floor"], 1)
        self.assertEqual(result["zero_reference"], 1)
        self.assertEqual(result["valid_points"], 1)
        self.assertEqual(result["valid_fraction"], 0.2)
        # The mismatched points differ by far more than the bound, but they
        # are not valid points, so they are not violations either.
        self.assertEqual(result["violations"], 0)
        self.assertEqual(result["max_abs_diff"], 0.0)

    def test_zero_reference_points_stay_out_of_the_relative_difference(self):
        result = e2e([3.0, 1.0005], [0.0, 1.0])
        self.assertEqual(result["zero_reference"], 1)
        self.assertEqual(result["valid_points"], 1)
        self.assertEqual(result["max_rel_index"], 1)
        self.assertAlmostEqual(result["max_rel_diff"], 5e-4, places=12)
        self.assertTrue(np.isfinite(result["max_rel_diff"]))
        self.assertEqual(result["violations"], 0)

    def test_maxima_report_their_index_with_the_offset_and_their_reference(self):
        # Point 1: abs 2e-3, rel 1e-3; point 2: abs 1.5e-4, rel 1.5e-3.
        result = e2e([1.0, 2.002, 0.10015], [1.0, 2.0, 0.1], offset=100)
        self.assertEqual(result["valid_points"], 3)
        self.assertEqual(result["max_abs_index"], 101)
        self.assertEqual(result["max_abs_reference"], 2.0)
        self.assertEqual(result["max_rel_index"], 102)
        self.assertEqual(result["max_rel_reference"], 0.1)
        self.assertEqual(result["violations"], 0)

    def test_no_valid_points_gives_no_maxima(self):
        result = e2e([0.0, 0.0], [0.0, 0.0], n_test=[0.0, 0.0], n_ref=[0.0, 0.0])
        self.assertEqual(result["valid_points"], 0)
        self.assertEqual(result["valid_fraction"], 0.0)
        self.assertIsNone(result["max_abs_diff"])
        self.assertIsNone(result["max_rel_diff"])

    def test_a_non_finite_result_on_a_valid_point_is_a_violation(self):
        self.assertEqual(e2e([np.nan, np.inf], [1.0, 1.0])["violations"], 2)

    def test_result_is_json_ready(self):
        json.dumps(e2e([1.0, 2.0], [1.0, 2.0]), allow_nan=False)


class Formula(unittest.TestCase):

    def test_zero_reference_with_a_non_zero_result_fails(self):
        result = formula([1e-300], [0.0])
        self.assertEqual(result["zero_reference_points"], 1)
        self.assertEqual(result["zero_reference_nonzero_test"], 1)
        self.assertFalse(result["passed"])

    def test_zero_reference_with_either_signed_zero_passes(self):
        result = formula([0.0, -0.0, 1.0], [0.0, -0.0, 1.0])
        self.assertEqual(result["zero_reference_points"], 2)
        self.assertEqual(result["zero_reference_nonzero_test"], 0)
        self.assertEqual(result["nonzero_reference_points"], 1)
        self.assertEqual(result["max_rel_diff"], 0.0)
        self.assertTrue(result["passed"])

    def test_relative_limit_is_1e_12(self):
        self.assertTrue(formula([1.0 + 1e-13], [1.0])["passed"])
        self.assertFalse(formula([1.0 + 2e-12], [1.0])["passed"])

    def test_points_below_the_floor_are_not_compared(self):
        result = formula([0.0, 1.0], [np.nan, 1.0], n=[0.0, 1.0])
        self.assertEqual(result["points"], 1)
        self.assertTrue(result["passed"])

    def test_a_non_finite_result_fails(self):
        for value in (np.nan, np.inf):
            result = formula([value], [1.0])
            self.assertEqual(result["nonfinite_test"], 1)
            self.assertFalse(result["passed"])
        self.assertFalse(formula([np.nan], [0.0])["passed"])

    def test_result_is_json_ready(self):
        json.dumps(formula([1.0, 0.0], [1.0, 0.0]), allow_nan=False)


class Verdict(unittest.TestCase):

    def test_everything_within_bounds_passes(self):
        result = cmp.verdict(all_categories_valid(), [formula([1.0], [1.0])])
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual(result["reasons"], [])
        self.assertEqual(result["violations"], 0)
        self.assertEqual(result["formula_max_rel"], 0.0)
        for category in cmp.CATEGORIES:
            self.assertEqual(result["categories"][category]["valid_points"], 1)

    def test_a_category_without_valid_points_cannot_be_decided(self):
        judged = [(c, r) for c, r in all_categories_valid() if c != "tone_pulse"]
        judged.append(("tone_pulse", e2e([0.0], [0.0], n_test=[0.0], n_ref=[0.0])))
        result = cmp.verdict(judged, [formula([1.0], [1.0])])
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["categories"]["tone_pulse"]["valid_points"], 0)
        self.assertTrue(any("tone_pulse" in r and "cannot decide" in r for r in result["reasons"]), result["reasons"])

    def test_a_category_missing_from_the_input_cannot_be_decided(self):
        judged = [(c, r) for c, r in all_categories_valid() if c != "step"]
        result = cmp.verdict(judged, [formula([1.0], [1.0])])
        self.assertEqual(result["verdict"], "FAIL")
        self.assertTrue(any("step" in r and "cannot decide" in r for r in result["reasons"]), result["reasons"])

    def test_only_classification_mismatches_besides_in_bound_points_still_pass(self):
        judged = all_categories_valid()
        judged.append(("sine", e2e([9.0], [1.0], n_test=[0.2], n_ref=[0.05])))
        result = cmp.verdict(judged, [formula([1.0], [1.0])])
        self.assertEqual(result["verdict"], "PASS", result["reasons"])
        self.assertEqual(result["violations"], 0)

    def test_one_violation_fails(self):
        judged = all_categories_valid()
        judged.append(("step", e2e([1.1], [1.0])))
        result = cmp.verdict(judged, [formula([1.0], [1.0])])
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["violations"], 1)
        self.assertEqual(result["categories"]["step"]["violations"], 1)

    def test_a_formula_failure_fails(self):
        result = cmp.verdict(all_categories_valid(), [formula([1.0], [1.0]), formula([1e-300], [0.0])])
        self.assertEqual(result["verdict"], "FAIL")
        self.assertTrue(result["reasons"])

    def test_result_is_json_ready(self):
        json.dumps(cmp.verdict(all_categories_valid(), [formula([1.0], [1.0])]), allow_nan=False)


# Makes `mosqito` and `soneflow` unimportable in a child process, so the
# environment of the CI `tools` job is reproduced even where they exist.
BLOCKER = """
import importlib.abc, sys
class Block(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name.split('.')[0] in ('mosqito', 'soneflow'):
            raise ImportError('blocked for the test: ' + name)
        return None
sys.meta_path.insert(0, Block())
sys.path.insert(0, {tools!r})
"""


def run_blocked(body):
    code = BLOCKER.format(tools=str(TOOLS)) + body
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120)


class WithoutMosqito(unittest.TestCase):

    def test_module_imports_without_mosqito_or_soneflow(self):
        done = run_blocked(
            "import compare_sharpness_mosqito as c\n"
            "assert 'mosqito' not in sys.modules and 'soneflow' not in sys.modules\n"
            "print('ok', callable(c.main), callable(c.verdict))\n"
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), "ok True True")

    def test_main_stops_with_exit_2_and_still_writes_the_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "t13.json"
            done = run_blocked(
                "import compare_sharpness_mosqito as c\n"
                f"sys.exit(c.main(['--out', {str(out)!r}, '--source', 'abc123']))\n"
            )
            self.assertEqual(done.returncode, 2, done.stderr)
            last = done.stdout.strip().splitlines()[-1]
            self.assertTrue(last.startswith("compare_sharpness_mosqito: STOP "), last)
            self.assertIn(str(out), last)
            report = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(report["verdict"], "STOP")
            self.assertTrue(any("mosqito" in r.lower() for r in report["reasons"]), report["reasons"])
            self.assertEqual(report["versions"]["source"], "abc123")


if __name__ == "__main__":
    unittest.main()
