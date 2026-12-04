# M0–M4 live-integration evidence ledger

This ledger keeps actual observations separate from rootless fixtures and
action-layer qualifications.

| Scenario | Evidence | Result | Boundary |
|---|---|---|---|
| Stage-A passive ICMP | `R3-STAGE-A-20261204-gzlkqklc` at `/home/mishaz/HN-AISS-M1-M2-STAGE-A-20261204-gzlkqklc` | PASS, 5/5 observed, zero kernel/application drops | Passive source only; no detector efficacy |
| Stage-B BLOCK | `/home/mishaz/HN-AISS-M1-STAGE-B-20261204-a74kdq6w` | PASS, 0%→100%→0% loss | `ACTION_LAYER_ONLY`; controller-death interval inconclusive |
| Stage-B RATE_LIMIT | Same Stage-B evidence | PASS, bounded effect and rollback | `ACTION_LAYER_ONLY` |
| Stage-C DNAT/deception | `/home/mishaz/HN-AISS-M2-STAGE-C-20261204-puzzl7cv` | PASS_SCOPED, translated TCP sessions and rollback | No public exposure; ground truth UNKNOWN |
| M0–M4 rootless harness | `tests/test_m0_m4_integrated_harness.py` | PASS, 87-test focused gate | Simulated action; no kernel effect |
| Genuine detector-triggered kernel action | No sealed evidence | NOT_VALIDATED | No score or threshold was forced |

The Stage-A manifest is `12848e0661e6b888ddc172de9bb79e82a37333627150aa1fbdcd5fe749c5e4e4`.
The Stage-C manifest is `7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
The current full-suite log is SHA-256 indexed in
`evidence/final-observability/SHA256SUMS`. No new privileged experiment was
run for this closeout because a fresh action-specific authorization package
was not created and prior scoped evidence already exists.
