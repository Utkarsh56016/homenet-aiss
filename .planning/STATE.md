---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
current_phase: B6B1
current_phase_name: clean-room-afterimage-core-reference-parity
status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED
stopped_at: Phase B6-B1 Clean-Room AfterImage Core Reference Parity Accepted (B6-B2 Awaiting Human Authorization)
last_updated: "2026-08-20T18:57:00.000000+00:00"
last_activity: 2026-08-20
last_activity_desc: Completed Phase B6-B1 clean-room AfterImage core implementation and independent reference oracle parity validation. 674 primitive comparisons evaluated against the corrected oracle within the predeclared tolerance. Status B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED.
progress:
  total_phases: 12
  completed_phases: 6
  deferred_phases: 2
  pending_phases: 4
---

# Project State: HomeNet-AiSS

> **S3-B FORENSICS VERIFIED — 2026-12-02:** Independently read saved PCAP (12 owned ICMP frames, tcpdump 0 kernel drops) and B5 JSONL (12 observations, 6/6 directions, B5 0 reported parser/queue errors, but **SESSION_STOP absent**). CLI console recorded **Stop UTC: None**, confirming incomplete finalization. Original PCAP SHA-256 `4a2950a769192c7d78826da709f080cf31dca26665645ccc08db730def0a2131`; JSONL `fe9e1dc463dc2c7179162e4a17f3eb2d08c0c224f50ec545729536c6f94a7ae3`. **`S3_B_BOUNDED_PACKET_OBSERVATION_VERIFIED`; `S3_B_SESSION_FINALIZATION_FAILED`; full `PASSIVE_CAPTURE_ACCEPTED` blocked.** Timer/main-thread `LiveSniffer.stop()` race is the strongest code-supported hypothesis, not yet deterministically reproduced. Next scoped GSD/Codex lifecycle repair and rootless regression, plus independent S4 replay on existing immutable PCAP. [Incident/evidence](../docs/capstone/inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md). Do not re-run packet test or touch original evidence.

> **S3-B PARTIAL — B5 SESSION_STOP MISSING (2026-12-02):** Bounded observer `ha-o0` capture saw 12 expected ICMP `PACKET_OBSERVED` entries (six each direction), 2 `DEVICE_OBSERVED`, 10 `DEVICE_UPDATED`; both 3/3 owned pings and B5/tcpdump process exit code 0. **No `SESSION_STOP` JSONL**, so S3-B failed finalization acceptance; independent PCAP count/hashes not yet inspected. Strong code-supported concurrency hypothesis: `LiveSniffer.stop()` publishes `_running=False` before completion, main CLI can return and terminate daemon timer thread. Do NOT rerun packet probes or fabricate footer. Preserve original evidence directory and perform only read-only forensic inspection in [S3-B incident log](../docs/capstone/inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md), then scoped GSD/Codex repair/tests. `PASSIVE_CAPTURE_ACCEPTED` remains PENDING; S4 and B6-B2 not validated.

> **S3-B B5 CAPTURE AUTHORIZED / PENDING — 2026-12-02:** S3-A rebuilt three-owned-netns virtual lab passed. Scoped next single run uses `hn-aiss-observer/ha-o0` B5 passive JSONL sniffer plus raw `tcpdump` PCAP with IPv4 ICMP filter restricted to `10.250.42.0/24`; then 3 sender→receiver and 3 reverse echo requests, only after both capture processes are ready. Unique out-of-Git local raw evidence directory, SHA-256 and STOP/no-retry. **No S3-B result yet, S4 replay and live 115-feature inference not validated.** Exact command in [S2/S3 inspection log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).

> **S3-A REBUILD PASS — 2026-12-02:** Operator recreated the exact 3-netns, 2-direct-veth, 1-observer-bridge topology after the prior verified deletion. New distinct namespace inodes sender `4026532844`, receiver `4026533149`, observer `4026533202`; endpoints `10.250.42.10/24` and `10.250.42.20/24`; lab links UP/LOWER_UP, all sampled external FIB lookups rejected, original host network snapshot unchanged. **`S3_A_LAB_REBUILD_ACCEPTED` (static/reproducibility only).** Next S3-B bounded B5 passive capture on observer `ha-o0` with owned-only traffic after capture runtime review; no new packet evidence yet. See [S2/S3 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Live 115-feature model inference, S4 parity, host enforcement and publication claims remain unvalidated.

> **S2 ENGINEERING ACCEPTED (QUALIFIED), S3-A PENDING — 2026-12-02:** R2-E4 identified the additional DOWN, unnumbered host interface as USB `ipheth` (vendor `05ac`, product `12a8`), not a lab veth. Original host IPv4 prefixes/WARP routes/forwarding preserved; named lab objects were deleted and checks passed. **`R2_E4_HOST_INTERFACE_CLASSIFIED`; `CONTROLLED_LAPTOP_LAB_ACCEPTED` for scoped x86 namespace construction, owned traffic, structural isolation and teardown, NOT measured physical-NIC zero leakage.** Local Git remains `c1b7e794` with 16 protected manuscript edits. S3-A rebuild of previously tested topology now specified in [S2/S3 transition log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). S3 capture, live 115 feature inference, R3, actuation and publication claims not yet accepted.

> **S2 R2-E3 READ-ONLY AUDIT — 2026-12-02:** Exactly three named lab namespaces absent, no host lab-veth/bridge names, original IPv4 interface/prefix pairs preserved, WARP and WLAN routing-policy pattern and forwarding settings match S1. Raw IPv4 address text drifted across two seconds while stable IP pairs remained unchanged, supporting (not proving) address-lifetime false mismatch in R2-E2. **Additional host interface `enp6s0f3u1c4i2` DOWN/no IPv4 was newly observed; source unknown.** `R2_E2_EXACT_OBJECT_TEARDOWN_VERIFIED`; `R2_E3_POST_TEARDOWN_AUDIT_PARTIAL` for exact host inventory; full S2 gate remains open pending R2-E4 read-only interface identification and S3 preflight. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Do not rerun teardown or alter host interface.

> **S2 R2-E2 PARTIAL — 2026-12-02:** Operator successfully deleted both observer veth ends (and their endpoint peers), observer `br-ha0`, and exactly the three original named namespaces after matching inodes and link ownership. Namespace handle/name and host lab-interface checks passed. **STOP at full-text host `ip -o -4 addr show` comparison**, so host route/policy/forwarding comparisons were not executed. Decreasing address `valid_lft`/`preferred_lft` seconds could produce a false mismatch; genuine DHCP/address change also possible. **Do NOT rerun teardown. `R2_E2_CLEANUP_PARTIAL`; `CONTROLLED_LAPTOP_LAB_ACCEPTED` still pending.** Next R2-E3 read-only lifetime-independent address, WARP/routes, veth/bridge remnants and namespace inventory audit in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No S3 traffic/capture yet.

> **S2 R2-E2 AUTHORIZED — 2026-12-02:** Owner provided broad approval to continue bounded owned laptop-only testing toward Dec 5 and specifically approved the proposed **R2-E2 exact-name lab teardown**. Explicit R2-E2 guarded command records original namespace inode checks, 2/2/4 link inventory, down state, veth peer identity, exact object deletion and before/after host snapshot. **AWAITING OPERATOR EXECUTION**, not yet accepted. Standing approval does not waive R3 research/actuation gates, independently validate scientific results or permit physical Wi-Fi/WARP/firewall changes. See [S2 inspection log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). S2 overall PARTIAL until actual cleanup evidence.

> **S2 R2-E1 PASS — 2026-12-01:** Operator successfully brought DOWN exactly sender `ha-s0`, receiver `ha-r0`, observer `ha-o0`, `ha-o1`, `br-ha0`. All 3 namespace loopbacks remain UP, veth/bridge/three named namespaces and two IPv4 endpoint addresses remain intact; both bridge ports now `state disabled`, `M-DOWN`. Host in-script network snapshots matched. **`R2_E1_LAB_DEACTIVATION_ACCEPTED`; S2 overall PARTIAL.** Next proposed **R2-E2 exact-name deletion and host preservation**, not authorized without separate operator approval. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No capture, B6-B2 or enforcement authorized.

> **S2 R2-E1 AUTHORIZED — 2026-12-01:** After `R2_D2_NO_UPLINK_TOPOLOGY_ACCEPTED`, owner approved *deactivation only* of the exact five lab interfaces sender `ha-s0`, receiver `ha-r0`, observer `ha-o0`, `ha-o1`, `br-ha0`. **R2-E1 PENDING OPERATOR EXECUTION**, no result yet. Preserve 3 named namespaces, bridge, 2 veth pairs and endpoint IPv4 assignments; leave all 3 loopbacks UP. [Guarded command and rollback scope](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). R2-E2 deletion, S3 capture, B6-B2 and enforcement NOT AUTHORIZED. S2 overall PARTIAL.

> **S2 R2-D2 PASS — 2026-12-01:** Operator's read-only post-ping bridge/neighbor inspection confirmed both veth cross-namespace peers, dynamic sender/receiver FDB entries on correct observer ports, correct ARP peer MACs (STALE), two observer bridge ports, no host veth/bridge members and no lab default routes. Host `ip route get` for lab IPs falls through to `wlan0` default route because there is no lab-facing host link; do not ping lab IPs from host. **`R2_D2_NO_UPLINK_TOPOLOGY_ACCEPTED` (structural); physical NIC zero-leakage not directly measured. S2 PARTIAL.** Next proposed R2-E1 deactivation-only; separate operator approval required, followed by exact-name teardown. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).

> **S2 R2-D1 PASS — 2026-12-01:** Operator completed approved three ICMP echo requests each direction exclusively between owned sender `10.250.42.10` and receiver `10.250.42.20` via veth/observer bridge: **3/3 replies each way; 0% loss; mean RTTs 0.061 ms and 0.046 ms**. RX/TX packet counter deltas `+7/+7` on sender, receiver, observer `ha-o0` and `ha-o1`; host network snapshot unchanged. **`R2_D1_OWNED_BIDIRECTIONAL_ICMP_ACCEPTED`; S2 overall PARTIAL.** No proof of zero physical NIC leakage, no IDS latency result or packet capture. Next **R2-D2 read-only host/lab topology and neighbor/FDB check** in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No new traffic, S3, B6-B2 or enforcement authorized.

> **S2 R2-D1 OWNER AUTHORIZATION — 2026-12-01:** Owner approved exactly 3 benign IPv4 ICMP echo requests sender→receiver and 3 receiver→sender using only lab interfaces/IPs. **R2-D1 PENDING OPERATOR EXECUTION**, no observed packets yet. Guarded route/ownership prechecks, RX/TX counter changes, no-rerun and host checks recorded in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No external traffic probe, capture, host network changes, B6-B2 or enforcement authorized; S2 overall PARTIAL.

> **S2 R2-C1 PASS — 2026-12-01:** Operator verified active endpoint IPv4 addresses and links, standard per-namespace IPv4/IPv6 rules, no default routes, no namespace PIDs, observer-only two-port bridge, no named host lab endpoint; kernel sender→receiver and reverse FIB resolve `ha-s0`/`ha-r0`, while external IPv4 `1.1.1.1` and IPv6 `2606:4700:4700::1111` FIB lookups fail in all 3 namespaces. **`R2_C1_STATIC_ACTIVE_ISOLATION_ACCEPTED`; S2 overall PARTIAL (no actual controlled packets or teardown yet).** Proposed next `R2-D1`: exactly three IPv4 ICMP echo requests each way between owned endpoints, pending explicit operator authorization. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No capture/B6-B2/enforcement authorized.

> **S2 R2-B2 PASS — 2026-12-01:** Operator configured `10.250.42.10/24` on sender `ha-s0` and `10.250.42.20/24` on receiver `ha-r0` and brought up approved endpoint, observer bridge/port and loopback links. Two observer bridge ports entered forwarding state; IPv4 has only lab-connected/loopback routes, IPv6 automatic link-local routes with **no default**. Observer `br-ha0` and `ha-o0` share a kernel IPv6 link-local address because of identical MACs; record for further review. Host in-script network snapshot unchanged. **`R2_B2_LAB_ACTIVATION_ACCEPTED`; S2 remains PARTIAL**. Next R0/R1 **R2-C1** static active-isolation inspection in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md), without deliberate packet transmission. No R2-D, S3, B6-B2 or enforcement authorization.

> **S2 R2-B2 OWNER AUTHORIZATION — 2026-12-01:** Operator approved assigning `10.250.42.10/24` to sender and `10.250.42.20/24` to receiver and bringing up only the already owned three-namespace veth/observer bridge/loopback interfaces. **R2-B2 PENDING LOCAL EXECUTION** (not yet PASS). Guarded procedure and failure preservation in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Auto IPv6 link-local/control packets possible; no deliberate traffic, capture, host route/iptables/nft changes, or live ML inference permitted. After execution, R2-C1 static active-isolation review still required.

> **S2 R2-C0 PASS — 2026-12-01:** Operator independently verified sender `ha-s0 ifindex=2/iflink=3` ↔ observer `ha-o0 ifindex=3/iflink=2`, receiver `ha-r0 2/4` ↔ observer `ha-o1 4/2`. All lab interfaces DOWN; no IPv4/IPv6 addresses or routes reported, namespace PIDs empty, exactly two observer bridge ports and no host-visible named lab interface. **`R2_C0_OWNERSHIP_AUDIT_ACCEPTED` (inactive topology only).** Next proposal **R2-B2**: assign two lab-only IPv4 addresses and bring up approved interfaces; **NOT YET AUTHORIZED**. See [S2 inspection log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Active isolation, traffic, capture and enforcement unverified.

> **S2 R2-B1 PASS — 2026-12-01:** Operator created two namespace-to-namespace veth pairs and observer-local `br-ha0`. Sender/receiver each have 2 links; observer has 4, all new links DOWN/unnumbered, bridge ports attached but disabled, no namespace routes, host snapshot unchanged during script. **`R2_B1_DOWN_ONLY_LINKS_ACCEPTED`; S2 overall PARTIAL**. Next read-only `R2-C0`: independent cross-namespace peer-index and address/route/bridge ownership audit; see [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Link UP/IP configuration and traffic remain NOT AUTHORIZED.

> **S2 R2-B1 AUTHORIZATION — 2026-12-01:** Operator explicitly approved the next bounded change: two veth pairs with both endpoints directly in the accepted three namespaces plus observer-local bridge `br-ha0`, all newly created interfaces **DOWN, unnumbered**, no traffic. **R2-B1 AWAITING LOCAL EXECUTION**, not yet accepted. Guarded command and stop/rollback protocol in [S2 control log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). R2-B2 IP/link-UP, S3 capture, B6-B2 or network enforcement remain NOT AUTHORIZED.

> **S2 R2-A PASSED — 2026-12-01:** Operator completed approved namespace-only creation: host `net:[4026531833]`, sender inode `4026533173`, receiver `4026533233`, observer `4026533286`, only `lo DOWN` in each, IPv4/IPv6 route assertions and host before/after links/main-route/IPv4+IPv6 rule comparisons passed. **`R2_A_NAMESPACE_CREATION_ACCEPTED`**, leave namespaces intact. Next proposal `R2-B1` would add only internal veth pairs and unnumbered observer bridge, all DOWN; **NOT YET AUTHORIZED**. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). `CONTROLLED_LAPTOP_LAB_ACCEPTED` remains NOT ACCEPTED.

> **S2 R2-A AUTHORIZATION — 2026-12-01:** Operator explicitly approved *namespace-only* creation of `hn-aiss-sender`, `hn-aiss-receiver`, `hn-aiss-observer`. **R2-A PENDING LOCAL EXECUTION**, not accepted yet. The [S2 design log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md) contains a guarded sudo operator block and safe stop/rollback conditions. No veth/bridge, IP address, route, capture, traffic, host network changes, B6-B2 work, or enforcement authorized. Do not infer execution from approval.

> **S2 INSPECTION 2 UPDATE — 2026-12-01:** Host `bridge link show` and host `ip ... type veth` returned empty (no current host bridge members or host-visible veths), and shell netns inode was `net:[4026531833]`. Candidate isolated lab prefix `10.250.42.0/24` had **0 overlaps in the host's main IPv4 route table**, not a proof regarding WARP policy tables or isolation. **Inspection 2 PASS, S2 DESIGN ONLY / NO R2 AUTHORIZATION.** [Staged R2-A→R2-E implementation and rollback proposal](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md) is ready for operator review; do not execute privileged setup before explicit scoped approval.

> **S2 INSPECTION 1 UPDATE — 2026-12-01:** Operator found no named netns, existing bridges only `virbr0` and `docker0`, WLAN/WARP remain active, no visible lab-veth naming collisions, and all `ip`/`bridge`/`ss` tools available. Existing host main-table subnets were inspected; **`10.250.42.0/24` is a provisional candidate**, not isolation proof. **S2 DESIGN ONLY; `CONTROLLED_LAPTOP_LAB_ACCEPTED` NOT ACCEPTED.** Next R0 check: bridge ports, veth inventory, host main-table candidate overlap. See [S2 design log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No privileged network modification authorized.

> **ACTIVE EXECUTION CHECKPOINT — 2026-12-01:** `LAPTOP_S1_PREFLIGHT_ACCEPTED` for operator-verified x86 laptop inventory and offline application runtime: six hashes, benign IF/AE inference, persistent event/six stages, same-DB restart recovery, final process stop, two evidence SHA-256 checks, 16 protected manuscript-modified paths unchanged in Git status. Historical accepted dry-run policy simulation carried forward explicitly; it was not freshly rerun in S1. **NEXT: S2 DESIGN / R0 read-only inventory only.** No namespaces/veth created, no packet capture or containment authorized. Read [latest status report](../docs/capstone/STATUS_REPORT_2026-12-01.md), [S1 closure](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md) and [S2 topology design](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). GSD research frontmatter below remains unchanged by this engineering gate.

> **S1 INSPECTION 11B UPDATE — 2026-12-01:** Same-DB restart retention verified by operator GET-only test: original event `HN-AISS-DEMO-20261201101332-ed6d11d6`, one event, original IF/AE scores and policy, simulated MONITOR receipt and all six correlated stages recovered. Summary at `/tmp/homenet-aiss-s1-Qszugt/service-inspection11b.json` SHA-256 `ea4b098412e53a8fa0050e5959d356f77e14c1d2edfaeca5a0ac0b800dc08477`. **Inspection 11B PASS; S1 final closure pending listener shutdown + evidence/worktree check.** Next: inspection 12 from [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No S2 or gated live network actions authorized.

> **S1 INSPECTION 11A UPDATE — 2026-12-01:** Operator restarted the panel on `127.0.0.1:8765` reusing the same `/tmp/homenet-aiss-s1-Qszugt/panel-service.sqlite3`. Pinned inspection 9 summary checksum passed, prior listener was absent, frozen Danmini preflight passed and Uvicorn launched successfully. GETs of prior event stages returned HTTP 200, but payload/content verification remains pending. **Inspection 11A PASS (startup only); S1 PARTIAL.** Next: one GET-only retained-event/stages validation in [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No new demo POST, lab topology, or enforcement.

> **S1 INSPECTION 10 UPDATE — 2026-12-01:** After operator shutdown, `ss` reported **no port 8765 listener** and all four dedicated S1 evidence files remained; the Inspection 9 summary SHA-256 still matched. The exact Uvicorn shutdown log was not supplied, so graceful termination details are not independently verified. **Inspection 10 PASS for observed checks; S1 PARTIAL.** Next: restart the panel with the **same** SQLite file, then GET-only verification of previously persisted event and six stages. See [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). Do not create new events or build lab networking yet.

> **S1 INSPECTION 9 UPDATE — 2026-12-01:** Operator verified a genuine localhost POST on the accepted frozen Danmini row0: HTTP 200, event `HN-AISS-DEMO-20261201101332-ed6d11d6` persisted and retrieved, both detectors NORMAL, three policies MONITOR, simulated receipt, and six correlated pipeline stages. Dashboard corroborated one healthy event; summary SHA-256 recorded in the [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). **Inspection 9 PASS; S1 PARTIAL / NOT ACCEPTED** pending graceful shutdown and restart retention test. No live packet inference or network enforcement.

> **S1 INSPECTION 8 UPDATE — 2026-12-01:** Operator reports that the loopback-only FastAPI/Uvicorn panel started at `127.0.0.1:8765`, with SQLite healthy and initially 0 events, 9 device profiles, OFFLINE_DEMO/SIMULATED_OFFLINE. Browser and standard API/static GETs returned 200; missing favicon returned harmless 404. **Inspection 8 PASS (startup only); S1 PARTIAL** until a controlled benign POST, persisted event and six correlated stages are confirmed. Next one-shot Terminal B command is in the [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No lab isolation or network enforcement was tested.

> **S1 INSPECTION 7 UPDATE — 2026-12-01:** Operator reported genuine approved Danmini row-0 IF=0.339593 (threshold 0.682872), AE=0.000393 (threshold 0.285892), both NORMAL, agreement C=1, CTX_LOW R=0, all P0/P1/P2 MONITOR. One JSON result saved under the isolated S1 /tmp directory with SHA-256 recorded in [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). **Inspection 7 PASS; S1 PARTIAL.** Next: start a loopback-only panel against a separate temp DB; inspect durable correlated API records before S1 acceptance. No networking topology changes or model modifications.

> **S1 INSPECTION 6 UPDATE — 2026-12-01:** Operator-reported `panel_cli --check-only` PASS, exit code 0: trusted Danmini seed-42 fixture/artifacts loaded successfully; disposable SQLite at `/tmp/homenet-aiss-s1-Qszugt/panel-preflight.sqlite3` initialized (65,536 bytes); operating mode OFFLINE_DEMO / SIMULATED_OFFLINE. **S1 PARTIAL / NOT ACCEPTED.** Next R1 inspection: single approved benign row 0 actual model inference, saved under the existing disposable directory without overwriting past evidence. See [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md).

> **S1 INSPECTION 5 UPDATE — 2026-12-01:** The operator reports PASS and exit code 0 for SHA-256 checks of both pinned manifests, the Danmini seed-42 preprocessor, Isolation Forest, autoencoder checkpoint and approved fixture CSV. **S1 PARTIAL / NOT ACCEPTED** until local model-loading/SQLite R1 preflight and a benign replay pass. Next: disposable-database offline `--check-only` in the [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No networking mutations or research-gated actions.

> **S1 INSPECTION 4 UPDATE — 2026-12-01:** Both Python interpreters report 3.14.10, model-compatible scikit-learn is 1.9.0, required package metadata is present, 6.0 GiB RAM available and 87 GiB filesystem available. Frozen manifest, Danmini fixture and Track A directory are present but **not integrity-verified yet**. `homenet-aiss-panel --check-only` loads model artifacts and initializes/checks SQLite, so the next R0 check is manifest/artifact SHA-256 validation before R1 preflight. **S1 PARTIAL / NOT ACCEPTED.** See [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md).

> **S1 INSPECTION 3 UPDATE — 2026-12-01:** Read-only route lookups confirmed unmarked IPv4/IPv6 select CloudflareWARP table 65743, while marked IPv4 selects wlan0. `unshare`, `nsenter`, `tcpdump`, and `ping` are present; 16 manuscript modifications remain protected. **S1 PARTIAL / NOT ACCEPTED**. Next: read-only Python/environment/artifact-presence inspection 4 from the [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No network changes or tests beyond routing lookups.

> **S1 INSPECTION 2 UPDATE — 2026-12-01:** Local `main` is still `c1b7e794` (accepted offline sprint), behind newer documentation commits on remote. IPv4/IPv6 WARP policy uses rule priority 32765 and route table 65743 for unmarked traffic; IPv4 forwarding is **enabled** and IPv6 forwarding is disabled in the inspected global setting. No isolated network has been created. **S1 PARTIAL — NOT ACCEPTED.** The next read-only route-selection/tool check is specified in [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). Keep Wi-Fi/WARP/Docker/libvirt untouched.

> **HAND-OPERATED VALIDATION CHECKPOINT — 2026-12-01:** S0 scope lock complete; **S1 PARTIAL, NOT ACCEPTED** after initial read-only host inventory. Active host: Archcraft Linux `7.3.6-arch1-1` x86_64, uid 1000; `wlan0` uplink and active `CloudflareWARP`; `virbr0` and `docker0` exist; no named netns listed. Local Git HEAD and WARP/policy routing need read-only verification. See [protocol](../docs/capstone/HANDS_ON_VALIDATION_PROTOCOL.md) and [sanitized S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No lab network changes, live capture, feature adapter or enforcement have been performed in S1.

> **CURRENT EXECUTION DIRECTIVE (2026-11-29):** DRY_RUN_CORE_ACCEPTED on Linux x86_64; Jetson Nano removed from active scope following the owner's report of faulty hardware. Execute the [laptop-only S0–S9 roadmap](../docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md) step by step, beginning with S1 laptop inventory *after* S0 documentation review. B6-B2 remains NOT_AUTHORIZED, synthetic OOD remains NOT_AUTHORIZED, and actual enforcement remains disabled. GSD frontmatter and historical B6-B1 research state are intentionally retained; see [hardware-scope decision](../docs/capstone/HARDWARE_SCOPE_CHANGE_2026-11-29.md) and [status report](../docs/capstone/STATUS_REPORT_2026-11-29.md). Historical follow-up lines predate the accepted 2026-11-29 offline sprint.

## Current offline engineering acceptance (2026-11-29)

DRY_RUN_CORE_ACCEPTED for the tested offline engineering scope; evidence and independent gate status are recorded in `docs/capstone/FINAL_CAPSTONE_READINESS.md` and `TEST_EVIDENCE.md`. Synthetic OOD remains unapproved, B6-B2 remains NOT_AUTHORIZED, and no live enforcement or Jetson performance claim is made.


## Project Reference

See: .planning/PROJECT.md (updated 2026-08-14)

**Core value:** Produce defensible, reproducible evidence for whether a contextual detector-consensus-aware response policy reduces unnecessary IoT containment while preserving attack-containment effectiveness on edge-constrained home-network infrastructure.
**Current focus:** Capstone Completion & Live Testbed Demonstration Roadmap (Phase B6-B1 Clean-Room AfterImage Core)

## Current Position

Phase: B6-B1 (clean-room-afterimage-core-reference-parity) — PARITY ACCEPTED
Status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED (B6-B2: NOT_AUTHORIZED)
Last activity: 2026-08-20 — Phase B6-B1 clean-room core implemented and validated against the corrected reference oracle (674 comparisons within predeclared tolerance).

Progress: ░░░░░░░░░░ [██████████] 100% of approved offline research scope; Phase B6-B1 reference parity accepted.

## Execution State Summary

- [Phase 00]: Complete & Closed.
- [RQ1]: RQ1 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE. Governed H1 is NOT_SUPPORTED.
- [Portability]: ARM64 Linux Userspace Portability is COMPLETE with APPROVED_VALID_WITH_DOCUMENTED_POST_RUN_DERIVED_SUPPLEMENT. Physical Jetson resource benchmark is DEFERRED_HARDWARE_UNAVAILABLE.
- [RQ2]: RQ2 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE. Governed H2 is SUPPORTED.
- [RQ3]: RQ3 remains DEFERRED.
- [Capstones B1-B3]: B1, B2, B3 ACCEPTED under SIMULATED_OFFLINE action mode.
- [RQ4 Extension]: Primary Attempt 004 accepted, systems envelope characterized, findings frozen under research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json. Gate is RQ4_CLOSED_WITH_FROZEN_FINDINGS.
- [Capstone Completion Lock (Phase B4 Final)]: ACCEPTED_AND_CLOSED (37 source requirements mapped across Proposal Objectives and PRD FRs/NFRs: 16 verified, 3 not live-validated, 9 design-only, 6 not implemented, 3 deferred).
- [Phase B5 (Live Ingestion & Device Identity)]: ACCEPTED_AND_CLOSED (ENGINEERING_INCREMENT_ACCEPTED).
- [Phase B6-A (Live 115-Feature Semantic Compatibility Lock)]: ACCEPTED_AND_CLOSED (B6A_CORRECTIVE_REVIEW_COMPLETE, Disposition: B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK).
- [Phase B6-B1 (Clean-Room AfterImage Core & Reference Oracle)]:
  - Status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED.
  - Reference Baseline: ymirsky/Kitsune-py commit 28a654b5 (AfterImage.py) / f3cef35c (netStat.py).
  - Parity Result: 674 comparisons within predeclared rtol=1e-12 and atol=1e-12 (maximum relative error 3.62e-14); some primitives bit-exact. Attempt 001 and its 432/432 claim were invalidated; see research/compatibility/b6b1-attempt-history.md.
  - B6-B2 Authorization: NOT_AUTHORIZED (full 115-vector packet adapter and detector inference remain pending authorization).
- [Manuscript Fast-Track (PAPER-PASS-FINAL-01)]: PAPER_PASS_FINAL_01_EVIDENCE_AND_PROMPTS_READY (Reconciled all registries, 10 reproducible tables T1-T10, 8 figures F1-F8, 15 claims, 17 prohibitions, 30 blocks, 10 constrained Claude prompt packs; status MANUSCRIPT_IN_PREPARATION).

## Pending Todos

- Await human authorization for B6-B after B6-A corrective review.

## Blockers/Concerns

- [Physical Jetson] Physical hardware validation remains DEFERRED_HARDWARE_UNAVAILABLE. Live demo will execute on verified x86 host.
- [115-Feature Extractor] Live demo requires AfterImage-equivalent per-packet stream-statistics adapter in Phase B6 to bridge live packets to frozen model input dimensions (B6-B implementation awaiting human authorization).

## Deferred Items

| Category | Item | Status | Deferred At |
|---|---|---|---|
| Hardware validation | Physical NVIDIA Jetson Nano hardware resource benchmarking | DEFERRED_HARDWARE_UNAVAILABLE | 2026-08-17 |
| Research | RQ3 (Self-learning / adaptation) | DEFERRED | 2026-08-15 |
| Productization | Dashboard/cloud/SIEM/mobile/IAM, Kubernetes, and production VLAN orchestration | v2 | 2026-08-14 |
| Research extension | Broad transfer claims, production-grade CVE attribution, and large-scale residential deployment | v2 | 2026-08-14 |

## Dry-run release candidate engineering follow-up (2026-11-29)

Core acceptance remains pending saved browser screenshots and completion of the required browser/recovery matrix. A separate isolated 274-test regression and clean-wheel offline service/restart check passed; see `docs/capstone/TEST_EVIDENCE.md`. The synthetic OOD protocol remains proposed and B6-B2 remains NOT_AUTHORIZED. This engineering status changes no frozen research outcome.
