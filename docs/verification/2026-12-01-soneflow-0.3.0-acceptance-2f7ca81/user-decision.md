# 使用者裁決：阻擋項 B1

- 日期：2026-12-01
- 受驗 commit：`2f7ca81`（`release/0.3.0`）
- 本資料夾的 `report.md`／`report.en.md`、`commands.md`、`evidence/` 與 `MANIFEST.sha256` 是驗收者的原始交付，未改動；判定仍為 FAIL（1 項阻擋項）。本檔與 `.gitattributes` 是進庫時另外加的，不在 `MANIFEST.sha256` 內。

## 裁決

使用者明確接受 B1，0.3.0 照受驗 commit 發版，不改程式碼、不重跑驗收。

## 理由

- B1 是金絲雀突變 `soneflow/src/core/main_loudness/core_band.rs:19:12`（Diffuse 場 `le += DDF_C[band]` 改成 `-=`）。它沒被交辦指定的 7 個整合測試抓到，因為 `hash_gate` 只凍結 Free 場。
- CI 每個平台都跑 `cargo test --lib`，驗收者補充實測確認它抓得到這支突變（`diffuse_and_free_field_differ_only_by_ddf` 與 `order4_downstream_restart_flush_and_due_ab` 失敗，見 `evidence/a4_mut_lib_check.log`）。A4 要證明的「輸出路徑被改時 CI 會失敗」實質成立。
- 缺口出在交辦的突變白名單只列整合測試、漏了 CI 本來就跑且不讀 `data/` 的 `--lib`，不是 CI 的缺口。0.3.0 沒有改動 Diffuse 場的程式碼。

## 後續（停車場，0.3.0 之後由使用者逐項決定）

- `hash_gate` 增補 `FieldType::Diffuse` 凍結雜湊，或在 `BEHAVIOUR-CONTRACTS.md` 納入 `diffuse_and_free_field_differ_only_by_ddf`（驗收者 P2）。
- 之後的金絲雀突變白名單納入 `--lib`（驗收者 P2）。
- `CONTRIBUTING.md` 第 85–91 行的 CRAP 說明過時（驗收者 P1）。
- `commands.md` 的 cargo-mutants 指令以 `...` 省略中段；實際參數可由 `evidence/` 內的 `outcomes.json` 還原（更正項）。
