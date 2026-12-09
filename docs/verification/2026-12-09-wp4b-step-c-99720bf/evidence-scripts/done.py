import hashlib, json
from verify import ROOT, REPO, OUT, run
report=(OUT/'report.zh-TW.md').read_text(encoding='utf-8')
gates=report.split('## V1–V8 結果\n\n',1)[1].split('\n## 本輪執行與比較',1)[0]
pc=(OUT/'parking-lot.zh-TW.md').read_text(encoding='utf-8')
user=(ROOT/'tmp/user-only.zh-TW.txt').read_text(encoding='utf-8')
folder='repo/docs/verification/2026-12-09-wp4b-step-c-99720bf'
text=f'''# Astra 獨立驗收完成

**總判定 PASS；阻擋 0、更正 2、停車場 9。**

驗收者 Astra（gpt-6-astra），日期 2026-12-09 Asia/Taipei。受驗 commit `99720bf1cff91ea4777c676b4a6398aa66ff7060`；基準 `639f7cd`。交辦檔 SHA-256 開頭 `44406285`，含交辦共 11 份輸入雜湊在開工前核對符合，交付前 11 份輸入與 22 份改動來源重新比對也未變。

此 PASS 只限交辦明定的本機 C 範圍。ARM runtime 不在本輪，r3「5 轉綠、18 仍紅、新紅 0」是完成逐支讀碼後的預測，不是 ARM 實測；沒有拿 P1/P3 或實作者歷史結果當成本輪通過。

{gates}

## 發現

阻擋清單：無。

更正清單（只記錄，未修改 inputs）：

1. C1，IMPLEMENTATION-REPORT-C.md:216：TOL FMA 說明混用呼叫點與迴圈次數，應明寫 advance 4＋advance_checked 4＝8 個原始碼呼叫點；每個方法的 section 本體 3 處、smoother 本體 1 處。
2. C2，同檔:238：AVX2 OQ 比較「NaN 不設旗標」應限定 quiet NaN；signaling NaN 可設 invalid。未影響整數入口檢查或 r3 判定。

停車場均非本輪阻擋，後續由使用者逐項裁決：

{pc}

## 交付

資料夾：`{folder}/`。

- [繁體中文報告](../{folder}/report.zh-TW.md)
- [English report](../{folder}/report.md)
- [逐支靜態審查](../{folder}/static-review.md)：23 支 r3、26 個 fast_path 呼叫點、10 支 E1.13 各自理由、運算對照及 diff 分類。
- 命令與結束碼：commands.jsonl、command-exit-codes.csv、logs/。
- 比較：test-list-comparison.json、numerical-comparison.json、riscv-diagnostic-comparison.json、metrics-comparison.json。
- 突變：mutation.diff、mutation-result.json、logs/mutation-lib.txt。
- 去識別化與完整性：delivery-audit.md、format-path-audit.json、SHA256SUMS.json。

去識別化、資料夾 strict check、整個 docs strict check 均已 exit 0，沒有 skipped／不支援格式；另做 UTF-8、NUL 與殘留 drive path 檢查。來源與輸入 hash 保留原檔意義。SHA256SUMS.json 是 JSON，頂層 `files` 陣列逐筆列 `path`（資料夾相對路徑）、`bytes`、`sha256`；涵蓋資料夾內全部檔案，唯一排除清單自身，hash 均對應去識別化後內容。

完整性清單 SHA-256：`MANIFEST_HASH_PENDING`；清單筆數：`MANIFEST_COUNT_PENDING`。本 ASTRA-DONE 位於交付資料夾外，不在該清單涵蓋範圍。

正常沙箱曾有 7 次 MSRV 的 rustc 啟動 os error 5；相同 8 組必要 MSRV 已透過獲准的升權命令全部 exit 0。原始失敗及成功重跑均保留，詳 execution-notes.md。預先 docs 掃描的 144 個路徑全在本輪原始日誌，去識別化後已清除。兩個既有 ignored、Windows 只印不斷言的 Linux filter-bank hash、CRAP skip 與突變警告都已逐項分類。

## 未做及交使用者執行

{user}

受驗 tracked tree 未改；沒有 commit、push 或操作其他專案。突變只在 tmp/mutation。完整 WP4b、ARM 實跑、材料檢查及效能仍未宣稱完成。
'''
(ROOT/'delivery').mkdir(exist_ok=True)
(ROOT/'delivery/ASTRA-DONE.md').write_text(text,encoding='utf-8')
_,code=run('tracked-diff-final',['git','diff','--exit-code','HEAD']);assert code==0
_,code=run('preservation-final',['python','tmp/finish.py','preserve'],ROOT);assert code==0
_,code=run('done-redact-check',['python','tools/redact_paths.py','--check','--strict','../delivery']);assert code==0
from finish import table
table()
print('ASTRA-DONE written; final tracked diff and 33 hashes unchanged')
