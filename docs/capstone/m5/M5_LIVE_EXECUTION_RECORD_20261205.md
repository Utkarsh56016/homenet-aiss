# M5-L2–L5 live execution record — 2026-12-05

The four runs below were executed after validating GitHub issue-comment
`7422370577` by `JaspreetSingh33` (`2026-12-04T19:46:42Z`). The comment
approved the immutable records at package commit
`795d06d948fc27222f1a68d3d6140b40831f638c` for executable source
`452652be0198ebd0e68eff3ba0c4a1929906d8df` and the exact record hashes in
`M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md`. Runtime seals are separate files;
the hashed records were not edited.

Approval was independently fetched with:

```bash
gh api repos/Utkarsh56016/homenet-aiss/issues/comments/7422370577
```

The validated digests were L2
`1f8d8c3de4f3be7efba3fe9325039bfb7a3afb40f144fdbf568fc8176ed18f6a`, L3
`7989cece9ffef8ee29d4eb545d15fc027bcd9883023734e376f31ead99db215d`, L4
`7e61e2d6a81fcda8f051ac5cfd9e27ab28bcb584d1caee28a99f5119b585bb0b`, and L5
`065b0943ada47e73fed17a9a1c7988f2796f1184d1b0643705777f8941042a87`.

| Experiment | Evidence directory | Manifest SHA-256 | Result | Observed evidence |
|---|---|---|---|---|
| M5-L2 BLOCK | `/home/mishaz/HN-AISS-M5-L2-20261205-81d02789` | `cdfeb1e7e46fc6e2258bd40787c3f2e6a8b8bd196d183f8535448b9d26d13201` | `PASS` | Authenticated bridge submit and rollback returned 0; ICMP was suppressed while the owned nft rule was active and recovered after rollback. |
| M5-L3 RATE_LIMIT | `/home/mishaz/HN-AISS-M5-L3-20261205-9895bc27` | `7ba09cd1544fb3379a25b0dea1c7adce1dd27c68a3385a4156bed5813b32ad72` | `INCONCLUSIVE` | The approved ingress flower/police object installed and read back, but was reported `not_in_hw` with zero counters; 100/100 ICMP replies continued. No rate-limit effect is claimed. |
| M5-L4 DNAT/deception | `/home/mishaz/HN-AISS-M5-L4-20261205-e5ea82c5` | `d1a53eb35ececdf5575cc1c982cb09d5a56cc7621df51dfdd84403159ae22285` | `PASS` | Fresh gateway-owned DNAT for TCP 22/23/80 reached namespace-local SSH/Telnet/HTTP listeners; each owner-scoped rollback removed its table. |
| M5-L5 controller crash | `/home/mishaz/HN-AISS-M5-L5-20261205-178575a0` | `9a6af1b07d5dcd8165c950098f81f42601b98a9a4b38ebccfe4ecb10fa6765a8` | `PASS` | BLOCK was active before controller-only SIGKILL; the independent worker survived, suppressed ICMP during absence, and expiry removed the object before ICMP recovery. |

All runs used only the approved three namespaces, four veths and private
10.250.42.0/29 segments. No production worker, host firewall, physical
interface, default route, Wi-Fi, WARP/VPN, DNS or Docker state was modified.

`sha256sum -c manifest.sha256` passed for all four directories. Semantic host
link/address/nft comparators and route state matched before and after each run;
`ip netns list` was empty after cleanup. The pre-existing `/var/lib/homenet-s8`
state was restored after L2/L5 and the systemd worker remained inactive.

Gate decisions: L2 `PASS_ACTION_LAYER`, L3 `INCONCLUSIVE_KERNEL_COUNTERS`,
L4 `PASS_ACTION_LAYER_AND_DECEPTION`, L5 `PASS_CONTROLLER_CRASH_RECOVERY`.
Detector-triggered containment remains `NOT_VALIDATED`; production enforcement
remains `NOT_AUTHORIZED`.
