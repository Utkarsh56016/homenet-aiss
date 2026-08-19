# HomeNet-AiSS — Phase B6-A Live 115-Feature Semantic Compatibility Lock
**Authoritative Compatibility Investigation & Governance Lock Document**

---

## 1. Executive Summary

- **Phase**: B6-A (Live 115-Feature Semantic Compatibility Lock)
- **Status**: `B6A_COMPATIBILITY_INVESTIGATION_COMPLETE`
- **Disposition**: **`B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK`**
- **Governed Schema Header SHA-256**: `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`
- **Total Features**: Exactly 115 continuous float64 numeric features across 5 feature families.

> [!IMPORTANT]
> **Primary Engineering Boundary**:
> The frozen 115 features are **per-packet online damped incremental statistics** (AfterImage framework), **NOT** conventional completed 5-tuple flow records. A conventional bidirectional flow builder cannot feed the frozen models. Phase B6-B must implement an incremental packet stream statistic engine.

---

## 2. Facts

1. **Frozen Dataset & Schema**:
   - Dataset: UCI N-BaIoT (`DS-NBAIOT-UCI-2018`, DOI: `10.24432/C5RC8J`).
   - Feature count: Exactly 115 continuous features per observation vector.
   - Header SHA-256 digest: `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`.
2. **Feature Family Structure**:
   - `MI_dir` (Host MAC-IP 1D stream): 3 statistics $\times$ 5 lambdas = 15 features.
   - `H` (Host IP 1D stream): 3 statistics $\times$ 5 lambdas = 15 features.
   - `HH` (Host-to-Host IP pair 2D stream): 7 statistics $\times$ 5 lambdas = 35 features.
   - `HH_jit` (Host-to-Host Jitter 1D stream): 3 statistics $\times$ 5 lambdas = 15 features.
   - `HpHp` (Socket-to-Socket 4-tuple 2D stream): 7 statistics $\times$ 5 lambdas = 35 features.
   - Sum: $15 + 15 + 35 + 15 + 35 = 115$ features.
3. **Decay Parameters**:
   - 5 exponential decay rates: $\lambda \in \{5.0, 3.0, 1.0, 0.1, 0.01\}$ with decay factor $\delta = 2^{-\lambda \Delta t}$.
4. **Frozen Preprocessing Pipeline**:
   - Raw 115-vector $\to$ `inf` $\to$ `NaN` $\to$ Frozen Benign Training Medians $\to$ Frozen `StandardScaler` (fit on imputed benign training data only) $\to$ Frozen Anomaly Detector (`IsolationForest` / `Autoencoder`).

---

## 3. Evidence

1. **Repository Parity**:
   - `GovernedContractLoader.FROZEN_115_FEATURE_NAMES` contains the exact ordered 115 feature columns matching `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`.
   - All 9 per-device preprocessor artifacts (`preprocessor.joblib`) store frozen medians and `StandardScaler` parameters with dimension 115.
2. **Primary Literature**:
   - Meidan et al. (IEEE Pervasive Computing 2018) confirms that N-BaIoT features are generated via AfterImage streaming incremental statistics on packet arrivals.
   - Mirsky et al. (NDSS 2018) provides the exact mathematical derivations for 1D and 2D incremental damped statistics.
3. **Open-Source Implementation Truth**:
   - `ymirsky/Kitsune-py` (`netStat.py`, `incStat.py`) confirms state keys, initialization rules ($w=1, \mu=v, \sigma^2=0$), and packet demultiplexing.

---

## 4. Assumptions

1. **Timestamp Monotonicity**:
   - Live packet arrival timestamps satisfy $\Delta t \ge 0$. Any out-of-order packet with $\Delta t < 0$ is treated with $\Delta t = 0$ to prevent negative decay.
2. **Precision**:
   - Microsecond timestamp precision is sufficient to avoid numerical instability in $2^{-\lambda \Delta t}$.

---

## 5. Unknowns & Unresolved Points

1. **Multi-Scale Warm-Up Period**:
   - Cold-start feature vectors on live startup will produce lower weights ($w \ll w_{\text{steady}}$) for long decay windows ($\lambda=0.01$, half-life $\sim 100$s) until steady state is reached.
2. **Live Physical Device Domain Transfer**:
   - Evaluating non-identical physical testbed hardware against frozen per-device N-BaIoT models remains a distinct behavioral mismatch risk.

---

## 6. Risks

1. **Flow vs Packet Confusion Risk**:
   - Attempting to use a standard session-level 5-tuple flow aggregator will result in complete semantic incompatibility and immediate model failure.
2. **Memory Leak Risk**:
   - Unbounded state tables for dynamic IPs/ports could cause memory growth without LRU state eviction.

---

## 7. Decision & Gate Disposition

### Disposition: **`B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK`**

#### Justification:
- All 115 feature semantics, state keys, update equations, and decay factors are mathematically resolved and verified.
- The Phase B5 capture layer provides the required raw packet fields.
- Compatibility requires an **AfterImage-equivalent damped packet stream engine** in Phase B6-B rather than a conventional flow builder.

#### Authorized Next Steps for Phase B6-B:
1. Implement `src/homenet_aiss/ingestion/stream_stats.py` (Damped 1D/2D statistics).
2. Implement `src/homenet_aiss/ingestion/packet_feature_adapter.py` (Mapping packets to 115-vectors).
3. Validate parity against reference golden test fixtures before connecting to frozen detectors.
