# Final M0–M4 live closed-loop qualification

**Implementation baseline:** `58a67e453bea9d31c4d6146b6b1836b8f5c14da2`
**Bridge implementation commit:** `f371cbf3c06becca2a4d1bb103100bda3693b895`
**Final regression repair commit:** `c2ab28ba7d8ad8743d8394344f45e82b9fca9975`
**Final bridge provenance commit:** `602d08b269b6102f6a4361a9fbf62e3e10281735`
**Branch:** `feat/issue16-operational-complete`
**Decision:** `BLOCKED — LIVE_ACTION_AUTHORIZATION_AND_KERNEL_QUALIFICATION_PENDING`

## Preflight

`sudo -n true` succeeded. Read-only preflight found no disposable namespaces.
Current host-only digests were captured for links
(`8a4021ea22f144bd1349ee6760354aa2557fd36a0ca6ed67bd2604550fb9d54f`), routes
(`faf8a7623d95a65735ac3a0cc3a7543b82f07cd4b7cba6a472fd522dfd4d519b`) and
nftables (`d9c38b4026ed8382c024729fa08bcc5d2bca92581ccb2d9ecc29cfc6a93fc089`).
No network mutation was performed.

## Execution-path finding

The operational path produces genuine 18-feature scores and policy proposals,
but its default `ActionGateway` remains `SIMULATED_OFFLINE`. The reviewed
`S8WorkerBridgeExecutor` now provides a narrowly scoped authenticated Unix
socket, durable request journal and worker-side provenance/scope checks. It is
opt-in only; `executor/s8_1.py` remains fail-closed and `s8_worker.py` still
requires an exact root-owned approval file, durable journal, pinned namespace
and independent watchdog. No fresh action-specific approval or disposable
post-creation identity seal exists for the current run, so no live
detector-triggered kernel experiment was executed.

## Gate decisions

| Gate | Result |
|---|---|
| M0 backend reliability | PASS, 87 focused rootless tests |
| M1 real packet → operational model | PASS, prior Stage-A scoped evidence |
| M1 genuine policy decision | PASS, engineering proposal path |
| M1 detector-triggered kernel action | BLOCKED, bridge rootless-verified; fresh authorization/live worker pending |
| M1 kernel traffic effect | PASS, prior action-layer evidence only |
| M1 controller-crash recovery | INCONCLUSIVE / NOT_VALIDATED |
| M2 deception/DNAT | PASS_SCOPED, prior sealed evidence |
| M2 session/action correlation | PASS, rootless and prior scoped evidence |
| M3 adaptation barrier | PASS, default `DEFERRED` |
| M4 nonadaptive closed loop | PASS, rootless |
| S8 bridge rootless engineering | PASS |
| M4 live closed loop | BLOCKED |
| Active backend regressions | PASS, focused suite |
| Historical frozen research suite | BLOCKED, 33 governed failures |
| Detector effectiveness | NOT_VALIDATED |
| RQ3 research status | NO-GO / DEFERRED |

No detector score, threshold, model artifact, research split or policy was
altered to induce an action. M5/M6 remain unopened.

The bridge contract and unfilled per-run authorization template are
`S8_WORKER_BRIDGE_CONTRACT.md` and `S8_BRIDGE_LIVE_AUTHORIZATION_TEMPLATE.md`.
