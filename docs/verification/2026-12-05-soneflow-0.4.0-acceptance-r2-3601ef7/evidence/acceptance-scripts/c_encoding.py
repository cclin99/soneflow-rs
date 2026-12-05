import hashlib
name='c-compile-smoke';raw=(ROOT/'tmp-r2'/(name+'.raw')).read_bytes();decoded=raw.decode('utf-8');(E/(name+'.log')).write_text(decoded,encoding='utf-8')
p=E/'c-smoke-summary.json';a=json.loads(p.read_text());a['results'][0]['C4819']=[l for l in decoded.splitlines() if 'C4819' in l];a['stdout_encoding_note']='The compiler interpreted source under CP950 (chcp 950), but its redirected diagnostic was UTF-8. Initial CP950 decoding was corrected from unchanged raw bytes; no compilation/test rerun.';p.write_text(json.dumps(a,indent=2,ensure_ascii=False),encoding='utf-8')
(E/'c-diagnostic-encoding.json').write_text(json.dumps({'original_sha256':hashlib.sha256(raw).hexdigest(),'actual_stdout_encoding':'utf-8','source_codepage':950,'initial_decode':'cp950 with replacement; corrected using original bytes without rerun','diagnostic':decoded},indent=2,ensure_ascii=False),encoding='utf-8')
print(decoded)
