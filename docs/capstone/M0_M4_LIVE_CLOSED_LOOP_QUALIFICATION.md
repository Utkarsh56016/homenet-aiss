# Final M0–M4 live closed-loop qualification

**Implementation commit reviewed:** `58a67e453bea9d31c4d6146b6b1836b8f5c14da2`
**Qualification record commit:** `34678f840284eec73b3d1b6da3b618c4408adaed`
**Branch:** `feat/issue16-operational-complete`
**Decision:** `BLOCKED — LIVE_DETECTOR_TO_KERNEL_BRIDGE_NOT_AUTHORIZED`

## Preflight

`sudo -n true` succeeded. Read-only preflight found no disposable namespaces.
Current host-only digests were captured for links
(`8a4021ea22f144bd1349ee6760354aa2557fd36a0ca6ed67bd2604550fb9d54f`), routes
(`faf8a7623d95a65735ac3a0cc3a7543b82f07cd4b7cba6a472fd522dfd4d519b`) and
nftables (`d9c38b4026ed8382c024729fa08bcc5d2bca92581ccb2d9ecc29cfc6a93fc089`).
No network mutation was performed.

## Execution-path finding

The operational path produces genuine 18-feature scores and policy proposals,
but its default `ActionGateway` is `SIMULATED_OFFLINE`. The available
`S8ActionExecutorAdapter` explicitly accepts only the in-memory fake backend;
`executor/s8_1.py` hard-disables apply/rollback/recover, while `s8_worker.py`
is a separately supervised root-owned process requiring an exact approval file,
durable journal, pinned namespace and independent watchdog. No reviewed bridge
maps an operational action request to that worker. Therefore a fresh
detector-triggered kernel experiment cannot be safely or honestly executed from
this branch.

## Gate decisions

| Gate | Result |
|---|---|
| M0 backend reliability | PASS, 87 focused rootless tests |
| M1 real packet → operational model | PASS, prior Stage-A scoped evidence |
| M1 genuine policy decision | PASS, engineering proposal path |
| M1 detector-triggered kernel action | BLOCKED, no authorized production bridge |
| M1 kernel traffic effect | PASS, prior action-layer evidence only |
| M1 controller-crash recovery | INCONCLUSIVE / NOT_VALIDATED |
| M2 deception/DNAT | PASS_SCOPED, prior sealed evidence |
| M2 session/action correlation | PASS, rootless and prior scoped evidence |
| M3 adaptation barrier | PASS, default `DEFERRED` |
| M4 nonadaptive closed loop | PASS, rootless |
| M4 live closed loop | BLOCKED |
| Active backend regressions | PASS, focused suite |
| Historical frozen research suite | BLOCKED, 33 governed failures |
| Detector effectiveness | NOT_VALIDATED |
| RQ3 research status | NO-GO / DEFERRED |

No detector score, threshold, model artifact, research split or policy was
altered to induce an action. M5/M6 remain unopened.
