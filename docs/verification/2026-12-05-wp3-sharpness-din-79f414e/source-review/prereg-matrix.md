# Preregistered cells / 事前登記逐格證據

The evidence names below are relative to this delivery. Source construction review supplements executed assertions; dump-only output is never treated as an asserted frozen hash.

| Cell | Result | Evidence and boundary |
|---|---|---|
| 1 | PASS | commands/hash: existing Windows scalar/AVX2 × Zero/MosqitoTail asserted, old constants unchanged. |
| 2 | PASS | commands/hash: frozen sharpness st/tv/tail asserted for scalar and AVX2. |
| 3 | PASS | ci-current-summary: Ubuntu x86 test and arch jobs assert both existing and sharpness hashes including AVX2; freeze provenance reviewed. |
| 4 | PASS | ci-current-summary: Ubuntu ARM test and coverage-aarch64 assert scalar hashes; old constants unchanged. |
| 5 | DUMP ONLY | Windows/macOS CI dumps intentionally excluded from frozen-hash acceptance evidence. Local Windows assertion and macOS cells 7–12 provide their separate evidence. |
| 6 | PASS | Linux x86 and ARM Python existing N hashes asserted for both initialization modes, test files unchanged. |
| 7 | PASS | Local integration and all four CI platforms execute T5, one test each with backend assertion labels. |
| 8 | PASS | Local lib/integration and four CI platforms execute T6 integration plus five crate tests; macOS 6 actual tests. |
| 9 | PASS | T7 actual assertions compare entire frames and quality/diagnostics through injected faults and recovery; all four CI platforms. |
| 10 | PASS (tested scope) | T7b actual counter assertion on clean computed frames on all four platforms. Qualification correction: tainted zero fallback bypasses calculation; see review.md and reports. |
| 11 | PASS | Six T11 Rust/C assertions and both native C smoke programs on four CI platforms; local MSVC smoke also exit 0. |
| 12 | PASS | 37 expanded sharpness Python cases each platform; Linux frozen S hashes asserted, local Windows matches independently executed Rust dump. macOS frozen hash is dump only; functional assertions and source construction supplement it. |
| 13 | PASS | test-collection-comparison.json: lib 151→186 each feature, integration 81→83, Python 47→84, tools 209→244; removed names 0. Both current x86 CI lib name sets include all 151 old names. Existing assertion changes separately reviewed. |
| 14 | PENDING USER | Prohibited ISO-material tests were not read or executed; report U contains commands for the user. |

CI evidence: source-review/ci-current-summary.json, macos-prereg-cells.json and freeze excerpts. Local exact commands, exits and tails: commands/. Cell 5 and cell 14 are not counted as passed asserted tests.
