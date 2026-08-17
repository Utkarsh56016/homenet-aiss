# HomeNet-AiSS Manuscript Evidence Packs (Section-by-Section)

**Document ID:** `EVIDENCE-PACKS-20260818`  
**Governing Gate Record:** [`research/gates/research-scope-completion-decision.json`](file:///home/mishaz/Documents/homenet-aiss/research/gates/research-scope-completion-decision.json)  
**Audited Head Commit:** `39b053d`  
**Status:** `EVIDENCE_READY`

---

## Pack A: Introduction

### 1. Problem Motivation & Domain Framing
- Proliferation of resource-constrained, heterogeneous commercial IoT devices in residential networks.
- Inherent tension between false alarm containment overhead (breaking legitimate IoT device operation) and containment effectiveness against active botnet malware (Mirai, BASHLITE/Gafgyt).
- High false positive penalties in smart homes: blocking a camera, thermostat, or baby monitor degrades primary device utility.

### 2. Supported Research Gap
- While lightweight anomaly detectors (Isolation Forest, Autoencoders) and contextual risk policies have been studied separately, the empirical benefit of combining contextual risk with an uncalibrated detector-agreement consensus gate to modulate autonomous containment severity on resource-constrained home IoT infrastructure has not been rigorously characterized under reproducible, leakage-controlled conditions.

### 3. Exact Research Questions
- **RQ1:** *"How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?"*
- **RQ2:** *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*

### 4. Supported Contribution Claims
1. A reproducible, leakage-controlled empirical characterization of Isolation Forest, Autoencoder, and their logical ensembles (AND, OR) on the 9-device N-BaIoT benchmark, revealing that standalone AE strictly dominates the OR ensemble under multi-objective detection/resource evaluation ($H_1$ not supported).
2. A formal contextual response policy formulation incorporating an uncalibrated binary detector consensus gate ($C \in \{0, 1\}$) that achieves a statistically significant reduction in unnecessary benign containment ($\Delta\text{UCR} = -0.00322 \pm 0.00004$, matched-null $p = 0.00050$) without observed difference in attack containment across 80 attack source-file strata ($H_2$ supported under controlled offline evaluation scope).
3. A transparent systems microbenchmark demonstrating scalar CPU policy rule execution latencies (median 731 ns for $P_2$), showing a mean scalar policy-rule latency approximately 80.09 ns higher (and median 119 ns higher) than matched contextual policies ($P_1$).
4. A verified bit-exact cross-platform portability observation for Linux userspace execution across x86_64 and ARM64 on a verified test fixture.

---

## Pack B: Related Work

### 1. Lightweight IoT Anomaly Detection & Autoencoders
- **Precedent:** Meidan et al. (2018) established per-device deep autoencoders on N-BaIoT for Mirai/BASHLITE detection (`P-0002`).
- **Ensembles:** Mirsky et al. (2018) demonstrated Kitsune ensemble autoencoders for online NIDS (`P-0003`).
- **Quantization:** Sharmila & Nagapadma (2023) studied quantized autoencoders for resource-constrained IoT (`P-0005`).
- **HomeNet-AiSS Boundary:** Evaluates single-device lightweight MLPs ($115 \to 64 \to 32 \to 64 \to 115$) under strict train-only normalization.

### 2. Tree-Based Anomaly Detection (Isolation Forest)
- **Precedent:** Ortega et al. (2025) explored discretized Isolation Forests for compute-efficient edge anomaly detection (`P-0004`).
- **HomeNet-AiSS Boundary:** Evaluates scikit-learn standard Isolation Forest (100 trees, max_samples='auto') and quantifies its exact operating point trade-off at validation-derived quantiles ($q=0.01$).

### 3. Contextual Risk Fusion & Automated Response
- **Precedent:** Broad literature on risk-aware access control and automated mitigation (`P-0012` through `P-0020`, status `EVIDENCE_REQUIRED` for final BibTeX).
- **HomeNet-AiSS Boundary:** Formulates discrete vulnerability ($V$) and device exposure ($D$) context states into composite risk $R = V + D$, evaluating matched policy pairs ($P_1$ vs. $P_2$).

### 4. Model Agreement & Reliability Signals
- **Precedent:** Ensemble disagreement as an uncertainty/reliability proxy in machine learning (`P-0021`, status `EVIDENCE_REQUIRED` for final BibTeX).
- **HomeNet-AiSS Boundary:** Utilizes binary consensus $C = \mathbb{I}(\text{Decision}_{\text{IF}} == \text{Decision}_{\text{AE}})$ strictly as an uncalibrated heuristic reliability signal; avoids unvalidated probabilistic calibration claims.

---

## Pack C: Datasets and Traffic Sources

### 1. Dataset Identity & Provenance
- **Dataset:** N-BaIoT Dataset (UCI Machine Learning Repository, 2018).
- **Dataset DOI:** `10.24432/C5RC8J`.
- **ZIP SHA-256:** `64929678b081d8e579a8d7c488cf11cc588403f282d5fb065b4156edbd55de9b`.
- **Feature Schema:** 115 continuous stream statistics features.
- **Schema SHA-256:** `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`.
- **Commercial Devices (9):**
  1. Danmini Doorbell
  2. Ecobee Thermostat
  3. Ennio Doorbell
  4. Philips B120N10 Baby Monitor
  5. Provision PT 737E Security Camera
  6. Provision PT 838 Security Camera
  7. Samsung SNH 1011 N Webcam
  8. SimpleHome XCS7 1002 WHT Security Camera
  9. SimpleHome XCS7 1003 WHT Security Camera

### 2. Population & Split Protocol
- **Partitioning Strategy:** Per-device source-order contiguous split without shuffling (60% train, 20% validation, 20% final test).
- **Train Split (Benign):** 333,556 rows across 9 devices.
- **Validation Split (Benign):** 111,183 rows across 9 devices (used exclusively for quantile threshold calibration).
- **Final Test Split (Benign):** 111,193 rows across 9 devices.
- **Final Test Split (Attack):** 6,506,674 rows across 80 governed attack source-file strata (Gafgyt: combo, junk, scan, tcp, udp; Mirai: ack, scan, syn, udp, udpplain).
- **Total Evaluated Final Rows:** 6,617,867 rows.
- **Leakage Controls:** The governed preprocessing and split protocol strictly prevents the use of final-test or attack evidence during fitting and threshold selection.

---

## Pack D: System Architecture / Implementation Reality

| Component | Status | Reality & Limitation Boundary |
|-----------|--------|-------------------------------|
| Data Ingestion / Replay | `IMPLEMENTED` | Offline streaming from N-BaIoT CSVs with contiguous chunking. Live PCAP sniffing is `DEFERRED`. |
| Preprocessing | `IMPLEMENTED` | `StandardScalerTrainOnly` fitted exclusively on training benign data with NaN/Inf validation. |
| Isolation Forest Detector | `IMPLEMENTED` | Standard scikit-learn ensemble with per-device validation threshold $\tau_{\text{IF}, d}$ at $q=0.01$. |
| Autoencoder Detector | `IMPLEMENTED` | PyTorch MLP ($115 \to 64 \to 32 \to 64 \to 115$) with per-device $\times$ seed validation threshold $\tau_{\text{AE}, d, s}$ at $q=0.01$. |
| Detector Consensus Gate | `IMPLEMENTED` | Discrete binary agreement signal $C_s(x) \in \{0, 1\}$. Uncalibrated heuristic. |
| Response Policies | `IMPLEMENTED` | Rule-based policy evaluators ($P_0, P_1, P_2$) mapping $(A, R, C)$ to discrete actions. |
| Action Set | `EXPERIMENT_ONLY` | Actions $\text{MONITOR}$ (0), $\text{RATE\_LIMIT}$ (1), $\text{BLOCK\_CONTAIN}$ (2). Kernel iptables/tc actuation is `DEFERRED`. |
| Evidence Persistence | `IMPLEMENTED` | Deterministic raw NPZ shards, JSON metric ledgers, and SHA-256 hash manifests. |
| Cross-Platform Portability | `IMPLEMENTED` | Bit-exact Linux userspace verification on $100 \times 115$ Danmini fixture. Physical Jetson benchmark is `DEFERRED_HARDWARE_UNAVAILABLE`. |
| Honeypots & Adaptation | `DEFERRED` | RQ3 online model adaptation and deception deferred under Phase 00 governance. |

---

## Pack E: System Formulation & Notation

### 1. Anomaly Scoring & Thresholding
- **Isolation Forest Score:** $S_{\text{IF}}(x) = -\text{score\_samples}(x)$. Anomaly indicator $A_{\text{IF}}(x) = \mathbb{I}(S_{\text{IF}}(x) > \tau_{\text{IF}, d})$.
- **Autoencoder Score:** $S_{\text{AE}, s}(x) = \frac{1}{115} \sum_{j=1}^{115} (x_j - \hat{x}_{j, s})^2$. Anomaly indicator $A_{\text{AE}, s}(x) = \mathbb{I}(S_{\text{AE}, s}(x) > \tau_{\text{AE}, d, s})$.
- **Quantile Calibration:** $\tau = \text{Quantile}_{1 - q}(S(\mathcal{D}_{\text{val}, \text{benign}}))$ with primary $q = 0.01$ and secondary $q = 0.05$.
- **Logical Ensembles:**
  - $\text{OR}(x) = A_{\text{IF}}(x) \lor A_{\text{AE}, s}(x)$
  - $\text{AND}(x) = A_{\text{IF}}(x) \land A_{\text{AE}, s}(x)$

### 2. Context & Consensus Signals
- **Primary Detector Input:** $A(x) = A_{\text{IF}}(x)$ (Isolation Forest serves as the primary anomaly trigger).
- **Vulnerability Context:** $V \in \{0, 1\}$ (0: low/patched, 1: high/known exposure).
- **Device Criticality:** $D \in \{0, 1\}$ (0: standard IoT, 1: safety/mission critical).
- **Composite Risk:** $R = V + D \in \{0, 1, 2\}$.
- **Binary Model Agreement Consensus:**
  $$C_s(x) = \begin{cases} 1 & \text{if } A_{\text{IF}}(x) == A_{\text{AE}, s}(x) \\ 0 & \text{if } A_{\text{IF}}(x) \ne A_{\text{AE}, s}(x) \end{cases}$$

### 3. Governed Policy Suite
- **$P_0$ (Anomaly-Only Baseline):**
  $$\pi_0(A) = \begin{cases} \text{MONITOR} & \text{if } A = 0 \\ \text{BLOCK\_CONTAIN} & \text{if } A = 1 \end{cases}$$
- **$P_1$ (Contextual Baseline):**
  $$\pi_1(A, R) = \begin{cases} \text{MONITOR} & \text{if } A = 0 \\ \text{RATE\_LIMIT} & \text{if } A = 1 \land R \le 1 \\ \text{BLOCK\_CONTAIN} & \text{if } A = 1 \land R \ge 2 \end{cases}$$
- **$P_2$ (Consensus-Gated Contextual Policy):**
  $$\pi_2(A, R, C) = \begin{cases} \text{MONITOR} & \text{if } A = 0 \\ \text{RATE\_LIMIT} & \text{if } A = 1 \land R \le 1 \land C = 1 \\ \text{MONITOR} & \text{if } A = 1 \land R \le 1 \land C = 0 \\ \text{BLOCK\_CONTAIN} & \text{if } A = 1 \land R \ge 2 \land C = 1 \\ \text{RATE\_LIMIT} & \text{if } A = 1 \land R \ge 2 \land C = 0 \end{cases}$$

### 4. Evaluation Metrics & Analytical Weights
- **Analytical Action Severity Weights:** $w(\text{MONITOR}) = 0$, $w(\text{RATE\_LIMIT}) = 1$, $w(\text{BLOCK\_CONTAIN}) = 2$.
- **Controlled Context Regimes:**
  - $\text{CTX\_LOW}$: $V=0, D=0 \implies R=0$ (Weight: 0.5)
  - $\text{CTX\_HIGH}$: $V=1, D=1 \implies R=2$ (Weight: 0.5)
- **Unit Metrics:**
  - $\text{UCR}_{i, s}(P) = 0.5 \cdot \mathbb{I}(\text{Act}_{\text{LOW}} == \text{BLOCK}) + 0.5 \cdot \mathbb{I}(\text{Act}_{\text{HIGH}} == \text{BLOCK}) \quad (i \in \text{Benign})$
  - $\text{ACR}_{i, s}(P) = 0.5 \cdot \mathbb{I}(\text{Act}_{\text{LOW}} == \text{BLOCK}) + 0.5 \cdot \mathbb{I}(\text{Act}_{\text{HIGH}} == \text{BLOCK}) \quad (i \in \text{Attack})$
  - $\text{ACS}_{i, s}(P) = 0.5 \cdot w(\text{Act}_{\text{LOW}}) + 0.5 \cdot w(\text{Act}_{\text{HIGH}})$
- **Primary Governed Contrasts:**
  $$\Delta\text{UCR}_{i, s} = \text{UCR}_{i, s}(P_2) - \text{UCR}_{i, s}(P_1)$$
  $$\Delta\text{ACR}_{i, s} = \text{ACR}_{i, s}(P_2) - \text{ACR}_{i, s}(P_1)$$
  $$\Delta\text{ACS}_{i, s} = \text{ACS}_{i, s}(P_2) - \text{ACS}_{i, s}(P_1)$$

---

## Pack F: Methodology — Data & Preprocessing

- **Per-Device Source-Order Contiguous Split:** No shuffling across all partitions to preserve packet arrival order.
- **Normalization:** Per-device train-only `StandardScaler` ($\mu_{\text{train}}, \sigma_{\text{train}}$) applied out-of-sample to validation, final test benign, and final test attack data.
- **Feature Preservation:** All 115 features retained; float64 precision.
- **Missing / Infinite Value Handling:** Infinite values coerced to NaN and imputed using train-only medians.
- **Leakage Controls:** Zero test samples or attack data accessed during scaler fitting or threshold quantile estimation.

---

## Pack G: Methodology — RQ1 Detection & Resource Evaluation

- **Isolation Forest Config:** `n_estimators = 100`, `max_samples = 'auto'`, `max_features = 1.0`, `bootstrap = False`, `contamination = 'auto'`.
- **Autoencoder Architecture Selection:** Candidate MLPs evaluated: 115-64-32-64-115, 115-48-16-48-115, 115-32-8-32-115. Selected architecture: 115-64-32-64-115 based on mean benign-validation MSE across all 5 seeds ($42, 1337, 2026, 7, 99$).
- **Autoencoder Training:** LeakyReLU activations (negative_slope=0.1), linear output, He/Kaiming Uniform initialization, Adam optimizer (lr=1e-3, weight_decay=1e-5), MSE loss, batch size 256, maximum epochs 100, early stopping patience 10 epochs.
- **Primary Threshold:** Per-device validation quantile $q=0.01$.
- **Secondary Sensitivity Threshold:** Validation quantile $q=0.05$.
- **Macro-Averaging:** Equal unweighted averaging across all 9 devices.
- **Resource Benchmarking Protocol:** Single-threaded CPU execution on AMD Ryzen 5 5600H Linux host (Python 3.14.7, PyTorch CPU), whole-process RSS tracking, timing across batch sizes $B \in \{1, 16, 64, 256, 1024\}$ over 1,125,000 observations.

---

## Pack H: Methodology — RQ2 Policy Evaluation & Resampling Protocol

- **Matched Policy Contrast:** $P_2$ vs. $P_1$ evaluated simultaneously on identical traffic streams.
- **Aggregation Weights:** Equal device macro-weighting (1/9 per device); 50/50 dual-family weighting (Mirai 0.5, Gafgyt 0.5) for dual-family devices; 100% single-family weighting for Ennio/Samsung.
- **Moving Block Bootstrap (MBB):**
  - Block length $L = 100$ contiguous rows.
  - Resampling iterations $B = 2000$.
  - Quantile method: linear percentile interval (95% CI: $[2.5\%, 97.5\%]$).
  - RNG Master Seed: `20260817` via NumPy `SeedSequence`.
- **Matched-Null Permutation/Centering Test:**
  - Null hypothesis $H_0: \mathbb{E}[\Delta\text{UCR}] = 0$.
  - Centered resamples: $\tilde{d}_i = d_i - \bar{d}_{\text{device}}$.
  - Empirical $p$-value: $p = \frac{1 + \sum_{b=1}^B \mathbb{I}(T_b^* \le T_{\text{obs}})}{B + 1} \approx 0.00050$.
- **Attack Subtype-Cluster Bootstrap:**
  - Stratified cluster resampling over 80 attack source files ($B=2000$).
- **Microbenchmark Latency Protocol:**
  - 10,000 warmup iterations; 100,000 timed iterations using Python monotonic CPU timer.

---

## Pack I: Results — RQ1 Anomaly Detection Trade-offs

### 1. Primary Operating Point ($q=0.01$)

| Detector / Ensemble | Macro-F1 (Mean $\pm$ SD) | Macro-TPR | Macro-FPR | Pareto Frontier Status |
|---------------------|--------------------------|-----------|-----------|------------------------|
| **Autoencoder (AE)** | $\mathbf{0.816423 \pm 0.010233}$ | $0.7207$ | $0.0097$ | **Non-dominated (Best Macro-F1)** |
| **OR Ensemble ($\text{IF} \lor \text{AE}$)** | $0.816374 \pm 0.010233$ | $0.7207$ | $0.0162$ | **Strictly Dominated by AE** |
| **AND Ensemble ($\text{IF} \land \text{AE}$)** | $0.283247 \pm 0.000000$ | $0.2028$ | $0.0023$ | **Non-dominated (Lowest FPR)** |
| **Isolation Forest (IF)** | $0.283235 \pm 0.000000$ | $0.2028$ | $0.0088$ | **Non-dominated (Low FPR)** |

### 2. Secondary Sensitivity Operating Point ($q=0.05$)

| Detector / Ensemble | Macro-F1 (Mean $\pm$ SD) | Macro-TPR | Macro-FPR |
|---------------------|--------------------------|-----------|-----------|
| **OR Ensemble** | $\mathbf{0.931417 \pm 0.010655}$ | $0.8990$ | $0.0841$ |
| **Autoencoder (AE)** | $0.928534 \pm 0.006637$ | $0.8877$ | $0.0487$ |
| **Isolation Forest (IF)** | $0.731297 \pm 0.000000$ | $0.6015$ | $0.0465$ |
| **AND Ensemble** | $0.728392 \pm 0.006860$ | $0.5902$ | $0.0111$ |

*Note: At $q=0.05$, OR has highest observed Macro-F1, but also substantially higher benign FPR than AE.*

### 3. Device Heterogeneity Evidence
- **Danmini Doorbell:** AE F1 $= 1.0000$, TPR $= 1.0000$, FPR $= 0.0061$.
- **Ennio Doorbell:** AE F1 $= 0.5197$, TPR $= 0.3512$.
- **Samsung SNH-1011-N:** AE F1 $= 0.5241$, TPR $= 0.3552$.

### 4. Isolation Forest Score-Ranking vs. Thresholding
- Mean IF ROC-AUC $= 0.9523$ (device range: $0.8911$–$0.9943$).
- PR-AUC $\ge 0.994$ on every evaluated device.
- Thresholded IF TPR at primary $q=0.01$ is $0.2028$.
- *Finding:* Strong continuous score-ranking discrimination coexists with poor thresholded recall at the validation-derived $q=0.01$ operating point.

### 5. Hypothesis Resolution
- **$H_1$ Status:** **`NOT_SUPPORTED`**. The combined OR ensemble failed to improve Macro-F1 over standalone Autoencoder (difference $-0.000049$) while increasing FPR from $0.0097$ to $0.0162$.

---

## Pack J: Results — RQ1 Resource Profiling (x86_64 CPU)

- **Environment:** AMD Ryzen 5 5600H, Linux 7.1.8-arch1-3, Python 3.14.7, PyTorch CPU single-threaded (HN-AISS-R1-RES-X86-20260817-001 / attempt_001).
- **Throughput (rows/sec):**
  - Batch 1: IF $65.3127$, AE $703.6431$, Combined $63.3378$
  - Batch 16: IF $1074.2957$, AE $10538.0537$, Combined $1037.1648$
  - Batch 64: IF $4181.7430$, AE $38924.4613$, Combined $4024.1637$
  - Batch 256: IF $15247.4672$, AE $121813.6978$, Combined $14511.7919$
  - Batch 1024: IF $48554.3894$, AE $267547.7323$, Combined $44746.6467$
- **Batch-1 Pipeline Latency:** IF $15364.41 \ \mu\text{s}$, AE $1451.79 \ \mu\text{s}$, Combined $15846.50 \ \mu\text{s}$.
- **Batch-1 Component Latencies:** Preprocess $985.02 \pm 86.09 \ \mu\text{s}$, IF inference $14379.39 \pm 293.06 \ \mu\text{s}$, AE inference $466.77 \pm 71.82 \ \mu\text{s}$.
- **Memory Footprint:** Whole-process pipeline peak RSS was $1222.4 \pm 10.2$ MB (includes Python, PyTorch, sklearn, storage state; not detector-isolated).
- **CPU Utilization:** ~98.8% of one active core.
- **Constraint:** Benchmarks reflect x86_64 single-threaded CPU execution; they do not represent NVIDIA Jetson Nano performance.

---

## Pack K: Results — ARM64 Portability

- **Experiment:** `HN-AISS-PORT-ARM64-20260817-001 / attempt_001`.
- **Fixture:** $100 \times 115$ Danmini benign-validation fixture.
- **Portability Metric:** Prediction match rate $= 100.0\%$, Maximum score absolute difference $= 0.00000000$ (Bit-exact agreement observed on tested fixture).
- **Scope:** Validates deterministic Linux userspace execution on aarch64. Does not evaluate physical Jetson Nano hardware latency, JetPack, or CUDA acceleration.

---

## Pack L: Results — RQ2 Policy Contrast ($P_2$ vs. $P_1$)

### 1. Unnecessary Containment Rate Contrast ($\Delta\text{UCR} = \text{UCR}(P_2) - \text{UCR}(P_1)$)
- **Cross-Seed Arithmetic Mean ($N=5$):** $\mathbf{-0.00321694}$ ($-0.00322$)
- **Cross-Seed Sample Standard Deviation:** $\mathbf{0.00003822}$ ($0.00004$)
- **Per-Seed Breakdown ($L=100, B=2000$):**
  - Seed 42: $\Delta\text{UCR} = -0.00324684$, 95% MBB CI: $[-0.004445, -0.002266]$, $p = 0.00050$
  - Seed 1337: $\Delta\text{UCR} = -0.00317395$, 95% MBB CI: $[-0.004345, -0.002214]$, $p = 0.00050$
  - Seed 2026: $\Delta\text{UCR} = -0.00317657$, 95% MBB CI: $[-0.004326, -0.002244]$, $p = 0.00050$
  - Seed 7: $\Delta\text{UCR} = -0.00323908$, 95% MBB CI: $[-0.004426, -0.002281]$, $p = 0.00050$
  - Seed 99: $\Delta\text{UCR} = -0.00324824$, 95% MBB CI: $[-0.004350, -0.002295]$, $p = 0.00050$
- **Matched-Null Hypothesis Test:** $p = 1/2001 \approx \mathbf{0.00050}$ ($p < 0.001$) across all 5 seeds.
- **Pooled CI Policy:** No pooled cross-seed CI is defined.

### 2. Attack Containment Rate Contrast ($\Delta\text{ACR}$)
- **Cross-Seed Mean $\pm$ Sample SD:** $\mathbf{0.00000000 \pm 0.00000000}$
- **Per-Seed Cluster Bootstrap 95% CI:** $[0.000000, 0.000000]$ across all 5 seeds over 80 attack source-file strata.
- **Governed Boundary:** Neutral empirical observation; does not constitute a statistical non-inferiority or equivalence conclusion.

### 3. Action Severity Score Contrast ($\Delta\text{ACS}$)
- **Benign $\Delta\text{ACS}$ (Mean $\pm$ SD):** $\mathbf{-0.00643387 \pm 0.00007643}$ ($-0.00643 \pm 0.00008$)
- **Attack $\Delta\text{ACS}$ (Mean $\pm$ SD):** $\mathbf{0.00000000 \pm 0.00000000}$
- **Combined ACS:** `NOT_DEFINED`.

### 4. Hypothesis Resolution
- **$H_2$ Status:** **`SUPPORTED`** (Scope: `SUPPORTED_UNDER_GOVERNED_CONTROLLED_OFFLINE_EVALUATION`).

---

## Pack M: Results — Policy Latency Microbenchmark

- **Scope:** Python scalar rule evaluation on x86_64 CPU (10,000 warmup, 100,000 timed runs, Monotonic clock).
- **$P_0$ Latency (Adjusted):** Mean $335.92 \ \text{ns}$, Median $301.00 \ \text{ns}$, p99 $851.00 \ \text{ns}$.
- **$P_1$ Latency (Adjusted):** Mean $641.51 \ \text{ns}$, Median $612.00 \ \text{ns}$, p99 $1,323.00 \ \text{ns}$.
- **$P_2$ Latency (Adjusted):** Mean $721.60 \ \text{ns}$, Median $731.00 \ \text{ns}$, p99 $1,533.00 \ \text{ns}$.
- **Overhead:** $P_2$ had a mean scalar policy-rule latency approximately 80.09 ns higher (and median 119 ns higher) than $P_1$.

---

## Pack N: Limitations

1. **Internal Validity:** Offline replay benchmark without live closed-loop network dynamics; thresholds frozen at validation stage.
2. **External Validity:** Dataset age (N-BaIoT 2018), 9 commercial devices, 2 botnet families (Mirai, BASHLITE); generalizability to novel zero-day protocols requires future verification.
3. **Construct Validity:** $C$ is an uncalibrated model-agreement discrete proxy, not calibrated probability. Context regimes are controlled experimental scenarios, not empirical residential prevalence. Action severity weights are analytical constructs.
4. **Statistical Limitations:** RQ1 is descriptive; no pooled cross-seed CI for RQ2; attack cluster bootstrap quantifies subtype compositional variability across 80 strata, not within-capture variability.
5. **Systems Limitations:** Benchmarks reflect x86 CPU single-threaded execution; physical Jetson Nano hardware benchmarking was unavailable and deferred.

---

## Pack O: Conclusion Inputs

### Supported Conclusions
- Under the frozen primary $q=0.01$ contract, AE showed the strongest observed detection/false-positive balance among the evaluated variants and achieved substantially higher measured throughput than IF on the tested x86 host.
- Combining contextual risk with uncalibrated detector consensus ($P_2$) provides a quantifiable reduction in false-positive containment burden on benign IoT traffic ($\Delta\text{UCR} = -0.00322 \pm 0.00004$, matched-null $p = 0.00050$) while no difference was observed in the governed attack BLOCK_CONTAIN-rate contrast across 80 evaluated strata.
- $P_2$ had a mean scalar policy-rule latency approximately 80.09 ns higher (and median 119 ns higher) than $P_1$ on the evaluated x86 host.

### Prohibited Conclusions
- No claims of general policy superiority or optimal control.
- No claims of proven attack non-inferiority or equivalence.
- No claims of calibrated confidence or probability.
- No claims of physical Jetson Nano hardware validation.
- No claims of autonomous self-learning adaptation.

---

## Pack P: Future Work Inputs

- Validation on physical NVIDIA Jetson Nano and Jetson Orin edge hardware.
- Real-time live gateway packet capture and kernel-level mitigation (nftables/tc).
- Multi-dataset evaluation across contemporary IoT benchmarks (IoT-23, Edge-IIoTset).
- Dynamic honeypot deception and verified online adaptation with adversarial isolation.
