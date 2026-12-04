# M1/M2 final Stage-B and Stage-C qualification record

Date: 2026-12-04
Branch: `feat/issue16-operational-complete`
Reviewed commit: `887a70472c8ad8d6355b9a6789a36009db4871a8`

This record closes the action-layer portion of the owner-authorized M1
Stage-B experiment and records the independent M2 Stage-C stop decision. It
does not alter the frozen B6-B2 result, detector thresholds, or any previous
evidence directory.

## M1 Stage-B — PASS, action layer only

Experiment evidence is sealed outside Git at
`/home/mishaz/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`. The top-level
authorization record binds commit `887a70472c8ad8d6355b9a6789a36009db4871a8`,
boot ID `ee997f7b-7b41-4e0d-b4cf-13f803168d90`, host namespace inode
`4026531833`, receiver inode `4026533200`, the three approved namespaces and
four veths, a 30-second maximum action TTL, and the explicit prohibitions on
physical interfaces, host firewall, VPN/WARP, Docker, DNS, default routes and
the production worker. The operator instruction is the authorization source;
no handwritten signature or unobserved value is invented.

| Action | Owned scope | Observed effect | Recovery |
|---|---|---|---|
| BLOCK | `hn-aiss-receiver`, `ha-r0`, `10.250.42.10 → 10.250.42.20`, IPv4 ICMP echo-request; table `hn_aiss_1131aae7f7934713aea33c65c5d69756` | 0% loss before, 100% loss during, 0% loss after | watchdog exit 0; `OBJECT_ABSENCE_VERIFIED`; exact table absent |
| RATE_LIMIT | `hn-aiss-receiver`, `ha-r0`, same endpoints; 16 kbit/s, preference `44176` | 0% loss baseline, 8% loss during the bounded flood; tc read-back recorded 1,000 packets and 638 drops/overlimits | watchdog exit 0; `OBJECT_ABSENCE_VERIFIED`; owned filter/qdisc absent |

The independent watchdog receipts are
`block-watchdog-receipt.json` and `rate-watchdog-receipt.json` in the sealed
directory. The post-cleanup namespace inventory is empty. The canonical host
links/addresses/routes/nftables digest is
`cc86fe69cf4e02d15cb87de5c473579e04d83783ab66f706e8fc667dce17e3ca` before,
after, and post-cleanup. The complete manifest verifies successfully with
SHA-256
`346c7f1ce539c203aa83d1df59da0070db6984e6b7779ae08720763d66a0ed1a`.

This is a real, namespace-local action-layer result. It is **not** genuine
detector-triggered containment: `detector-correlation.json` is
`NOT_OBSERVED`, no score was forced, and no production worker was active.
Controller-crash recovery was not claimed; the run qualifies independent
watchdog expiry and exact rollback only.

## M2 Stage-C — BLOCKED / NOT AUTHORIZED

No Stage-C namespace, listener, NAT rule, or redirect was executed. The
current implementation has two hard blockers:

1. `LoopbackDeceptionProvider` rejects every non-loopback bind and therefore
   cannot receive traffic arriving on `ha-r0` at `10.250.42.20`.
2. `RedirectGateway` exposes only `SimulatedRedirectExecutor`; `LAB_EXECUTE`
   deliberately raises `RedirectAuthorizationError` and performs no network
   operation.

Consequently there is no truthful M2 action-specific post-creation identity
seal, TCP interaction evidence, REDIRECT/DNAT traffic effect, return-path
proof, or rollback receipt to report. The rootless provider tests remain
`TESTED_ROOTLESS`; they are not an isolated honeypot qualification. A future
M2 increment must add and independently review a namespace-local listener and
an owner-scoped NAT executor before a fresh Stage-C authorization can be
created. `redirect` must only be used for a service local to the NAT
namespace; a separate deception namespace requires explicit DNAT and a
reviewed return path.

## Gate decisions

| Gate | Decision |
|---|---|
| M1 action-layer BLOCK | PASS |
| M1 action-layer RATE_LIMIT | PASS |
| M1 watchdog expiry and owned rollback | PASS |
| M1 controller-crash recovery | NOT_VALIDATED |
| M1 genuine detector → policy → kernel action | NOT_VALIDATED |
| M1 detector effectiveness | NOT_VALIDATED |
| M2 rootless provider/evidence | TESTED_ROOTLESS |
| M2 isolated listener | BLOCKED |
| M2 real REDIRECT/DNAT and traffic effect | NOT AUTHORIZED / BLOCKED |
| M2 rollback/recovery | BLOCKED |
| Production worker / host enforcement | NOT AUTHORIZED |
| Canonical B6-B2 115-feature path | NO-GO (unchanged) |

No M3/M4 work is entered by this record.
