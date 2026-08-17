# HomeNet-AiSS — RQ4 Experiment Plan: Systems Operating Envelope

**Document ID:** `PLAN-RQ4-EXPERIMENT-20260818-001`  
**Governance Scope:** `RQ4_ISOLATED_EXTENSION`  
**Contract Reference:** `research/contracts/rq4-systems-evaluation-contract.json`  
**Gate Reference:** `research/gates/rq4-extension-readiness.json`  
**Status:** `DRAFT_AWAITING_HUMAN_REVIEW`  

---

## 1. Objective & Research Question

**RQ4:**
> *What throughput, latency, CPU, whole-process memory, queueing, and input-record loss envelope does the integrated HomeNet-AiSS decision pipeline exhibit under reproducible increasing workload on the verified deployment platform?*

This experiment plan establishes the step-by-step benchmarking methodology for evaluating the runtime performance and operating envelope of the integrated decision pipeline.

---

## 2. Experimental Configurations

| Config ID | System Configuration | Primary Metrics Targeted |
|---|---|---|
| **S1** | Preprocessing + Isolation Forest | Standalone IF latency & saturation point |
| **S2** | Preprocessing + Autoencoder (Seed 42) | Standalone AE latency & saturation point |
| **S3** | Preprocessing + IF + AE + Consensus $C$ | Dual detector consensus overhead |
| **S4** | **Full Integrated Pipeline** (Preprocessing + IF + AE + $C$ + Context $V,D,R$ + Policies $P_0,P_1,P_2$) | **Primary RQ4 Decision Pipeline Operating Envelope** |
| **S5** | Application Service ($S4$ + SQLite Persistence) | Optional systems boundary overhead comparison |

---

## 3. Workload & Load Points

- **Source Ingestion:** 115-feature records from `BENIGN_VALIDATION` partition (`Danmini_Doorbell` profile, verified schema SHA-256 `5ca9a48b...`).
- **Load Generation Process:**
  - Independent generator thread pushes records to bounded queue ($Q = 1000$).
  - Single-threaded worker process pulls from queue, computes pipeline decision, and records timestamps ($t_{\text{enqueue}}, t_{\text{start}}, t_{\text{end}}$).
- **Candidate Load Points:**
  - $L_0$ (1 rec/s): Baseline / Idle
  - $L_1$ (100 rec/s): Nominal Low Load
  - $L_2$ (500 rec/s): Nominal Medium Load
  - $L_3$ (1000 rec/s): Nominal High Load
  - $L_4$ (1500 rec/s): Near-Saturation
  - $L_5$ (2500 rec/s): Overload / Queue Saturation Stress
- **Repetitions & Warmup:**
  - 100 warmup decisions before measurement.
  - Duration: 10 seconds per load point $\times \ge 5$ independent replications.

---

## 4. Primary Metrics & Statistical Summary Plan

1. **Throughput:**
   - Offered Load vs. Completed Decisions per second ($\text{rec/s}$).
2. **Latency (Nanoseconds & Milliseconds):**
   - Service Time ($t_{\text{end}} - t_{\text{start}}$): Mean, Median ($p50$), $p95$, $p99$, Maximum.
   - Queue Wait Time ($t_{\text{start}} - t_{\text{enqueue}}$): Mean, $p99$.
   - Total Ingestion-to-Decision Latency ($t_{\text{end}} - t_{\text{enqueue}}$).
3. **Queue Depth & Loss:**
   - Mean & Peak Queue Depth.
   - Input-record drop count & drop rate: $\frac{\text{dropped}}{\text{submitted}}$.
4. **Host Resources:**
   - Process CPU Utilization ($\%$).
   - Whole-process Resident Set Size ($\text{RSS}$ in MiB) and Peak RSS.
5. **Statistical Reporting:**
   - Report point estimates (median, $p99$, mean) with $95\%$ bootstrap confidence intervals across repetitions.

---

## 5. Phased Execution Roadmap

```
  +------------------------------------+
  | Phase 1: Governance & Contract     | <--- CURRENT STEP (DRAFT)
  | (Isolation, Scope, Platform Class) |
  +-----------------+------------------+
                    | (Requires Human Review)
                    v
  +------------------------------------+
  | Phase 2: Pilot Calibration         |
  | (Verify queue, calibrate L0-L5)    |
  +-----------------+------------------+
                    | (Pilot Audit)
                    v
  +------------------------------------+
  | Phase 3: Contract Freeze & Runner  |
  | (Lock formal parameters)           |
  +-----------------+------------------+
                    | (Authorized Run)
                    v
  +------------------------------------+
  | Phase 4: Primary RQ4 Execution     |
  | (HN-AISS-R4-20260818-001)          |
  +-----------------+------------------+
                    |
                    v
  +------------------------------------+
  | Phase 5: Audit, Closure & Registry |
  +------------------------------------+
```

---

## 6. Strict Governance Invariants

- **Zero modification of RQ1/RQ2 frozen files or outputs.**
- **No manuscript evidence modification during draft planning.**
- **No physical Jetson claims on x86_64 host.**
- **No live network firewall manipulation.**
- **Model consensus $C$ strictly designated as model agreement reliability proxy.**
