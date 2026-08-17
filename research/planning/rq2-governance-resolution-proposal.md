# RQ2 Governance Resolution Proposal (Three Core Blockers & Methodology Reconciliation)

**Date**: 2026-08-17  
**Status**: `RQ2_GOVERNANCE_PROPOSAL_READY_FOR_HUMAN_DECISION`  
**Base Commit**: `9b9758a4953b54f323f166749eb28fbe1dac18c1`  
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (Implementation not authorized; proposal for review only)
- RQ3: `DEFERRED`

---

## 1. Executive Summary

Following human confirmation of the core RQ2 design (`P0/P1/P2`, $A = \text{Decision}_{\text{IF}}$, $C = \text{IF/AE agreement}$, offline matched evaluation), this proposal presents concrete, reproducible solutions for the three remaining implementation-blocking governance items (`UNK-RQ2-01`, `UNK-RQ2-02`, `UNK-RQ2-03`) and reconciles project-source baseline and terminology mismatches.

This document is a **governance proposal for human approval**. No RQ2 policy code, scenario generators, or experimental runs have been initiated.

---

## 2. UNK-RQ2-01 — Autoencoder Seed Policy Analysis & Recommendation

### Evaluation of Options
1. **Option A: Single Predeclared Seed (e.g., Seed 42)**
   - *Scientific Validity*: Simple, deterministic.
   - *Risk*: Risk of perceived seed selection bias / cherry-picking if not justified pre-outcome.
   - *Complexity*: Low.
2. **Option B: All Five Retained Seeds Evaluated Independently (`[42, 1337, 2026, 7, 99]`)**
   - *Scientific Validity*: High; preserves full Track A model lineage and eliminates seed selection bias.
   - *Pseudoreplication Protection*: Multiple AE seed evaluations of the *same* scenario are model variations, not independent traffic samples. Therefore, paired differences and bootstrap inference are performed *within each seed* over the scenario set, and the 5 resulting point estimates and CIs are summarized via $\text{Mean} \pm \text{SD}$ (matching the Phase 0 Macro-F1 protocol).
   - *Complexity*: Moderate; standard 5-fold evaluation pipeline.
3. **Option C: Deterministic Aggregate Consensus Across Seeds (Majority Vote)**
   - *Scientific Validity*: Produces a single ensemble consensus $C(x) = \mathbb{I}(\sum_{s=1}^5 \text{Decision}_{\text{AE}, s}(x) \ge 3 == \text{Decision}_{\text{IF}}(x))$.
   - *Risk*: Introduces an untracked secondary ensemble layer for $C$ that was not frozen in Track A.
   - *Complexity*: Moderate.

### Proposed Recommendation: Option B (Full 5-Seed Stratified Evaluation)
- **Status**: `PROPOSED_FOR_HUMAN_APPROVAL`
- **Protocol**:
  1. For each seed $s \in \{42, 1337, 2026, 7, 99\}$, generate the consensus signal $C_s(x) = \mathbb{I}(\text{Decision}_{\text{IF}}(x) == \text{Decision}_{\text{AE}, s}(x))$.
  2. Evaluate policies P0, P1, and P2 across the matched scenario set under seed $s$.
  3. Compute $\Delta\text{UCR}_s$, $\Delta\text{ACR}_s$, $\Delta\text{ACS}_s$, and 95% BCa CIs independently per seed.
  4. Report individual per-seed results and the overall $\text{Mean} \pm \text{SD}$ across the 5 seeds.

---

## 3. UNK-RQ2-02 — Scenario & Episode Design Proposal

### Design Principles (Selection-Allowed Information Only)
- Primary evaluation consumes Track B matched replay fixtures generated from validation/test feature streams without inspecting final outcome labels.
- Symmetrical balance across devices and ground-truth traffic classes.

### Proposed Structure
- **Scenario Unit**: A discrete evaluation episode consisting of a windowed sequence of flow records from a specific device session.
- **Scenario ID Convention**: `SCEN-RQ2-<device_id>-<partition>-<seq_num:04d>`.
- **Target Episode Volume**:
  - 100 scenario episodes per device $\times$ 9 N-BaIoT devices = **900 scenario episodes**.
  - **Class Balance**: 50 Benign episodes and 50 Attack episodes per device (balanced across representative attack families: Bashlite and Mirai variants where supported).
- **Contextual Attachment**:
  - Each scenario carries immutable metadata: `device_id`, `ground_truth` ($y \in \{\text{Benign}, \text{Attack}\}$), `device_importance` ($D$), and `vulnerability_level` ($V$).
- **Matched Pairing Key**: `PAIR-RQ2-POLICY-MATCHED-001`.
  - Every scenario episode $i$ is evaluated under P0, P1, and P2 identically.
- **Status**: `SCENARIO_DESIGN_PROPOSED_FOR_HUMAN_APPROVAL`.

---

## 4. Context Mapping Specification ($V, D$)

### Governance Separation
- Exact device-specific CVE/CVSS mappings are separated from heuristic device-class priors (`CVE_HEURISTIC_SEMANTIC_CONFLICT = false`).
- All $V$ values below are explicitly categorized as `HEURISTIC_VENDOR_OR_DEVICE_CLASS_RISK`.

### Proposed 9-Device Mapping Table
| Device Name | Device Class | Asset Importance ($D$) | Rationale for $D$ | Vulnerability Level ($V$) | Rationale for $V$ | $V$ Mode | Composite Risk $R = V+D$ |
|---|---|---|---|---|---|---|---|
| `Danmini_Doorbell` | Smart Doorbell | 2 (High) | Perimeter physical access | 2 (High) | Known IoT auth bypass prior | `HEURISTIC_PRIOR` | 4 (High) |
| `Ecobee_Thermostat` | HVAC Thermostat | 2 (High) | Climate/facility control | 1 (Medium) | Enterprise IoT vendor prior | `HEURISTIC_PRIOR` | 3 (High) |
| `Ennio_Doorbell` | Smart Doorbell | 2 (High) | Perimeter physical access | 3 (Critical) | Unauthenticated RTSP/door relay prior | `HEURISTIC_PRIOR` | 5 (High) |
| `Philips_B120N10_Baby_Monitor` | Living Space Monitor | 3 (Critical) | Sensitive privacy/AV monitoring | 2 (High) | Known wireless streaming vulnerability | `HEURISTIC_PRIOR` | 5 (High) |
| `Provision_PT_737E_Security_Camera` | IP Camera | 2 (High) | Video surveillance | 2 (High) | Embedded web server vulnerability | `HEURISTIC_PRIOR` | 4 (High) |
| `Provision_PT_838_Security_Camera` | IP Camera | 2 (High) | Video surveillance | 2 (High) | Embedded web server vulnerability | `HEURISTIC_PRIOR` | 4 (High) |
| `Samsung_SNH_1011_N_Webcam` | Smart Webcam | 2 (High) | Video monitoring | 2 (High) | Default credential / RTSP prior | `HEURISTIC_PRIOR` | 4 (High) |
| `SimpleHome_XCS7_1002_WHT_Security_Camera` | IP Camera | 2 (High) | Video surveillance | 2 (High) | Generic consumer camera prior | `HEURISTIC_PRIOR` | 4 (High) |
| `SimpleHome_XCS7_1003_WHT_Security_Camera` | IP Camera | 2 (High) | Video surveillance | 2 (High) | Generic consumer camera prior | `HEURISTIC_PRIOR` | 4 (High) |

- **Status**: `PROPOSED_FOR_HUMAN_APPROVAL`.

---

## 5. UNK-RQ2-03 — ACR Safety Criterion & Material-Degradation Treatment

### Repository Evidence Search
- Search of `research/position/`, `research/evaluation/`, `research/contracts/`, and `research/literature/` yields no pre-existing numeric margin for attack containment degradation: `NO_JUSTIFIED_NUMERIC_ACR_MARGIN_FOUND`.
- Inventing an ad-hoc numeric non-inferiority margin (e.g. $-\delta = -0.01$) without empirical calibration would violate governance integrity.

### Proposed Resolution
- **Approach**: Retain $\Delta\text{ACR} = \text{ACR}_{P2} - \text{ACR}_{P1}$ as a **mandatory descriptive safety co-outcome** reported with full 95% BCa Bootstrap CIs alongside $\Delta\text{UCR}$.
- **Claim Rule**:
  - If the 95% CI for $\Delta\text{ACR}$ includes zero or is positive, and $\Delta\text{UCR} < 0$, H2 is supported.
  - If $\Delta\text{ACR}$ shows a statistically significant decrease ($\text{Upper bound of 95\% CI} < 0$), no claim of unqualified policy superiority may be made, and the trade-off must be reported descriptively.
- **Status**: `PROPOSED_FOR_HUMAN_APPROVAL`.

---

## 6. Cost-Aware Baseline Consistency

### Observation
- The candidate RQ2 wording references *"matched anomaly-only, contextual, and cost-aware baselines"*.
- However, P3 (cost-aware policy) was categorized as `OPTIONAL_SECONDARY_NOT_FROZEN` in Phase 0 contracts.
- Flag: **`RQ2_WORDING_COST_AWARE_BASELINE_MISMATCH`**.

### Recommendation
- In the final formal RQ2 contract, clarify that the primary inferential evaluation tests the progression $P0 \rightarrow P1 \rightarrow P2$, while $P3$ remains an optional secondary sensitivity exploration.

---

## 7. Architecture & PRD Override Register

The following historical engineering and product concepts from external project sources are explicitly **overridden by Phase 0 scientific governance** and do **NOT** control RQ2 experiments:

1. **Continuous Anomaly Combination ($S = w_1 S_{\text{IF}} + w_2 S_{\text{AE}}$)**: Overridden by discrete binary anomaly input $A = \text{Decision}_{\text{IF}}$ and discrete agreement term $C$.
2. **Continuous Confidence Heuristic**: Overridden by binary model agreement reliability proxy $C \in \{0, 1\}$.
3. **Linear Risk Formula ($R = \alpha A + \beta V + \gamma D$)**: Overridden by gated structural logic ($A$ as threshold trigger, $R(V, D) = V + D$ as severity regulator, $C$ as demotion gate).
4. **Ad-Hoc Vendor Score Multipliers**: Overridden by governed ordinal domain $V \in \{0, 1, 2, 3\}$.
5. **VLAN "ISOLATE" Terminology**: Overridden by `BLOCK_CONTAIN` (host firewall filtering).
6. **Continuous Adaptation / Honeypot Feedback**: Overridden by the strict deferral of RQ3.

---

## 8. Exact Human Decisions Required

Before implementation planning and contract freezing can begin, the human scientific reviewer must decide:

1. [ ] **Approve 5-Seed Stratified Evaluation** (Option B) for `UNK-RQ2-01`.
2. [ ] **Approve 900-Episode Scenario Structure** (100 per device, 50/50 balance) for `UNK-RQ2-02`.
3. [ ] **Approve Heuristic Device Mapping Table** ($V$ and $D$ values) for the 9 N-BaIoT devices.
4. [ ] **Approve Descriptive CI Treatment for $\Delta\text{ACR}$** (Option B) for `UNK-RQ2-03`.
5. [ ] **Confirm Hypothesis Lineage Reconciliation** (Working H2/H3 $\rightarrow$ Phase-0 H2).

---

## 9. Proposal Classification

### **`RQ2_GOVERNANCE_PROPOSAL_READY_FOR_HUMAN_DECISION`**
