#!/usr/bin/env python3
"""Summarize Criterion median.point_estimate (ns) per prereg.md Section 2."""
import json
import statistics
import sys
from pathlib import Path

ARMS = [
    ("zwtv_10s_t1/scalar/480000", "zwtv_10s_t1__scalar__480000__estimates.json"),
    ("zwtv_10s_t1/avx2/480000", "zwtv_10s_t1__avx2__480000__estimates.json"),
    ("stream_push_10s_480chunk/scalar", "stream_push_10s_480chunk__scalar__estimates.json"),
    ("stream_push_10s_480chunk/avx2", "stream_push_10s_480chunk__avx2__estimates.json"),
]


def load_median_ns(path: Path) -> float:
    data = json.loads(path.read_text(encoding="utf-8"))
    return float(data["median"]["point_estimate"])


def analyze_batch(batch_dir: Path) -> dict:
    results = []
    noisy = False
    all_formula_pass = True

    for arm_name, fname in ARMS:
        base_vals = [load_median_ns(batch_dir / f"base{i}" / fname) for i in (1, 2, 3)]
        new_vals = [load_median_ns(batch_dir / f"new{i}" / fname) for i in (1, 2, 3)]

        base_med = statistics.median(base_vals)
        new_med = statistics.median(new_vals)
        base_range = max(base_vals) - min(base_vals)
        new_range = max(new_vals) - min(new_vals)
        base_noise = base_range / base_med
        new_noise = new_range / new_med
        diff = new_med - base_med
        limit = max(base_range, new_range)

        arm_noisy = (base_noise > 0.05) or (new_noise > 0.05)
        arm_pass = diff <= limit
        if arm_noisy:
            noisy = True
        if not arm_pass:
            all_formula_pass = False

        results.append({
            "arm": arm_name,
            "base_rounds_ns": base_vals,
            "new_rounds_ns": new_vals,
            "base_median_ns": base_med,
            "new_median_ns": new_med,
            "base_range_ns": base_range,
            "new_range_ns": new_range,
            "base_noise_ratio": base_noise,
            "new_noise_ratio": new_noise,
            "diff_new_minus_base_ns": diff,
            "limit_max_range_ns": limit,
            "formula_pass": arm_pass,
            "noisy": arm_noisy,
        })

    if noisy:
        verdict = "NOISY_RETRY"
    elif all_formula_pass:
        verdict = "PASS"
    else:
        verdict = "FAIL"

    return {"batch": batch_dir.name, "noisy": noisy, "all_formula_pass": all_formula_pass, "verdict": verdict, "arms": results}


def main() -> int:
    batch_dir = Path(sys.argv[1])
    out_json = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    summary = analyze_batch(batch_dir)

    print(f"Batch: {summary['batch']} | noisy={summary['noisy']} | formula_pass={summary['all_formula_pass']} | verdict={summary['verdict']}")
    for a in summary["arms"]:
        print(f"\nArm: {a['arm']}")
        print(f"  base rounds (ns): {[round(x, 3) for x in a['base_rounds_ns']]}")
        print(f"  base median (ns): {a['base_median_ns']:.3f} ({a['base_median_ns']/1e6:.4f} ms) | range: {a['base_range_ns']:.3f} ns ({a['base_range_ns']/1e6:.4f} ms) | range/med: {a['base_noise_ratio']:.6f}")
        print(f"  new  rounds (ns): {[round(x, 3) for x in a['new_rounds_ns']]}")
        print(f"  new  median (ns): {a['new_median_ns']:.3f} ({a['new_median_ns']/1e6:.4f} ms) | range: {a['new_range_ns']:.3f} ns ({a['new_range_ns']/1e6:.4f} ms) | range/med: {a['new_noise_ratio']:.6f}")
        print(f"  new - base  (ns): {a['diff_new_minus_base_ns']:+.3f} ({a['diff_new_minus_base_ns']/1e6:+.4f} ms) <= limit {a['limit_max_range_ns']:.3f} ns ({a['limit_max_range_ns']/1e6:.4f} ms) => {'PASS' if a['formula_pass'] else 'FAIL'} (noisy={a['noisy']})")

    if out_json:
        out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
