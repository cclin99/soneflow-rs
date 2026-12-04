"""Compare soneflow's DIN 45692 sharpness with MoSQITo 1.2.1 (T13).

Run locally (needs MoSQITo 1.2.1 and a soneflow wheel; not a CI step):

    python tools/compare_sharpness_mosqito.py --out <json> [--source <commit>]

The signals are generated here (1.0 s, 48 kHz, free field); nothing is read
from disk. The reference is MoSQITo's `sharpness_din_st` and
`sharpness_din_tv` (`weighting="din"`, `skip=0`); the implementation under
test is soneflow's `sharpness_din_st` and `sharpness_din_tv`. Two layers are
compared:

- formula: the same soneflow `n`, `n_specific` fed to soneflow's and
  MoSQITo's `sharpness_din_from_loudness`; at every point with `N >= 0.1` the
  relative difference is at most 1e-12, and a zero reference needs a zero
  result (`+0.0` and `-0.0` both count as zero);
- end to end: frames aligned by index; a valid point has `N >= 0.1` on both
  sides and a non-zero MoSQITo `S`, and must satisfy
  `|S - S_MoSQITo| <= 1e-3 * |S_MoSQITo| + 1e-4` acum. The time-varying
  verdict uses `nl_init="mosqito_tail"` after the first 100 output frames;
  the whole sequence and `nl_init="zero"` are reported only.

Exit codes: 0 PASS, 1 FAIL, 2 STOP (frame counts differ, MoSQITo is not
1.2.1, MoSQITo or soneflow is missing). The JSON report is written in every
case. The last line on stdout is the summary.

Only the standard library and NumPy are imported at module level, so the
pure functions can be tested without MoSQITo or soneflow.
"""

import argparse
from collections import Counter
import contextlib
import importlib.metadata
import io
import json
import math
import platform
import sys
import traceback
from pathlib import Path

import numpy as np


FS = 48_000
N_FLOOR = 0.1
REL_TOL = 1e-3
ABS_TOL = 1e-4
FORMULA_REL_LIMIT = 1e-12
TRIM_FRAMES = 100
MOSQITO_VERSION = "1.2.1"
CATEGORIES = ("sine", "white_noise", "tone_pulse", "step", "high_frequency")

# (name, category, stationary, time-varying)
SIGNALS = (
    ("sine_1k_60", "sine", True, True),
    ("sine_250_80", "sine", True, False),
    ("sine_4k_60", "sine", True, False),
    ("white_60", "white_noise", True, False),
    ("pulse_1k_70", "tone_pulse", False, True),
    ("step_60_80", "step", False, True),
    ("sine_8k_60", "high_frequency", True, True),
)
NL_INITS = ("mosqito_tail", "zero")
VERDICT_NL_INIT = "mosqito_tail"

RULES = {
    "fs_hz": FS,
    "field_type": "free",
    "n_floor_sone": N_FLOOR,
    "end_to_end_bound": "|S - S_ref| <= rel_tol * |S_ref| + abs_tol",
    "rel_tol": REL_TOL,
    "abs_tol_acum": ABS_TOL,
    "formula_rel_limit": FORMULA_REL_LIMIT,
    "formula_zero_test": "a value counts as zero when value == 0.0 (+0.0 and -0.0 both)",
    "trimmed_frames": TRIM_FRAMES,
    "verdict_nl_init": VERDICT_NL_INIT,
    "frame_alignment": "by output frame index; no interpolation, no shift",
}


def _max_at(values, positions, offset):
    """Largest value (NaN counts as largest) and its reported index."""
    i = int(np.argmax(values))
    return float(values[i]), int(positions[i]) + offset


def compare_end_to_end(s_test, s_ref, n_test, n_ref, offset=0):
    """Classify and compare one end-to-end sequence; return a JSON-ready dict.

    `s_test`, `n_test` come from soneflow, `s_ref`, `n_ref` from MoSQITo; the
    four arrays have the same length and are aligned by index. `offset` is
    added to every reported index (the number of frames trimmed before the
    arrays were passed).

    Keys: `total_points`; `both_at_or_above_floor` (both `N >= 0.1`);
    `classification_mismatch` (exactly one side `N >= 0.1`: neither valid nor
    passed, reported only); `both_below_floor`; `zero_reference` (both
    `N >= 0.1` and MoSQITo `S == 0`); `valid_points` and `valid_fraction`
    (both `N >= 0.1` and MoSQITo `S != 0`); over the valid points
    `max_abs_diff`, `max_abs_index`, `max_abs_reference`, `max_rel_diff`,
    `max_rel_index`, `max_rel_reference` (None without valid points); and
    `violations`, the valid points where `|S - S_ref| <= 1e-3 * |S_ref| +
    1e-4` does not hold (a non-finite difference is a violation).
    """
    s_test, s_ref, n_test, n_ref = (
        np.asarray(a, dtype=np.float64) for a in (s_test, s_ref, n_test, n_ref)
    )
    if s_ref.ndim != 1 or not s_test.shape == s_ref.shape == n_test.shape == n_ref.shape:
        raise ValueError("the four arrays must be 1-D and of the same length")
    above_test = n_test >= N_FLOOR
    above_ref = n_ref >= N_FLOOR
    both = above_test & above_ref
    valid = both & (s_ref != 0.0)
    total = int(s_ref.size)
    valid_count = int(np.count_nonzero(valid))
    result = {
        "total_points": total,
        "both_at_or_above_floor": int(np.count_nonzero(both)),
        "classification_mismatch": int(np.count_nonzero(above_test != above_ref)),
        "both_below_floor": int(np.count_nonzero(~above_test & ~above_ref)),
        "zero_reference": int(np.count_nonzero(both & (s_ref == 0.0))),
        "valid_points": valid_count,
        "valid_fraction": valid_count / total if total else 0.0,
        "max_abs_diff": None,
        "max_abs_index": None,
        "max_abs_reference": None,
        "max_rel_diff": None,
        "max_rel_index": None,
        "max_rel_reference": None,
        "violations": 0,
    }
    if valid_count == 0:
        return result
    positions = np.flatnonzero(valid)
    ref = s_ref[positions]
    diff = np.abs(s_test[positions] - ref)
    with np.errstate(all="ignore"):
        rel = diff / np.abs(ref)
    within = diff <= REL_TOL * np.abs(ref) + ABS_TOL
    result["violations"] = int(np.count_nonzero(~within))
    result["max_abs_diff"], result["max_abs_index"] = _max_at(diff, positions, offset)
    result["max_abs_reference"] = float(s_ref[result["max_abs_index"] - offset])
    result["max_rel_diff"], result["max_rel_index"] = _max_at(rel, positions, offset)
    result["max_rel_reference"] = float(s_ref[result["max_rel_index"] - offset])
    return result


def compare_formula(s_test, s_ref, n):
    """Compare soneflow's and MoSQITo's formula on the same loudness.

    `s_test` is soneflow's `sharpness_din_from_loudness`, `s_ref` MoSQITo's,
    both from the same `n` (and `n_specific`). Only points with `n >= 0.1`
    are compared. A non-zero reference gives a relative difference
    `|s_test - s_ref| / |s_ref|`; a zero reference (`+0.0` or `-0.0`) needs a
    zero `s_test` (`+0.0` or `-0.0`).

    Keys: `points` (`n >= 0.1`), `nonzero_reference_points`,
    `zero_reference_points`, `zero_reference_nonzero_test`,
    `nonfinite_test`, `max_rel_diff` and `max_rel_index` (None without
    non-zero references), `passed` (every relative difference finite and
    at most 1e-12, no zero-reference point with a non-zero or non-finite
    result).
    """
    s_test, s_ref, n = (np.asarray(a, dtype=np.float64) for a in (s_test, s_ref, n))
    if s_ref.ndim != 1 or not s_test.shape == s_ref.shape == n.shape:
        raise ValueError("the three arrays must be 1-D and of the same length")
    positions = np.flatnonzero(n >= N_FLOOR)
    test = s_test[positions]
    ref = s_ref[positions]
    zero = ref == 0.0
    zero_bad = int(np.count_nonzero(zero & ~(test == 0.0)))
    nonfinite = int(np.count_nonzero(~np.isfinite(test)))
    result = {
        "points": int(positions.size),
        "nonzero_reference_points": int(np.count_nonzero(~zero)),
        "zero_reference_points": int(np.count_nonzero(zero)),
        "zero_reference_nonzero_test": zero_bad,
        "nonfinite_test": nonfinite,
        "max_rel_diff": None,
        "max_rel_index": None,
        "passed": False,
    }
    rel_ok = True
    if np.any(~zero):
        with np.errstate(all="ignore"):
            rel = np.abs(test[~zero] - ref[~zero]) / np.abs(ref[~zero])
        result["max_rel_diff"], result["max_rel_index"] = _max_at(rel, positions[~zero], 0)
        rel_ok = bool(np.all(rel <= FORMULA_REL_LIMIT))
    result["passed"] = rel_ok and zero_bad == 0 and nonfinite == 0
    return result


def verdict(judged, formulas):
    """Combine the parts that decide the result.

    `judged` is a list of `(category, compare_end_to_end result)` holding only
    the parts used for the verdict (stationary; time-varying `mosqito_tail`
    after trimming); `formulas` is a list of `compare_formula` results.

    Returns a dict with `verdict` ("PASS" or "FAIL"), `reasons` (list of
    str), `categories` (per category in `CATEGORIES`: `valid_points`,
    `violations`), `violations` (total) and `formula_max_rel` (None when no
    formula point had a non-zero reference). PASS needs every formula result
    passed, no violation, and at least one valid point in each of the five
    categories; a category without valid points is a FAIL that cannot be
    decided.
    """
    categories = {c: {"valid_points": 0, "violations": 0} for c in CATEGORIES}
    for category, result in judged:
        if category not in categories:
            raise ValueError(f"unknown category {category!r}")
        categories[category]["valid_points"] += result["valid_points"]
        categories[category]["violations"] += result["violations"]
    formulas = list(formulas)
    reasons = []
    failed = sum(1 for f in formulas if not f["passed"])
    if failed:
        reasons.append(
            f"formula layer: {failed} of {len(formulas)} comparisons fail (a relative "
            f"difference above {FORMULA_REL_LIMIT:g} or not finite, or a zero reference "
            "with a non-zero or non-finite result)"
        )
    violations = sum(c["violations"] for c in categories.values())
    if violations:
        reasons.append(
            f"end to end: {violations} valid points outside "
            f"|S - S_ref| <= {REL_TOL:g} |S_ref| + {ABS_TOL:g} acum"
        )
    for category, counts in categories.items():
        if counts["valid_points"] == 0:
            reasons.append(f"category {category}: no valid points, cannot decide (無法判斷)")
    rels = [f["max_rel_diff"] for f in formulas if f["max_rel_diff"] is not None]
    return {
        "verdict": "FAIL" if reasons else "PASS",
        "reasons": reasons,
        "categories": categories,
        "violations": violations,
        "formula_max_rel": float(np.max(rels)) if rels else None,
    }


# ---------------------------------------------------------------- signals


def sine(freq, db, duration):
    """`sqrt(2) * 2e-5 * 10^(dB/20) * sin(2 pi f t)` at 48 kHz, Pa."""
    t = np.arange(round(duration * FS)) / float(FS)
    return np.sqrt(2) * 2e-5 * 10 ** (db / 20) * np.sin(2 * np.pi * freq * t)


def white_noise(db):
    """1.0 s of seeded Gaussian noise scaled to an RMS of `2e-5 * 10^(dB/20)` Pa."""
    x = np.random.default_rng(532).standard_normal(FS)
    return x * (2e-5 * 10 ** (db / 20) / np.sqrt(np.mean(x**2)))


def tone_pulse():
    """1.0 s of silence with a 10 ms, 70 dB, 1 kHz tone from sample 24,000."""
    x = np.zeros(FS)
    pulse = sine(1000, 70, 0.01)
    x[24_000 : 24_000 + pulse.size] = pulse
    return x


def make_signal(name):
    """The named 1.0 s test signal (contiguous float64, Pa)."""
    signals = {
        "sine_1k_60": lambda: sine(1000, 60, 1.0),
        "sine_250_80": lambda: sine(250, 80, 1.0),
        "sine_4k_60": lambda: sine(4000, 60, 1.0),
        "white_60": lambda: white_noise(60),
        "pulse_1k_70": tone_pulse,
        "step_60_80": lambda: np.concatenate([sine(1000, 60, 0.5), sine(1000, 80, 0.5)]),
        "sine_8k_60": lambda: sine(8000, 60, 1.0),
    }
    return np.ascontiguousarray(signals[name](), dtype=np.float64)


# ---------------------------------------------------------------- runs


class _Stop(Exception):
    """A condition under which no verdict is given (exit code 2)."""


class _Quiet:
    """Redirects MoSQITo's prints away from stdout and counts them."""

    def __init__(self):
        self.messages = Counter()

    @contextlib.contextmanager
    def __call__(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            yield
        for line in buffer.getvalue().splitlines():
            if line.strip():
                self.messages[line.strip()] += 1


def _mosqito_formula(mq, quiet, n, n_specific):
    """MoSQITo's formula on copies: a stationary `n` goes in as a float (with
    `(240,)`), a time-varying one as a 1-D array (with `(240, frames)`)."""
    n = float(n) if np.ndim(n) == 0 else np.array(n, dtype=np.float64)
    with quiet(), np.errstate(all="ignore"):
        return mq.sharpness_din_from_loudness(n, np.array(n_specific, dtype=np.float64), weighting="din")


def _stationary(x, mq, sf, quiet):
    with quiet():
        s_ref = float(mq.sharpness_din_st(x.copy(), FS, weighting="din", field_type="free"))
        n_ref = float(mq.loudness_zwst(x.copy(), FS, field_type="free")[0])
    s_test = float(sf.sharpness_din_st(x, float(FS), "free"))
    n_test, n_specific = sf.loudness_zwst(x, float(FS), "free")[:2]
    n_test = float(n_test)
    formula_test = sf.sharpness_din_from_loudness(n_test, n_specific)
    formula_ref = _mosqito_formula(mq, quiet, n_test, n_specific)
    return {
        "values": {"s_soneflow": s_test, "s_mosqito": s_ref, "n_soneflow": n_test, "n_mosqito": n_ref},
        "end_to_end": compare_end_to_end([s_test], [s_ref], [n_test], [n_ref]),
        "formula": compare_formula([float(formula_test)], [float(formula_ref)], [n_test]),
    }


def _time_varying(name, x, mq, sf, quiet):
    with quiet():
        s_ref, _ = mq.sharpness_din_tv(x.copy(), FS, weighting="din", field_type="free", skip=0)
        n_ref, n_specific_ref, _, _ = mq.loudness_zwtv(x.copy(), FS, "free")
    s_ref = np.asarray(s_ref, dtype=np.float64)
    n_ref = np.asarray(n_ref, dtype=np.float64)
    own_formula = np.asarray(_mosqito_formula(mq, quiet, n_ref, n_specific_ref), dtype=np.float64)
    part = {
        "frames": int(s_ref.size),
        "mosqito_tv_equals_its_loudness_then_formula": bool(
            own_formula.shape == s_ref.shape
            and np.array_equal(own_formula.view(np.uint64), s_ref.view(np.uint64))
        ),
    }
    for init in NL_INITS:
        s_test, _ = sf.sharpness_din_tv(x, float(FS), "free", nl_init=init)
        n_test, n_specific, _, _ = sf.loudness_zwtv(x, float(FS), "free", nl_init=init)
        if not s_test.size == n_test.size == s_ref.size == n_ref.size:
            raise _Stop(
                f"{name} ({init}): frame counts differ: soneflow S {s_test.size}, N {n_test.size}; "
                f"MoSQITo S {s_ref.size}, N {n_ref.size}"
            )
        formula_ref = np.asarray(_mosqito_formula(mq, quiet, n_test, n_specific), dtype=np.float64)
        part[init] = {
            "trimmed": compare_end_to_end(
                s_test[TRIM_FRAMES:], s_ref[TRIM_FRAMES:], n_test[TRIM_FRAMES:], n_ref[TRIM_FRAMES:],
                offset=TRIM_FRAMES,
            ),
            "whole": compare_end_to_end(s_test, s_ref, n_test, n_ref),
            "formula": compare_formula(sf.sharpness_din_from_loudness(n_test, n_specific), formula_ref, n_test),
        }
    return part


def _imports(report):
    try:
        import mosqito.sq_metrics as mq
    except ImportError as error:
        raise _Stop(f"MoSQITo cannot be imported: {error}") from None
    version = importlib.metadata.version("mosqito")
    report["versions"]["mosqito"] = version
    if version != MOSQITO_VERSION:
        raise _Stop(f"MoSQITo is {version}, not {MOSQITO_VERSION}")
    try:
        import soneflow as sf
    except ImportError as error:
        raise _Stop(f"soneflow cannot be imported: {error}") from None
    report["versions"]["soneflow"] = getattr(sf, "__version__", None)
    return mq, sf


def _run(report, quiet):
    mq, sf = _imports(report)
    judged, formulas = [], []
    per_category_formula = {c: [] for c in CATEGORIES}
    for name, category, stationary, time_varying in SIGNALS:
        x = make_signal(name)
        entry = report["signals"].setdefault(name, {"category": category, "samples": int(x.size)})
        if stationary:
            entry["stationary"] = _stationary(x, mq, sf, quiet)
            judged.append((category, entry["stationary"]["end_to_end"]))
            formulas.append(entry["stationary"]["formula"])
            per_category_formula[category].append(entry["stationary"]["formula"])
        if time_varying:
            entry["time_varying"] = _time_varying(name, x, mq, sf, quiet)
            judged.append((category, entry["time_varying"][VERDICT_NL_INIT]["trimmed"]))
            for init in NL_INITS:
                formulas.append(entry["time_varying"][init]["formula"])
                per_category_formula[category].append(entry["time_varying"][init]["formula"])
        entry["judged_max_rel_diff"] = _judged_max_rel(entry)
    decision = verdict(judged, formulas)
    for category, results in per_category_formula.items():
        rels = [f["max_rel_diff"] for f in results if f["max_rel_diff"] is not None]
        decision["categories"][category]["formula_max_rel"] = float(np.max(rels)) if rels else None
    return decision


def _judged_max_rel(entry):
    """Largest relative difference over the parts of one signal that decide."""
    parts = []
    if "stationary" in entry:
        parts.append(entry["stationary"]["end_to_end"])
    if "time_varying" in entry:
        parts.append(entry["time_varying"][VERDICT_NL_INIT]["trimmed"])
    rels = [p["max_rel_diff"] for p in parts if p["max_rel_diff"] is not None]
    return float(np.max(rels)) if rels else None


def _plain(value):
    """JSON-safe copy: numpy scalars to Python, non-finite floats to text."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return repr(value)
    return value


def _versions(source):
    versions = {
        "soneflow": None,
        "source": source,
        "mosqito": None,
        "numpy": np.__version__,
        "scipy": None,
        "python": platform.python_version(),
    }
    try:
        versions["scipy"] = importlib.metadata.version("scipy")
    except importlib.metadata.PackageNotFoundError:
        pass
    return versions


def _summary_number(value):
    return f"{value:.3e}" if isinstance(value, float) else "n/a"


def main(argv=None):
    """Run the comparison, write the JSON report and return the exit code."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, help="path of the JSON report")
    parser.add_argument("--source", default=None, help="commit the soneflow wheel was built from")
    args = parser.parse_args(argv)
    out = Path(args.out)
    quiet = _Quiet()
    report = {
        "tool": "compare_sharpness_mosqito",
        "verdict": "STOP",
        "reasons": [],
        "versions": _versions(args.source),
        "rules": RULES,
        "categories": None,
        "violations": None,
        "formula_max_rel": None,
        "signals": {},
    }
    try:
        decision = _run(report, quiet)
        report.update(decision)
        code = 0 if decision["verdict"] == "PASS" else 1
    except _Stop as stop:
        report["verdict"] = "STOP"
        report["reasons"].append(str(stop))
        code = 2
    except Exception as error:  # noqa: BLE001 - still write what was measured
        traceback.print_exc()
        report["verdict"] = "STOP"
        report["reasons"].append(f"unexpected error: {type(error).__name__}: {error}")
        code = 2
    report["mosqito_messages"] = dict(quiet.messages)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(_plain(report), indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(
        f"compare_sharpness_mosqito: {report['verdict']} "
        f"formula_max_rel={_summary_number(report['formula_max_rel'])} "
        f"violations={report['violations'] if report['violations'] is not None else 'n/a'} "
        f"(json: {out})"
    )
    sys.stdout.flush()
    return code


if __name__ == "__main__":
    raise SystemExit(main())
