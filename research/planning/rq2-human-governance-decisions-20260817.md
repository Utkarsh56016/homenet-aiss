# RQ2 Human Governance Decisions & Methodological Lineage Record

**Date**: 2026-08-17
**Status**: `GOVERNANCE_DECISIONS_RECORDED`
**Base Commit**: `9f7463543c797bf25fe6314eb611212fd2d16a0f`
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (No implementation or experiments authorized)
- RQ3: `DEFERRED`

---

## 1. Authoritative Human Decisions Recorded

### Decision 1: Autoencoder Seed Policy (APPROVED WITH CLARIFICATION)
* **Policy**: `RQ2_AE_SEED_POLICY = ALL_FIVE_RETAINED_SEEDS`
* **Retained Seeds**: `[42, 1337, 2026, 7, 99]`
* **Protocol**:
  - For each seed $s$, compute consensus $C_s(x) = \mathbb{I}(\text{Decision}_{\text{IF}}(x) == \text{Decision}_{\text{AE}, s}(x))$.
  - Evaluate the exact same matched scenario population separately under each seed model realization.
  - Compute $\Delta\text{UCR}_s, \Delta\text{ACR}_s, \Delta\text{ACS}_s$, latency, and governed CIs/tests per seed.
  - Report seed-level results along with sample $\text{Mean} \pm \text{SD}$ across the 5 model realizations.
* **Prohibitions**:
  - `SEED_CHERRY_PICKING_PROHIBITED`: No best-seed reporting or selecting seed 42 as representative.
  - `SEED_REALIZATIONS_NOT_INDEPENDENT_TRAFFIC_EPISODES`: Repeated seed evaluations of the same traffic episode are model variations, not independent traffic observations. No majority-vote pooling across seeds.

### Decision 2: 900-Episode Proposal (REJECTED)
* **Status**: `900_EPISODE_PROPOSAL_REJECTED`
* **Rationale**: Round counts ($900$ episodes, $100$/device, $50$/$50$ class balance) were arbitrary proposals lacking data-structural and statistical justification.
* **Resolution**: Episode population and sampling must be derived reproducibly from selection-allowed data without inspecting final-test feature outcomes.

### Decision 3: Static Device V/D Mapping Table (REJECTED)
* **Status**: `STATIC_DEVICE_VD_MAPPING_REJECTED`
* **Rationale**:
  1. The values were unsupported heuristic ordinal assignments.
  2. Every device had $V \ge 1$ and $D \ge 2$, giving $R = V + D \ge 3$ across the entire dataset. Under P1 logic ($A=1 \land R \ge 2 \rightarrow \text{BLOCK\_CONTAIN}$), the low-risk branch ($R \le 1 \rightarrow \text{RATE\_LIMIT}$) was never exercised, collapsing P1 into P0 and preventing empirical evaluation of contextual risk.
* **Resolution**: Replace static device assignments with an experimentally controlled context factor protocol covering both $R \le 1$ (`LOW_CONTEXT`) and $R \ge 2$ (`HIGH_CONTEXT`).

### Decision 4: ACR Safety Criterion (PARTIALLY APPROVED / CLAIM RULE REJECTED)
* **Approved**: $\Delta\text{ACR} = \text{ACR}(P2) - \text{ACR}(P1)$ is a mandatory safety co-outcome reported with 95% BCa CI.
* **Rejected Claim Rule**: Reject the assumption that "CI includes zero $\implies$ no material degradation / full H2 supported" (absence of evidence is not evidence of non-inferiority).
* **Status**: `ACR_NONINFERIORITY_MARGIN = NONE_JUSTIFIED`, `NO_POST_HOC_ACR_MARGIN_ALLOWED = TRUE`, `NO_NONINFERIORITY_CLAIM_AUTHORIZED = TRUE`.
* **Resolution**: Targeted academic literature search confirmed no transferable standardized non-inferiority margin for attack containment exists in intrusion-response literature. Therefore, claims must remain descriptive without formal "non-inferior / comparable" terminology.

### Decision 5: Hypothesis Lineage (APPROVED)
* **Status**: `HYPOTHESIS_LINEAGE_CONFIRMED`
* **Lineage Mapping**:
  - `ROADMAP_WORKING_H2 = SUPERSEDED_BY_PHASE0_NARROWING`
  - `ROADMAP_WORKING_H3 = INCORPORATED_IN_FINAL_RQ2_POLICY_HYPOTHESIS`
* **Controlling Wording**: The Phase-0 repository wording is confirmed as the approved synthesis of working H2 and H3.

### Decision 6: Cost-Aware Baseline & RQ2 Wording (APPROVED)
* **Status**: `RQ2_WORDING_COST_AWARE_BASELINE_MISMATCH = RESOLVE_BY_WORDING_NARROWING`
* **Policy Scope**: Primary evaluation consists of $P0, P1, P2$ with primary contrast $P1 \text{ vs } P2$. P3 is not in primary RQ2.
* **Proposed Narrowed Wording for Final Freeze**:
  > *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*

### Decision 7: Primary Controlled Context Protocol (APPROVED)
* **Primary Regimes**:
  - `CTX_LOW`: $V = 0, D = 0 \implies R = 0$
  - `CTX_HIGH`: $V = 1, D = 1 \implies R = 2$
* **Within-Traffic-Unit Weighting**: $0.5 \text{ (LOW)} + 0.5 \text{ (HIGH)}$
* **Claim Boundary**: `REAL_WORLD_CONTEXT_PREVALENCE_NOT_CLAIMED` (50/50 is an experimental coverage protocol, not a real-world prevalence estimate).
