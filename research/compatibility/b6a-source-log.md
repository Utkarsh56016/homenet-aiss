# HomeNet-AiSS — Phase B6-A Source & Provenance Log
**Authoritative Citations, Repositories, and Methodology Evidence for 115-Feature N-BaIoT Schema**

---

## 1. Primary Academic Sources

### Source 1: N-BaIoT Original Dataset and Architecture Paper
- **Title**: N-BaIoT: Network-Based Detection of IoT Botnet Attacks Using Deep Autoencoders
- **Authors**: Yair Meidan, Michael Bohadana, Yael Mathov, Yisroel Mirsky, Asaf Shabtai, Dominik Breitenbacher, Yuval Elovici
- **Year**: 2018
- **Venue**: IEEE Pervasive Computing (Vol. 17, No. 3, pp. 12-22) / arXiv:1805.03409
- **DOI**: [10.1109/MPRV.2018.03367731](https://doi.org/10.1109/MPRV.2018.03367731) | [arXiv:1805.03409](https://arxiv.org/abs/1805.03409)
- **Source Type**: Peer-reviewed journal paper & preprint
- **Exact Semantic Claims Supported**:
  1. Identifies the 115-feature extraction methodology using online incremental statistics over packet streams.
  2. Defines the 5 stream scopes: Host MAC-IP (`MI_dir`), Host IP (`H`), Host-to-Host (`HH`), Host-to-Host Jitter (`HH_jit`), and Socket-to-Socket (`HpHp`).
  3. Defines the 5 exponential decay time windows: $\lambda \in \{5, 3, 1, 0.1, 0.01\}$ corresponding to approximate half-lives (100ms, 500ms, 1.5s, 10s, 100s).
  4. Confirms that features are extracted **per packet arrival** (not per completed flow session).
  5. Establishes the 9 commercial IoT devices monitored (Danmini Doorbell, Ecobee Thermostat, Ennio Doorbell, Philips B120N10 Baby Monitor, Provision PT 737E Security Camera, Provision PT 838 Security Camera, Samsung SNH 1011 N Webcam, SimpleHome XCS7 1002 WHT Security Camera, SimpleHome XCS7 1003 WHT Security Camera).

---

### Source 2: Kitsune Framework & AfterImage Feature Extractor Paper
- **Title**: Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection
- **Authors**: Yisroel Mirsky, Tomer Doitshman, Yuval Elovici, Asaf Shabtai
- **Year**: 2018
- **Venue**: Network and Distributed System Security Symposium (NDSS 2018)
- **DOI / URL**: [10.14722/ndss.2018.23204](https://dx.doi.org/10.14722/ndss.2018.23204) | [arXiv:1802.09089](https://arxiv.org/abs/1802.09089)
- **Source Type**: Peer-reviewed conference paper (NDSS)
- **Exact Semantic Claims Supported**:
  1. Detailed mathematical derivation of the **AfterImage** damped incremental statistics framework (`incStat`).
  2. Formulates the exponential decay equation: $\delta = 2^{-\lambda \Delta t}$ applied to running weight, linear sum, squared sum, and cross-products.
  3. Formulates the incremental 1D stream updates for weight $w$, mean $\mu$, and sample variance $\sigma^2$.
  4. Formulates the incremental 2D stream updates for covariance $cov(x,y)$, magnitude $\sqrt{\mu_x^2 + \mu_y^2}$, radius $\sqrt{\sigma_x^2 + \sigma_y^2}$, and Pearson correlation coefficient (PCC) $pcc = \frac{cov(x,y)}{\sigma_x \sigma_y}$.
  5. Formulates inter-arrival packet time tracking ($\Delta t$) for channel jitter statistics (`HH_jit`).
  6. Demonstrates feasibility on embedded network gateways (e.g. Raspberry Pi).

---

## 2. Authoritative Dataset Repositories & Implementations

### Source 3: UCI Machine Learning Repository — N-BaIoT Dataset
- **Dataset Title**: Detection of IoT Botnet Attacks N-BaIoT
- **Principal Investigators**: Yair Meidan, Michael Bohadana, Asaf Shabtai, Yuval Elovici
- **Year**: 2018
- **Repository URI / DOI**: [10.24432/C5RC8J](https://doi.org/10.24432/C5RC8J)
- **Source Type**: Curated public dataset repository
- **Exact Semantic Claims Supported**:
  1. Contains 115 continuous numeric feature columns across all 90 CSV files (9 benign, 81 attack).
  2. Confirms header column naming convention (`MI_dir_L5_weight`, ..., `HpHp_L0.01_pcc`).
  3. Governs the SHA-256 header hash (`5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`).
  4. Confirms that CSV records represent sequential per-packet feature observations without raw packet payload or raw timestamp headers embedded in the CSV rows.

---

### Source 4: Official Kitsune-py / AfterImage Open Source Repository
- **Repository**: [https://github.com/ymirsky/Kitsune-py](https://github.com/ymirsky/Kitsune-py)
- **Author**: Yisroel Mirsky
- **License**: MIT License
- **Key Modules Inspected**:
  - `AfterImage.py` / `netStat.py` (Packet metadata parsing and channel demultiplexing)
  - `incStat.py` (1D and 2D incremental damped statistic tracking classes `incStat` and `incStat_2D`)
- **Exact Semantic Claims Supported**:
  1. State keys:
     - `MI_dir`: Key is string concatenation `srcMAC + srcIP`.
     - `H`: Key is string `srcIP`.
     - `HH`: Key is string concatenation `srcIP + dstIP`.
     - `HH_jit`: Key is string concatenation `srcIP + dstIP`, value is $\Delta t = t_{\text{curr}} - t_{\text{prev}}$.
     - `HpHp`: Key is string concatenation `srcIP + srcPort + dstIP + dstPort`.
  2. Handling of Non-IP / ARP traffic:
     - For ARP: `srcIP` and `dstIP` are extracted from ARP payload (`psrc`, `pdst`); transport ports default to empty/0.
  3. Initialization:
     - First packet in a stream initializes $w = 1$, $\mu = v$, $\sigma^2 = 0$, $t_{\text{last}} = t$.
     - Jitter for first packet in a channel defaults to $0$.
     - Pearson correlation coefficient defaults to $0$ when $\sigma_x \cdot \sigma_y = 0$.
