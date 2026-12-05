# WP3 尖銳度：ARM 效能 A/B 原始資料（79f414e 對 9c0a43b）

這個資料夾放兩個 GitHub Actions `bench-ab` run 下載的 artifact 與 run 日誌，未經改動。第一輪獨立驗收（`../2026-12-05-wp3-sharpness-din-79f414e/`）的 `performance/aarch64/` 由這些檔案重算，ARM 結果只列報告、不作判定。

| run | runner | 舊 | 新 |
|---|---|---|---|
| `47457599698` | `macos-15` | `9c0a43b` | `79f414e` |
| `47457603297` | `ubuntu-24.04-arm` | `9c0a43b` | `79f414e` |

- 工作流程：`.github/workflows/bench-ab.yml`，在 `main` @ `9c0a43b` 上手動觸發；每個 run 30 輪、輪流先後、`RAYON_NUM_THREADS=1`，篩選 `stream_push_10s_480chunk/scalar|zwtv_10s_t1/scalar`。
- 每個 run 的 `run.log` 是 `gh run view --log` 的輸出；`bench-ab-*/` 是 artifact：`environment.txt`、`rounds.csv`、`summary.json`、`summary.md` 與每輪的 Criterion 輸出。
- 第一輪報告的 `performance/aarch64/*-rounds.csv` 與 `recompute.py` 引用的路徑以本資料夾為根。
- 進庫前跑過 `tools/redact_paths.py`，0 個檔案改變；`MANIFEST.sha256` 是進庫版本的 SHA-256（不含自己），與下載時的位元相同。
