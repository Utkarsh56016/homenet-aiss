# HomeNet-AiSS — RQ4 Research Extension Positioning Document

**Document ID:** `POS-RQ4-EXTENSION-20260818-001`  
**Status:** `GOVERNED_RESEARCH_EXTENSION_POSITION`  
**Governance Scope:** `RQ4_ISOLATED_EXTENSION`  
**Date:** 2026-08-18  

---

## 1. Executive Summary & Opening Purpose

The HomeNet-AiSS program has formally closed the core detection and decision research questions under strict scientific governance:
- **RQ1:** `CLOSED` — Hypothesis $H_1$ `NOT_SUPPORTED` (Autoencoders did not achieve statistically non-inferior attack detection compared to Isolation Forests under the frozen dataset, feature, and split contract). Detector inference latency and whole-process memory on x86_64 were characterized.
- **RQ2:** `CLOSED` — Hypothesis $H_2$ `SUPPORTED` under governed controlled offline evaluation (Consensus-gated defense $P_2$ significantly reduced benign disruption compared to static contextual policy $P_1$ while maintaining attack containment).
- **ARM64 Portability:** `COMPLETE` — Evaluated on tested fixture with bit-exact detector output parity.
- **Engineering Capstone (Phases B1, B2, B3):** `ACCEPTED` — Integrated demonstration runtime (`homenet_aiss.demo`), Application Service & SQLite persistence (`homenet_aiss.service`), and Web Operations Console (`static/index.html`) are implemented, tested, and verified under `SIMULATED_OFFLINE` action mode.

With the integrated decision pipeline fully instantiated and verified in code, **RQ4 (Integrated Systems Operating Envelope)** is formally opened as an **isolated research extension** to characterize the throughput, latency, queueing, CPU, memory, and input-record loss envelope of the integrated pipeline under reproducible increasing workloads.

---

## 2. Scientific Isolation from RQ1 and RQ2

RQ4 is governed under the `RQ4_ISOLATED_EXTENSION` invariant:
1. **RQ1 and RQ2 Evidence is Frozen and Immutable:** Existing dataset splits, model weights, anomaly thresholds, policy definitions ($P_0, P_1, P_2$), and scientific findings are permanent inputs to RQ4 and cannot be altered.
2. **Distinct Research Objectives:**
   - RQ1 evaluated statistical detector quality (Macro-F1, TPR, FPR) and standalone detector inference times.
   - RQ2 evaluated decision policy safety and operational accuracy under consensus gating.
   - RQ4 evaluates systems runtime dynamics, queuing behavior, resource consumption, and saturation points of the integrated multi-stage pipeline.
3. **Independent Scientific Validity:**
   - An RQ4 systems bottleneck or failure does *not* invalidate or weaken RQ1/RQ2 findings.
   - RQ4 throughput or latency success does *not* upgrade RQ1/RQ2 statistical or security claims.
4. **No Threshold or Policy Tuning:** Detector thresholds ($\tau_{\text{IF}}, \tau_{\text{AE}}$) and policy matrices cannot be adjusted to optimize throughput or latency metrics during RQ4.

---

## 3. Role of Prior Systems Evidence

Existing resource measurements in the repository:
- `HN-AISS-R1-RES-X86-20260817-001` (Standalone detector throughput on x86_64: IF ~1,677 req/s, AE ~5,717 req/s; whole-process RSS ~162 MiB).
- `HN-AISS-R2-20260817-001` (Policy evaluation mean overhead: $P_1$ ~641.5 ns, $P_2$ ~721.6 ns, difference ~80.1 ns).
- `HN-AISS-PORT-ARM64-20260817-001` (ARM64 userspace deterministic execution).

**Usage Boundaries:**
- These prior records are classified as **`PRIOR_SYSTEMS_EVIDENCE`**.
- They serve exclusively as engineering references for workload calibration, load-point pre-registration, and bottleneck hypothesis formation.
- They **cannot** be directly re-labeled or submitted as primary RQ4 benchmark evidence.
- Existing experiment IDs and evidence files remain unchanged.

---

## 4. Platform Classification & Hardware Reality

Platform availability is explicitly classified according to repository reality:

* **Current Deployment Environment:** **`PLATFORM_C: X86_ONLY_AVAILABLE`**
  - Host: AMD Ryzen 5 5600H (6 physical cores, 12 threads), 14 GiB RAM, Linux 7.1.8 x86_64.
  - Python 3.14.7, PyTorch 2.6.0+cpu, scikit-learn 1.6.1.
* **Physical NVIDIA Jetson Nano:** **`DEFERRED_HARDWARE_UNAVAILABLE`**
  - Physical Jetson hardware was unavailable during the research execution window.
* **Governance Invariant on Platform Claims:**
  - If RQ4 is executed on x86_64, the results **must not** be described as "Jetson", "JetPack", "L4T", or "embedded edge benchmark".
  - The evaluation is strictly scoped and reported as an *integrated systems operating envelope on the verified host platform*.

---

## 5. Permitted vs. Prohibited Claims for RQ4

| Claim Category | Prohibited Language | Permitted / Defensible Language |
|---|---|---|
| **Performance** | "Real-time", "Zero-overhead", "Ultra-fast" | "At load point $L$, measured p99 core latency was $X$ ms (median $Y$ ms)." |
| **Capacity** | "Scalable to enterprise networks", "Lossless at wire rate" | "The tested single-thread pipeline sustained $R$ records/sec before input queue saturation occurred." |
| **Memory** | "Detector uses only 20MB RAM" | "Whole-process RSS was $M$ MiB under sustained workload." |
| **Platform** | "Edge-ready for IoT routers", "Jetson-validated" | "Evaluated under controlled single-threaded CPU execution on Linux x86_64 host." |
| **Loss** | "Zero packet loss" | "Zero input-record drops observed below load point $K$; queue-drop rate reached $D\%$ at overload." |

---

## 6. Manuscript Evidence Integration

- **No Manuscript Changes During Setup:** `evidence-registry.json`, `claim-registry.json`, table registries, and figure registries remain unmodified during the contract and governance phase.
- **Eventual Integration:** If and when RQ4 primary benchmarks are executed, audited, and accepted under a frozen contract, a dedicated manuscript evidence update will add the systems envelope results into the experimental evaluation section without modifying prior frozen RQ1/RQ2 records.

---

## 7. Deferred Research Elements

* **RQ3 (Online Model Adaptation & Deception Detection):** Remains formally **`DEFERRED`** under the Phase 00 charter. No online model updating, weight adaptation, or synthetic deception experiments are permitted.
* **Live Kernel Actuation (iptables/tc):** Remains **`DEFERRED`**. Action mode remains strictly `SIMULATED_OFFLINE`.
