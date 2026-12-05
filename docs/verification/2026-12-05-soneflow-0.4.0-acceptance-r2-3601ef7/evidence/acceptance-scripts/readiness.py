import hashlib
run('mut2-ready-status',['git','status','--porcelain'],ROOT/'mut2')
run('mut2-ready-diff',['git','diff','--exit-code','--','.',':!docs/verification'],ROOT/'mut2')
run('repo-ready-diff',['git','diff','--exit-code','3601ef7','--','.',':!docs/verification'])
run('repo-ready-status',['git','status','--porcelain'])
manifest=PRIOR/'MANIFEST.sha256';entries=[l.split('  ',1) for l in manifest.read_text().splitlines()];listed={p for _,p in entries};missing=[p for _,p in entries if not (PRIOR/p).is_file()];mismatch=[p for h,p in entries if (PRIOR/p).is_file() and hashlib.sha256((PRIOR/p).read_bytes()).hexdigest()!=h];actual={str(p.relative_to(PRIOR)).replace('\\','/') for p in PRIOR.rglob('*') if p.is_file() and p!=manifest};unlisted=sorted(actual-listed)
a={'entries':len(entries),'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'missing':missing,'mismatch':mismatch,'unlisted':unlisted};assert not missing and not mismatch and not unlisted and a['manifest_sha256']=='8bd579fa820c4faf71958a14853ddbe816f03e7816de8fcb76e9486d9f20f034';(E/'prior-delivery-integrity.json').write_text(json.dumps(a,indent=2),encoding='utf-8');print(json.dumps(a))
