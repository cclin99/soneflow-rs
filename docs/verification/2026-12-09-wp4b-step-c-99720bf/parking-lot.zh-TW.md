| 停車場 | 獨立判讀 |
|---|---|
| PC-1 | 補遺 §3 已授權 store4/load4/write4；呼叫端偏移合法，非阻擋。 |
| PC-2 | AVX2 load/write 的額外 slice 邊界檢查確實存在；輸出閘門通過，效能留 D，未量測。 |
| PC-3 | 直接 AVX2 的 due-hook 測試分支在 ARM 仍 scalar；R10 涵蓋部分，C 的 R7 尚到不了 NL 段。揭露缺口，測試擴充留後續。 |
| PC-4 | 剩餘 use_avx2 呼叫保留關閉分派的狀態；D 開分派時一併處理。 |
| PC-5 | 其餘舊 expect 未變，沒有新增豁免。 |
| PC-6 | nonlinear_with_backend 的 ploc 是 72/80，D 須留意餘裕。 |
| PC-7 | ARM 未實跑；r3 是有讀碼支持的預測，等後續 workflow 逐支比對。 |
| PC-8 | 本輪依交辦用 639f7cd，riscv 全診斷含行欄一致；較早 65b0edd 的行號不是本輪判準。 |
| PC-9 | upper 須為正有限值，現有產品呼叫滿足與 x86 相同前提；C 未要求新增斷言。 |
