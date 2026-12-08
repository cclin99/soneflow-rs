from verify import *
import re,shutil

def finish():
 # Only after every required executable gate and the two mutation checks have completed.
 rows=[json.loads(x) for x in (OUT/'commands.jsonl').read_text().splitlines()]
 latest={r['id']:r for r in rows}
 required=['fmt','doc-0','doc-1','test-lib-0','test-lib-1','test-doc-0','test-doc-1','integration-plain','integration-internals','example-cli','hash-gate','public-api','ffi-test','ffi-arm-check','module-graph','arch','fnmetrics','ci-lists','doc-pairs','unittest','unittest-all','contract-refs']
 required += [f'clippy-{t}-{f}-{scope}' for t in ['host','aarch64-unknown-linux-gnu','aarch64-apple-darwin'] for f in [0,1] for scope in ['all-targets','lib']]
 required += [f'check-{t}-{f}' for t in ['aarch64-unknown-linux-gnu','aarch64-apple-darwin'] for f in [0,1]]
 for n in required:assert latest[n]['exit_code']==0,(n,latest.get(n))
 for n in ['mutation-batch','mutation-stream']:assert latest[n]['exit_code']==101,(n,latest.get(n))
 analysis_code,_=run('inventory-hash-mutation-analysis',['python',str(ROOT/'tmp/summarize.py')]); assert analysis_code==0
 run('final-source-diff-after-isolation',['git','diff','--exit-code','HEAD','--'])
 run('final-index-diff-after-isolation',['git','diff','--cached','--exit-code'])
 run('final-status-after-isolation',['git','status','--porcelain'])
 run('final-input-source-integrity-after-isolation',['python','-c',"from pathlib import Path; import hashlib,json; r=Path(r'<WORK_DIR>'); o=r/'repo/docs/verification/2026-12-08-wp4b-step-b-ba5c85c'; counts=[];\nfor mf,base in [('input-sha256.json',r/'inputs'),('source-sha256.json',r/'repo'),('reviewed-source-sha256.json',r/'repo')]:\n m=json.loads((o/mf).read_text()); assert all(hashlib.sha256((base/p).read_bytes()).hexdigest()==h for p,h in m.items()),mf; counts.append((mf,len(m)))\nprint('Original input/source hashes unchanged:',counts)"])
 check_rows={r['id']:r for r in [json.loads(x) for x in (OUT/'commands.jsonl').read_text().splitlines()]}
 for check_id in ['final-source-diff-after-isolation','final-index-diff-after-isolation','final-status-after-isolation','final-input-source-integrity-after-isolation']:
  assert check_rows[check_id]['exit_code']==0,(check_id,check_rows[check_id])
 from datetime import datetime
 mutation_start=datetime.fromisoformat(check_rows['mutation-batch']['started'])
 mutation_end=datetime.fromisoformat(check_rows['mutation-restored']['started'])
 elapsed=(mutation_end-mutation_start).total_seconds()
 decision_path=OUT/'decisions.md'
 decision=decision_path.read_text()
 if 'Final counter decision:' not in decision:
  decision+='\nFinal counter decision: batch and stream one-record removals in distinct clean targets; '+str(round(elapsed,1))+' seconds including compilation between first mutation launch and restored-copy check; both rejected at the prescribed > 0 assertion, so detectors accepted; no semantic decision reversal. The same two probes were repeated only because the earlier shared-cache evidence set was rejected.\n'
  decision+='\nSnapshot isolation decision: shared build cache yielded baseline names in the HEAD list, so shared secondary evidence was rejected and 19 command IDs replaced using four independent targets; see cache-evidence-rejection.json. This changes evidence handling, not product or test thresholds.\n'
  decision_path.write_text(decision,encoding='utf-8')
 import reports
 reports.write_reports()
 groups=json.loads((OUT/'inventory-comparison.json').read_text())
 table='\n## Measured local evidence / 本輪本機實測\n\n| Gate / 閘門 | Result / 結果 |\n|---|---|\n| lib, default / internals | 190 / 190 passed each |\n| doctest, default / internals | 29 / 29 passed each |\n| integration default / internals | 37 / 48 passed; one ignored in each |\n| FFI test-panic | 29 passed |\n| tools unittest discover | 334 passed |\n| relocated kernels on baseline | 10 passed |\n| host hash gate | Both exact asserted lines match baseline; exit 0 |\n| two counter mutations | Each exit 101 at the intended > 0 assertion; source restored |\n\n| Test inventory / 測試集合 | Baseline | HEAD | Missing after declared renames / 改名後缺漏 |\n|---|---:|---:|---:|\n'
 for group,x in groups.items():table+=f"| {group} | {x['baseline_count']} | {x['head_count']} | {len(x['missing'])} |\n"
 metrics='\n'.join(x for x in (OUT/'logs/head-e1-3-metrics.txt').read_text().splitlines() if ': max abs ' in x)
 table+='\nE1.3 host metrics / 本機差值（only emitted observables; no stream-specific row exists / 僅既有觀察量，串流比響度沒有結果）：\n\n```text\n'+metrics+'\n```\n\nThe stream mutation leaves its now-unused test-only recorder and can emit a dead_code warning; this belongs only to the deliberate mutation copy, not to candidate clippy. / 串流突變移除讀者後可出現測試記錄函式 dead_code 警告，僅屬突變副本，不是受驗候選的 clippy 警告。\n'
 for name in ['report.md','report.zh-TW.md']:
  p=OUT/name;p.write_text(p.read_text()+table,encoding='utf-8')
 scripts=OUT/'scripts';scripts.mkdir(exist_ok=True)
 for name in ['verify.py','static.py','audit.py','source_review.py','secondary.py','summarize.py','reports.py','identity.py','extras.py','boundaries.py','finish.py','redact_delivery.py','bootstrap.py']:
  content=(ROOT/'tmp'/name).read_text(encoding='utf-8-sig')
  if name=='verify.py':content=content.replace("ROOT=Path(r'<WORK_DIR>')","ROOT=Path(os.environ['WP4B_ACC_ROOT'])")
  (scripts/name).write_text(content,encoding='utf-8')
 done='''# ASTRA-DONE\n\n**FAIL — B1 阻擋 1 項；C1 更正 1 項；新增停車場 0 項。**\n\n受驗 ba5c85c31dbf341070acbde64316fae86f2734d4，基準 65b0edd，日期 2026-12-08（Asia/Taipei）。\n\n| 項目 | 結果 |\n|---|---|\n| V1 | PASS：固定輸入／來源、範圍與不可動路徑 |\n| V2 | PASS（允許本機範圍）：安全的 x86 測試、品質及工具閘門 |\n| V3 | PASS：兩個 ARM target、兩 feature 編譯矩陣及 FFI；未執行 ARM |\n| V4 | FAIL（B1）：E1.3 測試維度缺漏；22 支紅燈與 26 呼叫點預測子檢查 PASS |\n| V5 | PASS：10 支搬移及四個正反計數器；兩突變各在指定斷言 exit 101 |\n| V6 | PASS：6 unsafe fn／28 blocks 全有說明，沒有未授權豁免 |\n| V7 | PASS：164 雙語引用與 CI 設定／工具正反例；ARM 收集待 CI |\n\nB1：E1.3 要求串流總響度與比響度，simd_parity.rs:390-405 只收集 frame.n；批次 n_specific 的證據不能自行替代。這是定案驗收方法缺漏，不是已觀察產品數值回歸。沒有修改受驗碼或放寬門檻。\n\nC1：拋棄式 workflow 的「每步 continue-on-error、每個 cargo test --no-fail-fast」文字過度概括：五個執行測試步驟符合，但五個 --list 不帶 --no-fail-fast、setup 不帶 continue-on-error；不影響目前可編譯的預期紅燈收集，列更正。\n\n交付相對本工作目錄：`repo/docs/verification/2026-12-08-wp4b-step-b-ba5c85c/`。雙語報告 report.md／report.zh-TW.md、完整命令退出碼 commands.jsonl、原始輸入與來源 hash、22/26 靜態清單、兩個 mutation diff 及日誌俱在。\n\n去識別化範圍為上述完整新證據目錄及本 ASTRA-DONE.md；未掃描歷史 ISO 證據。integrity.json 逐檔涵蓋最終去識別化證據，另在 receipt 欄位記本檔 SHA-256；唯一排除清單自身，避免遞迴 hash。原始輸入／來源 hash 不冒稱去識別化副本 hash。全部交付為 UTF-8 文字，沒有 binary／ZIP；strict 路徑檢查與額外路徑掃描紀錄見 redaction-audit.json。未 commit、push、CI 觸發、ARM 執行或效能量測。\n\n'''+(OUT/'user-only.md').read_text()
 (ROOT/'delivery').mkdir(exist_ok=True);(ROOT/'delivery/ASTRA-DONE.md').write_text(done,encoding='utf-8')
 # Record only text-oriented files; integrity is generated after redaction in a separate final step.
 print('Reports/receipt written; final redaction and manifest remain.')
if __name__=='__main__':finish()
