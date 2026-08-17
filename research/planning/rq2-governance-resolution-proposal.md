# RQ2 Governance Resolution & Methodological Specification

**Date**: 2026-08-17
**Status**: `RQ2_METHOD_SPEC_READY_FOR_FINAL_HUMAN_FREEZE`
**Base Commit**: `9f7463543c797bf25fe6314eb611212fd2d16a0f`
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (No implementation or experiments authorized; specification for review only)
- RQ3: `DEFERRED`

---

## 1. Executive Summary & Governance Freeze

Following human review of the initial re-entry packet and scenario-design correction:
1. **AE Seed Policy**: `ALL_FIVE_RETAINED_SEEDS` (`[42, 1337, 2026, 7, 99]`) approved with stratified bootstrap inference and sample $\text{Mean} \pm \text{SD}$ reporting across model realizations.
2. **Controlled Context Protocol**: `CTX_LOW` ($V=0, D=0 \implies R=0$) and `CTX_HIGH` ($V=1, D=1 \implies R=2$) with equal $0.5/0.5$ within-unit weighting approved for full policy-branch coverage.
3. **ACR Non-Inferiority Margin**: `ACR_NONINFERIORITY_MARGIN = NONE_JUSTIFIED` / `NO_POST_HOC_ACR_MARGIN_ALLOWED = TRUE` / `NO_NONINFERIORITY_CLAIM_AUTHORIZED = TRUE`.
4. **Window Independence Correction**: `NON_OVERLAPPING_DOES_NOT_IMPLY_INDEPENDENCE` recorded. Non-overlapping windows share no rows, but statistical independence is not assumed.
5. **Natural Scenario Unit**: **`ROW_LEVEL`** scenario unit recommended and formalized with cluster/block-aware dependence handling.
6. **Data Volume Feasibility**: Full population row-level evaluation is computationally trivial ($< 2$ seconds in vectorized NumPy). No downsampling required (`SAMPLING_REQUIRED = FALSE`).

---

## 2. Proposed Final RQ2 & H2 Wording

### Proposed Final RQ2 Wording
> *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*

### Proposed Final H2 Wording
> *"Adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduces unnecessary containment ($\Delta\text{UCR} < 0$) under controlled evaluation, while its empirical effect on attack containment ($\Delta\text{ACR}$) and action severity ($\Delta\text{ACS}$) is descriptively characterized with 95% confidence intervals."*

- **Primary Inferential Comparison**: $P1 \text{ vs } P2$
- **Primary Hypothesis Endpoint**: $\Delta\text{UCR} = \text{UCR}_{P2} - \text{UCR}_{P1}$ tested at $\alpha = 0.05$ (one-sided left-tail directional test: $H_0: \mathbb{E}[\Delta\text{UCR}] = 0 \text{ vs } H_1: \mathbb{E}[\Delta\text{UCR}] < 0$).
- **Mandatory Safety Co-Outcome**: $\Delta\text{ACR} = \text{ACR}_{P2} - \text{ACR}_{P1}$ reported with 95% BCa CI.
- **Secondary Outcomes**: $\Delta\text{ACS}$, Decision Latency (ms), and secondary comparisons ($P0 \text{ vs } P1$, $P0 \text{ vs } P2$) corrected via Holm-Bonferroni.

---

## 3. Natural Scenario Unit Assessment (Row-Level vs Window)

### Option A: ROW_LEVEL Scenario Unit (Recommended)
- **Concept**: Each governed N-BaIoT 115-feature vector $x_i$ constitutes one evaluation event/unit.
- **Scientific Strengths**:
  1. *Exact Match to Detector Decision Semantics*: Anomaly input $A(x_i) = \text{Decision}_{\text{IF}}(x_i)$ and consensus $C_s(x_i) = \mathbb{I}(\text{Decision}_{\text{IF}}(x_i) == \text{Decision}_{\text{AE}, s}(x_i))$ are inherently vector-level predictions.
  2. *Exact Metric Semantics*: Per-row $\text{UCR}_i$ and $\text{ACR}_i$ definitions are exact binary indicator evaluations without arbitrary averaging over arbitrary window lengths.
  3. *Eliminates Arbitrary Hyperparameters*: No artificial window length $W$ or stride $S$ must be invented.
  4. *Preserves Exact Cluster Metadata*: Row sequence index and source-file identity are preserved for cluster/block-aware dependence handling.
- **Dependence Handling**: Temporal correlation among adjacent rows within the same capture file is handled via **cluster / block bootstrap resampling** (resampling at the device / source-file level) rather than pretending rows are independent and identically distributed (IID).

### Option B: SOURCE_ORDER_WINDOW ($W > 1$)
- **Assessment**: Non-overlapping blocks of size $W$ contiguous rows.
- **Scientific Weaknesses**:
  1. $W$ is inherently arbitrary (no natural session or packet boundaries exist in N-BaIoT).
  2. Results vary with the choice of $W$.
  3. Grouping rows does not make non-overlapping windows independent due to the rolling decay features (100ms to 1min) and continuous attack execution.

### Recommendation
**`RECOMMENDED_SCENARIO_UNIT = ROW_LEVEL`** with device / source-file cluster resampling.

---

## 4. Authoritative N-BaIoT Dataset Semantics

From governed contracts (`mapping-contract.json`, `split-leakage-contract.json`, `feature-public-live-contract.json`):
- **Feature Vector Structure**: 115 continuous summary statistics across rolling time decay windows (100ms, 500ms, 1.5s, 10s, 1min).
- **Temporal Sequence**: CSV rows preserve the chronological flow-arrival order of capture.
- **Absence of Session Columns**: CSV files contain **no session IDs, no flow IDs, and no packet-level timestamps**.
- **Correlation Structure**: Rows within a source file exhibit temporal autocorrelation due to overlapping decay time windows.

---

## 5. Cluster Identifiers for Dependence-Aware Tracking

Every evaluation record preserves the following immutable metadata fields:
- `device_id`: Canonical device identity (1 of 9 N-BaIoT devices).
- `source_file_id`: Canonical source capture file identity.
- `ground_truth`: $y \in \{\text{Benign}, \text{Attack}\}$.
- `attack_family`: `BASHLITE`, `Mirai`, or `Benign`.
- `attack_subtype`: `combo, junk, scan, tcp, udp` (BASHLITE); `ack, scan, syn, udp, udpplain` (Mirai); `benign`.
- `source_order_index`: Exact zero-based row index within the source file.
- `partition`: `validation` or `final_test`.

---

## 6. Primary Controlled Context Design & Estimand

### Regimes
- **`CTX_LOW`**: $V = 0, D = 0 \implies R = 0$ (exercises low-risk branch: $A=1 \land R \le 1 \rightarrow \text{RATE\_LIMIT}$ under P1).
- **`CTX_HIGH`**: $V = 1, D = 1 \implies R = 2$ (exercises high-risk branch: $A=1 \land R \ge 2 \rightarrow \text{BLOCK\_CONTAIN}$ under P1).

### Weighting & Claim Boundary
- Within each underlying traffic row $i$, context weight is **50% LOW + 50% HIGH**.
- **`REAL_WORLD_CONTEXT_PREVALENCE_NOT_CLAIMED`**: Equal weighting is a controlled experimental coverage protocol across policy branches, NOT an empirical estimate of home-IoT context distribution.

### Traffic-Unit Metric Definitions
For underlying traffic row $i$ and AE seed $s$:

1. **For Benign Row $i$ ($y_i = \text{Benign}$)**:
   $$\text{UCR}_{i, s, k}(P) = \mathbb{I}(\text{Action}_{i, s, k}(P) == \text{BLOCK\_CONTAIN})$$
   $$\text{UCR}_{i, s}(P) = 0.5 \cdot \text{UCR}_{i, s, \text{LOW}}(P) + 0.5 \cdot \text{UCR}_{i, s, \text{HIGH}}(P)$$
   $$\text{ACR}_{i, s}(P) = \text{undefined / NA}$$

2. **For Attack Row $i$ ($y_i = \text{Attack}$)**:
   $$\text{ACR}_{i, s, k}(P) = \mathbb{I}(\text{Action}_{i, s, k}(P) == \text{BLOCK\_CONTAIN})$$
   $$\text{ACR}_{i, s}(P) = 0.5 \cdot \text{ACR}_{i, s, \text{LOW}}(P) + 0.5 \cdot \text{ACR}_{i, s, \text{HIGH}}(P)$$
   $$\text{UCR}_{i, s}(P) = \text{undefined / NA}$$

3. **Primary Paired Differences**:
   $$d^{\text{UCR}}_{i, s} = \text{UCR}_{i, s}(P2) - \text{UCR}_{i, s}(P1)$$
   $$d^{\text{ACR}}_{i, s} = \text{ACR}_{i, s}(P2) - \text{ACR}_{i, s}(P1)$$
   $$d^{\text{ACS}}_{i, s} = \text{ACS}_{i, s}(P2) - \text{ACS}_{i, s}(P1)$$

---

## 7. Hierarchical Aggregation & Statistical Dependence Structure

### Aggregation Hierarchy
$$\text{Row } i \longrightarrow \text{Context Condition } k \in \{\text{LOW}, \text{HIGH}\} \longrightarrow \text{Source File / Subtype} \longrightarrow \text{Device } d \longrightarrow \text{Seed } s \longrightarrow \text{Macro Mean across Devices/Seeds}$$

1. **Device Macro Aggregation**:
   To prevent high-volume capture files from dominating the results, metrics are computed within each device $d$ and summarized as unweighted macro means:
   $$\text{Macro\_UCR}_s(P) = \frac{1}{9}\sum_{d=1}^9 \text{UCR}_{d, s}(P), \quad \text{Macro\_ACR}_s(P) = \frac{1}{9}\sum_{d=1}^9 \text{ACR}_{d, s}(P)$$
2. **Attack-Family Weighting**:
   - For the 7 devices with both Gafgyt and Mirai: $\text{ACR}_{d, s} = 0.5 \cdot \text{ACR}_{d, s, \text{Gafgyt}} + 0.5 \cdot \text{ACR}_{d, s, \text{Mirai}}$.
   - For the 2 devices with Gafgyt only (`Ennio_Doorbell`, `Samsung_SNH_1011_N_Webcam`): $\text{ACR}_{d, s} = \text{ACR}_{d, s, \text{Gafgyt}}$.
3. **Resampling Protocol**:
   - **Cluster Resampling**: Bootstrap resamples at the device / source-file cluster level (or stationary block bootstrap within source file) to respect temporal autocorrelation.
   - Status: **`RQ2_STATISTICAL_GOVERNANCE_AMENDMENT_REQUIRED`** recorded to formally specify cluster/block bootstrap resampling in the RQ2 contract before final evaluation.

---

## 8. Data Volume & Feasibility

- **Validation Partition Scale**: $\approx 111,173$ rows across the 9 devices.
- **Evaluation Scale**: $111,173 \text{ rows} \times 2 \text{ contexts} \times 5 \text{ AE seeds} \times 3 \text{ policies} \approx 3.3 \times 10^6 \text{ decision evaluations}$.
- **Computational Benchmark**: Vectorized NumPy lookup evaluates 3.3M decisions in $< 1.5$ seconds on the development host.
- **Conclusion**: **`SAMPLING_REQUIRED = FALSE`**. Full-population row-level evaluation is computationally practical and eliminates sampling bias.

---

## 9. ACR Safety Evidence Disposition & Fallback Claim Logic

- **Literature Search Disposition**: Targeted academic search across intrusion-response literature identified **no standardized transferable non-inferiority percentage margin** for attack-containment rate (`ACR_MARGIN_TARGETED_SEARCH_RESULT = NO_DEFENSIBLE_STANDARD_MARGIN_IDENTIFIED`).
- **Governed Dispositions**:
  - `ACR_NONINFERIORITY_MARGIN = NONE_JUSTIFIED`
  - `NO_POST_HOC_ACR_MARGIN_ALLOWED = TRUE`
  - `NO_NONINFERIORITY_CLAIM_AUTHORIZED = TRUE`
- **Fallback Claim Logic**:
  - $\Delta\text{ACR}$ point estimate and 95% BCa CI are reported descriptively alongside $\Delta\text{UCR}$.
  - Without an approved margin, terms such as *"non-inferior"*, *"comparable"*, or *"no material degradation"* are strictly prohibited.

---

## 10. Classification

### **`RQ2_METHOD_SPEC_READY_FOR_FINAL_HUMAN_FREEZE`**
- All methodological questions (AE seeds, controlled context, row-level unit, attack weighting, device macro aggregation, cluster resampling, ACR safety claim boundaries) are resolved and specified.
- Awaiting human confirmation to freeze the formal RQ2 Research Contract (`research/contracts/rq2-policy-evaluation-contract.json`).
