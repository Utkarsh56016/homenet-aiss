# Autonomous defence — active engineering roadmap (A–G)

**Version:** execution overlay v1, 2026-12-03. Does not silently renumber historical GSD phases or alter locked RQ1–RQ4 methodology/results.
**Goal:** an evidence-backed, auditable continuous IoT-defence loop; **controlled lab first**, authorized real-network deployment only after a separate threat-model and permissions review.
**Planning rule:** engineering completion != scientific validation != authorization to act.

## Dependency map

```text
S9 bounded demo [frozen]        Milestone A supervised B5 capture [bounded ACCEPTED]
                                          |
                                          v
                             B0 data contract / protocol review [COMPLETE, B1 REVIEWED ROOTLESS-ONLY]
                               /                             \
                              v                               v
                B1 feature/window extraction             Independent 2018/115
                with provenance and unit tests           N-BaIoT oracle inquiry
                              |                               |
                              v                               v
                B2 new versioned detector                 S6 canonical path
                + held-out validation                     remains NO-GO
                              |
                              v
                B3 real capture -> shadow inference
                              |
                              v
                C durable autonomous shadow policy
                              |
                              v   [separate R3 actuation approval,
                                  executor review, benign false-containment gate]
                D controlled AUTO_LAB scoped timed action
                              |
                              v
                G sustained systems/safety evaluation

                E deception -> F candidate adaptation [separate RQ3 gate;
                   neither is a prerequisite for accepted benign monitoring]
```

Two independent detector routes must remain distinguishable:
- **Canonical N-BaIoT route:** do not connect frozen 115-feature IF/AE until independently authenticated original-vector semantics, full packet-to-vector parity and device binding pass S5/S6/S7. A numerical 115-length output is insufficient.
- **New live-window route (candidate recommendation):** define a **new, versioned schema and model** fitted only on its own governed training data, with prospective held-out testing. Requires explicit research-protocol impact review before training/claims. Do not relabel its results as frozen RQ1/RQ2 evidence or retrofit them into N-BaIoT.

## Milestone contracts

| Milestone | Objective and minimum deliverables | Gate to advance |
| --- | --- | --- |
| **A — Observe** | One supervised passive collector, owned-ns identity, bounded sessions/logs, rotation, retention, fail-safe recovery, read-only API/console. | **BOUNDED REAL-LAB ACCEPTED**: 20-min operator qualification, 23 sessions, 12 packets; kernel loss/rotation-gap loss not quantified and not 24/7 proof. |
| **B0 — Decide feature/data science** | **DOCUMENTATION COMPLETE** at `607d821f`: source-field audit; event-time, device binding, proposed `B_DEVICE_WINDOW_V1`, prospective split and metrics contract. | Rootless feature-only B1 engineering scope reviewed; **research protocol, model training, privileged collection and actuation still gated**. [Review](B0_REVIEW_AND_B1_HANDOFF.md). |
| **B1 — Build extractor** | Stable typed packet->window schema; capture timestamps; bounded state; device mapping; explicit incomplete/invalid windows; replay/rootless fixtures; independent expected-value tests. | Reproducible golden examples, deterministic replay, missing/stale/restart/rotation/unknown-device rejection; no silent fabricated values. |
| **B2 — Validate model** | Versioned candidate model + frozen preprocessing, config, hash and calibration protocol; appropriate IF/simple-statistical baselines; benign/attack/variant held-outs. | Report false-alert rates and detection/precision/recall (as applicable), per-device and per-window burden, uncertainty, data leakage audit, resources; no final-test threshold tuning. Negative results do not pass themselves into enforcement. |
| **B3 — Shadow live inference** | Real captured event->approved feature->model version/score->shadow decision lineage, durable read-only UI; independent source labels. | Prospective real-run traceability, restart/idempotence, fail-closed unknowns, bounded cost/latency, no actuating calls. |
| **C — Autonomous policy proposals** | Continuous shadow decisions combining detector output, context and policy with provenance, state machine, proposal TTL/rate limits and deduplication. | Benign false-containment *proposals* and attack containment-cost baselines independently assessed. Detector agreement is not calibrated confidence. |
| **D — Auto lab containment** | Reviewed explicit bridge from eligible approved shadow decision to separate least-privileged S8 executor, owned receiver-ns rule, watchdog, rollback and recheck. | **Distinct R3 safety review**: authorized test action, exact netns/rule, expiry, independent before/during/after probes, crash/rollback/effect verification, host preservation, and unacceptable-benign-impact stop condition. No host/global firewall. |
| **E — Deception** | Separately contained honeypot and immutable interaction/attack evidence, measured deception trigger policy. | Permission, isolation, data integrity and negative controls; not presumed to improve detector quality. |
| **F — Adaptation** | Trusted-benign normality remains separate from adversarial candidate adaptation; shadow candidates, reproducible rollback and promoted-version ledger. | **Separate RQ3 methodological review**; held-out attack variants + benign false-alert regression and significance/uncertainty analysis before promotion. |
| **G — Operational validation** | Multi-run sustained observation/inference, load/capture-gap and kernel-loss measurement, CPU/RAM/disk/latency profiling, recovery and safety drills; paper/evidence mapping. | Explicit per-environment limits and measured tradeoffs; claims restricted to the tested hardware/topology and frozen raw evidence. |

## Autonomous controller progression (future design, not implemented)

`MONITOR_ONLY -> SHADOW -> LAB_ARMED -> AUTO_LAB`. The controller must fail closed on missing data, unknown device/model mapping, stale/no heartbeat, invalid schema/hash, over-capacity queues, unreliable inference, absent watchdog/rollback, wrong namespace or absent action authorization. Never silently promote to an actuating state after restart. Time-limited kernel rules need fail-open expiry independent of the controller's life, followed by owned-object cleanup.

**Network semantics:** nftables DROP in receiver namespace is a scoped **block/contain** action, *not* VLAN quarantine. A passive observer on an ordinary laptop does not see all traffic on a household LAN; real deployment needs an authorized gateway/mirror/TAP or equivalent observation point.

## Metrics and experimental guardrails

Record observability (packets, capture/queue losses separately, session gaps, file consistency), detection (device/window-level false-alert burden, per-attack and held-out variants), policy (unnecessary containments and missed malicious actions), action (verified effect/rollback/TTL failure), operations (service availability, CPU/RSS/cgroup RAM, storage/retention, throughput, latency distributions) and reproducibility (run ID, commit, config, dataset/hash, seed, env, raw vs derived outputs).

Predeclare thresholds and error bars/statistical tests. No claims about unmeasured kernel loss, 24/7 uptime, autonomous protection effectiveness, Jetson, exact CVE/CVSS per device or statistically significant improvement without matching evidence.

## Immediate next increment

**B1 feature-only rootless engineering next**: B0 artifacts are documentation-complete on separate [B0 draft PR #9](https://github.com/Utkarsh56016/homenet-aiss/pull/9). Implement strict event/receipt/binding contracts, independent fixture/PCAP normalization, deterministic 5-second eligible windows, and isolated transactional derived store per [B0 handoff](B0_REVIEW_AND_B1_HANDOFF.md). No training, scoring, live producer wiring, privileged capture, or enforcement. Review B0 and documentation PRs separately before intentional merge. Do not modify `.planning/STATE.md` concurrently.
