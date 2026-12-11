# soneflow 0.5.0 打 tag 前獨立驗收

**總判定：PASS。阻擋項 0；更正項 1（文件口徑，已依優先規則處理）；新停車場項 0。**

受驗 C2：`7630d0d701446c6da8072a751f61ab2b94890299`；基準 `v0.4.0`（`5ea009e`）；CI run `48700122204`。量測 C1：`bb35b66db9eccc9fa0050e19451f0a0da9b8f5fc`，CI `48696230966`。驗收者：GPT-6 Astra；日期：2026-12-11（Asia/Taipei）。

以下 30 項本輪證明項全部成立；只有 E1.9、E2.8、E5.4、E5.5 不在本輪。沒有待環境項。此結論不代替使用者檢查或 tag/release 後續關卡。沒有改受驗內容、交辦檔或 inputs，也沒有 commit/push。

| 項目 | 判定 | 依據 | 證據 |
|---|---|---|---|
| E1.1 | PASS | 三 crate、lock、CFF 為 0.5.0；lock 僅三行版本；0.4.0 殘留逐筆為歷史或對照。 | static-results.json; documentation-audit.md; diff-release-all.txt |
| E1.2 | PASS | 54 句均有證據；Unreleased 空白；serde_json 為 criterion 的 dev 間接依賴。 | changelog-sentence-audit.md; cargo-tree-serde.txt |
| E1.3 | PASS | 62 個原始數值直接捨入比對兩語一致；平台、Q4、重現指令與歷史引用適當。 | readme-number-audit.md; metrics-results.json |
| E1.4 | PASS | ROADMAP 兩語更新版本與狀態；第 15 行未動；doc_pairs 成功。 | documentation-audit.md; doc_pairs.txt |
| E1.5 | PASS | CHECKLIST 兩語為 0.5.0，明列重凍結取 [auto]；同步日期更新。 | documentation-audit.md; doc_pairs.txt |
| E1.6 | PASS | 乙-1 八項含 PF-5 七處完整；修改前後 grep 逐處核對。 | documentation-audit.md; location-grep-0.txt through location-grep-41.txt |
| E1.7 | PASS | P9、P4 已揭露；PC-9 兩檔三處完整；精確限縮文字與產品呼叫點一致。 | documentation-audit.md; location-grep-42.txt through location-grep-47.txt |
| E1.8 | PASS | CRLF/Git Bash 說明已加入；設定與標頭不變。 | documentation-audit.md; diff-cbindgen-unchanged.txt; cbindgen-compare.txt |
| E1.9 | 不在本輪 | tag 與 GitHub release 在驗收後處理。 | ACCEPTANCE-BRIEF.md section 0; inputs/plan-excerpt.md E1.9 |
| E1.10 | PASS | 五個靜態項逐項核對；僅閱讀 SOP，不執行材料測試。 | documentation-audit.md; extra-results.json; changed-files-redaction.txt |
| E2.1 | PASS | Linux x86 Rust 兩種 hash gate asserted；凍結常數未動。 | ci-results.json (job 149697311964:823-824); diff-v040-hashes.txt |
| E2.2 | PASS | ARM test 與 coverage 均 assert scalar/NEON 含 tail；常數未動。 | ci-results.json (149697312015:824-826; 149697311903:931-932); diff-wp4b-hashes.txt |
| E2.3 | PASS | 兩 Linux Python gate asserted；ARM 強制 scalar 舊值斷言成功。 | ci-results.json (149697312112:605-612; 149697312053:606-613; 149697312015:921); diff-v040-hashes.txt |
| E2.4 | PASS | 本機 debug/release Rust 與 C2 wheel Python 凍結 hash 均 asserted。 | hash-debug.txt; hash-release.txt; python-hashes.txt; wheel-build.txt; wheel-loaded.txt; hash-env-confirmation.txt |
| E2.5 | PASS | 兩版本十行合成 fixture MSTAT 順序與內容相同。 | metrics-results.json (MSTAT); metrics-input-references.json |
| E2.6 | PASS | macOS 預期僅 dump；REQUIRE_NEON=1，NEON parity 與其餘 CI 成功。 | ci-results.json (149697311927:870,888,1112-1116; 149697312000:665-672) |
| E2.7 | PASS | 八個改動 Rust 檔去註解後只有三處許可測試字串；產品/建置/工具與 doctest 集合未變。 | static-results.json; post-results.json; e27-supplied.txt; diff-wp4b-link.txt |
| E2.8 | 不在本輪 | 使用者本人於最後證據 commit 執行材料與 parity 檢查。 | ACCEPTANCE-BRIEF.md sections 0,5 |
| E3.1 | PASS | CI 與本機 semver 對 v0.4.0；229 checks passed、0 破壞項。 | semver-local.txt; tool-semver.txt; ci-results.json (149697312002:372-391) |
| E3.2 | PASS | 公開 API 恰 +2/−0；乾淨 default doc target 的清單檢查成功。 | diff-v040-api.txt; public-api-doc.txt; public-api-check.txt; unused-targets-before-build.txt |
| E3.3 | PASS | 標頭與 v0.4.0 相同；cbindgen 0.29.4 本機重產逐位元一致，CI 亦成功。 | diff-v040-api.txt; tool-cbindgen.txt; cbindgen-compare.txt; ci-results.json (149697311931:456-467) |
| E3.4 | PASS | Python 介面不變，Cargo 僅版本；四 runner py 與 164/164 contracts 成功。 | diff-v040-api.txt; static-results.json; ci-results.json (149698906141:251-252) |
| E3.5 | PASS | 兩個 CI MSRV job 與本機兩條 1.88.0 check 成功；初次權限錯誤已放行重試解決。 | msrv-workspace.txt; msrv-internals.txt; msrv-workspace-escalated.txt; msrv-internals-escalated.txt; ci-results.json |
| E4.1 | PASS | 既有四組上界均 ≤ 舊平均 1%；v0.4.0→WP4b→C2 產品碼證據鏈成立。 | metrics-results.json (wp4b); diff-v040-link.txt; diff-wp4b-link.txt; extra-results.json |
| E4.2 | PASS | 四組變動 −2.53%、−4.55%、+1.27%、+0.92%，未觸發 3%；精度未變且登記早於量測。 | readme-number-audit.md; metrics-results.json; source-references.md |
| E4.3 | PASS | A1–A4 各 30 配對且四個 upper < 0；36 個抽樣值與原始 median 一致。 | metrics-results.json; metrics_checks.py; metrics-input-references.json |
| E4.4 | PASS | A5 N=4、A6 N=3；只報告無速度門檻；macOS 超過 5% 雜訊有揭露。 | metrics-results.json; readme-number-audit.md |
| E4.5 | PASS | M1/M2 三條指令均 0，C1 wheel/sdist 正確；Q4 逐 runner 實施。 | metrics-results.json; workflow-c1-source.txt; readme-number-audit.md |
| E5.1 | PASS | C2 19/19 job success；規則與豁免未增加；本機補充檢查全成功。 | ci-results.json; static-results.json; post-results.json; commands.md |
| E5.2 | PASS | 五文件最後一輪 PASS；保留前輪 FAIL 引用，九輪雜湊前後紀錄一致。 | ci-results.json (reviews); inputs/claude-execution-log.md; source-references.md |
| E5.3 | PASS | 本輪 34 列完整、30 項 PASS、4 項不在本輪；雙語報告，阻擋 0。 | report.md; report.en.md; MANIFEST.sha256; delivery/ASTRA-DONE.md |
| E5.4 | 不在本輪 | 證據進庫與進庫後 blob 核對由 Claude 接續。 | ACCEPTANCE-BRIEF.md section 0; inputs/plan-excerpt.md E5.4 |
| E5.5 | 不在本輪 | 使用者執行發版檢查、防毒與工具未涵蓋格式確認。 | ACCEPTANCE-BRIEF.md sections 0,5; inputs/plan-excerpt.md E5.5 |
| E5.6 | PASS | 乾淨 default/internals release 的每份 rlib，目標函式均 20 個 pow 重定位。 | post-results.json; pow-excerpt-default.txt; pow-excerpt-internals.txt; tool-rustc.txt |

證據檔名預設位於 `evidence/`；`commands.md` 與 `source-references.md` 位於本資料夾。inputs 路徑相對於工作區，不是交付副本。CI 引用行號指原始 log，來源 SHA-256 見 source-references。所有執行命令、工作目錄、結束碼與最後輸出另見 commands.md。

## 完整性、環境與範圍

開工先確認 manifest 完整 SHA-256 為 `421fd9dadf159211c7b5b899ac7cbc6da20e38833443140b4893badb79b52b7c`，再驗 3830 檔，無不符、無漏列；完成後重驗一致。交辦檔 SHA-256 為 `39b58d2191699ee6a21ffd7cdf76a918a13cc632d878f818b84170ff2991247b`，初末一致。HEAD、受版控索引與工作樹未變，詳 post-results.json。

本機 Windows x86_64：rustc 1.99.1（58cf8f9c3，LLVM 23.1.1）、Python 3.11.9、maturin 1.14.1、numpy 2.4.6、scipy 1.17.1；後兩者與 lock 相同。建置離線，TEMP/TMP/targets 在工作區；VIRTUAL_ENV 與 HASH_GATE_DUMP_ONLY 未設。一般 target=tc，基線=tb，default 文件=tdoc，pow=tpow-default/tpow-internals，事前不存在後三類目錄。wheel 由 C2 release 建置並裝進指定 venv-py。

依 D-P、D-M，本輪沒有重量效能或突變測試。Linux/ARM/macOS 是對封存原始 CI 紀錄的驗收，不冒稱本機執行。沒有開啟 ISO 官方材料或 data，也沒有執行禁止清單中的任何程式。README Annex B 小節僅用差異確認未改，不審其內容；舊驗收只讀交辦點名的兩輪。

## 條件 1：版本與文件

以 Git blob 比對避免 CRLF 干擾。static-results.json 證明三個 crate 的 0.5.0／rust-version 1.88、workspace Cargo 不變、lock 僅三個 version。documentation-audit.md 列出每筆 0.4.0 殘留（CHANGELOG 歷史段合列）、乙-1 八項的 21 處含兩語位置與 PC-9 三處、P9/P4、CRLF 說明，以及 CHECKLIST 五個靜態項。48 次 git grep 前後輸出結束碼全 0。ROADMAP 第 15 行兩語相同；三對文件 synced=2026-12-11；doc_pairs 結束碼 0。

CHANGELOG 的 54 句對照見 changelog-sentence-audit.md：開頭四項齊、Unreleased 空白、原條目未改變承諾，工具條目整合；cargo tree -i serde_json --offline 結束碼 0，確認 criterion/tinytemplate 的 dev 路徑。README 的 62 個數值比對見 readme-number-audit.md（全數一致），方法、fixture 數量、CPU、Python 3.11.18/3.11.9、共用 runner、日期與 Q4 也逐項核對。英文的「1 thread」在中文為「單執行緒」，不是數值不一致。

三個已揭露差異不阻擋：89.2/89.2 ms 句子明列 WP4b 的 2026-12-10 歷史證據；macOS 整欄 9%–17% 額外提醒沒有改門檻；第三架構限制沒有宣稱未驗證的編譯成功，且 lanes_valid 限於產品呼叫點（CORE_MAX=1e306 或 f64::MAX）符合實際。暫定發版日 2026-12-12 與 CFF 一致，tag 當天可按計畫更新。

## 條件 2：輸出與產品碼相同

C2 Linux x86 job 149697311964:823–824 兩個 gate asserted；ARM test 149697312015:824–826 與 coverage 149697311903:931–932 均含 scalar、tail、NEON；Python Linux x86 149697312112:605–612、ARM 149697312053:606–613 asserted。ARM py_contract_dump 強制 scalar 舊值測試在 test:921 與 coverage:827 成功。hash diff 對 7db3717 為空；v0.4.0 的既有 x86/scalar 常數未動。macOS REQUIRE_NEON=1、hash dump only 與具名 parity 成功，未宣稱凍結 hash。

本機 hash-debug/hash-release 結束碼 0，兩者 scalar/scalar-tail/AVX2/AVX2-tail 與 sharpness scalar/AVX2 全 asserted。C2 wheel pytest 84 passed、結束碼 0；N 零初始 0x14ea93cd3db8ee1e、tail 0x6b9dfe6cb1b8dc0a；尖銳度 stationary 0x53172cb2126f1a2a、time-varying 0xd0585e0a285103ce、tail 0x33e0cf164b92acb9。十行合成 MSTAT 對照完全相同；未執行產生它們的私有程式。

先讀 e27_check.py 再重跑；不單靠其 PASS。獨立列出所有新增/刪除/修改 .rs（八個、全 M），用指定 strip_comments 再去空行/行尾空白：產品碼零差，僅 ignore 理由與兩個 assert 訊息三處許可字串。腳本檢查的工作區/lock/文件 fence 還以獨立 TOML 比對、build.rs/.cargo 檔名盤點及兩組基線/C2 doctest 集合補強：各 29 個相同。tools 不變，ci.yml YAML 解析相同；py_contract_dump 在獨立 test job，未被許可的字串遮蔽。8224c17→7db3717 唯一 Rust 差異為 cfg(test) 模組的 65 行測試；E2.7 前提成立。

腳本審閱（E2.7）：e27_check.py 的 (a) 只以指定產品路徑 numstat 驗證唯一 +65/−0 檔，並不自行證明新增內容屬測試；(b) 列出所有 .rs 狀態、拒絕新增/刪除/重新命名，以基準 Git blob 的 strip_comments 正規化，並限制三個舊行白名單只改單一字串內部、前後程式碼不變；(c) fenced() 只辨識 ///、//! 的三反引號區塊，另拒絕新增行的三反引號及符合五個以上空白模式的新增行文件註解；(d) 解析比對 Cargo/lock、檢查 build.rs/.cargo、tools 不變與 ci.yml YAML 相等。這不是完整 Rust/Markdown 語法或語意證明：區塊文件註解、波浪號 fence、Tab 或其他縮排重整不由 (c) 完整涵蓋，行正規化也不能泛化為任意字面值的語意等價。本輪沒有把這些啟發式當成充分證據：diff-wp4b-link.txt 與 test-only-linkage.txt 確認 +65 在 cfg(test) 連結的測試模組；diff-release-all.txt 已逐段審閱八個 Rust 檔，static-results.json 記錄全部新增/移除的行文件註解與八個 block_doc_present=false，實際改動只有列出的文字和三個簡單測試字串，沒有上述未涵蓋的寫法；post-results.json 又確認兩種 feature 的基線/C2 doctest 集合各 29 項相同。TOML、lock、建置檔與 CI 另有獨立核對。因此這些工具侷限沒有在本受驗差異形成未排除的缺口。

## 條件 3：介面與 MSRV

semver 0.51.0 本機與 CI 都用 v0.4.0、release-type patch，229 checks passed、31 skipped、0 項破壞；skipped 是工具列出的不適用檢查，不是跳過基準。API 恰新增 neon_available/use_neon；先 cargo doc --no-deps --offline 用全新 default-only tdoc，再 public_api --doc-dir ... --check，均 0。C/Python diff 符合門檻；四 runner py 成功，contracts 聚合 164/164。

cbindgen 0.29.4 使用 git cat-file 的原始設定位元，Python subprocess 直接寫 bytes（與 brief 的 shell 原始重導向等價，避免 PowerShell 改碼）；重產與原始標頭 SHA-256 完全一致、結束碼 0。CI ffi Linux 的同一步也完成。

MSRV 初次兩條指令因 rustc 1.88.0 -vV 無法啟動、os error 5、結束碼 101；依 brief 申請放行後，以原指令、相同環境重跑，workspace all-targets 與 internals all-targets 均 0，沒有待環境項。兩個 CI MSRV job 亦 success。原始失敗與重試輸出均保留。

## 條件 4：既有量測紀錄核對

WP4b E3.6 四組數字如下（毫秒，upper=dbar+1.699×SE）：

| Case | old mean (ms) | new mean (ms) | dbar (ms) | SE (ms) | upper (ms) | 1% old (ms) | Result |
|---|---|---|---|---|---|---|---|
| zwtv_10s_t1/scalar/480000 | 181.885347370 | 181.550600659 | -0.334746712 | 0.403553634 | 0.350890913 | 1.818853474 | PASS |
| zwtv_10s_t1/avx2/480000 | 89.241376070 | 89.241373948 | -0.000002122 | 0.152707126 | 0.259447285 | 0.892413761 | PASS |
| stream_push_10s_480chunk/scalar | 173.658433583 | 173.432205524 | -0.226228059 | 0.260691345 | 0.216686536 | 1.736584336 | PASS |
| stream_push_10s_480chunk/avx2 | 73.691571796 | 73.789829521 | 0.098257726 | 0.135066714 | 0.327736073 | 0.736915718 | PASS |

四組全符合 upper ≤ old mean×1%。來源是 2026-12-10-wp4b-neon-8224c17 的 report.zh-TW.md:55、68–77 與 performance/x86/batch-1/analysis/summary.json。該首輪總判定曾因其他項 FAIL，不把它冒稱總 PASS；E3.6 當時是 PASS，第二輪 3a20b3e 報告:3 已總 PASS。v0.4.0→943c6f5 指定產品路徑 diff 空；943c6f5→8224c17 是上述已驗比較；8224c17→7db3717 僅測試；7db3717→C2 由 E2.7 證明產品碼相同。這完整支持歷史 89.2/89.2 ms 引用與本版不重量決定。

| Case | selected raw (ms) | v0.4.0 display (ms) | change (%) |
|---|---|---|---|
| zwtv_10s_t1/scalar/480000 | 178.957052500 | 183.6 | -2.528838508 |
| zwtv_10s_t1/avx2/480000 | 87.335261111 | 91.5 | -4.551627201 |
| stream_push_10s_480chunk/scalar | 174.581010556 | 172.4 | 1.265087329 |
| stream_push_10s_480chunk/avx2 | 74.879370000 | 74.2 | 0.915592992 |

單執行緒 scalar 取三次中位 run 3、AVX2 取 run 1；Python mean 7.612/7.763/7.836 ms 取 run 2。四絆線都未超過 +3%，無須重跑/探針。精度列與 0.4.0 同；sharpness JSON 除 versions 外全同，MSTAT 十行全同。prereg SHA-256=`2691574603348ad21378e34e8343cf8a2bdd910183bcb4df61f837c3198b8ed6` 與紀錄一致；2026-12-11T10:12:16+08:00 早於八個 ARM run 與全部 15 個 x86 started 紀錄。

| Run | scalar mean (ms) | NEON mean (ms) | dbar (ms) | SE (ms) | upper (ms) | ratio | old/new CV (%) |
|---|---|---|---|---|---|---|---|
| a1-48696841796 | 203.575937291 | 116.003835267 | -87.572102023 | 0.074220339 | -87.446001668 | 1.754907 | 0.176/0.323 |
| a2-48696859428 | 205.539152394 | 94.792272374 | -110.746880020 | 0.013223781 | -110.724412817 | 2.168311 | 0.036/0.037 |
| a3-48696877466 | 235.313567391 | 87.112130387 | -148.201437004 | 2.070027450 | -144.684460367 | 2.701272 | 9.471/16.810 |
| a4-48696896196 | 206.533127945 | 72.512996747 | -134.020131198 | 4.861902402 | -125.759759016 | 2.848222 | 14.029/14.310 |
| a5-48696915450 | 69.437808554 | 49.205060949 | -20.232747604 | 0.077531119 | -20.101022233 | 1.411192 | 0.859/1.161 |
| a6-48696934029 | 101.950937812 | 50.423847419 | -51.527090394 | 2.970465644 | -46.480269264 | 2.021879 | 13.560/15.838 |

A1–A4 正式門檻 upper<0 全成立；A5/A6 只報告，沒有套用快慢門檻。每 run 60 行、30 配對齊全，奇偶 old-new/new-old 交替；抽第 1、2、30 輪兩邊共 36 個 estimates.json 的 median.point_estimate 均與 CSV 一致。兩邊 mean/樣本 SD、配對 dbar/樣本 SD/SE/upper、先後分組 dbar 全與 summary 相符。A1/A2/A5 Linux N2 4 核；A3/A4/A6 macOS M1 Virtual 3 核；threads=1 與 all/unset 符合登記，filter、old=new=C1 全從 log/environment 核對。八 run attempt=1、success，提供的執行紀錄沒有被丟棄的正式 run；不把離線紀錄稽核冒稱全站查詢。

文件口徑出入 C1：plan-excerpt:101 寫直接取 summary.json 且不另寫重算腳本，brief E4.3/E4.4 要自行重算（prereg 亦允許獨立重算）。依 brief 第 0 節，正式判定採 plan 的 summary 欄位及同一門檻；另外重算只作核實，未取代統計量或放寬門檻。本輪確認全數相符，因此不影響任何證明項。

M1/M2 的三條指令 exit 0；iterations=30、tail=5、C1 匯出樹建 wheel、安裝 soneflow 0.5.0，sdist SHA-256=`50c0ebdc5102c67cfe4362178ce07d7e6b3211d7cb3e6051082e503ff019f16f` 符合 lock。Linux：soneflow 10.819±0.833 ms、MoSQITo 3.601842±0.011070 s、332.92 倍；macOS：30.070±23.573 ms、4.151652±0.471187 s、138.07 倍。Q4：Linux 全四列同；macOS 響度列與尖銳度前兩列同，公式列 2.834071…e-15 捨入 2.8e-15，README 另列。workflow 無 --check-tables，也無 data/ 讀取步驟。沒有跨機器快慢推論。

## 條件 5：CI、補充檢查與交付

| Job | Job ID | Result |
|---|---|---|
| msrv (ubuntu-24.04-arm) | 149697311547 | success |
| coverage-aarch64 | 149697311903 | success |
| test (macos-15) | 149697311927 | success |
| ffi (ubuntu-latest) | 149697311931 | success |
| ffi (windows-latest) | 149697311932 | success |
| test (ubuntu-latest) | 149697311964 | success |
| py (macos-15) | 149697312000 | success |
| semver | 149697312002 | success |
| tools | 149697312010 | success |
| test (ubuntu-24.04-arm) | 149697312015 | success |
| ffi (ubuntu-24.04-arm) | 149697312025 | success |
| test (windows-latest) | 149697312038 | success |
| py (ubuntu-24.04-arm) | 149697312053 | success |
| msrv (ubuntu-latest) | 149697312054 | success |
| py (windows-latest) | 149697312058 | success |
| py (ubuntu-latest) | 149697312112 | success |
| ffi (macos-15) | 149697312146 | success |
| arch | 149698283644 | success |
| contracts | 149698906141 | success |

C1 與 C2 都 19/19 success；以 ci.yml matrix 展開為 19（contracts 是聚合一個 job，使用四平台輸入）。arch_rules.toml、deny.toml 對 7db3717 差異空，allow/expect 逐檔計數相同。下表是本輪實際本機結果，各命令結束碼 0：

| Command output | Observed result |
|---|---|
| hash-debug.txt | test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.93s |
| hash-release.txt | test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s |
| python-hashes.txt | ============================= 84 passed in 14.26s ============================= |
| lib-default.txt | test result: ok. 201 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 34.37s |
| lib-internals.txt | test result: ok. 201 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 34.41s |
| doc-default.txt | test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 230.12s |
| doc-internals.txt | test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 241.68s |
| example-cli.txt | test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s |
| integration-default.txt | test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.47s; test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.11s; test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.16s; test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 24.93s; test result: ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.47s; test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.39s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.46s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.37s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.77s |
| integration-internals.txt | test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.72s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.49s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.55s; test result: ok. 10 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 3.05s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.38s; test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s |
| ffi-test.txt | test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; test result: ok. 17 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.42s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.04s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.13s; test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s |
| tools-unittest.txt | Ran 324 tests in 10.617s; OK |
| list-tests-unittest.txt | Ran 10 tests in 0.054s; OK |

此外 fmt、default/internals clippy -D warnings、doc_pairs、ci_test_lists、gen_tables、gen_sharpness_weights、public_api 均 0。integration 僅跑 brief 許可的 12+8 個具名目標；FFI test-panic 的裸 cargo test 是 brief 明許。原有兩個 ignored 項分別是手動凍結 dump_py_bitwise_contract_hashes 與 silence_throughput_within_20pct_of_sine；本輪不重凍結或量效能，未強制執行。完整 contracts/arch 用 C2 CI 紀錄，不自行補跑缺 CI 資料的完整模式。

| Review input | Final nonempty line | Verdict |
|---|---|---|
| inputs/reviews/2026-12-11-soneflow-0.5.0-acceptance-brief-review-gemini-4-neon.md | 177 | VERDICT: FAIL |
| inputs/reviews/2026-12-11-soneflow-0.5.0-acceptance-brief-review-r2-gemini-4-neon.md | 77 | VERDICT: PASS |
| inputs/reviews/2026-12-11-soneflow-0.5.0-brief2-review-gemini-4-neon.md | 249 | VERDICT: FAIL |
| inputs/reviews/2026-12-11-soneflow-0.5.0-brief2-review-r2-gemini-4-neon.md | 151 | VERDICT: PASS |
| inputs/reviews/2026-12-11-soneflow-0.5.0-plan-review-gemini-4-neon.md | 173 | VERDICT: FAIL |
| inputs/reviews/2026-12-11-soneflow-0.5.0-plan-review-r2-gemini-4-neon.md | 120 | VERDICT: PASS |
| inputs/reviews/2026-12-11-soneflow-0.5.0-step1a-review-gemini-4-neon.md | 71 | VERDICT: PASS |
| inputs/reviews/2026-12-11-soneflow-0.5.0-step1b-review-gemini-4-neon.md | 114 | VERDICT: FAIL |
| inputs/reviews/2026-12-11-soneflow-0.5.0-step1b-review-r2-gemini-4-neon.md | 81 | VERDICT: PASS |

五份文件最後一輪皆 PASS，前四個早期 FAIL 保留在上表。claude-execution-log.md 對九輪均有 before/after hash 相同紀錄，且列出通過後吸收的更正；這是記錄一致性核對，不宣稱拿到所有受審版本重算 hash，也不評論審查品質。交辦現版填入後續更正與 manifest hash，與受審版不逐位元相同是已揭露安排。

E5.6 以 rustc 1.99.1，在全新兩個 target 分別 release build（0），每份 libsoneflow-*.rlib 執行 llvm-objdump -d -r（0）；init_mp1_table_rn 的 IMAGE_REL_AMD64_REL32 pow 各 20 筆。完整組語輸出與含原始行號的函式摘錄均保留；post-results.json 記錄每份 rlib 的計數。

E5.3 依全部其他本輪證明項已成立及這份完整雙語交付判 PASS，不以未完成項自我替代。交付只有自製 UTF-8 文字/腳本、無二進位、無 inputs 副本；`.gitattributes` 為 `* -text`。去識別化兩次後產生清單，最終 strict 結果記於工作區 delivery/ASTRA-DONE.md，避免破壞清單。工具不依副檔名排除檔案；MANIFEST.sha256 與 .gitattributes 也在 strict 掃描內。另對全部交付檔做 UTF-8 解碼與內容格式檢查；無非 UTF-8、skipped 或警告。

## 發現

| 分類 | 數量 | 內容 |
|---|---|---|
| 阻擋項 | 0 | 無。 |
| 更正項 | 1 | C1：plan 與 brief 統計方法文字出入，已依優先規則處理；建議未來交辦明寫「採 summary 判定，另作核算」。不改受驗文件。 |
| 新停車場項 | 0 | 無新增；D-P/D-M、macOS 無凍結 hash、日期暫定等已決定事項不是新缺口。 |

MSRV 初次環境錯誤已排除，不留為待辦。輔助核對腳本的初稿語法/命令引號錯誤已更正重跑成功，命令記錄保留；不是產品失敗。

## 不在本輪

- E1.9：附註 tag、GitHub release、Latest、無附件、最後 commit CI 與允許差異核對。
- E2.8：使用者在含驗收證據的最後 commit 上執行材料與 parity 測試。
- E5.4：Claude 將證據進庫，再逐檔核對 Git blob 與 manifest。
- E5.5：使用者發版檢查、防毒、工具未涵蓋格式；Claude 提供最後差異的路徑/大小/hash 清單。

## 待使用者執行

以下只列指令，未執行。在使用者具有合法材料的原始 repo、含本輪證據的最後 commit 上執行；AI 不開啟材料測試 log。

```text
cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
python -m pytest soneflow-py/tests/test_parity_mosqito.py -v
python private/tools/iso_material_check.py --check
```

防毒：在防毒正常開啟的環境建置，掃描 release DLL／靜態庫與 wheel；記錄防毒產品/版本、產物 SHA-256、建置與掃描指令及結果。另確認工具看不到的格式與 Claude 的最後路徑/大小/hash 清單。

## 無法判斷

- 無法判斷（環境）：0。
- 無法判斷（非環境）：0。
- 本輪沒有任何未完成、以其他項代替或未經同意豁免的證明項。
