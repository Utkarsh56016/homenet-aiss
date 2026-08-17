# RQ2 Governance Resolution & Methodological Specification

**Date**: 2026-08-17
**Status**: `RQ2_METHOD_SPEC_READY_FOR_FINAL_HUMAN_FREEZE`
**Base Commit**: `def83210bf84d242ada1ca81f76e6028f3b81960`
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (No implementation or experiments authorized; specification for review only)
- RQ3: `DEFERRED`

---

## 1. Structural Monotonicity Derivation & Truth-Table Proof

Under the frozen policy definitions (`POLICY-RQ2-P1-001`, `POLICY-RQ2-P2-001`), P2 differs from P1 strictly by demoting the action severity by one level when consensus $C = 0$.

### Truth Table (Single Evaluation Vector $x_i$, Seed $s$)
| Case | $A$ | $C$ | Context | $R$ | P1 Action | P2 Action | $\text{Contain}(P1)$ | $\text{Contain}(P2)$ | $\Delta\text{Contain}$ | $\text{ACS}(P1)$ | $\text{ACS}(P2)$ | $\Delta\text{ACS}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 0 | LOW | 0 | `MONITOR` | `MONITOR` | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | 0 | 0 | HIGH | 2 | `MONITOR` | `MONITOR` | 0 | 0 | 0 | 0 | 0 | 0 |
| 3 | 0 | 1 | LOW | 0 | `MONITOR` | `MONITOR` | 0 | 0 | 0 | 0 | 0 | 0 |
| 4 | 0 | 1 | HIGH | 2 | `MONITOR` | `MONITOR` | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | 1 | 1 | LOW | 0 | `RATE_LIMIT` | `RATE_LIMIT` | 0 | 0 | 0 | 1 | 1 | 0 |
| 6 | 1 | 1 | HIGH | 2 | `BLOCK_CONTAIN` | `BLOCK_CONTAIN` | 1 | 1 | 0 | 2 | 2 | 0 |
| 7 | 1 | 0 | LOW | 0 | `RATE_LIMIT` | `MONITOR` | 0 | 0 | 0 | 1 | 0 | -1 |
| 8 | 1 | 0 | HIGH | 2 | `BLOCK_CONTAIN` | `RATE_LIMIT` | 1 | 0 | -1 | 2 | 1 | -1 |

### Mathematical Proof of Context-Averaged Differences
With equal 50/50 context weighting across `CTX_LOW` and `CTX_HIGH`:
1. **For Benign Rows ($y_i = \text{Benign}$)**:
   $$d^{\text{UCR}}_{i, s} = \text{UCR}_{i, s}(P2) - \text{UCR}_{i, s}(P1) = \begin{cases} -0.5 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$
2. **For Attack Rows ($y_i = \text{Attack}$)**:
   $$d^{\text{ACR}}_{i, s} = \text{ACR}_{i, s}(P2) - \text{ACR}_{i, s}(P1) = \begin{cases} -0.5 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$
3. **For Action Severity**:
   $$d^{\text{ACS}}_{i, s} = \text{ACS}_{i, s}(P2) - \text{ACS}_{i, s}(P1) = \begin{cases} -1.0 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$

### Scientific Implication
- **`RQ2_UCR_REDUCTION_STRUCTURALLY_MONOTONE_UNDER_P2 = TRUE`**: Because $d^{\text{UCR}}_{i, s} \le 0$ everywhere, $\Delta\text{UCR} \le 0$ is guaranteed by policy construction whenever any benign IF-positive disagreements occur.
- **`RQ2_POLICY_SUPERIORITY_NOT_INFERRED_FROM_DELTA_UCR_ALONE = TRUE`**: Observing $\Delta\text{UCR} < 0$ is NOT evidence of unconstrained policy superiority; it is the mechanistic consequence of demotion.
- **Empirical Estimand**: The true empirical question is the **JOINT TRADE-OFF** between the reduction in false containment ($\Delta\text{UCR} < 0$) and the corresponding reduction in attack containment ($\Delta\text{ACR} \le 0$).

---

## 2. Revised Candidate RQ2 & H2 Wording

### Revised Candidate RQ2 Wording
> *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*

### Revised Candidate H2 Wording
> *"Consensus-gated response demotion will reduce unnecessary BLOCK_CONTAIN actions relative to the matched contextual policy; the magnitude of that reduction and the associated changes in attack containment and action severity will be quantified under the governed controlled-context evaluation."*

### Phase-0 Predeclared Statistical Test Role
- **Status**: Retained for historical continuity.
- **Meaning**: `TEST_TARGET = EVIDENCE_OF_NONZERO_UCR_REDUCTION_UNDER_PREDECLARED_POLICY` (confirms whether empirical IF-positive disagreements occur on benign traffic; not an unconstrained test of policy superiority).

---

## 3. Authoritative Population Reconciliation

### Validation Row Count Reconciliation
- **Reported in earlier draft**: 111,173 rows
- **Authoritative count in `split-leakage-contract.json` (Line 398)**: **`111,183 rows`**
- **Discrepancy Cause**: A typographical error in the summary table (off by 10 rows); exact sum of per-device validation rows:
  $$9909 + 2622 + 7820 + 35048 + 12430 + 19702 + 10430 + 9317 + 3905 = 111,183 \text{ rows}$$

### Final Evaluation Populations (Metadata Only)
- **`BENIGN_VALIDATION`**: 111,183 rows (used strictly for preflight, mock verification, and unit tests; zero final-test access).
- **`BENIGN_FINAL_TEST`**: 111,193 rows across 9 devices.
- **`ATTACK_FINAL_TEST`**: 6,506,674 rows across 80 CSV files and 9 devices.
- **Strict Rule**: No policy weights, thresholds, or statistical parameters may be tuned or selected using `BENIGN_FINAL_TEST` or `ATTACK_FINAL_TEST`.

---

## 4. Exact Resampling Protocol & Statistical Governance

### Cluster Structure from Metadata
1. **Benign Final Data**: 9 devices with exactly 1 contiguous capture partition per device (size 2,624 to 35,048 rows).
2. **Attack Final Data**: 80 attack CSV files across 9 devices (averaging $\approx 9$ files per device across Gafgyt and Mirai subtypes).

### Proposed Resampling Protocol: Stratified Cluster & Block Bootstrap
- **Attack Uncertainty**: Stratified cluster bootstrap by device, resampling the 80 attack source files / subtype runs with replacement.
- **Benign Uncertainty**: Moving block bootstrap (or stationary block bootstrap) of contiguous row blocks within each device's benign sequence, preserving chronological correlation.
- **Governance Status**: **`RQ2_STATISTICAL_GOVERNANCE_AMENDMENT_REQUIRED`** to formally specify the block/cluster bootstrap algorithm and parameters prior to execution.
- **BCa / Fallback**: If BCa acceleration ($a$) is unstable under cluster/block jackknife, deterministically fallback to **95% Percentile Block Bootstrap CI** with $B = 2000$ replicates and fixed RNG seed `20260817`.

---

## 5. Aggregation & Weighting Specification

1. **Equal-Device Macro Aggregation**:
   $$\text{Macro\_UCR}_s(P) = \frac{1}{9}\sum_{d=1}^9 \text{UCR}_{d, s}(P), \quad \text{Macro\_ACR}_s(P) = \frac{1}{9}\sum_{d=1}^9 \text{ACR}_{d, s}(P)$$
2. **Attack-Family Weighting**:
   - For the 7 dual-family devices: $\text{ACR}_{d, s} = 0.5 \cdot \text{ACR}_{d, s, \text{Gafgyt}} + 0.5 \cdot \text{ACR}_{d, s, \text{Mirai}}$.
   - For the 2 Gafgyt-only devices (`Ennio_Doorbell`, `Samsung_SNH_1011_N_Webcam`): $\text{ACR}_{d, s} = \text{ACR}_{d, s, \text{Gafgyt}}$.
3. **Decision Latency Boundary**:
   - Measures pure CPU evaluation time for policy decision logic. Excludes detector inference, feature extraction, and network actuation overhead.

---

## 6. Remaining Blockers & Final Classification

### Remaining Blocker Count
* **`1`**: Formal authoring of `RQ2_STATISTICAL_GOVERNANCE_AMENDMENT_REQUIRED` into the formal execution contract (`research/contracts/rq2-policy-evaluation-contract.json`).

### Final Classification
### **`RQ2_METHOD_SPEC_READY_FOR_FINAL_HUMAN_FREEZE`**
