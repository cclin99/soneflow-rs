The two preserved folders contain 21 `*-mutation.diff` files: 7 from round 1 and 14 from round 2. Three additional round-1 empty-file cases are in mutations.json without diff files. All 24 were independently replayed. The old nine-row round-1 ledger omits the separately preserved canary-r6-minimal-echo diff; nine plus fourteen explains the brief's 23, but this delivery includes that extra stored case as well.

Every actual diff was applied to the identical archived ci.yml baseline. Empty-file metadata is not a valid git addition patch, so each listed empty file was created explicitly before checking and removed afterward. No prior evidence was edited. All cases expected nonzero; no stored positive-control mutation was found. Results: 24/24 exit 1 or 2.

- replay-r1-canary-duplicate: exit 1; source docs\verification\2026-12-06-ci-guards-stage1-0608a70\canary-duplicate-mutation.diff
- replay-r1-canary-echo-pytest: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-0608a70\canary-echo-pytest-mutation.diff
- replay-r1-canary-echo-unittest: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-0608a70\canary-echo-unittest-mutation.diff
- replay-r1-canary-parse: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-0608a70\canary-parse-mutation.diff
- replay-r1-canary-r3: exit 1; source docs\verification\2026-12-06-ci-guards-stage1-0608a70\canary-r3-mutation.diff
- replay-r1-canary-r4: exit 1; source docs\verification\2026-12-06-ci-guards-stage1-0608a70\canary-r4-mutation.diff
- replay-r1-canary-r6-minimal-echo: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-0608a70\canary-r6-minimal-echo-mutation.diff
- replay-r2-control-duplicate: exit 1; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\control-duplicate-mutation.diff
- replay-r2-control-parse: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\control-parse-mutation.diff
- replay-r2-control-r1: exit 1; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\control-r1-mutation.diff
- replay-r2-control-r3: exit 1; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\control-r3-mutation.diff
- replay-r2-control-r6: exit 1; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\control-r6-mutation.diff
- replay-r2-d1-and-before: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\d1-and-before-mutation.diff
- replay-r2-d1-and-tail-pytest: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\d1-and-tail-pytest-mutation.diff
- replay-r2-d1-semicolon-tail: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\d1-semicolon-tail-mutation.diff
- replay-r2-d2-quoted-job-continue: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\d2-quoted-job-continue-mutation.diff
- replay-r2-d2-quoted-step-if: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\d2-quoted-step-if-mutation.diff
- replay-r2-d2-spaced-job-if: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\d2-spaced-job-if-mutation.diff
- replay-r2-replay-canary-echo-pytest: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\replay-canary-echo-pytest-mutation.diff
- replay-r2-replay-canary-echo-unittest: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\replay-canary-echo-unittest-mutation.diff
- replay-r2-replay-canary-r6-minimal-echo: exit 2; source docs\verification\2026-12-06-ci-guards-stage1-r2-127633a\replay-canary-r6-minimal-echo-mutation.diff
- replay-r1-canary-r1: exit 1; source round1/mutations.json
- replay-r1-canary-r6: exit 1; source round1/mutations.json
- replay-r1-canary-r7: exit 1; source round1/mutations.json
