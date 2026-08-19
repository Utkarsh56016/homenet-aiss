# Capstone Requirements Traceability & Completion Lock

**Audit ID:** `AUDIT-CAPSTONE-COMPLETION-LOCK-20260820-001`  
**Date (UTC):** `2026-08-19`  
**Governing Baseline Commit:** `1c7a6e6c0a8b030ac11b4c80b51d0589da5c0ed6`  
**Scope:** Proposal + PRD + Architecture + Research Roadmap + Actual Repository Delta  

---

## 1. Executive Summary & Audit Statistics

- **Total Requirements Audited:** `35`
- **Implemented & Verified (Research / Algorithmic Core):** `16`
- **Implemented (Needs Live Testbed Adapter):** `4`
- **Partially Implemented:** `2`
- **Design-Only (Live Data Plane / Actuation / Honeypot):** `9`
- **Deferred by Research Governance (RQ3 Autonomous Retraining):** `2`
- **Deferred by Hardware Unavailability (Physical Jetson Nano):** `1`
- **Superseded / Survey Not Required:** `1`

- **Mandatory Before Final Paper Submission:** `18` (All scientific cores ready/frozen).
- **Mandatory Before Final Live Demo:** `31` (Requires live sniffer, flow builder, actuation wrappers, honeypot container).

---

## 2. Reconciled High-Risk Contradictions & Methodological Truth

| Conflict ID | Original Proposal / PRD Commitment | Actual Governed Truth in Code & Research | Methodological Reconciliation |
|---|---|---|---|
| `CONF-01-CONFIDENCE-VS-CONSENSUS` | **Calibrated Confidence** | Detector Consensus / Model Agreement (|IF - AE| concordant flag) | Term refined across all contracts and paper sections to prevent uncalibrated probabilistic claims. |
| `CONF-02-VLAN-VS-FIREWALL-BLOCK` | **VLAN Isolation / Quarantine Reassignment** | Firewall Host/Port Drop (iptables/nftables) & TC Rate Limiting | Prohibited claim register forbids calling packet filtering 'VLAN isolation'; IEEE 802.1Q dynamic VLANs are marked as future enterprise extension. |
| `CONF-03-CVE-EXACT-VS-HEURISTIC` | **Exact Device-Specific CVE Severity** | Device-Class / Manufacturer Vulnerability Weight Heuristic V in [0, 1] | Documented as vendor/class risk weight; dynamic live CPE lookup replaced with deterministic cached table. |
| `CONF-04-DECEPTION-RETRAINING-VS-RQ3-DEFERRED` | **Closed-Loop Autonomous Retraining on Attacker Traffic** | RQ3 Scientifically Deferred; Honeypot Session Logging Retained for Demo | Honeypot container captures session JSONL for demonstration; paper explicitly notes autonomous retraining is deferred to avoid model poisoning. |
| `CONF-05-JETSON-VS-X86-PORTABILITY` | **NVIDIA Jetson Nano Physical Benchmark** | ARM64 Software Portability Validated (QEMU/Docker); x86_64 Systems Envelope (RQ4) | Physical Jetson marked DEFERRED_HARDWARE_UNAVAILABLE; systems characterization frozen on verified x86_64 host. |
| `CONF-06-CICFLOWMETER-VS-SCAPY-FLOWBUILDER` | **CICFlowMeter / tshark Ingestion** | Python scapy AsyncSniffer + Custom NumPy FlowBuilder | Architecture fixed eliminated Java/JVM dependencies for lightweight edge execution. |

---

## 3. Complete Requirements Traceability Matrix

| ID | Source | Commitment Summary | Status | Classification | Demo Req? | Paper Req? | Next Phase | Acceptance Criteria |
|---|---|---|---|---|---|---|---|---|
| `PROP-OBJ-1` | Proposal (Section 5 / Page 11) | Design and implement per-device behaviour modelling for >=5 heter... | `IMPLEMENTED_NOT_LIVE_VALIDATED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B6 (Live feature/detection adapter)** | Live packet capture flow adapter loads per-device IF/AE models and produces anomaly scores in real time for testbed devices. |
| `PROP-OBJ-2` | Proposal (Section 5 / Page 11) | Develop multi-factor risk-fusion engine combining anomaly deviati... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B5 (Live ingestion + device identity)** | Decision engine computes R with explicit A, V, D telemetry and logs calculation in SQLite / dashboard. |
| `PROP-OBJ-3` | Proposal (Section 5 / Page 11) | Implement confidence-aware decision engine mapping (R, confidence... | `IMPLEMENTED_NOT_LIVE_VALIDATED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B7 (Safe action executor)** | Network action executor executes rate-limiting and blocking on testbed interface with verified rollback. |
| `PROP-OBJ-4` | Proposal (Section 5 / Page 11) | Construct deception layer with >=2 configurable IoT honeypot prof... | `PARTIALLY_IMPLEMENTED` | `DEFERRED_WITH_JUSTIFICATION` | YES | YES | **B8 (Honeypot + redirect)** | Honeypot container runs Cowrie (Telnet/SSH) and HTTP mock; redirected test traffic is captured in JSONL logs; simulated retraining trigger runs safely. |
| `PRD-FR-01` | PRD (Section 6 / Page 3) | Capture raw per-packet and per-flow network traffic passively at ... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B5 (Live ingestion + device identity)** | AsyncSniffer captures packets on target interface (eth0/wlan0/br0) and queues raw packets without packet loss at <=100 Mbps. |
| `PRD-FR-02` | PRD (Section 6 / Page 3) | Extract structured feature vector per flow including byte counts,... | `PARTIALLY_IMPLEMENTED` | `DEMO_REQUIRED` | YES | NO | **B6 (Live feature/detection adapter)** | FlowBuilder aggregates packets into 5-tuple flows and outputs standard feature dictionaries. |
| `PRD-FR-03` | PRD (Section 6 / Page 3) | Infer device identity from MAC address prefix using manufacturer ... | `IMPLEMENTED_NOT_LIVE_VALIDATED` | `DEMO_REQUIRED` | YES | NO | **B5 (Live ingestion + device identity)** | MAC prefixes of testbed devices resolve to device classes (e.g. Doorbell, Camera, Thermostat) with manual override capability. |
| `PRD-FR-04` | PRD (Section 6 / Page 3) | Train per-device baseline models using Isolation Forest and Autoe... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B6 (Live feature/detection adapter)** | Models load cleanly into memory and score live input vectors. |
| `PRD-FR-05` | PRD (Section 6 / Page 3) | Score each incoming flow against its device-class baseline in rea... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B6 (Live feature/detection adapter)** | Real-time scoring executes and returns normalized anomaly scores and agreement metrics. |
| `PRD-FR-06` | PRD (Section 6 / Page 3) | Flag flows exceeding configurable anomaly threshold and pass them... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B6 (Live feature/detection adapter)** | Configurable threshold per device triggers anomaly event dispatch. |
| `PRD-FR-07` | PRD (Section 6 / Page 3) | Retrieve CVE/CVSS severity scores associated with source and dest... | `IMPLEMENTED_NOT_LIVE_VALIDATED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B5 (Live ingestion + device identity)** | Device risk context database supplies V score to decision engine. |
| `PRD-FR-08` | PRD (Section 6 / Page 3) | Compute composite risk score R = alpha*A + beta*V + gamma*D with ... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B5 / B9 (Live service/dashboard integration)** | Risk scores strictly bounded in [0, 1] with explainable sub-factor components. |
| `PRD-FR-09` | PRD (Section 6 / Page 3) | Compute confidence estimate per detection event based on Isolatio... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B9 (Live service/dashboard integration)** | Agreement metric gating prevents false-positive containment under discordant detector states. |
| `PRD-FR-10` | PRD (Section 6 / Page 3) | Map each (R, confidence) pair to exactly one of four response tie... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B7 (Safe action executor)** | Deterministic tier assignment matching decision matrix. |
| `PRD-FR-11` | PRD (Section 6 / Page 3) | Execute VLAN reassignment and rate-limiting via OpenWrt-compatibl... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B7 (Safe action executor)** | Executor runs iptables/nftables DROP and tc tbf rate limit against target IP/MAC on testbed interface; provides verified rollback. |
| `PRD-FR-12` | PRD (Section 6 / Page 3) | Log all executed actions with timestamp, triggering evidence, and... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B9 (Live service/dashboard integration)** | All actions (live or simulated) persisted in SQLite with queryable audit trail. |
| `PRD-FR-13` | PRD (Section 6 / Page 3) | Operate a minimum of two honeypot profiles (Telnet camera, HTTP s... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B8 (Honeypot + redirect)** | Containerized Telnet/SSH (Cowrie) and HTTP smart plug decoy respond to redirected test traffic on isolated Docker network. |
| `PRD-FR-14` | PRD (Section 6 / Page 3) | Log full attacker session data (commands, payloads, session behav... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B8 (Honeypot + redirect)** | Honeypot emits structured JSONL logs with timestamp, src_ip, commands entered, and session duration. |
| `PRD-FR-15` | PRD (Section 6 / Page 3) | Deception layer SHALL be fully isolated from production network —... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B8 (Honeypot + redirect)** | iptables rules drop all packets from honeypot-net directed towards LAN subnets; verified via ping/nmap test. |
| `PRD-FR-16` | PRD (Section 6 / Page 3) | Aggregate confirmed true positives and honeypot interaction logs ... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B8 (Honeypot + redirect)** | Captured honeypot sessions saved to /data/honeypot/ with correlation metadata. |
| `PRD-FR-17` | PRD (Section 6 / Page 3) | Retrain anomaly detection models at configurable intervals or upo... | `DEFERRED_BY_RESEARCH_GOVERNANCE` | `DEFERRED_WITH_JUSTIFICATION` | NO | YES | **B8 (Honeypot + redirect)** | Retraining script exists for manual operator execution if desired, but live autonomous retraining is disabled. |
| `PRD-FR-18` | PRD (Section 6 / Page 3) | Replace active baseline models with retrained versions without se... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B6 (Live feature/detection adapter)** | Detection engine reloads model weights when new artifact is written to models directory. |
| `PRD-NFR-PERF` | PRD (Section 7 / Page 4) | Real-time flow scoring latency must not introduce perceptible net... | `IMPLEMENTED_AND_VERIFIED` | `RESEARCH_REQUIRED` | YES | YES | **B6 (Live feature/detection adapter)** | Live flow scoring latency <25 ms per flow on development host. |
| `PRD-NFR-SCALE` | PRD (Section 7 / Page 4) | Handle heterogeneous device inventories of typical home networks ... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B5 (Live ingestion + device identity)** | Device registry stores up to 50 device profiles without memory degradation. |
| `PRD-NFR-REL` | PRD (Section 7 / Page 4) | Continue passive monitoring even if action/deception layer is una... | `IMPLEMENTED_AND_VERIFIED` | `DEMO_REQUIRED` | YES | NO | **B7 (Safe action executor)** | Simulated/live action executor failures return error logs without terminating sniffer or API. |
| `PRD-NFR-SEC` | PRD (Section 7 / Page 4) | Honeypot environment must be network-isolated; no egress path fro... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B8 (Honeypot + redirect)** | Honeypot container cannot route or ping LAN gateway or testbed hosts. |
| `PRD-NFR-EXPL` | PRD (Section 7 / Page 4) | Explainability: All automated response decisions logged with trig... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B9 (Live service/dashboard integration)** | Dashboard displays live/near-live device status, risk breakdown, consensus agreement, and executed action timeline. |
| `SM-01` | PRD / Proposal (PRD Section 8 / Page 4) | Anomaly detection rate >=85% and FPR <10% on controlled testbed.... | `IMPLEMENTED_AND_VERIFIED` | `RESEARCH_REQUIRED` | YES | YES | **B6 / B10 (Rehearsal)** | Injected test anomaly triggers detection score > threshold. |
| `SM-02` | PRD / Proposal (PRD Section 8 / Page 4) | Risk fusion validated against >=3 documented real-world IoT attac... | `IMPLEMENTED_AND_VERIFIED` | `RESEARCH_REQUIRED` | YES | YES | **B10 (Full controlled-device rehearsal)** | Simulated attack traffic demonstrates progressive risk escalation. |
| `SM-03` | PRD / Proposal (PRD Section 8 / Page 4) | Measurable, statistically significant reduction in unnecessary is... | `IMPLEMENTED_AND_VERIFIED` | `RESEARCH_REQUIRED` | YES | YES | **B9 / B10 (Rehearsal)** | Discordant test case visualizes avoidance of unnecessary containment in UI. |
| `SM-04` | PRD / Proposal (PRD Section 8 / Page 4) | Post-retraining detection improvement on unseen attack variants a... | `DEFERRED_BY_RESEARCH_GOVERNANCE` | `DEFERRED_WITH_JUSTIFICATION` | NO | YES | **B8 (Honeypot + redirect)** | Formal deferral documented in capstone report. |
| `SM-05` | PRD / Proposal (PRD Section 8 / Page 4) | Minimum device classes with trained baselines >= 5 heterogeneous ... | `IMPLEMENTED_AND_VERIFIED` | `ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE` | YES | YES | **B5 / B6** | All 9 models loadable. |
| `SM-06` | PRD / Proposal (PRD Section 8 / Page 4) | Honeypot profiles deployed >= 2 configurable profiles (Telnet cam... | `DESIGN_ONLY` | `DEMO_REQUIRED` | YES | NO | **B8 (Honeypot + redirect)** | 2 profiles running and logging interactions. |
| `HW-JETSON-PHYSICAL` | Architecture / Roadmap (Roadmap Phase 3 / Architecture Sec 2) | Benchmark full system on physical NVIDIA Jetson Nano 4GB hardware... | `DEFERRED_HARDWARE_UNAVAILABLE` | `DEFERRED_WITH_JUSTIFICATION` | NO | NO | **B5 / B10** | Clear documentation in capstone report of development host execution with ARM64 container portability verified. |
| `HW-SURVEY-EVALUATION` | Literature / Methodological Audit (Proposal / PRD / Roadmap Complete Scan) | Human-subject survey, Likert questionnaire, or System Usability S... | `SUPERSEDED_BY_VALIDATED_DESIGN` | `SUPERSEDED_WITH_DOCUMENTED_REASON` | NO | NO | **None** | Formal record that SURVEY_NOT_REQUIRED_BY_SOURCES. |

---

## 4. Specific Audits

### 4.1 Survey & Human Evaluation Audit
- **Audit Finding:** `SURVEY_NOT_REQUIRED_BY_SOURCES`
- **Evidence:** Full regex text scan of Proposal PDF, PRD, Architecture, and Research Roadmap revealed zero requirements for human usability studies, questionnaires, Likert scales, or System Usability Scale (SUS) evaluations.
- **Conclusion:** The project is an autonomous systems and algorithmic defense framework evaluated purely on quantitative telemetry and network metrics.

### 4.2 The 115-Feature Engineering Problem
- **Status:** `LIVE_115_FEATURE_EXTRACTION = PARTIALLY_IMPLEMENTED`
- **Problem:** Offline models are trained on the 115-feature N-BaIoT schema (rolling socket statistics across 100ms, 500ms, 1.5s, 10s, 1min windows). Live streaming feature extraction of 115 socket statistics requires an active session state machine.
- **Live Demo Resolution Path:**
  1. Standardize a real-time FlowBuilder that computes basic flow features (byte rate, packet rate, IAT, duration, protocol) and maps them to the model input scaler, OR
  2. Provide a hybrid Live Ingestion Adapter that can replay live-captured testbed packets through a dedicated socket feature generator for real-time inference.

### 4.3 Network Action & Actuation Layer
- **Status:** `VLAN_ISOLATION_NOT_IMPLEMENTED` → `FIREWALL_BLOCK_AND_TC_RATE_LIMIT_DESIGNED`
- **Actions Implemented for Live Demo:**
  - `MONITOR`: Log event, 0 network side-effects.
  - `RATE_LIMIT`: Linux `tc qdisc add dev <iface> root handle 1: tbf rate <rate> burst <burst> latency <lat>` on source IP/MAC.
  - `BLOCK_CONTAIN`: `iptables -I FORWARD -m mac --mac-source <mac> -j DROP` (or `nftables`).
  - `REDIRECT`: `iptables -t nat -I PREROUTING -s <ip> -j DNAT --to-destination <honeypot_ip>`.
  - `ROLLBACK`: Subprocess idempotency with clear removal scripts (`iptables -D`, `tc qdisc del`).

### 4.4 Deception Layer & Feedback Loop (RQ3 Boundary)
- **Status:** `DEFERRED_BY_RESEARCH_GOVERNANCE` (for paper claims) / `DEMO_REQUIRED` (for capstone prototype).
- **Live Demo Scope:** Deploy containerized Cowrie (SSH/Telnet) + Flask HTTP mock on an isolated Docker bridge (`172.28.0.0/24`) with DROP egress to LAN. Log sessions in JSONL. Trigger manual simulated retraining script without claiming autonomous production retraining.

---

## 5. Live Capstone Demonstration Target & Setup

### Target Topology
```
┌────────────────────────────────────────────────────────┐
│ Controlled Lab / Home Testbed LAN (192.168.1.0/24)      │
├────────────────────────────────────────────────────────┤
│ 1. HomeNet-AiSS Host (Development PC / Gateway)        │
│    - Ingestion (AsyncSniffer on eth0/wlan0)            │
│    - S4 Detection & Contextual Consensus Policy Engine │
│    - Action Executor (iptables / tc / rollback)        │
│    - Web Console (:8000 / :3000)                       │
│    - Deception Container (:2222, :8080 on isolated br) │
│ 2. Live Testbed Device A (e.g. Smart Plug / Camera)    │
│ 3. Live Testbed Device B (e.g. Laptop / Second Device) │
│ 4. Controlled Testbed Attacker / Scapy Traffic Injector│
└────────────────────────────────────────────────────────┘
```

### Step-by-Step Live Demo Flow
1. **Device Discovery:** HomeNet-AiSS starts up, passively discovers active LAN MACs, assigns device classes and vulnerability weights.
2. **Normal Monitoring:** Clean traffic generated; dashboard shows low risk scores ($R < 0.2$), high detector consensus, `MONITOR` status.
3. **Discordant Test Injection (FP Avoidance):** Inject anomalous packet burst that triggers single detector only; system computes low detector agreement, holds device in `MONITOR` tier, visually demonstrating false-containment reduction.
4. **Full Attack Injection:** Inject synthetic Mirai-style SYN flood or scan targeting Device A.
5. **Consensus Escalation:** Both IF and AE anomaly scores elevate; composite $R > 0.85$; decision engine selects `BLOCK_CONTAIN` or `REDIRECT`.
6. **Actuation & Verification:** Action executor applies `iptables` drop rule; ping/traffic from Device A is immediately blocked on network.
7. **Deception Redirection:** Traffic to honeypot port is redirected; Cowrie logs attacker interaction session.
8. **One-Click Rollback:** Operator clicks [ROLLBACK] on dashboard; iptables rule removed; connectivity immediately restored.
