# WP3 sharpness: raw ARM performance A/B data (79f414e against 9c0a43b)

This folder holds the artifacts and run logs of two GitHub Actions `bench-ab` runs, as downloaded. The first independent acceptance round (`../2026-12-05-wp3-sharpness-din-79f414e/`) recomputed `performance/aarch64/` from these files; the ARM results are reported only and do not enter the verdict.

| run | runner | old | new |
|---|---|---|---|
| `47457599698` | `macos-15` | `9c0a43b` | `79f414e` |
| `47457603297` | `ubuntu-24.04-arm` | `9c0a43b` | `79f414e` |

- Workflow: `.github/workflows/bench-ab.yml`, dispatched on `main` @ `9c0a43b`; 30 rounds per run in alternating order, `RAYON_NUM_THREADS=1`, filter `stream_push_10s_480chunk/scalar|zwtv_10s_t1/scalar`.
- Each run's `run.log` is the output of `gh run view --log`; `bench-ab-*/` is the artifact: `environment.txt`, `rounds.csv`, `summary.json`, `summary.md` and the Criterion output of every round.
- The paths in the first round's `performance/aarch64/*-rounds.csv` and `recompute.py` are relative to this folder.
- `tools/redact_paths.py` was run before committing and changed 0 files; `MANIFEST.sha256` holds the SHA-256 of the committed files (itself excluded), which are bit-identical to the download.
