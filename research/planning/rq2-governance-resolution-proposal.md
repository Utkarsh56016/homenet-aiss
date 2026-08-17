# RQ2 Governance Resolution & Scenario Design Proposal

**Date**: 2026-08-17  
**Status**: `RQ2_GOVERNANCE_PROPOSAL_READY_FOR_HUMAN_DECISION`  
**Base Commit**: `7c23ce687e32f9390dbdfd1d2159777a457cd84b`
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (No implementation or experiments authorized; proposal for review only)
- RQ3: `DEFERRED`

---

## 1. Governance Context & Prior Proposal Status

Following human review of the initial re-entry packet:
- **Decision 1 (AE Seed Policy)**: `ALL_FIVE_RETAINED_SEEDS` (`[42, 1337, 2026, 7, 99]`) is **APPROVED WITH CLARIFICATION**.
- **Decision 2 (900-Episode Round Count)**: `REJECTED_BY_HUMAN_GOVERNANCE` (Round counts lacked scientific/data-structural justification).
- **Decision 3 (Static Device V/D Mapping)**: `REJECTED_BY_HUMAN_GOVERNANCE` (Heuristic values collapsed the low-risk policy branch $R \le 1$).
- **Decision 4 (ACR Safety Claim Rule)**: `PARTIALLY_APPROVED_CLAIM_RULE_REJECTED` (CI including zero does not prove non-inferiority; `ACR_NONINFERIORITY_MARGIN = UNRESOLVED`).
- **Decision 5 (Hypothesis Lineage)**: `APPROVED` (Working H2/H3 superseded/incorporated into Phase-0 H2).
- **Decision 6 (Cost-Aware Baseline)**: `RESOLVE_BY_WORDING_NARROWING` (Narrow candidate RQ2 wording to remove P3 from primary scope).

---

## 2. Proposed Narrowed RQ2 Research Question

To eliminate the `RQ2_WORDING_COST_AWARE_BASELINE_MISMATCH` without altering frozen policy scopes, the following narrowed wording is prepared for final freeze:

> *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*

- **Primary Contrast**: $P1 \text{ vs } P2$
- **Primary Endpoint**: $\Delta\text{UCR} = \text{UCR}_{P2} - \text{UCR}_{P1}$
- **Mandatory Safety Co-Outcome**: $\Delta\text{ACR} = \text{ACR}_{P2} - \text{ACR}_{P1}$
- **Secondary Endpoints**: $\Delta\text{ACS}$, Decision Latency (ms)

---

## 3. Controlled Context Design ($V, D$)

### Rationale
Static device-level heuristic assignments collapsed $R \ge 3$ across all 9 devices, entirely eliminating the $R \le 1 \rightarrow \text{RATE\_LIMIT}$ policy branch. To rigorously test the response logic, contextual factors $V$ and $D$ must be evaluated as an **experimentally controlled factor protocol**.

### Design Specification
- Context factors: $V \in \{0, 1, 2, 3\}$ and $D \in \{0, 1, 2, 3\}$.
- Composite risk: $R(V, D) = V + D \in [0, 6]$.
- Policy operating regions:
  - **`LOW_CONTEXT` ($R \le 1$)**:
    - Condition $C_0: (V=0, D=0) \implies R=0$
    - Condition $C_1: (V=0, D=1) \implies R=1$
    - Condition $C_2: (V=1, D=0) \implies R=1$
    - *Policy Branch Exercised*: $A=1 \land R \le 1 \rightarrow \text{RATE\_LIMIT}$ (under P1) vs $\text{RATE\_LIMIT}$ if $C=1$ / $\text{MONITOR}$ if $C=0$ (under P2).
  - **`HIGH_CONTEXT` ($R \ge 2$)**:
    - Condition $C_3: (V=1, D=1) \implies R=2$
    - Condition $C_4: (V=2, D=2) \implies R=4$
    - Condition $C_5: (V=3, D=3) \implies R=6$
    - *Policy Branch Exercised*: $A=1 \land R \ge 2 \rightarrow \text{BLOCK\_CONTAIN}$ (under P1) vs $\text{BLOCK\_CONTAIN}$ if $C=1$ / $\text{RATE\_LIMIT}$ if $C=0$ (under P2).

### Protocol Options
- **Option 1 (Factorial 2-Region Design - Recommended)**: Evaluate each traffic episode under representative low-risk ($R \le 1$) and high-risk ($R \ge 2$) controlled conditions.
- **Option 2 (Full 16-Cell Factorial Grid)**: Evaluate all $4 \times 4$ combinations of $(V, D)$ for complete response-surface mapping.
- **Status**: `PROPOSED_FOR_HUMAN_APPROVAL`.

---

## 4. Episode Construction & Semantic Finding from Selection-Allowed Data

### N-BaIoT Semantic Finding
- Inspection of `research/contracts/mapping-contract.json` (Line 445) confirms:
  - CSV files contain **no session IDs, no flow IDs, and no packet-level timestamps**.
  - Rows are 115 continuous summary statistics computed over rolling time windows (100ms to 1min).
  - Rows preserve the chronological capture sequence of that device's run.
- **Scientific Finding**: Calling contiguous rows a "device session" is an invented construct. The authoritative terminology is **`FEATURE_VECTOR_WINDOW`** or **`SOURCE_ORDER_WINDOW`**.

### Deterministic Windowing Rule
- **Window Length ($W$)**: A window of $W$ contiguous feature vectors from the same source file.
  - *Candidate Sizes*: $W = 1$ (vector-level episode, exact rate equivalence), $W = 20$, or $W = 50$.
- **Stride ($S$)**: $S = W$ (non-overlapping windows to maintain sample independence).
- **Boundary Handling**: Trailing rows $< W$ at the end of a source file are deterministically dropped without padding.
- **Class / File Segmentation**: Windows never span across files, devices, or traffic classes.
- **Status**: `SCENARIO_DESIGN_PROPOSED_FOR_HUMAN_APPROVAL`.

---

## 5. Actual N-BaIoT Attack-Family Availability & Balancing

From authoritative metadata in `research/contracts/mapping-contract.json` (Lines 402–441):

| Device Name | Gafgyt (BASHLITE) Subtypes Present | Mirai Subtypes Present | Missing Mirai Data in N-BaIoT |
|---|---|---|---|
| `Danmini_Doorbell` | `combo, junk, scan, tcp, udp` (5/5) | `ack, scan, syn, udp, udpplain` (5/5) | None |
| `Ecobee_Thermostat` | `combo, junk, scan, tcp, udp` (5/5) | `ack, scan, syn, udp, udpplain` (5/5) | None |
| `Ennio_Doorbell` | `combo, junk, scan, tcp, udp` (5/5) | *None* (0/5) | **NO MIRAI DATA** |
| `Philips_B120N10_Baby_Monitor` | `combo, junk, scan, tcp, udp` (5/5) | `ack, scan, syn, udp, udpplain` (5/5) | None |
| `Provision_PT_737E_Security_Camera` | `combo, junk, scan, tcp, udp` (5/5) | `ack, scan, syn, udp, udpplain` (5/5) | None |
| `Provision_PT_838_Security_Camera` | `combo, junk, scan, tcp, udp` (5/5) | `ack, scan, syn, udp, udpplain` (5/5) | None |
| `Samsung_SNH_1011_N_Webcam` | `combo, junk, scan, tcp, udp` (5/5) | *None* (0/5) | **NO MIRAI DATA** |
| `SimpleHome_XCS7_1002_WHT_Security_Camera` | `combo, junk, scan, tcp, udp` (5/5) | `ack, scan, syn, udp, udpplain` (5/5) | None |
| `SimpleHome_XCS7_1003_WHT_Security_Camera` | `combo, junk, scan, tcp, udp` (5/5) | `ack, scan, syn, udp, udpplain` (5/5) | None |

### Governed Balancing Rule
- **Strict Rule**: Do NOT synthesize or infer missing Mirai data for `Ennio_Doorbell` or `Samsung_SNH_1011_N_Webcam`.
- **Attack Stratification**:
  - For the 7 devices with both attack families: Sample equally from Gafgyt and Mirai subtypes.
  - For the 2 devices with Gafgyt only: Sample across all 5 Gafgyt subtypes.

---

## 6. Exact Per-Episode Metric Definitions & Bootstrap Compatibility

### Mathematical Compatibility with $d_i = \text{UCR}_i(P2) - \text{UCR}_i(P1)$

Let episode $i$ consist of $W$ feature vectors from a single source partition.

1. **For Benign Episodes ($y_i = \text{Benign}$)**:
   $$\text{UCR}_i(P) = \frac{1}{W} \sum_{j=1}^W \mathbb{I}(\text{Action}_{i, j}(P) == \text{BLOCK\_CONTAIN}) \in [0, 1]$$
   $$\text{ACR}_i(P) = \text{undefined / NA}$$
   $$\text{Paired Difference for Benign Episode } i: \quad d_i = \text{UCR}_i(P2) - \text{UCR}_i(P1)$$

2. **For Attack Episodes ($y_i = \text{Attack}$)**:
   $$\text{ACR}_i(P) = \frac{1}{W} \sum_{j=1}^W \mathbb{I}(\text{Action}_{i, j}(P) == \text{BLOCK\_CONTAIN}) \in [0, 1]$$
   $$\text{UCR}_i(P) = \text{undefined / NA}$$
   $$\text{Paired Difference for Attack Episode } i: \quad \delta_i = \text{ACR}_i(P2) - \text{ACR}_i(P1)$$

3. **Hierarchical Aggregation Structure**:
   $$\text{Flow Vector } j \longrightarrow \text{Episode } i \longrightarrow \text{Context Condition } k \longrightarrow \text{Seed } s \longrightarrow \text{Macro Mean across Devices/Seeds}$$

4. **Bootstrap Resampling Unit**:
   - The Paired Bootstrap Difference Test for $\Delta\text{UCR}$ resamples over the set of $N_{\text{benign}}$ benign episodes.
   - The Bootstrap Confidence Interval for $\Delta\text{ACR}$ resamples over the set of $N_{\text{attack}}$ attack episodes.

---

## 7. Five-Seed + Context Dependence Structure (Pseudoreplication Protection)

```mermaid
graph TD
    A["Traffic Episode i (Independent Sampling Unit)"] --> B1["Controlled Context Low (R <= 1)"]
    A --> B2["Controlled Context High (R >= 2)"]
    B1 --> S1["AE Seed 42"]
    B1 --> S2["AE Seed 1337"]
    B1 --> S3["AE Seed 2026"]
    B1 --> S4["AE Seed 7"]
    B1 --> S5["AE Seed 99"]
    S1 --> P0["Policy P0 (A)"]
    S1 --> P1["Policy P1 (A + V + D)"]
    S1 --> P2["Policy P2 (A + V + D + C)"]
```

- **Independent Sampling Unit**: Traffic Episode $i$ (cluster level).
- **Within-Episode Controlled Factor**: Context Condition $k = (V, D)$.
- **Repeated Model Realization**: AE Seed $s \in \{42, 1337, 2026, 7, 99\}$.
- **Matched Policy Treatment**: $P \in \{P0, P1, P2\}$.
- **Statistical Guarantee**: Paired bootstrap resampling is performed at the *traffic episode* level, preventing pseudoreplication.

---

## 8. ACR Safety Evidence Task Specification & Fallback Claim Logic

### Targeted Research-Search Question for External Tools
> *"Is there a defensible published non-inferiority or clinically/operationally meaningful margin for degradation in attack-containment rate / true-positive containment effectiveness when evaluating adaptive or context-aware intrusion-response policies?"*

### Evidence Qualification Criteria
- **Qualifying Evidence**: Peer-reviewed empirical intrusion-response publications, formal network security standards, or pre-registered security trade-off criteria.
- **Disqualifying Evidence**: Arbitrary post-hoc numeric thresholds, general ML classifier conventions unrelated to security containment, or thresholds chosen after inspecting results.

### Fallback Claim Logic (If No Numeric Margin is Justified)
- **Status**: `ACR_NONINFERIORITY_MARGIN = UNRESOLVED`
- **Permitted Claims**:
  - *"Under the governed paired test, P2 reduced UCR by $\Delta\text{UCR}$ ($p < 0.05$)."*
  - *"Observed $\Delta\text{ACR}$ was $X$ with 95% BCa CI $[L, U]$."*
  - *"Attack containment was descriptively characterized across evaluation episodes."*
- **Prohibited Claims** (without an approved margin):
  - Prohibited: *"P2 demonstrated non-inferior attack containment."*
  - Prohibited: *"P2 maintained comparable attack containment without material degradation."*
  - (Merely observing that a 95% CI includes zero does not prove non-inferiority).

---

## 9. Historical Proposals Override Register

The following earlier proposal elements are formally **rejected and superseded**:
1. `900_EPISODE_ROUND_COUNT_PROPOSAL`: Overridden by selection-allowed population windowing.
2. `STATIC_DEVICE_VD_HEURISTIC_MAPPING`: Overridden by controlled context factor protocol ($R \le 1$ vs $R \ge 2$).
3. `CI_CONTAINS_ZERO_PROVES_NON_INFERIORITY`: Overridden by descriptive CI reporting without ad-hoc non-inferiority claims.

---

## 10. Summary of Proposal Status & Next Steps

### **`RQ2_GOVERNANCE_PROPOSAL_READY_FOR_HUMAN_DECISION`**
- All 6 human decisions have been recorded and incorporated.
- RQ2 remains `NOT_STARTED`.
- Implementation remains blocked until human authorization of the controlled context design and windowing parameters.
