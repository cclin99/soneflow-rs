# ASTRA-DONE-r4

總判定：**FAIL，1 阻擋項 R4-B1**。固定受驗 commit `6beda5efd34b3598522e49c3ec9c40a31a058349`，獨立驗收者 GPT-6 Astra。

- R4-V1／V3／V4：PASS 回歸。19 CI jobs 成功；兩架構 MSRV 四條 check Finished；cargo-deny 四項 ok；六受保護路徑零差異；arch/contracts 無 Node.js 20 警告。
- R4-V2：FAIL。62/62 unittest、baseline exit 0、舊 mutation 30/30 拒絕；新 3 案中 1 案靜默通過。
- R4-V5：FAIL。C1、C2 已處理；C3 為歷史 mutation 計數筆誤，已記錄；全面執行保證仍被 B1 反證。
- 阻擋 R4-B1：含計入 unittest 的同一步驟內，未計入 Cargo 命令的 --config runner 不經參數白名單，可清空列入的測試模組。gate exit 0；archive scratch runner 示範後 Ran 0 / OK，gate 仍 exit 0。變異 CI 未執行，其 CI 效果是官方 Cargo 語意與 baseline metadata 支持的推論。
- 更正：C1–C3 狀態如上，無額外獨立更正項。停車場：既存 Buffer DEP0005（非 Node20）及 duplicate syn warning，未擴查。

交付：`repo/docs/verification/2026-12-06-ci-guards-stage1-r4-6beda5e/`，含中英報告、逐句核對、命令／mutation／CI 證據。兩次 redaction exit 0，--check --strict 無殘留、無 skipped；SHA256SUMS.json 涵蓋該資料夾所有檔案，僅排除其自身；DONE 為外部檔，SHA 記在 delivery-audit.json。前三輪交付與舊 DONE hash 全部未變，repo tracked/index diff 均空。

未做：ISO 材料處理、讀 data/ 的工具／測試、iso_material_check、本機 cargo check/test、pytest、代修、commit、push、變異 CI dispatch。未跑整組變異 unittest／CI；1.87 與 BSD-2-Clause 金絲雀及 action runtime metadata 明確沿用；本機 MSRV 是使用者回報。需要私人材料檢查時交使用者在完整私人 repo 執行：`python private/tools/iso_material_check.py --check`。

已遵守發現範圍內繞過即不再修正的停止條件；威脅模型後續決策交使用者。
