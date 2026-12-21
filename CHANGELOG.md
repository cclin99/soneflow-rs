# Changelog

All notable changes to this project will be documented here. The project follows
[Semantic Versioning](https://semver.org/) for public API and ABI changes.

This repository restarts the version series at 0.1.0. Earlier development
happened in a private repository and is not published.

## Unreleased

### Changed

- Sharpness tests now verify the scheduled fault sequence and report the
  first mismatched record field. CI checks that three injected faults trigger
  the expected failures.

## 0.6.0 - 2026-12-13

### Added

- Rust streams can return all 240 specific-loudness samples (sone/Bark)
  alongside each frame, quality record and DIN sharpness value with
  `ZwtvStream::push_with_specific_loudness` and `ZwtvStream::flush_with_specific_loudness`.
  The output is frame-major, with 240 consecutive samples per frame.
  A frame marked `FAULT_FALLBACK` returns positive zeros for all 240 samples.
  Existing Rust calls, the C ABI and Python interfaces are unchanged.

### Changed

- The mixed-worker test now exercises both workers without relying on scheduling
  timing. The assertions for the floating-point environment are unchanged.
- Updated the measured results in both READMEs and added the cost of requesting
  specific loudness from the Rust stream.

## 0.5.0 - 2026-12-11

A NEON backend for aarch64 (Linux, and macOS on Apple Silicon). Because of
it, the automatic output of the time-varying path on aarch64 is no longer bit
for bit that of 0.4.0; see Changed. On x86-64 the output does not change, bit
for bit, and the stationary output does not change on any platform. The
public Rust API only gains `soneflow::simd::neon_available` and
`soneflow::simd::use_neon`; C ABI v1 and the Python interface do not change.
Building from source still requires Rust 1.88 or newer.

### Added

- A NEON backend on aarch64 (Linux, and macOS on Apple Silicon). The
  time-varying third-octave filter bank and nonlinear decay, in batch (fast
  path and checked path) and in the stream, run on NEON when the CPU
  supports it, detected at run time, as they run on AVX2+FMA on x86-64.
  `soneflow::simd::set_force_scalar(true)` forces the scalar backend on
  either architecture.
- `soneflow::simd::neon_available` and `soneflow::simd::use_neon`, the NEON
  counterparts of `avx2_available` and `use_avx2`. The C ABI and the Python
  interface do not change. Building from source still requires Rust 1.88 or
  newer.

### Changed

- On aarch64 the automatic output of the time-varying path is no longer bit
  for bit that of 0.4.0, which computed it on the scalar backend. This
  covers `loudness_zwtv`, `ZwtvProcessor` and `ZwtvStream`, and the
  time-varying and streaming sharpness computed from them, through the Rust
  API, the C ABI and Python.
  - Loudness: on the test signals of `soneflow/tests/simd_parity.rs`, NEON
    differs from scalar within the same tolerances as AVX2 does (relative
    1e-10, absolute 1e-12 for the total loudness, batch and stream, and for
    the specific loudness, batch). This is verified on those test signals
    only, not for every input.
  - Time-varying and streaming sharpness may differ from 0.4.0. There is no
    test of NEON against scalar sharpness within a tolerance.
  - The stationary output (`loudness_zwst`, `sharpness_din_st`) does not
    change: that path has no SIMD kernel.
  - To get the 0.4.0 scalar output back, force the scalar backend through
    the Rust API: `soneflow::simd::set_force_scalar(true)`. The C ABI and
    Python do not expose this switch; they always use the automatic backend.
  - On x86-64 the output does not change, bit for bit.
- Frozen output hashes on Linux aarch64: the Rust hash gate asserts the
  scalar and the NEON hashes of loudness and of sharpness. The Python
  contract hashes for Linux aarch64 now hold the NEON values; the earlier
  scalar values moved to `soneflow/tests/py_contract_dump.rs`, which asserts
  them with the scalar backend forced. macOS still has no frozen values and
  only prints.

### Documentation

- The measured results in the README (both languages) are those of 0.5.0.
  They now include aarch64, measured on the two CI runners
  (`ubuntu-24.04-arm`, `macos-15`): NEON against scalar for the batch (one
  thread and every core) and for the stream, and the Python binding against
  MoSQITo 1.2.1 for speed and agreement.
- The READMEs show badges for the latest release, the licence, the supported
  languages (Rust 1.88+, C ABI, Python 3.9+) and the LISQM listing, and thank
  LISQM for listing soneflow.
- The README (both languages), the crate README, the roadmap (both
  languages), the release checklist (both languages), the package
  description of `soneflow` and the crate documentation describe the NEON
  backend on aarch64. The roadmap lists the NEON kernel as released in
  0.5.0. The release checklist asks for both asserted hash-gate lines on
  Linux aarch64, scalar and NEON.
- The behaviour contracts (both languages) say that the automatic dispatch
  is AVX2 on x86_64 and NEON on aarch64, that sharpness from a signal gives
  the bits of sharpness from a loudness result on the NEON backend as well,
  and list the NEON tests.
- The roadmap (both languages) names 0.5.0 in its current state, scope line
  and execution order, and no longer says that the dispatch call sites are
  inside `#[cfg(target_arch = "x86_64")]`: they are shared by x86_64 and
  aarch64, and only the AVX2 kernel is limited to x86_64. The release
  checklist (both languages) names 0.5.0 in its measured-results step and
  says to refreeze the Python contract constants from the `[auto]` set that
  `py_contract_dump` prints.
- The behaviour contracts (both languages) limit the row on the caller's
  MXCSR to x86-64, and say that the AVX2, NEON and scalar kernels give the
  same result within the tolerances the listed tests assert, on the signals
  of those tests.
- `CONTRIBUTING.md` lists two more known limitations: only x86_64 and
  aarch64 are built and tested, and on another architecture the test code
  does not build; the cross-architecture hash check of the SIMD filter bank
  in `simd_parity.rs` asserts on Linux only. It also notes how to regenerate
  the C header with LF line endings in a Windows working tree with
  `core.autocrlf` on. The code comments of `lanes_valid` state that `upper`
  must be positive and finite, which the function does not assert.
- Code comments and two test assertion messages that named only MXCSR or
  AVX2 now cover aarch64 (FPCR, FPSR, NEON) as well.

### Tools

- CI checks that the workspace builds with the minimum supported Rust
  version, 1.88, on Linux x86-64 and Linux aarch64: all targets, and
  `soneflow` with `internals`.
- CI checks the hand-written test lists (`tools/ci_test_lists.py`): a new
  test file must be listed in a CI command that runs it, and the lists of
  the jobs must agree. Rust and Python binding tests that cannot run in CI
  go into the script's local-only list with their reason; tools tests have
  no local-only option.
- CI checks dependency licences against an allow list of permissive
  licences (`cargo deny`).
- CI downloads artifacts with `actions/download-artifact` v7, which runs on
  Node.js 24.
- CI requires NEON on the aarch64 runners (`REQUIRE_NEON`): a NEON test
  fails there instead of skipping when NEON is missing.
- On Linux aarch64, `hash_gate` and the Python contract tests assert the
  NEON hashes; `py_contract_dump` prints the hashes of the automatic and the
  forced scalar backend, and asserts both on Linux aarch64.
- The benchmarks label the automatic backend `neon` on aarch64 (`avx2` on
  x86-64, `auto_scalar_fallback` on a CPU with neither).
- The behaviour-contract check in CI (`contracts`) covers the NEON contract
  tests, which the aarch64 runners collect.
- `bench-ab.yml`, the manual paired-timing workflow, has two new inputs.
  `new_filter` turns on a two-filter mode: old and new name the same commit,
  which is built once, and the old side runs `filter` while the new side
  runs `new_filter`, each selecting one bench, for example the scalar and
  the SIMD bench of one build. `threads` is `1` (the default, as before) or
  `all`, which leaves `RAYON_NUM_THREADS` unset so that the batch bench uses
  every core of the runner.
- A manual workflow, `compare-mosqito.yml`, builds the Python wheel from a
  given commit on a chosen runner (Linux aarch64, macOS on Apple Silicon or
  Linux x86-64), installs MoSQITo 1.2.1 from its source distribution after
  checking the SHA-256 recorded in `tools/requirements.lock`, and runs
  `tools/compare_mosqito.py` and `tools/compare_sharpness_mosqito.py`. It
  reads nothing under `data/` and gates nothing.
- `Cargo.lock` updates `serde_json` from 1.0.150 to 1.0.157 for
  RUSTSEC-2026-0650. `serde_json` is in no `Cargo.toml`: it comes in
  indirectly through the development dependency `criterion`, so the update
  matters to those who run the benchmarks in this repository. Projects that
  use `soneflow` as a library are not affected: they do not use this
  `Cargo.lock` and do not build its development dependencies.

## 0.4.0 - 2026-12-06

DIN 45692 sharpness, in Rust (batch and stream), through the C ABI and in
Python. On aarch64 (Linux, and macOS on Apple Silicon), batch calls and the
stream take the scalar fast path when the floating-point environment
qualifies; output does not change. Loudness output is bit for bit that of
0.3.0: the frozen output hashes are unchanged, and CI asserts them on Linux
x86-64 and Linux aarch64. The public Rust API, C ABI v1 and the Python
interface only gain additions. Building from source still requires Rust 1.88
or newer.

### Added

- DIN 45692 sharpness, in acum: a DIN 45692 sharpness implementation
  consistent with MoSQITo 1.2.1, computed from the ISO 532-1 specific
  loudness with the DIN 45692 weights at 0.1, 0.2, ..., 24 Bark.
  - Rust batch: `sharpness_din_st` and `sharpness_din_tv` (nonlinear decay
    from zero state) and `.sharpness_din()` on `LoudnessStationary` and
    `LoudnessTimeVarying`. Computing sharpness from a loudness result
    reports invalid input as the new error type `SharpnessInputError`.
  - Rust stream: `ZwtvStream::push_with_sharpness_din` and
    `ZwtvStream::flush_with_sharpness_din` write one sharpness value per
    frame, next to the frames and quality records of `push_with_quality`.
    From the first frame through the flush tail the values are bit for
    bit those of batch time-varying sharpness on the same signal.
  - C ABI: `snf_sharpness_din_st`, `snf_sharpness_din_tv`,
    `snf_stream_push_with_sharpness_din_v1` and
    `snf_stream_flush_with_sharpness_din_v1`.
  - Python: `sharpness_din_st`, `sharpness_din_tv` (with `nl_init`),
    `sharpness_din_from_loudness`, and the stream methods
    `push_with_sharpness_din` and `flush_with_sharpness_din`.
  - A point whose total loudness is below 0.1 sone has sharpness 0, in the
    stationary and the time-varying case, so the output is always finite.
    MoSQITo's stationary sharpness instead follows the formula below
    0.1 sone and is `NaN` at 0 sone.
  - Time-varying sharpness peaks at onsets: the specific loudness in the
    numerator is not weighted over time, while the total loudness in the
    denominator is. This is a property of the model, as in MoSQITo.
  - On targets other than x86-64 and aarch64 the two sharpness stream
    methods return `UnsupportedEnvironment`, as `push_with_quality` does.
- `tools/compare_sharpness_mosqito.py` compares sharpness with MoSQITo
  1.2.1 locally, on generated signals, and writes a JSON report with a
  PASS, FAIL or STOP verdict.
- Two stream benchmarks in `soneflow/benches/loudness.rs`,
  `stream_push_quality_10s_480chunk` and
  `stream_push_sharpness_10s_480chunk`, measure the cost of sharpness over
  `push_with_quality`.

### Changed

- On aarch64 (Linux, and macOS on Apple Silicon), batch calls and the
  stream now take the same scalar fast path as x86-64 when the
  floating-point environment qualifies: round to nearest, every trap
  disabled, the default-NaN and alternate handling modes off (flush-to-zero
  either way). Output is bit for bit unchanged. Any other environment
  still runs on the checked path.
- The first line of the C header `soneflow-ffi/include/soneflow.h` uses `--`
  instead of an em dash (U+2014), so the header is ASCII only. MSVC under the
  CP950 or CP932 code page reported warning C4819 for it, which fails a build
  with `/WX`. The ABI does not change.

### Documentation

- The README (both languages) and the crate README describe DIN 45692
  sharpness; the README and the roadmap describe the aarch64 scalar fast
  path.
- The behaviour contracts have a sharpness section (section 7) with its
  tests, two properties of the model and two limits of the interfaces: the
  Bark positions are computed as `0.1 + (24 - 0.1)*i/239`, not with NumPy's
  `linspace` as in MoSQITo, and Python `sharpness_din_from_loudness` raises
  `TypeError` for an integer `n` outside the range of `float`. The row on how
  often the sharpness stream calls compute the specific loudness says which
  frames count as computed: those whose calculation reaches the slopes stage.
- The README's measured results (speed, agreement with MoSQITo) are those of
  0.4.0, and the agreement section adds DIN 45692 sharpness from
  `tools/compare_sharpness_mosqito.py`.
- The roadmap's current state and execution order cover 0.4.0; the next main
  line is the aarch64 NEON kernel. The release checklist's measured-results
  step names 0.4.0.
- The package descriptions of `soneflow` and of the Python binding
  (`soneflow-py/Cargo.toml` and `pyproject.toml`) and the first sentence of
  the crate README name DIN 45692 sharpness, and `CITATION.cff` names it in
  its title and lists `DIN 45692` and `sharpness` among its keywords.
- `THIRD_PARTY_NOTICES.md` names MoSQITo 1.2.1 as the comparison reference
  for DIN 45692 sharpness too.

### Tools

- Lower the architecture gate's per-file limit on product code lines under
  `zwtv` from 740 to 550.
- Validate bilingual behaviour-contract test references against Rust test
  inventories and executed pytest results merged across CI platforms, rejecting
  missing, ambiguous, or ignored tests. Parameterized executions share one test
  identity while class paths distinguish methods; any skipped case still fails.
  Ambiguity means multiple distinct tests in the same platform and step.
- Check generated coefficient tables with exact structure and integer values
  and a 1e-12 relative tolerance for other coefficients, allowing platform
  math-library rounding while detecting drift.

## 0.3.0 - 2026-12-01

aarch64 (Linux, and macOS on Apple Silicon) now computes, on the checked
scalar path: there is no fast path and no NEON kernel yet. The public API does
not change. On x86-64, under round-to-nearest, output is bit for bit that of
0.2.1 built on the same machine. Building from source requires Rust 1.88 or
newer, declared as `rust-version` in all three crates from 0.3.0 on. Earlier
releases did not declare it: their library already needed Rust 1.87 and their
tests Rust 1.88.

### Changed

- aarch64 (Linux, and macOS on Apple Silicon): the batch functions and the
  stream calls with quality records compute instead of returning
  `UnsupportedEnvironment`. The rounding mode is read from FPCR; outside
  round-to-nearest these calls return `UnsupportedRounding` and
  `UnsupportedRoundingMode`, as on x86-64, and the plain stream calls still
  compute. During `push` and `flush` the stream sets flush-to-zero (FPCR FZ)
  and leaves the caller's FPCR and FPSR as it found them. aarch64 runs on
  the checked scalar path: no fast path, no NEON kernel. Behaviour and
  output on x86-64 are unchanged.
- Python bindings now use PyO3 0.30 and numpy 0.30. PyO3 0.30 itself needs
  Rust 1.85, but the build as a whole needs Rust 1.88 (next item).
- `soneflow`, `soneflow-ffi` and `soneflow-py` declare
  `rust-version = "1.88"`, which covers the libraries and the tests. Since
  0.1.0 the `soneflow` library has called `u64::is_multiple_of` (stable from
  Rust 1.87; with Rust 1.85 it does not compile) and its tests have called
  `<[T]>::as_chunks` (stable from Rust 1.88), so earlier releases needed
  these versions without declaring them.

### Documentation

- The README, roadmap, behaviour contracts and release checklist describe
  aarch64 as computing and covered by CI, and say that macOS has no frozen
  hash values (its hash checks print and assert nothing).
- The README lists, under its current boundaries, when a stream computes the
  cached main loudness factors in its first `push` instead of at creation.
- The release checklist asks for the `pow` relocation check on every release
  `soneflow` rlib, one per feature set built.
- The roadmap now limits soneflow to the Zwicker model (loudness, then
  sharpness) and lists the Sottek hearing model (ECMA-418-2, with roughness
  and fluctuation strength), the plug-in and the panel as separate projects.
- The roadmap's current state and execution order cover 0.3.0; the next main
  line is sharpness and the aarch64 NEON kernel. The release checklist's
  measured-results step names 0.3.0.
- The behaviour contracts name PyO3 0.30's `detach`, not `allow_threads`, as
  the place where the Python binding releases the GIL; no test checks it yet.
- The README quick start and `CONTRIBUTING.md` state the Rust 1.88 minimum.
- The README's measured results are those of 0.3.0 (measured on 2026-12-01,
  x86-64 only). Agreement with MoSQITo 1.2.1 on the synthetic fixtures is the
  same as for 0.2.1.
- The `soneflow` package description says AVX2 on x86-64 and scalar on
  aarch64, and `CITATION.cff` lists `aarch64` among its keywords.

### Tools

- `tools/redact_paths.py` covers more path spellings: UTF-16 files,
  quadruple-backslash paths, UNC shares, driveless and POSIX user homes,
  spaced profile names, encoded file URLs, hyphen-encoded user homes, WSL
  spellings of a drive (`/mnt/<drive>/...`) and drive-root directories whose
  name only starts with a repository name (new placeholder `<WORK_DIR>`). It
  reports files under skipped directories, and CI runs it with `--strict`.
  Paths elsewhere on a workstation are still not recognised and need a
  manual read.
- CI checks dependency advisories, bans and sources (`cargo deny`).
- CI compiles and runs the C smoke test `soneflow-ffi/tests/quality_v1_smoke.c`
  on all four FFI runners (Windows, Linux x86-64, Linux aarch64, macOS).
- CI checks the default-feature Rust API of `soneflow` against the preceding
  release tag with `cargo-semver-checks` 0.51.0.
- `tools/arch_check.py` checks the CRAP limits for every workspace crate, not
  only `soneflow`.
- `tools/fnmetrics.py`, `tools/module_graph.py` and `tools/arch_check.py`
  share one test-code classifier, `tools/rust_source.py`.
- `tools/fnmetrics.py` fails when the analyzer fails, its JSON output for a
  file is missing, or the output cannot be parsed.
- `tools/arch_check.py` checks the diagnostics that cargo-crap reports
  against its metric entries and fails on unmatched product files.
- `tools/arch_check.py` fails when a CRAP rule in `tools/arch_rules.toml`
  lacks a required key.
- `tools/arch_check.py` no longer counts test functions in the CRAP check.

## 0.2.1 - 2026-11-28

Maintenance after 0.2.0. The public API does not change. Under
round-to-nearest, the default floating-point rounding mode, output is bit for
bit that of 0.2.0 built on the same machine.

### Changed

- The main loudness stage computes the factor of its power law that does not
  depend on the input (one per critical band) once per process, under
  round-to-nearest, instead of in every frame. Time-varying loudness
  (`loudness_zwtv`, `ZwtvProcessor`, `ZwtvStream`) spends less time per frame;
  output is unchanged. A stream created under round-to-nearest computes the
  factors when it is created, not in its first `push`.
- Under any other rounding mode, and on targets other than x86_64, where the
  crate cannot read the rounding mode, the factors are computed in every frame
  as before, so these cases do not get faster. Under a rounding mode other
  than round-to-nearest, the output of the legacy `push`/`flush` (the batch
  functions and `push_with_quality` reject such a mode) may now differ from
  0.2.0 in the last bits of the three lowest critical bands: 0.2.0 release
  builds computed some of these factors at compile time, in
  round-to-nearest, and now every factor is computed at run time in the
  current rounding mode. Results computed under such a rounding mode are not
  valid measurements in either version.

### Removed (`internals` only)

- `dsp::sos::onepole`, `tables::N_CRITICAL_BANDS` and `tables::N_BARK_STEPS`
  had no callers. They were reachable only with the `internals` feature, which
  semver does not cover.

### Tests

- `push_and_flush_restore_mxcsr` now compares the whole MXCSR, including the
  six exception-status flags, instead of the control bits only.
- `main_loudness_rounding` calls the main loudness stage first under
  round-toward-zero, then under round-to-nearest, and checks each result bit
  for bit against the values computed at run time in that mode, so that
  cached factors cannot keep the rounding mode of the call that filled them.
  CI runs it in the test and coverage jobs.

### CI and documentation

- CI checks the per-function limits on product code (`tools/fnmetrics.py
  --check`: CC at most 15, at most 80 lines of code).
- `docs/GOLDEN-REGEN-SOP` lists `stream_golden` among the local golden tests
  and, like the README, notes that MoSQITo 1.2.1 needs matplotlib although it
  does not declare it. `CONTRIBUTING.md` lists the known limitations of
  `cargo crap` and `tools/public_api.py`.

## 0.2.0 - 2026-11-27

Output is bit for bit that of 0.1.0 (frozen hashes, Python contract hashes and
scalar/AVX2 parity unchanged), and the measured batch and stream timings are
within 3% of 0.1.0.

### Changed (breaking)

- The public Rust API of `soneflow` is now what the crate root exports, plus
  `soneflow::simd`. The modules `core`, `dsp`, `error`, `tables`,
  `tables_noct`, `zwst` and `zwtv` are no longer public. Everything the
  bindings and the documented workflows use was already re-exported at the
  root and keeps working unchanged (`loudness_zwst`, `loudness_zwtv`,
  `ZwtvProcessor`, `ZwtvStream`, `NlInit`, the error and frame types, ...).
  Code that named an item through its module path, such as
  `soneflow::zwtv::NlInit` or `soneflow::error::SoneflowError`, uses the root
  path instead. The C ABI and the Python module do not change.
- Single pipeline stages (third-octave levels, nonlinear decay, temporal
  weighting, slopes, main loudness, filters and tables), `ParMode` and the
  checked slope functions (`try_calc_slopes*`, `SlopeInputError`) moved to
  `soneflow::internals`, behind the new `internals` feature. It exists for the
  crate's own tests and benches and for research code; it is not covered by
  semver and may change in any release.
- `dsp::filtfilt::decimate(x, q)` became
  `internals::dsp::filtfilt::decimate_with_sos(sections, x, q)`: the filter
  for `q` is chosen by the caller (`internals::tables_noct::CHEBY_SOS`)
  rather than looked up inside the filter module. Results are unchanged.

### Changed

- Internal restructuring for maintainability: the stream push path, the
  batch stages (one file per stage, one control flow for the scalar and AVX2
  nonlinear decay) and the stream filter bank's fast blocks were split or
  merged, and test-only code paths go through hook traits instead of
  `cfg(test)` parameters (except in the batch third-octave stage). No product
  function exceeds cyclomatic complexity 15 or 80 code lines.
- CI can be started by hand on any branch (`workflow_dispatch`).

### Added

- `soneflow/public-api.txt`, the committed list of public items, checked in
  CI by `tools/public_api.py`.
- Documentation for `soneflow::simd` and for the conditions under which the
  legacy `ZwtvStream::push`, `flush` and `reset` panic (`# Panics`).
- Runnable examples (doctests) for `loudness_zwst`, `loudness_zwtv`,
  `zwtv_out_frames`, `ZwtvProcessor`, the `ZwtvStream` lifecycle (push, flush,
  reset, quality records, diagnostics), `sone2phon`, `SoneflowError` and
  `StreamUsageError`; the two crate-level examples now run instead of only
  compiling.
- `docs/BEHAVIOUR-CONTRACTS.md` (and the Chinese version): each promise of the
  library with the tests that guard it, checked in CI by
  `tools/contract_tests.py`.

## 0.1.0 - 2026-11-25

First public release.

### Added

- ISO 532-1:2017 stationary loudness (`loudness_zwst`) and time-varying
  loudness (`loudness_zwtv`, `ZwtvProcessor`): total loudness in sone,
  specific loudness in sone/Bark on 240 Bark steps, free and diffuse field.
- Stateful 48 kHz stream (`ZwtvStream`) on the same 2 ms output grid as the
  batch path, with phon conversion (`sone2phon`), frame index and status
  flags. The Rust hot path does not allocate after construction and does not
  start Rayon.
- Output-grid contract: `ceil(ceil(L/24)/4)` points for `L` samples, point `j`
  at `96j/48000` s, each point determined by the samples up to its time
  (`zwtv_out_frames`).
- AVX2+FMA kernels selected at run time on x86-64, with a scalar fallback;
  scalar and AVX2 results are checked for parity.
- C ABI v1 (`soneflow-ffi`, header `soneflow-ffi/include/soneflow.h`) and a Python
  binding (`soneflow-py`, NumPy arrays, GIL released during batch work).
- Input checks: 48 kHz only, levels above 120 dB in the third-octave bands
  below 300 Hz are rejected in batch and clamped (flagged) in the stream; a
  non-finite sample is an error in batch (`NonFiniteInput`, C ABI code 4) and
  is zeroed and flagged in the stream.
- WAV CLI example with an explicit linear calibration factor to pascals.

### Behaviour that differs from MoSQITo 1.2.1

MoSQITo 1.2.1 is the compatibility baseline (goldens and a direct parity suite
run locally). This crate follows the standard where the two differ:

- The low-frequency DLL correction reaches its last row above the seventh
  threshold (MoSQITo stops one row early).
- The batch nonlinear temporal decay starts from zero state, so a result for a
  signal prefix does not depend on later samples. `NlInit::MosqitoTail`
  reproduces MoSQITo's seed for comparisons only.
- The slope stage follows ISO 532-1 Annex A: no per-frame rounding of the
  total, every band completed, and the core loudness written in the cell where
  a slope ends. Total loudness agrees with MoSQITo within 5e-3 sone on the
  compatibility fixtures; specific loudness differs by up to about 4e-2
  sone/Bark by design.
- The core loudness constants are held in single precision.

### Verification

- CI runs the tests that need no external data on Linux and Windows,
  including bitwise hash gates per platform, scalar/AVX2 parity, streaming
  allocation checks and the C ABI and Python smoke tests.
- MoSQITo golden tests and the ISO 532-1 Annex B tests run locally. Annex B
  files are supplied from your own licensed copy of the standard (see
  `README.md`, "Verification scope").
