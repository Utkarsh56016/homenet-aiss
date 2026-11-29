# Capstone completion plan

Discuss: the requested program defines the scope; existing research and safety gates remain controlling. Execute in dependency order; acceptance is not a research finding. Preserve experiment evidence and pre-existing manuscript changes. Record commands and outcomes in test evidence before declaring each increment accepted.

| Increment | Objective and affected areas | Research impact and acceptance/tests | Artifacts and rollback risk |
|---|---|---|---|
| A | Track missing Python source, repair packaging/docs and validate a clean checkout; `.gitignore`, `src/homenet_aiss/models`, README | No changes to frozen models. Clean checkout installs and imports; manifest-matched supplied artifacts load; absence and hash mismatch fail closed. | Setup/recovery guidance; rollback source tracking only; never replace frozen artifacts. |
| B | Verify offline fixture → preprocessor → IF/AE → binary context and P0/P1/P2 → SQLite/API/UI | Preserve governed R=V+D; integration tests with real approved artifacts, benign and anomalous cases, explicit simulation. | Runbook and results; do not claim live operation. |
| C | Validate passive capture and device observations, ingestion diagnostics | Controlled interface only; packet provenance, JSONL, queue/drop and permission negative paths. | Capture logs outside Git; no network mutation. |
| D | Investigate feature compatibility and gated packet adapter | B6-B2 currently unauthorized. Require human review, accepted oracle strategy and bounded unresolved semantics; fail closed on uncertainty. | Comparison evidence and provenance; no inference on unsupported vectors. |
| E | Mock action executor, then approved isolated testbed only | Network safety gate and rollback, allowlist, expiry, receipts, probes and cleanup mandatory before real actions. | Test receipts; network impact risk; separate authorization. |
| F | Isolated deception demonstration if feasible | RQ3 adaptation deferred; no automatic training. Verify isolation, logs and cleanup under separate safety approval. | Isolated test logs; no uncontrolled exposure. |
| G | Inventory real Jetson and measure latency, throughput, resources and loss | Physical-board results only; x86/QEMU is not Jetson performance. | Hardware/environment logs; board unavailable until confirmed. |

Each increment requires relevant unit/integration and negative-path checks, exact command results, scoped diff review, and a scoped commit and push when verified. A failed or blocked gate is recorded rather than marked complete.

## Dry-run follow-up (2026-11-29)

Artifact recovery, a nested simulated receipt, and initial responsive styling have been implemented and checked. They do not close Increment A or B: independently reproducible pinned dependencies, approved anomalous replay, separate correlated stage events and complete browser/error-path acceptance remain. See `SYSTEM_STATUS.md` and `TEST_EVIDENCE.md` for observed results. Do not advance B6-B2 without its explicit research gate.
