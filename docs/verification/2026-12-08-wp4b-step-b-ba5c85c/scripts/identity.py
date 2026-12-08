from verify import *
# Snapshot only this round's reviewed Rust sources for reproducible source citations.
paths=['soneflow/src/numeric_guard.rs','soneflow/src/numeric_guard/c4_tests.rs','soneflow/src/numeric_guard/test_env.rs','soneflow/src/zwtv/batch_checked/tests.rs','soneflow/src/zwtv/batch_checked/env_tests.rs','soneflow/src/zwtv/batch_checked/levels.rs','soneflow/src/zwtv/batch_checked/nonlinear.rs','soneflow/src/zwtv/batch_checked/nl_unit.rs','soneflow/src/zwtv/batch_checked/test_counters.rs','soneflow/src/zwtv/stream/tests.rs','soneflow/src/zwtv/stream/env_tests.rs','soneflow/src/zwtv/stream/sharpness_tests.rs','soneflow/src/zwtv/stream/tol_stage.rs','soneflow/src/zwtv/stream/test_stream_hooks.rs','soneflow/src/zwtv/stream/frame.rs','soneflow/tests/simd_parity.rs','soneflow/tests/simd_dispatch.rs','soneflow/tests/common/mod.rs','soneflow/tests/sharpness.rs','soneflow/tests/stream_sharpness.rs','soneflow/tests/fp_environment.rs','soneflow/tests/hash_gate.rs']
# Save hashes, not duplicate all source files; tested git commit resolves their line citations.
manifest={p:hashlib.sha256((REPO/p).read_bytes()).hexdigest() for p in paths}
(OUT/'reviewed-source-sha256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
run('source-integrity-tracked',['git','diff','--exit-code','HEAD','--'])
run('source-index-integrity',['git','diff','--cached','--exit-code'])
run('input-hash-check',['python','-c',"from pathlib import Path; import hashlib,json; root=Path(r'<WORK_DIR>'); m=json.loads((root/'repo/docs/verification/2026-12-08-wp4b-step-b-ba5c85c/input-sha256.json').read_text()); assert all(hashlib.sha256((root/'inputs'/p).read_bytes()).hexdigest()==v for p,v in m.items()); print('All original inputs unchanged:',len(m))"])
