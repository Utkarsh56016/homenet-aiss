# HomeNet-AiSS: Capstone Completion & Engineering Plan

This document governs the remaining engineering phases required to deliver the final live-device capstone demonstration and prepare the final academic report.

## Phased Implementation Roadmap

### Phase B4: Capstone Requirements Completion Lock [COMPLETED]
- Comprehensive audit of Proposal, PRD, Architecture, and Roadmap against codebase.
- Reconciled conflicts (Consensus vs Confidence, Firewall vs VLAN, x86_64 vs Jetson, RQ3 boundary).
- Produced completion lock matrix and dependency plan.

### Phase B5: Live Ingestion & Device Identity
- Implement `src/homenet_aiss/ingestion/sniffer.py` using `scapy.AsyncSniffer` on target interface.
- Implement `src/homenet_aiss/ingestion/device_discovery.py` (passive ARP/DHCP sniffer + OUI manufacturer lookup).
- Tests: `tests/test_live_ingestion.py`.

### Phase B6: Live Feature Extraction & Detection Adapter
- Implement `src/homenet_aiss/ingestion/flow_builder.py` (5-tuple aggregation, state tracking).
- Implement `src/homenet_aiss/ingestion/feature_adapter.py` bridging real-time flows to model input scaler.
- Tests: `tests/test_flow_builder.py`.

### Phase B7: Safe Network Action Executor
- Implement `src/homenet_aiss/executor/network_actions.py` (`tc` rate-limiting, `iptables`/`nftables` block/redirect, rollback commands).
- Implement safety guardrails (management subnet allowlist, auto-expire dry-run timers).
- Tests: `tests/test_network_actions.py`.

### Phase B8: Deception Honeypot & Session Logging
- Configure containerized Cowrie (SSH/Telnet) + Flask HTTP device mock in `docker/honeypot/`.
- Setup isolated Docker bridge (`honeypot-net`) with strict LAN egress DROP rules.
- Implement session logger emitting JSONL to `data/honeypot/`.
- Tests: `tests/test_honeypot_isolation.py`.

### Phase B9: Live Service & Dashboard Integration
- Wire live sniffer, decision engine, action executor, and web console via FastAPI WebSocket / REST.
- Update web UI with live/simulated mode toggle, active device cards, consensus badges, and rollback buttons.
- Tests: `tests/test_live_service_integration.py`.

### Phase B10: Full Controlled-Device Rehearsal
- Conduct end-to-end rehearsal on 2-4 testbed devices (benign monitoring -> attack injection -> consensus alert -> firewall drop -> honeypot session -> rollback).
- Capture demo evidence log (`HN-AISS-DEMO-<YYYYMMDD>-001`).

### Phase B11: Final Demo Evidence Lock
- Package demo runbook, configuration manifests, sample PCAPs, and screencasts.

### Phase B12: Manuscript Assembly & Capstone Final Submission
- Assemble final LaTeX paper and capstone project report.
- Sync all empirical evidence from frozen RQ1, RQ2, and RQ4 registries.
