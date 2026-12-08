from r2_run import *
base=subprocess.check_output(['git','show','ba5c85c:soneflow/tests/hash_gate.rs'],cwd=REPO,text=True)
start=base.index('    let mut sharpness_asserted = Vec::new();');stop=base.index('    #[cfg(target_arch = "x86_64")]',start)
fragment=base[start:stop]
p=TMP/'r2_p6_base.rs'
p.write_text('const EXPECTED_SHARPNESS_SCALAR: (u64,u64,u64) = (0,0,0);\nfn main() {\n let sharpness_scalar = (0,0,0);\n'+fragment+' eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");\n}\n',encoding='utf-8')
(OUT/'p6-base-projection.rs').write_text(p.read_text(),encoding='utf-8')
run('p6-base-projection',['rustc','--edition=2024','--emit=metadata','-D','warnings',str(p),'-o',str(TMP/'r2_p6_base.rmeta')],TMP)
(OUT/'probe-decisions.md').write_text('''# Preregistered narrow decisions

- R2-V1 mutation decision: removal of the SIMD counter write, or changing the SIMD run to scalar, must each fail specifically at the final counter assertion. A matching panic validates the counter guard; success or another failure does not. Two mutations, one test run each, isolated copies and targets. Budget below half a day.
- R2-V2 P6 decision: project only the non-x86_64/non-aarch64 sharpness assertion block into standalone Rust. If HEAD introduces unused_mut absent from baseline, classify as blocking under BRIEF-B any-configuration prohibition; otherwise revisit source derivation. These are host-compiled branch projections, NOT whole-crate cross-compiles on a third architecture. Other architecture mutation branches are omitted explicitly. Baseline retains unconditional scalar push; HEAD's push is inside helper and its caller mutability is redundant. One paired probe, below half a day.
- No product implementation or strategy changes authorized. Findings outside these gates stay in parking. Completion conditions remain input/snapshot identity, R2-V1 through V5 adjudication, bilingual delivery/evidence, redaction/integrity.
''',encoding='utf-8')
