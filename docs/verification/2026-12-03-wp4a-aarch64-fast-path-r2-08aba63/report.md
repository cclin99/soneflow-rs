# WP4a aarch64 快路徑第二輪獨立驗收

**總判定：PASS。R1、R2、R3、R5 成立；R4 關鍵臂成立（不進總判定）；R6 成立，沒有新的阻擋項。B2：使用者已裁決接受，不改寫成 PASS。**

阻擋項 0。更正項 3（R3 原始 object 相同的說法、public_api 目錄參數、變異結果的歷史性）；停車場維持文末範圍。ISO/資料測試與私有材料檢查均待使用者本人執行；本判定不是 ISO 符合性或全部材料驗收。

驗收者：Astra，獨立於實作者。完成日期 2026-12-03（Asia/Taipei）。固定受驗 SHA `08aba6323ca3c1a291eafa8a9093d4592621c2f3`；前輪 `6d80036dd8ae852b17406bb1c95a436f898abb81`；基準 `48782cd22088a92f9211130e4a7af35ec24a9fe4`。最新契約 BRIEF.md SHA-256 `c2b96231e9cf4c1da082eeab5b4aacc0bf0ae16e2c4a4196bc4c037caacd617e`。判定完全依 BRIEF 第二輪契約與其使用者例外，沒有改門檻、產品碼、既有測試或重測效能。

## R1：B1 封閉，成立

`env_tests.rs:117–140` 的同一個 T4 同時斷言：預設環境 reference 的 `env_fallbacks == 0`、`spec_blocks == 20`；DN 端 `env_fallbacks == 20`、`spec_blocks == 0`；兩端 `frames` 相同。`run_stream_in:41–77` 把 N、phon 轉為 `to_bits()`，並比較 frame index、flags、quality bits。兩端使用同一份有限的 burst/silence、scalar 後端及 quality=true，創建與 push 前重設環境，重設 thread-local 計數器。`numeric_guard/test_env.rs:55–94` 指出預設 FPCR/FPSR=0/0、DN 參照=FPCR_DN/0；FZ 均0、RN與其餘條件相同，唯一差異 DN 不影響這個有限訊號的結果。

計數器足夠證明進入快路徑：`stream/fast.rs:98–100` 在 `advance_block_spec` 緊前記 `on_spec_block`，故20個區塊確實進推測控制器。這不是宣稱20個區塊都成功 swap 或沒有 cold replay；回放本來就是快路徑控制器的一部分。登記要求的是到達快路徑與逐位元結果，沒有要求零回放，因此不缺 swaps/cold_replays 斷言。T3（FZ=1）整段對前輪零差異，既有斷言不變。

CI `run-47115536065.log`：macOS T4 ok 第559行、138 passed 第580行；Ubuntu ARM T4 ok 第7466行、138 passed 第7488行；coverage ARM 第9947／9969行亦相同。x86 Windows 第2356行、Linux 第11544行均151 passed。本機x86不能執行僅aarch64編譯的T4，ARM結論取自所提供CI記錄。

## R2：範圍與註解，成立

恰7檔、22新增/11刪除。四產品檔每一個被替換的行，兩邊均為整行 `//` 或 `///` 註解；總行數相同；以 `git show` 的LF內容移除整行註解後逐檔相同，避免工作樹CRLF干擾。`env_tests.rs` SequenceMatcher僅兩個insert，合計11行（3行說明+8行斷言），零刪改，無新ignore/cfg/early return。T3零差異。tests、benches、FFI、Python、tools、.github、docs、CHANGELOG、workspace及crate manifests/lock、public-api全無差異；Rust/Python凍結hash檔零差異。方法與逐行結果見 `source-review/checks.json`。

README兩語各只改39行，其餘內容（含Measured results 0.3.0整節）不變；新句中英對等，下方表格確實只含Windows x86-64的測量，沒有NEON核心的敘述與程式一致。doc_pairs exit0。新註解對應整數bit判定、D0未推測直接checked、worker/unit資格與TW讀取環境，均與實作一致。NL的讀取受既有 `ctx.qualified && unit_qualified()` 短路控制，因此「once」是合格worker的至多一次，不代表每個不合格worker都讀一次；未見足以造成錯誤使用的新語義。

## R3：沿用x86證據，成立

獨立以 git archive 匯出前輪與候選（限定建置需要的workspace/crate檔），各自新target：`build-r2-prev`、`build-r2-new`。兩個 `cargo bench --manifest-path ... --bench loudness --no-run --locked --offline` exit0；未執行bench。rustc/cargo 1.99.1，rustc LLVM23.1.1；反組譯工具為1.100.0 toolchain的LLVM23.1.5。完整指令、耗時、尾端在commands。

rlib逐函式比對去掉 `.llvm.<數字>`，保留指令operand、分支offset與同名重複body；1130個正規化符號群全部相同，0不同、0僅單側。這套計數包含清理片段，與交辦者1066的取樣方式不同，不把數字硬湊相同。直接讀COFF section bytes比較機器碼及唯讀資料：16個object的 `.text/.rdata` 多重集合均相同，跨所有object的 `.text/.rdata/.data/.xdata/.pdata` 多重集合也全部相同。

**更正 C-R3：**「16個目的檔所有section原序相同，差異只有LLVM hash」在本輪新建產物未完全重現。object00/07有.data區塊分配與section/符號/relocation編號差異，14/16原序比較相同；原結果完整留在 `codegen/R3.json`，沒有把不相同消去。這不是運算差異，連結結果提供直接證據如下。

額外比較前輪真正受測 `build-perf-new`、本輪新建6d80036及08aba63三個loudness.exe：整段 `.text`、`.data`、`.pdata`、`.reloc`逐byte相同；`.text` SHA-256 `f78ed85914a018d632392cd2fbf45f0de2bc227ce05b6834c6d2f13e5b00e43f`。`.rdata`唯一差異限三個debug directory的4-byte timestamp與CodeView的16-byte PDB GUID；僅遮罩這些欄位後三者SHA-256均 `e98e5ae8f7836b926404c46301d4b0f42864d60cf4ac0a85f4f92891f0215007`。原binary hash與遮罩後hash明確分開記錄，沒有宣稱整個exe逐byte相同。

因此本輪不僅有rlib相同，也查到連結後程式碼配置與主要資料相同，**足以支持依使用者例外沿用前輪x86效能證據**。這不保證重跑的牆鐘時間完全一樣（OS負載與量測雜訊仍變動），也不是新的效能測量。B2保留前輪上界1.480570ms對門檻0.897453ms；使用者已裁決接受。詳前輪交付report.md第17、135行，本輪不重新判那一列。

## R4：PB2關鍵臂成立；因果說法有限

基準與候選均設定 RELEASE/BENCH_CODEGEN_UNITS=1，獨立target `build-r2-base-cgu1`、`build-r2-new-cgu1`，兩個建置exit0。447個函式中446個同名body相同、0不同；僅 `fast_x86::push_cold_replay_with_mxcsr_restore` 改名為 `fast::push_cold_replay_with_env_restore`，兩邊17條，對應改名後相同。`codegen/R4.json`保存摘要與唯一差異清單。

可支持「此工具鏈下單一CGU生成的x86函式指令相同」，並支持CGU設定會影響差異的解釋。不能僅由這一臂證明預設16-CGU的哪個來源變動觸發切分，或B2牆鐘差異全部只由切分造成；其他PB2臂本輪未重做，R4不進總判定。未測量效能。

## R5：ARM四格成立

從兩個run各30輪、兩組、old/new的240個 `new/estimates.json` 讀 `median.point_estimate`，未把Criterion的 `base/` 當當輪值；不剔輪。先算後對rounds.csv、summary.json、summary.md。d=new-old，sample SD分母29，SE=SD/√30，上界=d平均+1.699SE，嚴格小於0。CSV零差；JSON摘要最大差僅2.9802322387695312e-8ns（浮點彙總順序）；Markdown所有三位小數結果相符。每格30/30輪新版本較快。

| Runner | Group | old mean ms | new mean ms | d mean ms | SE ms | upper ms | Result |
|---|---|---:|---:|---:|---:|---:|---|
| ubuntu-24.04-arm | stream | 382.614952275 | 205.476797859 | -177.138154416 | 0.272115507 | -176.675830169 | 成立 |
| ubuntu-24.04-arm | batch | 298.305343825 | 203.986874485 | -94.318469340 | 0.356724447 | -93.712394505 | 成立 |
| macos-15 | stream | 407.690984392 | 190.396503628 | -217.294480764 | 4.767495143 | -209.194506516 | 成立 |
| macos-15 | batch | 305.495756922 | 213.197147456 | -92.298609466 | 5.608940404 | -82.769019719 | 成立 |

完整各版分布如下；每格30輪原值、SD與hash見performance/aarch64。

| Runner / group | Side | Mean ms | Sample SD ms | Median ms | Min ms | Max ms |
|---|---|---:|---:|---:|---:|---:|
| ubuntu-24.04-arm / stream | old | 382.614952275 | 1.450507479 | 382.412733125 | 380.271601500 | 385.601549750 |
| ubuntu-24.04-arm / stream | new | 205.476797859 | 0.096242178 | 205.459884924 | 205.353407157 | 205.748994563 |
| ubuntu-24.04-arm / batch | old | 298.305343825 | 1.875714097 | 297.601963167 | 295.809967833 | 303.662591000 |
| ubuntu-24.04-arm / batch | new | 203.986874485 | 0.301840914 | 203.881436219 | 203.416858813 | 204.563554048 |
| macos-15 / stream | old | 407.690984392 | 35.505483578 | 394.748192625 | 368.472750000 | 523.527552000 |
| macos-15 / stream | new | 190.396503628 | 19.101143398 | 184.813143467 | 166.267617825 | 233.057576500 |
| macos-15 / batch | old | 305.495756922 | 31.304576759 | 299.787604125 | 266.091361167 | 388.134520750 |
| macos-15 / batch | new | 213.197147456 | 13.987326691 | 208.713398076 | 195.859684583 | 249.548729167 |

T = macOS串流新版平均 **190.396503628 ms**，小於310ms；依契約交使用者決定WP3是否排在WP4b之前，本輪不改排程。

Ubuntu run47115542875、macOS run47115547642的完整日誌各120個帶timestamp的結果列，逐輪兩bench核對為60次old/new invocation，30輪全為奇數old→new、偶數new→old，時間戳單調且數值與artifact相符。日誌export/build與timed-round環境均記錄完整old `48782cd22088a92f9211130e4a7af35ec24a9fe4`、new `08aba6323ca3c1a291eafa8a9093d4592621c2f3`。`run-order.json`列每輪時間戳/行號與SHA證據；`input-hashes.json`保留每個原始estimates SHA。這是離線核對提供記錄，不是遠端runner即時重建或供應鏈簽章驗證。

## R6：CI與本機閘門，成立

CI JSON的headSha正確、attempt2、17/17 jobs success。不能把未執行的conditional steps算成功。`source-review/ci-jobs.json`逐job完整列skipped：ARM測試略過require AVX2；非Linux ARM測試略過Python hash列印；cbindgen/header檢查僅Ubuntu x86實跑，其他三個FFI略過；FFI C smoke/setup依平台略過。不受這些條件略過影響的資料自由閘門依指定證據確認。

Rust asserted：Ubuntu ARM第7625、coverage ARM第10167行均scalar兩組；Ubuntu x86第11692、arch第6636行均含AVX2四組。Linux Python兩個hash測試PASSED：x86第4310–4311、ARM第8518–8519行；asserted輸出x86第4358/4361、ARM第8566/8569行。contracts第13294行matched111/111；arch第6835–6841行cycles/layers/unruled/unsupported/crap/size/forbid七類PASS；semver第12460行no semver update required。Windows/macOS dump-only不算凍結hash斷言。

本機結果如下，均為本輪實跑，非用CI代替：

| Command record | Exit | Evidence |
|---|---:|---|
| [ lib-default ](commands/lib-default.json) | 0 | 151 passed, 0 failed |
| [ lib-internals ](commands/lib-internals.json) | 0 | 151 passed, 0 failed |
| [ hash-gate ](commands/hash-gate.json) | 0 | 1 passed; scalar/scalar mosqito_tail/avx2/avx2 mosqito_tail asserted |
| [ doc-tests ](commands/doc-tests.json) | 0 | 20 passed, 0 failed |
| [ fmt ](commands/fmt.json) | 0 | no output |
| [ clippy-x86 ](commands/clippy-x86.json) | 0 | finished, no warnings |
| [ clippy-arm ](commands/clippy-arm.json) | 0 | finished, no warnings |
| [ rustdoc ](commands/rustdoc.json) | 0 | generated default-feature docs |
| [ doc-pairs ](commands/doc-pairs.json) | 0 | ok |
| [ public-api ](commands/public-api.json) | 1 | FileNotFoundError: default repo/target path; retained failed invocation |
| [ public-api-explicit-doc-dir ](commands/public-api-explicit-doc-dir.json) | 0 | public_api: ok (266 lines) |
| [ arch-check ](commands/arch-check.json) | 0 | cycles/layers/unruled/unsupported/size/forbid PASS; crap SKIPPED (--skip-crap) |
| [ fnmetrics ](commands/fnmetrics.json) | 0 | over limits: 0 |
| [ docs-redaction ](commands/docs-redaction.json) | 0 | clean |

**更正 C-API：** 原樣 `python tools/public_api.py --check` exit1，因工具硬編碼repo/target/doc而本輪遵守隔離CARGO_TARGET_DIR。使用工具既有 `--doc-dir` 指向本輪剛生成的default-feature rustdoc，exit0/266 lines。保留兩條命令；未修改工具或受驗程式。兩項非閘門診斷亦保留失敗：Win32_Process拒絕存取；read-only查詢誤import有初始化寫入的helper被sandbox拒絕，改直接讀結果即成功。沒有自動審查拒絕後被隱藏的產品動作。

**更正 C-MUT：** 不重跑的範圍理由成立：產品只改註解、測試只新增斷言，舊失敗斷言仍在；在相同突變與穩定執行條件下不會因此削弱偵測。但「只會維持或變好」不能作為任何工具鏈/timeout/unviable結果的無條件保證。前輪兩平台10 caught/0 missed/2 unviable是6d80036的歷史證據（首輪report.md第95行），不是08aba63新跑結果。沒有新測試削弱或產品變動需要本輪重跑的證據；不新增阻擋。

## 停車場與待使用者執行

沿用實作者停車場：nl_unit.rs、shared.rs、emitter.rs、stream/denormal.rs的共用MXCSR用語；numeric_guard nonfinite_mask_bit及batch_checked/tests的用語；BEHAVIOUR-CONTRACTS兩語未說FPCR/FPSR。本輪不修它們，不擴張契約。README固定0.3.0測量段仍有「aarch64尚未量測」歷史用語，與本次新句的時間範圍可再明確化，列文件更正停車場；沒有產品輸出/API錯用的新阻擋。

下列只交使用者本人；本輪未執行、未列舉其測試二進位、未讀資料或官方材料。下列三條指令統一從完整授權repo的根目錄執行。材料檢查另需人工涵蓋改寫程式/換欄名數列/二進位/ZIP。

```powershell
# User only; run all three commands from the authorized full repository root.
cargo test --manifest-path soneflow/Cargo.toml --locked --offline --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```

## 交付完整性與限制

所有快照、target、TEMP/TMP及證據留在指定驗收根；預設cargo home僅作離線快取。repo最後git status空白。未讀repo/docs/verification舊證據；只引用允許的首輪delivery。inputs、inputs2與首輪delivery未寫入。無push、CI觸發、cargo mutants、效能量測或產品修復。

去識別化與最終manifest檢查結果見 `delivery-audit.md`；命令exit/tails在commands。交付只含UTF-8文字、派生統計與hash/差異摘要，不含完整反組譯、binary、ZIP、ISO材料或輸入副本。`.gitattributes`為 `* -text`。MANIFEST.sha256涵蓋處理後全部交付檔，排除清單自身；原始input/rlib/exe SHA仍表示原檔，不是去識別化副本。SUMMARY.md在上層另核對。PASS僅針對第二輪允許的範圍，所有使用者材料閘門維持待執行。

去識別化寫入與最終 `--check --strict` 均 exit 0，輸出 clean；skipped 0、警告 0。逐檔UTF-8及額外格式檢查無未涵蓋檔。MANIFEST於處理後重算並驗證全部檔名及hash；詳delivery-audit.md。
