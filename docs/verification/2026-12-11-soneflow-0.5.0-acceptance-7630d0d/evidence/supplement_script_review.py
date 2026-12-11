from auditlib import *
import shutil
s=json.loads((EV/'static-results.json').read_text(encoding='utf-8'))
assert len(s['rust'])==8 and all(not r['block_doc_present'] for r in s['rust'])
zh='腳本審閱（E2.7）：e27_check.py 的 (a) 只以指定產品路徑 numstat 驗證唯一 +65/−0 檔，並不自行證明新增內容屬測試；(b) 列出所有 .rs 狀態、拒絕新增/刪除/重新命名，以基準 Git blob 的 strip_comments 正規化，並限制三個舊行白名單只改單一字串內部、前後程式碼不變；(c) fenced() 只辨識 ///、//! 的三反引號區塊，另拒絕新增行的三反引號及符合五個以上空白模式的新增行文件註解；(d) 解析比對 Cargo/lock、檢查 build.rs/.cargo、tools 不變與 ci.yml YAML 相等。這不是完整 Rust/Markdown 語法或語意證明：區塊文件註解、波浪號 fence、Tab 或其他縮排重整不由 (c) 完整涵蓋，行正規化也不能泛化為任意字面值的語意等價。本輪沒有把這些啟發式當成充分證據：diff-wp4b-link.txt 與 test-only-linkage.txt 確認 +65 在 cfg(test) 連結的測試模組；diff-release-all.txt 已逐段審閱八個 Rust 檔，static-results.json 記錄全部新增/移除的行文件註解與八個 block_doc_present=false，實際改動只有列出的文字和三個簡單測試字串，沒有上述未涵蓋的寫法；post-results.json 又確認兩種 feature 的基線/C2 doctest 集合各 29 項相同。TOML、lock、建置檔與 CI 另有獨立核對。因此這些工具侷限沒有在本受驗差異形成未排除的缺口。'
en='Script review (E2.7): e27_check.py (a) checks only the specified product-path numstat shape, with one +65/-0 file; it does not itself prove that the added contents are tests. (b) inventories all .rs statuses, rejects additions/deletions/renames, normalizes using strip_comments from the baseline Git blob, and restricts the three old-line allowlisted changes to a single string interior with unchanged surrounding code. (c) fenced() recognizes only triple-backtick blocks in /// and //! comments, additionally rejecting triple backticks on added lines and added line-doc comments matching its five-or-more-space pattern. (d) compares parsed Cargo/lock data, checks build.rs/.cargo, unchanged tools and equal ci.yml YAML. This is not a complete Rust/Markdown syntax or semantic proof: block doc comments, tilde fences, tabs or other indentation restructuring are not fully covered by (c), and line normalization is not a general proof of arbitrary literal semantics. This round does not treat those heuristics as sufficient: diff-wp4b-link.txt and test-only-linkage.txt establish that the +65 lines belong to the cfg(test)-linked test module; all eight Rust-file diffs in diff-release-all.txt were reviewed, and static-results.json records every added/removed line-doc comment plus eight block_doc_present=false results. The actual changes contain only the listed prose and three simple test strings, with none of the uncovered forms. post-results.json additionally confirms identical baseline/C2 doctest collections of 29 tests for both feature sets. TOML, lock, build files and CI also have independent checks. These tool limitations therefore leave no unresolved gap in the tested changes.'
for name,marker,para in [('report.md','## 條件 3：介面與 MSRV',zh),('report.en.md','## Condition 3: Interfaces and MSRV',en)]:
    p=OUT/name;text_=p.read_text(encoding='utf-8');assert marker in text_
    p.write_text(text_.replace(marker,para+'\n\n'+marker),encoding='utf-8')
p=ROOT/'tmp/write_reports.py';text_=p.read_text(encoding='utf-8')
marker="    '## 條件 3：介面與 MSRV'"
assert marker in text_
text_=text_.replace(marker,'    '+repr(zh)+' if zh else '+repr(en)+",'',\n"+marker)
p.write_text(text_,encoding='utf-8')
shutil.copyfile(p,EV/p.name)
shutil.copyfile(ROOT/'tmp/supplement_script_review.py',EV/'supplement_script_review.py')
print('Added equivalent E2.7 supplied-script coverage/limitations and existing closure evidence to both reports; no tested command rerun.')
