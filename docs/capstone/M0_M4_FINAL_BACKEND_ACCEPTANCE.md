# M0–M4 final backend acceptance

**Result:** `PARTIAL_ACTIVE_BACKEND_PASS`

The implemented and tested backend is ready for continued engineering, but
the requested full live closed loop is not accepted. A separately supervised
operational-to-S8 worker bridge is now implemented and rootless-verified; the
remaining gap is fresh action-specific authorization and independently
verified kernel execution.

## Verified

- M0 service/API/runtime reliability: 87 focused tests pass.
- Operational 18-feature model and policy proposal provenance.
- Durable SQLite, lifecycle ledger, restart-safe action idempotency.
- Prior Stage-A passive capture and Stage-B/C scoped action evidence.
- M3 fail-closed adaptation barrier and M4 rootless nonadaptive loop.
- Evidence SHA-256 inventory verification.
- Authenticated Unix-socket S8 bridge, durable request journal, provenance
  binding, worker-side scope checks and restart-safe pending-request recovery.

## Not accepted

- Genuine detector-triggered kernel action.
- Full packet→IF→policy→authorization→kernel→effect→rollback trace.
- Controller-death BLOCK recovery.
- Detector effectiveness or RQ3 support.
- Production enforcement.
- Live bridge execution and detector-triggered kernel qualification.

The preserved hardening run remains 537 passed / 33 governed failures. The
post-bridge full-tree rerun collected the same governed 33 failures and
completed with 544 passed and 32,084 warnings; its raw log is
`evidence/final-observability/test-logs/HN-AISS-S8-bridge-full-suite-20261204.txt`
and its SHA-256 is recorded in `evidence/final-observability/SHA256SUMS`.
M5/M6 are not started.
