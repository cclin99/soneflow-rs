## 6. 效能的事前登記（使用者 2026-12-12 確認；另存成登記檔，量之前凍結）

登記檔：`private/briefs/2026-12-12-soneflow-0.6.0-prereg.md`，內容是本節定稿加上兩臂的 commit。第一輪正式量測之前記下它的 SHA-256，量完不改；驗收交辦附上它。

本機兩列的共同規則（沿用 WP3 第 7 節與 WP4b 的 E3.6）：

- 30 輪，每輪兩臂各跑一次；奇數輪先舊後新（B 列：先關後開），偶數輪對調。
- 兩臂各自 `git archive` 匯出、各建一次，輪與輪之間不編譯；兩臂一致設 `CARGO_PROFILE_BENCH_CODEGEN_UNITS=1` 與 `RAYON_NUM_THREADS=1`。 舊、新使用不同的 `CARGO_TARGET_DIR`，記錄來源 SHA、工具鏈、設定、執行檔 SHA-256。B 的開關兩臂共用同一候選執行檔。每列、輪次、臂及 B 後端分開保存 Criterion 結果，核對命中名稱和數量。
- 每輪取 Criterion `estimates.json` 的 `median.point_estimate`，每輪的估計各自保留、不覆寫。
- A 列：`dᵢ = 新ᵢ − 舊ᵢ`，`d̄` 是算術平均，`s_d` 是樣本標準差（分母 29），`SE = s_d / √30`。B 列：`rᵢ = 開ᵢ ÷ 關ᵢ`，`r̄`、`SE_r` 同樣算法。單側 `t = 1.699`。30 輪全算，不剔除。
- 先看式子，成立就過。不成立時才看雜訊，雜訊太大屬無法判斷，可整批重量一次，以一次為限。A 列的「太大」是 `1.699·SE` 大於舊版平均的 1%；B 列是 `1.699·SE_r` 大於 0.01。 重量單位是各判定組的完整 30 對（使用者 2026-12-12 確認：只重量那一組）。未過且雜訊未超標即 FAIL，不重試。未過且雜訊超標的組才重跑完整 30 對一次，其他組保留原判。兩批證據都留，第二批單獨依同式判定，不合併、不擇優；仍未過且雜訊超標則 BLOCKED，停止並回報。
- 分析另輸出依先後順序分組的結果：A 列是先舊、先新兩組各自的平均差；B 列是先關、先開兩組各自的平均比值。
- 量之前確認機器閒置並記下程序清單；只在前景量。

| 列 | 機器 | 兩臂 | 每一臂的 Criterion filter | 通過的式子 |
|---|---|---|---|---|
| A 既有路徑不退步（E3.1） | 發版量測用的本機 Windows x86-64 | 舊 `77729f1`、新候選 commit | `zwtv_10s_t1\|stream_push_10s_480chunk\|stream_push_quality_10s_480chunk\|stream_push_sharpness_10s_480chunk`（實際傳入的是 `\|` 不帶反斜線）；選到八個 bench：`zwtv_10s_t1/scalar/480000`、`zwtv_10s_t1/avx2/480000`，以及三個串流組各自的 `/scalar`、`/avx2` | 八組各自 `d̄ + 1.699·SE ≤ 舊版平均的 1%` |
| B 開 240 點的成本（E3.2） | 同上 | 同一個候選建一次；每輪分兩次呼叫 bench 執行檔，一次只跑一個 bench | AVX2 那一組：關 `stream_push_quality_10s_480chunk/avx2`、開 `stream_push_specific_10s_480chunk/avx2`。scalar 那一組：關 `stream_push_quality_10s_480chunk/scalar`、開 `stream_push_specific_10s_480chunk/scalar` | 兩組各自 `r̄ + 1.699·SE_r ≤ 1.10` |
| aarch64（E3.3；階段 R 取） | `ubuntu-24.04-arm`、`macos-15` | 舊 `77729f1`、新候選；`bench-ab.yml` 照它現行的設定執行（它不設 `CODEGEN_UNITS`），輸入明寫 `rounds=30`、`threads=1` | `filter=zwtv_10s_t1\|stream_push_10s_480chunk\|stream_push_quality_10s_480chunk\|stream_push_sharpness_10s_480chunk`（符合 workflow 的字元白名單；新 bench 舊版沒有，不放進來） | 只報告，不判定 |

- B 列的 1.10 沿用使用者 2026-11-29 為尖銳度定的上限；P1 快看的比值是 AVX2 約 1.033、scalar 約 1.016。使用者 2026-12-12 確認沿用。
- 30 輪由驗收方（Claude）在階段 D 量一次。階段 A′ 的三輪快看用同樣的設定，只為早點發現明顯退步，不當證據，不併入正式的 30 輪，也不用它挑正式量測的時機。

Baseline: 77729f1bc8ec444b5c2708e4950872c0eded6f1a
Candidate: cfe0950dfc9fb7dabbadb78771ebb8b13791d56b
