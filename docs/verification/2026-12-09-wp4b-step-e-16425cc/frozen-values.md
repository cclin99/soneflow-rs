# V2 Frozen-value comparison

| Item | Source | Value | Result |
|---|---|---|---|
| EXPECTED_NEON | neon: | 0x4d03ad33f1b83dcf, 0x1f03d0e7af6dd0da, 0xf076bcb342595537 | PASS |
| EXPECTED_NEON_MOSQITO_TAIL | neon mosqito_tail: | 0x3ddcf3034b61da04, 0x1eaa3bce1557cde, 0xf076bcb342595537 | PASS |
| EXPECTED_SHARPNESS_NEON | sharpness neon: | 0x286a120386410eec, 0x43764069325e0d74, 0x5cc12bd5f92825d5 | PASS |
| N_HASHES[(linux,aarch64)] and NEON_N | CI py-contract dump; Python assertion failure excerpt | 0x903a8cd5d00e13d, 0xd6208c5d3656eecb | PASS |
| S_HASHES[(linux,aarch64)] and NEON_S | CI py-contract dump; Python assertion failure excerpt | 0x53172cb2126f1a2a, 0xf4f4b11b38c76cc, 0xbafea9a5fe24ca9b | PASS |

Both debug and release + llvm-cov excerpt occurrences match all three Rust NEON tuples. These are supplied CI excerpts, not newly fetched CI logs. All non-NEON Rust tuples and all non-Linux-aarch64 Python keys are unchanged. Tuple order: Rust (n, spec, time), sharpness (st, tv, tv_tail), Python N (zero, mosqito_tail). New NEON literals are independent of AVX2 constants.

Old scalar Python tuples are preserved as SCALAR_N and SCALAR_S inside the Linux-aarch64 test:
- SCALAR_N: 0xe620694f2130d45b, 0xe234c0d052d7e3bd
- SCALAR_S: 0x53172cb2126f1a2a, 0x61a606992b5baf90, 0x930c85e500fee486
