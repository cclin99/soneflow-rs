# Supplemental remote probe verification

Checked 2026-11-29 (Asia/Taipei), read-only through GitHub connector. This is inspection of historical runs, not new test execution. Original log line numbers below refer to the decoded job logs returned by the connector. Only selected synthetic-test summaries and timing lines are retained; these extracts are not byte-identical copies of full logs.

Fixed product baseline: a14d86b33610be835c9f02cb58fae46e59965672.
Current documentation branch HEAD: b1f2106a9580efcdd36dee84120cd0c26eb1430a.
Read-only git diff between them lists only CHANGELOG.md, README.md, README.zh-TW.md, docs/ROADMAP.md, docs/ROADMAP.zh-TW.md. No product or CI differences. Existing .gitignore change was not modified.

P1 commit a52bca5c144997a7a81bb95f3c5e0eb0b44506f5 adds only .github/workflows/probe-aarch64.yml.
P2 commit 2d51556c1bdcfd5a8ed2d928b18ad17e47ce2df3 changes the workflow and five product/test files on the probe branch; not merged by this review. P2 fetched job logs identify that commit.

## Run 46155701767

Source: https://github.com/cclin99/soneflow-rs/actions/runs/46155701767

- test (ubuntu-24.04-arm): failure (job 141011754204)
- py (ubuntu-24.04-arm): failure (job 141011754462)
- test (macos-15): failure (job 141011754463)
- ffi (macos-15): failure (job 141011754500)
- bench (ubuntu-24.04-arm): failure (job 141011754542)
- py (macos-15): failure (job 141011754589)
- bench (ubuntu-latest): success (job 141011754593)
- bench (macos-15): failure (job 141011754612)
- ffi (ubuntu-24.04-arm): failure (job 141011754686)

## Run 46157719228

Source: https://github.com/cclin99/soneflow-rs/actions/runs/46157719228

- test (macos-15): success (job 141017935114)
- bench (macos-15): success (job 141017935312)
- py (ubuntu-24.04-arm): failure (job 141017935383)
- py (macos-15): success (job 141017935385)
- ffi (ubuntu-24.04-arm): success (job 141017935391)
- ffi (macos-15): success (job 141017935426)
- bench (ubuntu-latest): success (job 141017935448)
- bench (ubuntu-24.04-arm): success (job 141017935470)
- test (ubuntu-24.04-arm): success (job 141017935754)

## Evidence limits

- P2 workflow omits Clippy. SIMD parity on ARM has zero executed tests because the probe gates the test file to x86_64. Green jobs do not establish NEON or ARM environment-contract acceptance.
- macOS hash values were dump-only in effect because no frozen macOS values exist. A step called asserting does not change that code behavior.
- Console timing center estimates match the plan's rough ranges. The console alone does not establish that they are medians; no Criterion estimates artifact was inspected. The scalar and automatic-fallback timing runs are both scalar on ARM.
- 64-track CPU occupancy is an extrapolation of throughput, not a measured 64-track callback deadline.
- No ISO-material checker or restricted tests were run by this review. The historical workflow explicitly skips CSV-backed validator cases.

## Selected P2 log lines

### Job 141017935312

Source: https://github.com/cclin99/soneflow-rs/actions/runs/46157719228/job/141017935312

```text
L377: 2026-11-28T15:02:32.7816150Z Apple M1 (Virtual)
L584: 2026-11-28T15:03:19.7436150Z                         time:   [128.43 ms 133.71 ms 141.47 ms]
L595: 2026-11-28T15:03:28.8807220Z                         time:   [127.12 ms 134.60 ms 143.67 ms]
L605: 2026-11-28T15:03:38.6526060Z                         time:   [381.36 ms 396.89 ms 414.47 ms]
L613: 2026-11-28T15:03:48.2409400Z                         time:   [371.91 ms 387.93 ms 403.84 ms]
L713: 2026-11-28T15:03:59.7509140Z                         time:   [277.27 ms 285.69 ms 294.08 ms]
L720: 2026-11-28T15:04:11.5423310Z                         time:   [267.78 ms 278.18 ms 289.30 ms]
```

### Job 141017935470

Source: https://github.com/cclin99/soneflow-rs/actions/runs/46157719228/job/141017935470

```text
L380: 2026-11-28T15:02:30.0797407Z Model name:                              Neoverse-N2
L616: 2026-11-28T15:03:01.8318726Z                         time:   [94.832 ms 95.105 ms 95.674 ms]
L625: 2026-11-28T15:03:14.5203118Z                         time:   [94.536 ms 94.924 ms 95.276 ms]
L635: 2026-11-28T15:03:24.6103742Z                         time:   [399.75 ms 400.62 ms 401.42 ms]
L641: 2026-11-28T15:03:34.5173929Z                         time:   [397.83 ms 399.35 ms 400.99 ms]
L741: 2026-11-28T15:03:43.6224302Z                         time:   [303.24 ms 303.91 ms 304.57 ms]
L748: 2026-11-28T15:03:54.5908656Z                         time:   [301.20 ms 301.41 ms 301.63 ms]
```

### Job 141017935448

Source: https://github.com/cclin99/soneflow-rs/actions/runs/46157719228/job/141017935448

```text
L386: 2026-11-28T15:02:31.7480855Z Model name:                              INTEL(R) XEON(R) PLATINUM 8573C
L446: 2026-11-28T15:02:47.1084437Z                         time:   [89.934 ms 90.780 ms 91.658 ms]
L455: 2026-11-28T15:02:57.5661099Z zwtv_10s_t4/avx2/480000 time:   [46.942 ms 47.297 ms 47.537 ms]
L466: 2026-11-28T15:03:10.3284749Z                         time:   [185.31 ms 185.50 ms 185.81 ms]
L475: 2026-11-28T15:03:19.7703680Z                         time:   [64.720 ms 65.118 ms 65.667 ms]
L499: 2026-11-28T15:03:29.1694330Z                         time:   [219.95 ms 220.15 ms 220.37 ms]
L506: 2026-11-28T15:03:42.9936742Z zwtv_10s_t1/avx2/480000 time:   [87.483 ms 87.761 ms 88.140 ms]
```

### Job 141017935383

Source: https://github.com/cclin99/soneflow-rs/actions/runs/46157719228/job/141017935383

```text
L781: 2026-11-28T15:02:58.2964904Z ========================= 2 failed, 45 passed in 1.25s =========================
```

### Job 141017935114

Source: https://github.com/cclin99/soneflow-rs/actions/runs/46157719228/job/141017935114

```text
L409: 2026-11-28T15:02:32.2158280Z Apple M1 (Virtual)
L923: 2026-11-28T15:03:08.0936420Z test result: ok. 115 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 15.87s
L1284: 2026-11-28T15:03:32.4877700Z test result: ok. 115 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 22.01s
L1407: 2026-11-28T15:03:36.2942480Z test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.89s
L1503: 2026-11-28T15:03:39.8822480Z test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.21s
L1651: 2026-11-28T15:03:45.4003970Z scalar: n=0xad804e7f580ccdb5 spec=0x047b421059a7402d time=0xf076bcb342595537
L1653: 2026-11-28T15:03:45.4105890Z scalar mosqito_tail: n=0xab4ac9f07afb11c2 spec=0x31c23e22b8159487 time=0xf076bcb342595537
L1656: 2026-11-28T15:03:45.4207770Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.65s
L1758: 2026-11-28T15:03:46.2308970Z scalar: n=0xad804e7f580ccdb5 spec=0x047b421059a7402d time=0xf076bcb342595537
L1760: 2026-11-28T15:03:46.2399700Z scalar mosqito_tail: n=0xab4ac9f07afb11c2 spec=0x31c23e22b8159487 time=0xf076bcb342595537
L1763: 2026-11-28T15:03:46.2479280Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.69s
L1876: 2026-11-28T15:03:48.5284290Z test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.19s
L1885: 2026-11-28T15:03:48.5796580Z test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s
L1898: 2026-11-28T15:03:55.5288440Z test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 6.92s
L1912: 2026-11-28T15:05:08.7501000Z test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 73.19s
L1919: 2026-11-28T15:05:08.7593200Z test result: ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s
L1927: 2026-11-28T15:05:08.7743710Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s
L1934: 2026-11-28T15:05:09.9127760Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.13s
L1941: 2026-11-28T15:05:11.5292290Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.58s
L1947: 2026-11-28T15:05:12.5120040Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.98s
L2058: 2026-11-28T15:05:15.6676810Z test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.09s
L2064: 2026-11-28T15:05:27.9612090Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 12.28s
L2077: 2026-11-28T15:05:31.2701100Z test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.29s
L2085: 2026-11-28T15:05:31.2763140Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
L2090: 2026-11-28T15:05:31.3126850Z test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
L2106: 2026-11-28T15:05:41.4731990Z test result: ok. 9 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 10.17s
L2112: 2026-11-28T15:05:42.8397400Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.37s
L2121: 2026-11-28T15:05:42.8648530Z test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s
L2241: 2026-11-28T15:05:43.8959210Z test result: ok. 18 passed; 0 failed; 0 ignored; 0 measured; 6 filtered out; finished in 0.01s
L2349: 2026-11-28T15:05:44.2670810Z test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

### Job 141017935754

Source: https://github.com/cclin99/soneflow-rs/actions/runs/46157719228/job/141017935754

```text
L413: 2026-11-28T15:02:32.2515419Z Model name:                              Neoverse-N2
L959: 2026-11-28T15:03:09.8368602Z test result: ok. 115 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 24.74s
L1321: 2026-11-28T15:03:35.6475605Z test result: ok. 115 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 24.01s
L1445: 2026-11-28T15:03:37.9891206Z test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.58s
L1541: 2026-11-28T15:03:40.4232030Z test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.60s
L1692: 2026-11-28T15:03:44.7258302Z scalar: n=0x924db9f750987806 spec=0x703fab1a5ecb2d74 time=0xf076bcb342595537
L1693: 2026-11-28T15:03:44.7258871Z scalar mosqito_tail: n=0xcc54d94d2033a5ea spec=0x4dcb1dda99efd42e time=0xf076bcb342595537
L1698: 2026-11-28T15:03:44.7260728Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.56s
L1800: 2026-11-28T15:03:45.3078196Z scalar: n=0x924db9f750987806 spec=0x703fab1a5ecb2d74 time=0xf076bcb342595537
L1801: 2026-11-28T15:03:45.3079005Z scalar mosqito_tail: n=0xcc54d94d2033a5ea spec=0x4dcb1dda99efd42e time=0xf076bcb342595537
L1805: 2026-11-28T15:03:45.3080908Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.53s
L1918: 2026-11-28T15:03:47.7988737Z test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.46s
L1927: 2026-11-28T15:03:47.8534728Z test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s
L1939: 2026-11-28T15:03:56.2237783Z test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 8.37s
L1953: 2026-11-28T15:05:32.7057029Z test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 96.48s
L1961: 2026-11-28T15:05:32.7078148Z test result: ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s
L1968: 2026-11-28T15:05:32.7091019Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
L1975: 2026-11-28T15:05:34.1572751Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.45s
L1982: 2026-11-28T15:05:36.1756753Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.02s
L1989: 2026-11-28T15:05:37.6182308Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.44s
L2100: 2026-11-28T15:05:38.6449411Z test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.09s
L2107: 2026-11-28T15:05:49.9144769Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 11.27s
L2119: 2026-11-28T15:05:53.4512598Z test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.54s
L2126: 2026-11-28T15:05:53.4533467Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
L2132: 2026-11-28T15:05:53.4544252Z test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
L2148: 2026-11-28T15:06:05.3359519Z test result: ok. 9 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 11.88s
L2155: 2026-11-28T15:06:07.0663735Z test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.73s
L2164: 2026-11-28T15:06:07.0805200Z test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s
L2285: 2026-11-28T15:06:07.5967262Z test result: ok. 18 passed; 0 failed; 0 ignored; 0 measured; 6 filtered out; finished in 0.00s
L2394: 2026-11-28T15:06:07.9393542Z test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

