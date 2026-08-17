# RQ2-IMPL-03 Increment Summary: Governed Policy Metrics and Hierarchical Macro Aggregation

**Increment ID:** `RQ2-IMPL-03`  
**Phase:** `03-frozen-baseline-decision-and-evaluation-harness`  
**Base Commit:** `9bd853f1f0e49db3224d54eb952ac98cca6020a3`  
**Governing Contract:** `research/contracts/rq2-policy-evaluation-contract.json` (SHA-256: `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09`)  
**Freeze ID:** `RQ2-CONTRACT-FREEZE-20260817-001`  

---

## 1. Objective

Implement the pure, deterministic metric and hierarchical macro aggregation layer for frozen RQ2:
1. **Row-level Metric Ownership Decision:** Reused the exact deterministic row-level properties from `MatchedRowEvaluation` (`ucr_contribution_p0/p1/p2`, `acr_contribution_p0/p1/p2`, `acs_contribution_p0/p1/p2`, `d_ucr`, `d_acr`, `d_acs`), avoiding conflicting definitions.
2. **Benign Hierarchical Aggregation:** Implemented $\text{row} \rightarrow \text{device mean} \rightarrow \text{equal-device unweighted macro}$ ($1/9$ weight per device).
3. **Attack Hierarchical Aggregation:** Implemented $\text{row} \rightarrow \text{subtype mean} \rightarrow \text{family mean (equal subtype weighting)} \rightarrow \text{device mean (50/50 for dual-family, 100\% Gafgyt for single-family)} \rightarrow \text{equal-device unweighted macro}$ ($1/9$ weight per device).
4. **Action Severity (ACS) Aggregation:** Aggregated separately for Benign and Attack populations across devices and macro averages.
5. **Streaming Accumulator Design:** Implemented $O(1)$ memory streaming aggregation (`PolicyMetricsAccumulator`) scaling to the 6.5M+ attack row final-test evaluation without loading rows in RAM.

---

## 2. Files Created and Modified

### Files Created:
* `src/homenet_aiss/evaluation/policy_metrics.py`: `PolicyTripletMetrics`, `DeviceBenignMetrics`, `SubtypeAttackMetrics`, `FamilyAttackMetrics`, `DeviceAttackMetrics`, `SeedMacroMetrics`, `HierarchicalMetricsSummary`, `PolicyMetricsAccumulator`, `canonicalize_family_name`, `canonicalize_subtype_name`, `SINGLE_FAMILY_DEVICES`, `DUAL_FAMILY_DEVICES`.
* `tests/test_rq2_policy_metrics.py`: 7 targeted unit test suites covering Delta convention ($P2 - P1$), string normalization, benign macro aggregation with unequal device volumes, attack 4-level hierarchy with unequal subtype/family volumes, structural monotonicity bounds, formal completeness enforcement, and contract parity.
* `.planning/phases/03-frozen-baseline-decision-and-evaluation-harness/RQ2-IMPL-03-SUMMARY.md`: This summary artifact.

### Files Modified:
* `src/homenet_aiss/evaluation/__init__.py`: Exported policy metrics classes and functions.
* `.planning/STATE.md`: Updated GSD increment state.

---

## 3. Interfaces and Data Structures Added

### A. `PolicyTripletMetrics` (Immutable Dataclass)
```python
@dataclass(frozen=True)
class PolicyTripletMetrics:
    p0: float
    p1: float
    p2: float

    @property
    def delta_p2_p1(self) -> float:
        """Strictly P2 - P1."""
        return self.p2 - self.p1
```

### B. Summary Hierarchy Types
* `DeviceBenignMetrics`: `(device_name, ae_seed, row_count, ucr, acs)`
* `SubtypeAttackMetrics`: `(device_name, family_name, subtype_name, ae_seed, row_count, acr, acs)`
* `FamilyAttackMetrics`: `(device_name, family_name, ae_seed, subtypes, acr, acs)`
* `DeviceAttackMetrics`: `(device_name, ae_seed, families, acr, acs)`
* `SeedMacroMetrics`: `(ae_seed, device_benign, device_attack, macro_ucr, macro_acr, macro_benign_acs, macro_attack_acs)`
* `HierarchicalMetricsSummary`: `(seed_macros, is_formal_complete)`

### C. `PolicyMetricsAccumulator`
* `__init__(formal_mode: bool = False)`
* `update(row: MatchedRowEvaluation) -> None`
* `update_batch(rows: Iterable[MatchedRowEvaluation]) -> None`
* `finalize() -> HierarchicalMetricsSummary`

---

## 4. Verification and Mathematical Proofs

1. **Delta Sign Convention:** Strictly $P2 - P1$ everywhere ($\Delta UCR = \text{Macro\_UCR}(P2) - \text{Macro\_UCR}(P1)$).
2. **Structural Monotonicity Bounds:** Verified $\Delta UCR \le 0, \Delta ACR \le 0, \Delta ACS \le 0$ across all input combinations.
3. **Hierarchical Macro vs Micro Proof:**
   - On a synthetic 2-device dataset with Device A (100 rows) and Device B (10 rows), Macro UCR evaluates to $0.30$ (unweighted equal-device average $0.5 \times 0.10 + 0.5 \times 0.50$), strictly differing from the micro-average of $0.13636$ ($15/110$).
   - On a synthetic attack dataset with unequal rows per subtype (100 vs 10) and unequal families (Gafgyt vs Mirai), the 4-level hierarchy preserves unweighted subtype averaging and 50/50 family weighting.
4. **Formal Completeness Enforcement:** `formal_mode=True` strictly verifies all 9 governed devices and required family structures are present.
5. **Contract Parity:** 100% field parity against `rq2-policy-evaluation-contract.json`.

---

## 5. Dataset and Artifact Boundaries

* **Real Dataset Rows Accessed:** **0 rows** (Pure synthetic fixtures used).
* **Final-Test Rows Accessed:** **0 rows** (`BENIGN_FINAL_TEST` and `ATTACK_FINAL_TEST` strictly untouched).
* **Inferential Statistics / Bootstrap:** **0** (No resampling, CIs, or hypothesis testing in this layer).
* **RQ2 Empirical Results:** **UNKNOWN / NOT_STARTED** (Engineering validation only).

---

## 6. Next Dependency

`RQ2-IMPL-04` — Dependence-Aware Resampling and Paired Contrast Statistics (Moving Block Bootstrap with $L=100$, Stratified Subtype-Cluster Bootstrap, percentile CIs, and matched null permutation test).
