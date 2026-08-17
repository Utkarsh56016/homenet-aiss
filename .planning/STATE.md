# Project State: HomeNet-AiSS

**Current Status**: Complete / Extension Governance & Post-Pilot Contract Freeze
**Active Milestone**: Milestone v1.0 / RQ4 Isolated Research Extension
**Last Updated**: 2026-08-18

## Position in Flow

- [Phase 00]: Complete & Closed.
- [RQ1]: RQ1 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE (Detection HN-AISS-R1-20260816-001/attempt_002 + Resource HN-AISS-R1-RES-X86-20260817-001/attempt_001). Governed H1 is NOT_SUPPORTED.
- [Portability]: ARM64 Linux Userspace Portability (HN-AISS-PORT-ARM64-20260817-001/attempt_001) is COMPLETE with APPROVED_VALID_WITH_DOCUMENTED_POST_RUN_DERIVED_SUPPLEMENT. Pass A is bit-exact (ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE); Pass B is NOT_REQUIRED (NO_PORTABILITY_EPSILON_FROZEN). Physical Jetson resource benchmark is DEFERRED_HARDWARE_UNAVAILABLE.
- [RQ2]: RQ2 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE (Formal Experiment HN-AISS-R2-20260817-001 / attempt_005, execution commit a112d8e). Governed H2 is SUPPORTED (Scope: SUPPORTED_UNDER_GOVERNED_CONTROLLED_OFFLINE_EVALUATION). Primary Delta_UCR = -0.00322 +/- 0.00004 (matched-null p = 0.00050), Delta_ACR = 0.00000 +/- 0.00000 across all 80 attack strata, Benign Delta_ACS = -0.00643 +/- 0.00008. Gate RQ2-GATE-CLOSURE-20260818 is PASSED.
- [RQ3]: RQ3 remains DEFERRED.
- [Capstones B1-B3]: B1 (Demo Runtime), B2 (Application Service & REST API), B3 (Dark Telemetry Web Console) ACCEPTED and verified under SIMULATED_OFFLINE action mode.
- [RQ4 Extension]:
  - RQ4 (Integrated Systems Operating Envelope) is opened as an ISOLATED RESEARCH EXTENSION.
  - Pilot calibration completed and validated (HN-AISS-R4-PILOT-20260818-001: attempt_001 invalidated/preserved, attempt_002 qualified/preserved, attempt_003 validated with atomic queue enforcement and 100% accounting closures).
  - RQ4 Primary Evaluation Contract (CONTRACT-RQ4-SYSTEMS-EVALUATION-20260818-001, record_version 2) is FROZEN_FOR_PRIMARY_EXECUTION.
  - Gate status: RQ4_CONTRACT_FROZEN_AWAITING_PRIMARY_EXECUTION.
  - Primary benchmark execution: NOT_YET_AUTHORIZED (Awaiting human review & authorization).

## Pending Todos

- Human review of frozen contract and explicit authorization for primary 9-device execution.

## Blockers/Concerns

- [Physical Jetson] Physical hardware validation remains DEFERRED_HARDWARE_UNAVAILABLE. Emulation runtime is EMULATION_RUNTIME_DIAGNOSTIC_ONLY.
- [Primary RQ4 Execution] Primary benchmark execution remains blocked pending explicit human authorization.

## Deferred Items

| Category | Item | Status | Deferred At |
|----------|------|--------|-------------|
| Hardware validation | Physical NVIDIA Jetson Nano hardware resource benchmarking | DEFERRED_HARDWARE_UNAVAILABLE | 2026-08-17 |
| Research | RQ3 (Self-learning / adaptation) | DEFERRED | 2026-08-15 |
| Productization | Dashboard/cloud/SIEM/mobile/IAM, Kubernetes, and production VLAN orchestration | v2 | 2026-08-14 |
| Research extension | Broad transfer claims, production-grade CVE attribution, and large-scale residential deployment | v2 | 2026-08-14 |
