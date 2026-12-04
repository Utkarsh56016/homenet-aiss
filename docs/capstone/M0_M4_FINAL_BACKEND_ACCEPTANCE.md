# M0–M4 final backend acceptance

**Result:** `PARTIAL_ACTIVE_BACKEND_PASS`

The implemented and tested backend is ready for continued engineering, but
the requested full live closed loop is not accepted. The exact missing link is
not packet capture, feature extraction, model scoring, policy, or persistence;
it is the separately supervised operational-to-S8 worker bridge with fresh
authorization and independently verified kernel execution.

## Verified

- M0 service/API/runtime reliability: 87 focused tests pass.
- Operational 18-feature model and policy proposal provenance.
- Durable SQLite, lifecycle ledger, restart-safe action idempotency.
- Prior Stage-A passive capture and Stage-B/C scoped action evidence.
- M3 fail-closed adaptation barrier and M4 rootless nonadaptive loop.
- Evidence SHA-256 inventory verification.

## Not accepted

- Genuine detector-triggered kernel action.
- Full packet→IF→policy→authorization→kernel→effect→rollback trace.
- Controller-death BLOCK recovery.
- Detector effectiveness or RQ3 support.
- Production enforcement.

The historical full suite remains 537 passed / 33 governed failures in the
latest hardening run. M5/M6 are not started.
