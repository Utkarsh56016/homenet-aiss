# RQ1 Integrated Detection and Resource Finding

- **Research Question:** RQ1
- **Status:** `COMPLETE_PENDING_HUMAN_GOVERNANCE_CLOSURE`
- **Detection Source:** `HN-AISS-R1-20260816-001` (`attempt_002`, approved Track A evidence)
- **Resource Source:** `HN-AISS-R1-RES-X86-20260817-001` (`attempt_001`, approved x86 resource evidence)
- **Forensic Audit Record:** `AUDIT-RQ1-RES-X86-ATTEMPT-001` (`research/audits/rq1-resource-attempt-001-evidence-audit.json`)
- **Execution Commit:** `3ea42d2eeb145f184f78de976a7e5b4038907671`
- **Audit Commit:** `47ff3b16230496f5defbe038c6c490143e7057a0`

---

## 1. Exact Governed Research Question

> **"How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?"**

---

## 2. Authoritative Evidence Chain

### 2.1 Detection Evidence (`HN-AISS-R1-20260816-001 / attempt_002`)
* Evaluated across 9 commercial home-IoT devices (N-BaIoT dataset, benign validation partition $N=111,183$, test evaluation on retained attack splits).
* Primary operating threshold rule: Upper $q=0.01$ quantile on benign validation scores ($\tau_{0.01}$).
* Governed Detection Results:
  * **Autoencoder (AE):** Macro-F1 = **$0.816423 \pm 0.010233$**, Macro-FPR = **$0.0097$**
  * **OR Ensemble (`IF | AE`):** Macro-F1 = **$0.816374 \pm 0.010233$**, Macro-FPR = **$0.0162$**
  * **AND Ensemble (`IF & AE`):** Macro-F1 = **$0.283247 \pm 0.000000$**, Macro-FPR = **$0.0023$**
  * **Isolation Forest (IF):** Macro-F1 = **$0.283235 \pm 0.000000$**, Macro-FPR = **$0.0088$**

### 2.2 Resource Evidence (`HN-AISS-R1-RES-X86-20260817-001 / attempt_001`)
* Evaluated under strict single-threaded CPU execution on the governed development host (`AMD Ryzen 5 5600H`, Linux kernel `7.1.8-arch1-3`, Python `3.14.7`, PyTorch CPU single-thread).
* 1,125,000 timing observations across 9 devices, 5 AE seeds (`42, 1337, 2026, 7, 99`), 5 batch sizes (`1, 16, 64, 256, 1024`), and 5 replicates.
* Raw Telemetry SHA-256: `b802a84bf02c1fbe8b3f8114502c1f3bb972a205bde4031c75c0815815db568f`
* Summary SHA-256: `8b27bcd3e5fb375de10a4a52278792a2e4e961fbede5d81ab8984cade8ba74a8`
* Final test partition rows accessed: **`0`** (`final_test_access_prohibited: true`).

---

## 3. Integrated Detection vs. Resource Comparison

The integrated evaluation distinguishes four detection decision policies (`AE`, `IF`, `OR`, `AND`) across three distinct computational execution paths:
1. **`AE-Only` Path** (`Preprocess + AE`): Evaluates feature scaling and the PyTorch Autoencoder forward pass.
2. **`IF-Only` Path** (`Preprocess + IF`): Evaluates feature scaling and the Scikit-Learn Isolation Forest decision tree traversal.
3. **`Combined IF+AE` Path** (`Preprocess + IF + AE + Decision`): Evaluates feature scaling, both detectors sequentially, and boolean decision reduction (shared computational path for both `OR` and `AND` policies).

### Comprehensive Multi-Objective Comparison (Batch Size $B=1$)

| Policy | Computational Path | Macro-F1 ($q=0.01$) | Macro-FPR ($q=0.01$) | Pipeline Latency ($\mu$s) | Per-Vector Latency ($\mu$s) | Pipeline Throughput (vec/s) | Pareto Status |
|---|---|---|---|---|---|---|---|
| **`AE`** | `AE_ONLY` | **$0.816423 \pm 0.0102$** | **$0.0097$** | **$1,451.79 \pm 157.66$** | **$1,451.79$** | **$688.80 \pm 74.8$** | **Strictly Dominates OR; Accuracy & Speed Leader** |
| **`OR`** | `COMBINED_IF_AE` | **$0.816374 \pm 0.0102$** | **$0.0162$** | **$15,846.50 \pm 419.36$** | **$15,846.50$** | **$63.34 \pm 1.61$** | **Dominated by AE** |
| **`IF`** | `IF_ONLY` | **$0.283235 \pm 0.0000$** | **$0.0088$** | **$15,364.41 \pm 360.50$** | **$15,364.41$** | **$65.09 \pm 1.52$** | **Severely Degraded F1; High Tree Cost** |
| **`AND`** | `COMBINED_IF_AE` | **$0.283247 \pm 0.0000$** | **$0.0023$** | **$15,846.50 \pm 419.36$** | **$15,846.50$** | **$63.34 \pm 1.61$** | **Lowest FPR, Severely Degraded F1, High Cost** |

---

## 4. Multi-Objective Pareto & Dominance Analysis

Multi-objective analysis on $(\text{Macro-F1} \uparrow, \text{FPR} \downarrow, \text{Latency} \downarrow, \text{Throughput} \uparrow)$ establishes the following decisive empirical relationships:

### 4.1 Strict Dominance of Autoencoder (AE) over OR Ensemble
1. **Detection Parity:** `AE` alone achieves statistical parity in Macro-F1 ($0.816423$ vs $0.816374$) compared to the `OR` ensemble.
2. **Superior Safety (Lower FPR):** `AE` achieves a Macro-FPR of **$0.0097$** (0.97% false alarm rate), whereas `OR` produces **$0.0162$** (1.62% false alarm rate)—representing a **$40.1\%$ lower false alarm rate** for AE alone.
3. **Massive Computational Superiority:** At online batch size $B=1$, the `AE-only` pipeline executes in **$1.45$ ms** versus **$15.85$ ms** for the `OR` combination (**$10.9\times$ lower latency**, **$10.9\times$ higher throughput**).
4. **Dominance Conclusion:** Under the evaluated environment, **`AE` strictly dominates `OR`** across false positive rate, inference latency, throughput, and operational simplicity without sacrificing detection accuracy.

### 4.2 Trade-Off Profile of Isolation Forest (IF)
1. **Severe Accuracy Degradation:** Isolation Forest achieves a Macro-F1 of only **$0.283235$** (caused by high false negatives on complex IoT attack vectors).
2. **Disproportionate Computational Overhead:** Despite being a tree-based method, single-threaded CPU evaluation of 100 decision trees over 115 features requires **$14.38$ ms** per vector, making `IF` **$30.8\times$ slower in inference** than `AE` ($0.47$ ms).
3. **Trade-off Conclusion:** `IF` provides a marginally lower FPR ($0.0088$ vs $0.0097$), but at the catastrophic cost of losing over $53$ percentage points in Macro-F1 while consuming $10.6\times$ more end-to-end pipeline latency than AE.

### 4.3 Evaluation of the AND Ensemble
1. **Ultra-Low False Positive Rate:** `AND` achieves the lowest empirical FPR (**$0.0023$**).
2. **Severely Constrained Recall:** Because `AND` requires both detectors to flag an anomaly, its detection accuracy is bottlenecked by IF's low recall, resulting in a low Macro-F1 of **$0.283247$**.
3. **Cost Inefficiency:** `AND` incurs the maximum pipeline cost ($15.85$ ms at $B=1$) to achieve an accuracy comparable to IF-alone.

---

## 5. Resolution of Primary Research Hypothesis H1

* **Governed Hypothesis H1:** *"An ensemble combining Isolation Forest and Autoencoder achieves a higher Macro-F1 score on the multi-device home-IoT benchmark than either individual detector family."*
* **Empirical Finding:**
  * Autoencoder standalone Macro-F1: **$0.816423 \pm 0.010233$**
  * OR Ensemble Macro-F1: **$0.816374 \pm 0.010233$**
  * Difference: $\Delta = -0.000049$ (zero empirical improvement).
  * AND Ensemble Macro-F1: **$0.283247 \pm 0.000000$** ($\Delta = -0.533176$).
* **Hypothesis Outcome:** **`H1 = NOT_SUPPORTED`**.
* **Integrated Scientific Insight:** Ensembling Isolation Forest with Autoencoder provides no detection benefit over Autoencoder alone while increasing false positive rate by 40% and computational latency by nearly $11\times$.

---

## 6. Batch-Size Scaling & Throughput Dynamics

Across batch sizes $B \in \{1, 16, 64, 256, 1024\}$, the Autoencoder and full pipeline scale with high numerical efficiency:

```
Batch Size (B)    AE Per-Vector Latency    Pipeline Full Latency    Pipeline Throughput
---------------------------------------------------------------------------------------
B = 1                    466.77 μs               15.85 ms               63.34 vec/s
B = 16                    32.63 μs               15.48 ms            1,037.16 vec/s
B = 64                     9.18 μs               15.95 ms            4,024.16 vec/s
B = 256                    3.27 μs               17.69 ms           14,511.79 vec/s
B = 1024                   1.74 μs               22.94 ms           44,746.65 vec/s
```

* **Batching Amortization:** While Isolation Forest latency increases significantly from $14.38$ ms at $B=1$ to $19.08$ ms at $B=1024$, Autoencoder vector amortization reduces per-vector AE inference latency from **$466.77\ \mu$s** ($B=1$) down to **$1.74\ \mu$s** ($B=1024$)—a **$268\times$ throughput efficiency gain** for batched offline analysis.

---

## 7. Platform Qualifications & Limitations

1. **Development Host Scope:** All resource metrics reflect execution on the development host (`x86_64`, AMD Ryzen 5 5600H, single-threaded CPU).
2. **Transferability Limitation:** Per `AMENDMENT-RQ1-RES-PLATFORM-20260816-001`, computational speedups and absolute latencies have **`UNKNOWN`** quantitative transferability to physical ARM64 NVIDIA Jetson Nano hardware.
3. **Execution Context:** Measurements were gathered under a `powersave` CPU governor, initial load average of $4.09$, initial temperature of $62.0^\circ$C, over a duration of $5.88$ hours.

---

## 8. Authoritative Answer to RQ1

Under the governed home-IoT dataset (N-BaIoT), 115-feature standard extraction, benign validation calibration split, and single-threaded CPU execution environment:

1. **Detection Behavior:** Retained Autoencoders provide vastly superior anomaly detection performance ($\text{Macro-F1} \approx 0.816$, $\text{FPR} < 1.0\%$) compared to Isolation Forests ($\text{Macro-F1} \approx 0.283$, $\text{FPR} \approx 0.88\%$).
2. **Resource Cost:** Autoencoder inference is substantially faster and more computationally efficient than Isolation Forest ($0.47$ ms vs. $14.38$ ms at $B=1$; $1.45$ ms vs. $15.36$ ms end-to-end pipeline latency).
3. **Ensemble Utility:** Combining Isolation Forest and Autoencoder via boolean OR or AND logic fails to improve Macro-F1, increases false alarm rates ($1.62\%$ for OR), and introduces a $10.9\times$ latency penalty.
4. **Optimal Architecture:** The **standalone Autoencoder** represents the clear Pareto-optimal choice, offering peak detection accuracy, robust false positive suppression, and the lowest computational overhead.

---

## 9. Paper-Claim-Safe Summary

* *"Under the evaluated single-threaded x86_64 CPU benchmark environment, lightweight Autoencoders achieved substantially higher Macro-F1 ($0.8164$) than Isolation Forests ($0.2832$) while requiring less than one-tenth of the online pipeline latency ($1.45$ ms vs. $15.36$ ms at batch size 1)."*
* *"Ensemble combinations (OR/AND) did not improve Macro-F1 over standalone Autoencoders and incurred an $11\times$ computational overhead, failing to support Hypothesis H1."*

---

## 10. Proposed Governance Decision

```
PROPOSED_FULL_RQ1_GATE_DECISION = RQ1_INTEGRATED_EVIDENCE_COMPLETE_READY_FOR_HUMAN_CLOSURE
```
