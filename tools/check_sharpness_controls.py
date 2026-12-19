"""Require two known faulty versions of the sharpness tests to fail for the right reason.

Run from a native debug build with the default Rust toolchain. Only test sources
in a temporary directory are mutated. Never edit the checkout or accept a build
failure as evidence that a test detected a fault.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("zwtv/stream/sharpness_tests.rs")
PREFIX = "zwtv::stream::sharpness_tests::"
T7 = PREFIX + "t7_sharpness_calls_leave_loudness_unchanged_through_faults"
T9 = PREFIX + "t9_recorder_pairs_each_computed_frame_with_its_write"
NEGATIVE = PREFIX + "controls::t9_rejects_each_record_difference"
TESTS = [T7, T9, NEGATIVE] + [PREFIX + name for name in (
    "t7_clean_runs_reuse_only_identical_bits_in_the_same_table",
    "t7b_only_sharpness_calls_compute_specific_loudness",
    "t9_extreme_inputs_and_the_premises_of_the_overflow_bound",
    "t9_summary_identifies_the_last_bin_and_offers_full_records",
    "t9_summary_counts_fields_then_unpaired_records_using_float_equality",
)]


def change(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"expected one mutation site: {old}")
    return source.replace(old, new)


def duplicate_stage(source):
    return change(source, "for stage in [2, 3, 5] {", "for stage in [2, 3, 3] {")


def omit_sharpness(source):
    return change(source, "actual == expected", """actual.len() == expected.len()
        && actual.iter().zip(expected.iter()).all(|(a, e)|
            SharpnessRecord { s: e.s, ..*a } == *e)""")


def corrupt_record(source):
    return change(source, "let actual = test_stream_hooks::take_sharpness_records();",
                  "let mut actual = test_stream_hooks::take_sharpness_records(); actual[0].s = 5.0;")


def build():
    cmd = ["cargo", "test", "--locked", "--offline", "--lib", "-p", "soneflow",
           "--no-run", "--message-format=json"]
    result = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr + result.stdout[-4000:])
    artifacts = [json.loads(line) for line in result.stdout.splitlines()]
    exe, = [Path(a["executable"]) for a in artifacts if a.get("executable")]
    # Cargo may place every crate in its own output directory. rustc also
    # needs to resolve transitive libraries and procedural macros there.
    directories = {Path(f).parent for a in artifacts for f in a.get("filenames", [])
                   if f.endswith((".rlib", ".so", ".dylib", ".dll"))}
    args = []
    for directory in sorted(directories):
        args.extend(["-L", f"dependency={directory}"])
    for lib in ("thiserror", "rayon", "criterion", "hound"):
        path, = [Path(f) for a in artifacts if a.get("target", {}).get("name") == lib
                 for f in a["filenames"] if f.endswith(".rlib")]
        args.extend(["--extern", f"{lib}={path}"])
    return exe, args


def compile_variant(folder, args, mutation):
    shutil.copytree(ROOT / "soneflow/src", folder / "src")
    source = folder / "src" / SOURCE
    source.write_text(mutation(source.read_text(encoding="utf-8")), encoding="utf-8")
    exe = folder / ("mutant.exe" if os.name == "nt" else "mutant")
    subprocess.run(["rustc", "--test", "src/lib.rs", "--crate-name", "soneflow",
                    "--edition=2021", *args, "-o", str(exe)], cwd=folder, check=True)
    return exe


def check_diagnostic(output, full):
    start = output.find("T9 recorder:")
    if start == -1:
        raise RuntimeError("missing T9 diagnostic")
    body = output[start:].split("\n\n", 1)[0].split("\nnote:", 1)[0]
    actual = "actual: [SharpnessRecord" in body
    expected = "expected: [SharpnessRecord" in body
    if full:
        if not (actual and expected):
            raise RuntimeError("missing full T9 records")
    elif actual or expected or len(body.encode("utf-8")) > 512 or "SONEFLOW_T9_FULL=1" not in body:
        raise RuntimeError("invalid short T9 summary")


def check(exe, tests, failure=None, *, full=False):
    env = os.environ.copy()
    env.pop("SONEFLOW_T9_FULL", None)
    env["RUST_BACKTRACE"] = "0"
    if full:
        env["SONEFLOW_T9_FULL"] = "1"
    result = subprocess.run([str(exe), "--exact", "--test-threads=1", *tests],
                            cwd=exe.parent, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=300)
    if not full:
        print(result.stdout, flush=True)
    outcome = "FAILED" if failure else "ok"
    lines = result.stdout.splitlines()
    if any(lines.count(f"test {name} ... {outcome}") != 1 for name in tests):
        raise RuntimeError(f"missing, skipped or wrong outcome: {tests}")
    passed, failed = (0, 1) if failure else (len(tests), 0)
    summary = f"{passed} passed; {failed} failed; 0 ignored; 0 measured;"
    if (result.returncode != (101 if failure else 0) or summary not in result.stdout
            or (failure and failure not in result.stdout)):
        raise RuntimeError(f"unexpected status or diagnostic: {tests}")
    if tests == [T9] and failure:
        check_diagnostic(result.stdout, full)


def main():
    exe, args = build()
    check(exe, TESTS)
    for mutation, name, reason in (
        (duplicate_stage, T7, "T7 schedule mismatch"),
        (corrupt_record, T9, "record[0].s: actual=5.0 expected=4.0"),
        (omit_sharpness, NEGATIVE, "T9 accepted invalid record[0].s:"),
    ):
        with tempfile.TemporaryDirectory(prefix="sharpness-") as work:
            binary = compile_variant(Path(work), args, mutation)
            check(binary, [name], reason)
            if mutation is corrupt_record:
                check(binary, [name], reason, full=True)
        print("Caught", mutation.__name__, flush=True)


if __name__ == "__main__":
    main()
