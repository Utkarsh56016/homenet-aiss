# Experiment matrix

| ID | Purpose | Source/workload | Result | Evidence |
|---|---|---|---|---|
| R3-STAGE-A corrective | B5 source qualification | Disposable source→gateway→receiver, ICMP | PASS for bounded passive source | `/home/mishaz/HN-AISS-R3-STAGE-A-20261204-tBZ5bY` |
| ISSUE16-BLOCK-003 | Receiver nftables BLOCK | Disposable ICMP | PASS, 3/3→0/3→3/3 | `/tmp/homenet-aiss-stageb-N9bHfv` |
| ISSUE16-TC-001 | Receiver tc RATE_LIMIT | 100-packet ICMP | PASS, 100/100→15/100→100/100 | `/tmp/homenet-aiss-stageb-tc-copYGL` |
| ISSUE16-BLOCK-WATCH-001 | Controller-death BLOCK recovery | SIGKILL + independent watchdog | Recovery PASS; during interval INCONCLUSIVE (1/3) | `/tmp/homenet-aiss-stageb-block-watch-Ewe8Pu` |
| P0-ROOTLESS-001 | Service/model/API lifecycle | Operational replay, sealed model | PASS | Focused test suite and smoke logs |
| HN-AISS-BENCH-20261204-002 | Telemetry overhead | Synthetic bounded metadata, rootless | Measured; performance-only | `/tmp/HN-AISS-BENCH-20261204-002` |

No new privileged experiment was run in this increment. Existing evidence is
not overwritten.

