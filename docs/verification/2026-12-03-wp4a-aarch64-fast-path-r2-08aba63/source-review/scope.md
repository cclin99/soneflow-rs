# Frozen scope and decision record

Contract: BRIEF.md SHA-256 c2b96231e9cf4c1da082eeab5b4aacc0bf0ae16e2c4a4196bc4c037caacd617e.
Tested SHA: 08aba6323ca3c1a291eafa8a9093d4592621c2f3.

Completion conditions fixed by the commissioning agent: (1) R1/R2 source review of the frozen SHA; (2) independent R3/R4 x86 codegen comparison without performance measurement; (3) R5 recomputation from original estimates and ARM run order/SHA audit; (4) allowed R6 local and CI gates with honest established/not-established/undetermined boundaries and B2 recorded only as accepted by the user; (5) equivalent Chinese/English report, command exit codes/tails, strict redaction, post-redaction manifest and external SUMMARY, preserving earlier delivery and inputs.

Decision probes are the two explicitly mandated codegen comparisons. Before comparing: if R3 code and read-only data agree, accept reuse of historical engine-performance evidence under the user's exception; if they differ, record the difference and do not assume reuse. If R4 single-CGU function bodies agree (apart from the documented rename), reproduce that limited PB2 finding; otherwise record non-reproduction. R4 never changes the overall verdict. No alternative implementation, product change, threshold change, repair/rejudge, CI trigger or timing run is authorized.

Each decision uses one mandatory comparison (within the three-probe budget), with elapsed build/check times retained in commands. Neither decision is a new public API/numerical/integration choice; the contract already fixed the workflow. New nonblocking wording issues remain in the parking list, for user decision only. No return to strategy selection or abandoned probe occurred.
