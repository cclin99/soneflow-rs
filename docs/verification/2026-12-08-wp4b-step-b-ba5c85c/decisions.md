# Verification decisions

Completion criteria, fixed before work: (1) input and snapshot identity; (2) all V1-V7 assessed; (3) bilingual reports and evidence; (4) redaction and integrity verification. No product changes or scope extension.

V5 decision probe, registered before mutation: if removing a batch or stream execution record makes the corresponding positive-counter test fail at its > 0 assertion, accept that counter detector; if it stays green or only fails to compile, reject its effectiveness. Budget: two mutations, one per record point, no additional probe matrix. Only the tmp/mutation worktree is changed. No threshold relaxation.

Cold-build interruption: an initial host clippy process was terminated during dependency preparation after prolonged inactivity; its Windows exit was 4294967295. The orchestrator was then restarted with explicit CARGO_NET_OFFLINE=true and TMP/TEMP within the authorized tmp directory, plus direct-to-file logs. Source and dependency files were not changed. Successful reruns supersede this interrupted attempt, which is not a product failure.

Final counter decision: batch and stream one-record removals in distinct clean targets; 272.0 seconds including compilation between first mutation launch and restored-copy check; both rejected at the prescribed > 0 assertion, so detectors accepted; no semantic decision reversal. The same two probes were repeated only because the earlier shared-cache evidence set was rejected.

Snapshot isolation decision: shared build cache yielded baseline names in the HEAD list, so shared secondary evidence was rejected and 19 command IDs replaced using four independent targets; see cache-evidence-rejection.json. This changes evidence handling, not product or test thresholds.
