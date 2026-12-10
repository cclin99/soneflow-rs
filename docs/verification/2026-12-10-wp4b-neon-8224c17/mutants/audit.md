# Mutation audit / 變異測試稽核

First run48444368127: 60 caught,28 missed,4 unviable,0 timeout. All four unmutated baselines Success. Second run48549374876:26/26 caught, four baselines Success, exact G3-missed-26 scope; no timeout. Original outcomes and predictions are joined in outcomes-and-predictions.json; g3b_compare rerun exit0 confirms26 matches/0 mismatches. First-round prediction differences remain recorded, not rewritten as successes.

43 first-round lib-only mutants: 1–21 failed lib tests each, total228 failures,33 distinct catching tests; each has21 integration binaries/87 passed and hash_gate1 passed. Second26:1–4 failures each,total44,9 catching lane_path_tests,21/87 integration passed and hash_gate1 passed. Both accepted by user in main plan§13 (69 total). All42 catching names are newly checked ...ok in C* final ARMtest and coverage, not borrowed from deedc3d. P1–P4 recount JSON retains individual failures/integration/hash checks. 69 個僅由 lib 抓到的結果已獲授權接受，不宣稱整合層有第二道防線。

Two equivalents: #7 neon_available->true is unchanged on the tested ARM NEON baseline; #44 nonfinite_acc signed <0 to <=0 differs only at zero, but a processed chunk ORs nonfinite_mask_bit >=0x0010000000000000, so acc cannot be zero; n=0 does not enter this fast path. Equivalence is scoped to the accepted mutation domain. 四個 unviable 保持獨立分類，未冒充 caught。

Probe dcec2e0 differs from C* in exactly12 unsafe-fn visibility signatures plus disposable workflow/list files. Each source change matches visibility.patch exactly; C* itself is not patched. 03e2d6c..C* changes only541-line lane_path_tests plus two cfg(test) module lines. No product fix made by this verifier.
