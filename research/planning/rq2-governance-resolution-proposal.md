# RQ2 Governance Resolution & Methodological Specification

**Date**: 2026-08-17
**Status**: `RQ2_METHOD_SPEC_READY_FOR_CONTRACT_FREEZE`
**Base Commit**: `27e5336489cff2b88a9f3c8f28af8973a80c578e`
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (No implementation or experiments authorized; specification for contract freezing)
- RQ3: `DEFERRED`

---

## 1. Executive Summary & Complete Specification

All methodological components of RQ2 have been resolved, derived, and frozen prior to experimental execution:
1. **AE Seed Policy**: `ALL_FIVE_RETAINED_SEEDS` (`[42, 1337, 2026, 7, 99]`) with stratified inference and sample $\text{Mean} \pm \text{SD}$ reporting across model realizations.
2. **Scenario Unit**: `ROW_LEVEL` (each 115-feature vector evaluated individually under controlled context).
3. **Controlled Context Protocol**: `CTX_LOW` ($V=0, D=0 \implies R=0$) and `CTX_HIGH` ($V=1, D=1 \implies R=2$) with equal $0.5/0.5$ within-unit weighting.
4. **Structural Monotonicity**: $\Delta\text{UCR} \le 0$ and $\Delta\text{ACR} \le 0$ proven by truth-table construction. Negative $\Delta\text{UCR}$ alone is not inferred as policy superiority; primary estimand is the empirical joint trade-off.
5. **ACR Safety Margin**: `ACR_NONINFERIORITY_MARGIN = NONE_JUSTIFIED` / `NO_POST_HOC_ACR_MARGIN_ALLOWED = TRUE` / `NO_NONINFERIORITY_CLAIM_AUTHORIZED = TRUE`.
6. **Dependence-Aware Resampling Protocol**:
   - Benign: **Moving Block Bootstrap (MBB)** with block length $L = 100$ rows derived from `BENIGN_VALIDATION` autocorrelation decay.
   - Attack: **Device-Stratified Source-File Cluster Bootstrap** across 80 attack CSV files.
   - 95% BCa with deterministic fallback to 95% Percentile Block Bootstrap ($B = 2000$, RNG seed `20260817`).
   - Recorded formally in `research/amendments/rq2-dependence-aware-resampling-amendment-20260817.md`.
7. **Decision Latency Boundary**: Pure CPU policy evaluation timing via `time.perf_counter_ns()` with 10,000 warmup iterations and 100,000 timed evaluations.

---

## 2. Proposed Final RQ2 & H2 Wording

### Proposed Final RQ2 Wording
> *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*

### Proposed Final H2 Wording
> *"Consensus-gated response demotion will reduce unnecessary BLOCK_CONTAIN actions relative to the matched contextual policy; the magnitude of that reduction and the associated changes in attack containment and action severity will be quantified under the governed controlled-context evaluation."*

---

## 3. Truth-Table Proof & Structural Monotonicity

### Mathematical Proof of Context-Averaged Differences
With equal 50/50 context weighting across `CTX_LOW` and `CTX_HIGH`:
1. **For Benign Rows ($y_i = \text{Benign}$)**:
   $$d^{\text{UCR}}_{i, s} = \text{UCR}_{i, s}(P2) - \text{UCR}_{i, s}(P1) = \begin{cases} -0.5 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$
2. **For Attack Rows ($y_i = \text{Attack}$)**:
   $$d^{\text{ACR}}_{i, s} = \text{ACR}_{i, s}(P2) - \text{ACR}_{i, s}(P1) = \begin{cases} -0.5 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$
3. **For Action Severity**:
   $$d^{\text{ACS}}_{i, s} = \text{ACS}_{i, s}(P2) - \text{ACS}_{i, s}(P1) = \begin{cases} -1.0 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$

- **`RQ2_UCR_REDUCTION_STRUCTURALLY_MONOTONE_UNDER_P2 = TRUE`**
- **`RQ2_POLICY_SUPERIORITY_NOT_INFERRED_FROM_DELTA_UCR_ALONE = TRUE`**

---

## 4. Reconciled Populations & Authoritative Counts

- **`BENIGN_VALIDATION`**: 111,183 rows (used strictly for preflight audits, pipeline unit tests, and runtime verification; zero final-test access).
- **`BENIGN_FINAL_TEST`**: 111,193 rows across 9 devices.
- **`ATTACK_FINAL_TEST`**: 6,506,674 rows across 80 CSV files and 9 devices.
- **Strict Rule**: No policy weights, thresholds, window lengths, or statistical parameters may be tuned or selected using final-test data.

---

## 5. Frozen Dependence-Aware Bootstrap Resampling Protocol

### A. Benign Resampling (Moving Block Bootstrap)
- **Method**: Moving Block Bootstrap (MBB).
- **Frozen Block Length**: **$L = 100$ rows**, derived from `BENIGN_VALIDATION` empirical autocorrelation analysis across 115 features.
- **Algorithm**:
  1. For device $d$ with length $n_d$ in `BENIGN_FINAL_TEST`, sample $K_d = \lceil n_d / L \rceil$ starting indices $j \in \{0, 1, \dots, n_d - L\}$ with replacement.
  2. Concatenate the contiguous $L$-row blocks.
  3. Truncate sequence to exactly $n_d$ rows.

### B. Attack Resampling (Device-Stratified Cluster Bootstrap)
- **Method**: Cluster bootstrap over the 80 attack CSV files stratified by device.
- **Algorithm**:
  1. For device $d$ with $M_d$ attack CSV files, draw $M_d$ files uniformly with replacement.
  2. Each sampled file contributes all of its rows.
  3. Apply frozen family weighting: 50% Gafgyt / 50% Mirai on 7 dual-family devices; 100% Gafgyt on Ennio and Samsung.
  4. Within each family, apply equal weighting across available subtypes.

### C. Macro Aggregation per Replicate
For replicate $b \in \{1, \dots, 2000\}$ and AE seed $s \in \{42, 1337, 2026, 7, 99\}$:
$$T_b^{\text{UCR}, s} = \frac{1}{9}\sum_{d=1}^9 \Delta\text{UCR}_{d, s}^{(b)}, \quad T_b^{\text{ACR}, s} = \frac{1}{9}\sum_{d=1}^9 \Delta\text{ACR}_{d, s}^{(b)}$$

### D. BCa Jackknife Units & Fallback
- **Benign Jackknife Unit**: Delete-one-device (9 jackknife leaves).
- **Attack Jackknife Unit**: Delete-one-source-file within device stratum (80 jackknife leaves).
- **Degeneracy Fallback**: If jackknife variance is zero, acceleration $a$ is undefined, or adjusted quantiles fall outside $[0, 1]$, deterministically compute the **95% Percentile Block Bootstrap CI** ($B = 2000$, RNG seed `20260817`).

### E. Retained Matched Null Test
- Re-centered null test on benign data:
  $$p = \frac{1 + \sum_{b=1}^B \mathbb{I}(T_b^{\text{UCR}, s} - \overline{T}^{\text{UCR}, s} \le T_{\text{obs}}^{\text{UCR}, s})}{B + 1}$$
- Special cases: No usable units $\rightarrow p = \text{NA}$; all paired differences zero $\rightarrow p = 1.0$.
- Meaning: `TEST_TARGET = EVIDENCE_OF_NONZERO_UCR_REDUCTION_UNDER_PREDECLARED_POLICY`.

---

## 6. Decision Latency Timing Boundary

- **Scope**: CPU execution time for pure policy logic evaluation.
- **Boundary**: Starts when inputs ($A, V, D, C$) are available; stops when action enum (`MONITOR`, `RATE_LIMIT`, `BLOCK_CONTAIN`) is returned.
- **Protocol**: `time.perf_counter_ns()`, 10,000 warmup runs, 100,000 timed evaluations. Reporting Mean, Median, and 99th Percentile latency (in $\mu\text{s}$ or $\text{ns}$). Excludes detector inference and network firewall actuation.

---

## 7. Blocker Status & Classification

### Remaining Blocker Count
* **`0`** (All methodological decisions, estimands, populations, algorithms, and governance amendments are fully specified and frozen).

### Classification
### **`RQ2_METHOD_SPEC_READY_FOR_CONTRACT_FREEZE`**
