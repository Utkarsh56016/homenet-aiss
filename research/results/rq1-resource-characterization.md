# RQ1 Development Host Resource Characterization Report

- **Experiment ID:** `HN-AISS-R1-RES-X86-20260817-001`
- **Attempt ID:** `attempt_001`
- **Execution Git Commit:** `3ea42d2eeb145f184f78de976a7e5b4038907671`
- **Evidence Audit Commit:** `47ff3b16230496f5defbe038c6c490143e7057a0`
- **Raw Telemetry SHA-256:** `b802a84bf02c1fbe8b3f8114502c1f3bb972a205bde4031c75c0815815db568f`
- **Stored Summary SHA-256:** `8b27bcd3e5fb375de10a4a52278792a2e4e961fbede5d81ab8984cade8ba74a8`
- **Audit Record SHA-256:** `3c18b7b5e4a33be92e5678a0f60c33ac4d4feab87133fda4a62d1046e594d991`
- **Evidence Classification:** `RQ1_X86_RESOURCE_ATTEMPT_001_VALID_PUBLICATION_GRADE_EVIDENCE`

---

## 1. Executive Summary & Experimental Boundary

This document provides the authoritative empirical resource characterization for the retained lightweight anomaly-detector families in HomeNet-AiSS under the governed single-threaded x86_64 development host environment.

> [!IMPORTANT]
> **Platform Scope Qualification**: Measured timing, memory, and throughput metrics characterize the governed x86_64 CPU-only execution environment (`AMD Ryzen 5 5600H`, Linux kernel `7.1.8-arch1-3`, Python `3.14.7`, PyTorch CPU single-thread). Under `AMENDMENT-RQ1-RES-PLATFORM-20260816-001`, computational resource transferability from x86_64 to physical ARM64 NVIDIA Jetson Nano hardware is **`UNKNOWN`**. No Jetson-specific performance claims are made.

---

## 2. Benchmark Design & Aggregation Hierarchy

### 2.1 Experimental Hierarchy
The resource benchmark executed an exhaustive Cartesian matrix comprising **1,125,000 measured observations**:
* **9 Home-IoT Devices:** `Danmini_Doorbell`, `Ecobee_Thermostat`, `Ennio_Doorbell`, `Philips_B120N10_Baby_Monitor`, `Provision_PT_737E_Security_Camera`, `Provision_PT_838_Security_Camera`, `Samsung_SNH_1011_N_Webcam`, `SimpleHome_XCS7_1002_WHT_Security_Camera`, `SimpleHome_XCS7_1003_WHT_Security_Camera`.
* **5 Retained Autoencoder Seeds:** `42`, `1337`, `2026`, `7`, `99` (all seeds independently evaluated; no seed cherry-picking).
* **5 Batch Sizes:** `1`, `16`, `64`, `256`, `1,024` vectors.
* **5 Replicates:** `0`, `1`, `2`, `3`, `4`.
* **1,000 Timing Measurements** per configuration (preceded by 100 warm-up iterations).

### 2.2 Hierarchical Aggregation Rule
1. For each `(device, seed, batch, replicate)` configuration, empirical component latencies are averaged across the 1,000 timing observations.
2. The resulting replicate means are averaged across the 5 replicates to establish stable `(device, seed, batch)` performance points.
3. Macro benchmark metrics represent unweighted averages across all 9 devices, preserving seed variation for Autoencoders.

### 2.3 Evaluated Computational Components
* **`PREPROCESS`**: Feature scaling transformation (`StandardScaler.transform` over 115 features).
* **`IF` (Isolation Forest)**: Tree traversal and path length calculation (`IsolationForest.decision_function` with `n_jobs=1`).
* **`AE` (Autoencoder)**: PyTorch forward pass, reconstruction error computation, and CPU synchronization (`Autoencoder.decision_function`).
* **`DECISION`**: Vectorized threshold comparison and boolean combination (`scores > tau`).
* **`COMBINED_DETECTOR`**: `IF + AE + DECISION` inference path.
* **`PIPELINE_FULL`**: `PREPROCESS + IF + AE + DECISION` end-to-end execution.

---

## 3. Macro Resource Breakdown Across Batch Sizes

The table below summarizes macro-averaged component latencies (in microseconds), derived per-vector latencies, and end-to-end pipeline throughput across all batch sizes:

| Batch Size ($B$) | Preprocess ($\mu$s) | IF Inference ($\mu$s) | AE Inference ($\mu$s) | Decision ($\mu$s) | Combined Det ($\mu$s) | Pipeline Full ($\mu$s) | Per-Vector Full ($\mu$s) | Pipeline Throughput (vec/s) |
|---|---|---|---|---|---|---|---|---|
| **$B = 1$** | $985.02 \pm 86.09$ | $14,379.39 \pm 293.06$ | $466.77 \pm 71.82$ | $15.32 \pm 1.34$ | $14,861.48 \pm 345.35$ | $15,846.50 \pm 419.36$ | $15,846.50$ | $63.34 \pm 1.61$ |
| **$B = 16$** | $1,026.05 \pm 85.92$ | $13,912.74 \pm 283.18$ | $522.04 \pm 73.60$ | $15.91 \pm 1.38$ | $14,450.69 \pm 338.64$ | $15,476.75 \pm 414.00$ | $967.30$ | $1,037.16 \pm 26.93$ |
| **$B = 64$** | $1,084.77 \pm 86.45$ | $14,262.85 \pm 260.70$ | $587.51 \pm 73.39$ | $16.16 \pm 1.31$ | $14,866.51 \pm 316.93$ | $15,951.28 \pm 393.47$ | $249.24$ | $4,024.16 \pm 95.52$ |
| **$B = 256$** | $1,291.55 \pm 84.93$ | $15,545.63 \pm 277.95$ | $838.25 \pm 73.44$ | $16.81 \pm 1.26$ | $16,400.69 \pm 334.23$ | $17,692.24 \pm 403.37$ | $69.11$ | $14,511.79 \pm 323.77$ |
| **$B = 1024$** | $2,069.66 \pm 98.73$ | $19,076.21 \pm 522.17$ | $1,776.89 \pm 64.94$ | $19.43 \pm 1.30$ | $20,872.54 \pm 554.36$ | $22,942.20 \pm 607.44$ | $22.40$ | $44,746.65 \pm 1,158.19$ |

---

## 4. Key Component-Level Resource Findings

### 4.1 Isolation Forest Latency Dominance
* Isolation Forest inference dominates total execution time across all batch sizes, accounting for **90.7%** of full pipeline latency at $B=1$ ($14.38$ ms out of $15.85$ ms) and **83.1%** at $B=1024$ ($19.08$ ms out of $22.94$ ms).
* The high computational cost is driven by tree traversal across the ensemble of 100 decision trees on 115 features.

### 4.2 Autoencoder Computational Efficiency
* Autoencoder inference is highly efficient on single-threaded CPU:
  * At $B=1$: AE inference takes **$466.77 \pm 71.82\ \mu$s** (~$0.47$ ms), which is **$30.8\times$ faster** than Isolation Forest inference ($14,379.39\ \mu$s).
  * At $B=1024$: AE inference scales to **$1,776.89 \pm 64.94\ \mu$s** (~$1.74\ \mu$s per vector), which is **$10.7\times$ faster** than Isolation Forest ($19,076.21\ \mu$s).

### 4.3 Pipeline Comparison: Standalone vs. Combined Paths
* **AE-Only Pipeline** (`Preprocess + AE`):
  * $B=1$: **$1,451.79 \pm 157.66\ \mu$s** (~$1.45$ ms) $\rightarrow$ Throughput: **$688.80$ vectors/sec**.
  * $B=1024$: **$3,846.56 \pm 163.10\ \mu$s** ($3.76\ \mu$s/vector) $\rightarrow$ Throughput: **$266,211.9$ vectors/sec**.
* **IF-Only Pipeline** (`Preprocess + IF`):
  * $B=1$: **$15,364.41 \pm 360.50\ \mu$s** (~$15.36$ ms) $\rightarrow$ Throughput: **$65.09$ vectors/sec**.
  * $B=1024$: **$21,145.88 \pm 566.96\ \mu$s** ($20.65\ \mu$s/vector) $\rightarrow$ Throughput: **$48,425.5$ vectors/sec**.
* **Full Combined Pipeline** (`Preprocess + IF + AE + Decision`):
  * $B=1$: **$15,846.50 \pm 419.36\ \mu$s** (~$15.85$ ms) $\rightarrow$ Throughput: **$63.34$ vectors/sec**.
  * $B=1024$: **$22,942.20 \pm 607.44\ \mu$s** ($22.40\ \mu$s/vector) $\rightarrow$ Throughput: **$44,746.6$ vectors/sec**.

> [!NOTE]
> The standalone AE-only pipeline is **$10.9\times$ faster** than the full combined pipeline at $B=1$ and **$5.9\times$ faster** at $B=1024$.

---

## 5. System Context, Memory & CPU Telemetry

1. **Process-Level Resident Memory (RSS):**
   * Process RSS averaged **$1,222.4\pm 10.2$ MB** during benchmark execution, reflecting the full benchmark runtime (PyTorch C++ backend, Scikit-Learn tree allocations, preprocessor metadata, and in-memory observation telemetry).
2. **CPU Telemetry:**
   * Single-threaded numerical execution was strictly maintained (`torch.get_num_threads() == 1`, `torch.get_num_interop_threads() == 1`, `effective_thread_pool_limit == 1`).
   * Observed `process_cpu_percent` averaged ~98.8% on a single active core.
3. **Execution Context & Limitations:**
   * CPU Governor: `powersave`
   * Pre-benchmark load averages: `4.09, 3.58, 3.25`
   * Initial host thermal state: `62.0°C`
   * Benchmark duration: `21,196.81 seconds` (~$5.88$ hours)
