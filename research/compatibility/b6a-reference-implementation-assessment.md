# HomeNet-AiSS — Phase B6-A Reference Implementation Strategy Assessment
**Evaluation of Feature Extraction Engine Strategies for Live N-BaIoT Compatibility**

---

## 1. Strategy Comparison

| Evaluation Dimension | Option A: Wrap Original AfterImage (Kitsune-py) | Option B: Clean-Room Reimplementation with Golden Validation | Option C: Disconnect Live Stream (Incompatible) |
|---|---|---|---|
| **Description** | Direct vendoring / wrapper around `ymirsky/Kitsune-py` `AfterImage.py` & `netStat.py`. | Native, type-safe Python/NumPy implementation of AfterImage equations in `homenet_aiss.ingestion`. | Declare live packet ingestion incompatible with frozen N-BaIoT models. |
| **Mathematical Correctness** | Exact reference baseline. | Exact (verified against reference output / golden test vectors). | N/A (aborts live integration). |
| **Code Quality & Typing** | Legacy untyped Python code from 2018; requires patching for Python 3.10+. | Fully typed with Pydantic / dataclasses, conforming to project standards. | N/A. |
| **Dependency Footprint** | External Git submodule or copy of legacy scripts. | Zero new external dependencies (uses standard NumPy and Scapy already in project). | Zero. |
| **Memory & State Control** | Unbounded Python dicts per stream key (risk of memory leak over days). | Explicit bounded LRU / state expiration cache with bounded memory. | None. |
| **Edge & Jetson Suitability** | Slower pure Python dict lookups; legacy structure. | Optimized NumPy vectorization and clean Cython/C++ upgrade path. | None. |
| **Testability** | Difficult to mock and isolate in unit tests. | Clean component unit tests and golden-vector parity verification. | N/A. |

---

## 2. Trade-Off Analysis & Recommendation

### Recommendation: **Option B (Clean-Room Implementation Validated Against Reference Vectors)**

1. **Defensibility**:
   - The AfterImage mathematical formulas (exponential decay $\delta = 2^{-\lambda \Delta t}$, running weights, linear sums, squared sums, cross-product sums, magnitude, radius, covariance, PCC) are fully published, peer-reviewed, and deterministic.
   - Reimplementing these clean mathematical equations natively in `src/homenet_aiss/ingestion/` avoids legacy technical debt while guaranteeing exact semantic parity.

2. **Integration Architecture for Phase B6-B**:
   - Create `src/homenet_aiss/ingestion/stream_stats.py` implementing `Damped1DStat` and `Damped2DStat`.
   - Create `src/homenet_aiss/ingestion/packet_feature_adapter.py` mapping live `PacketMetadata` directly to the ordered 115-feature NumPy array.
   - Validate numerical parity against synthetic golden packet traces and reference vectors.

3. **Performance & Memory Guardrails**:
   - Implement state table expiration (evicting stale stream keys that have decayed below $\epsilon = 10^{-5}$).
   - Guarantee single-packet latency $< 1$ ms on modern x86/ARM64 CPU cores.
