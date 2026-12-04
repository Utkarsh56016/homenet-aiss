# Architecture

```mermaid
flowchart LR
  K[Approved capture source] --> B5[LiveSniffer / B5 metadata]
  B5 --> Q[Bounded OperationalRuntime queue]
  Q --> W[18-feature event-time windows]
  W --> IF[Versioned operational IF artifact]
  IF --> P[Operational risk policy]
  P --> G[Typed ActionGateway]
  G -->|default| S[SIMULATED_OFFLINE receipt]
  G -. separately authorized .-> E[S8 executor worker]
  W --> DB[(Operational SQLite)]
  IF --> DB
  P --> DB
  G --> DB
  DB --> API[Read-only FastAPI operational API]
  M[Bounded metrics + runtime state] --> API
  WD[Independent watchdog] -. owns expiry/rollback .-> E
```

The operator parent (`operator_runtime.py`) owns PID/start-time/command
identity and starts `operational_v1.service`. The child loads a verified
artifact, starts the bounded runtime, optionally binds B5 callbacks, writes
atomic state/metrics, and handles SIGTERM. It never starts the S8 worker or
elevates privileges.

`passive-live` requires a complete two-stage R3 authorization bundle and exact
receiver interface/filter scope. `authorized-lab` adds an action-specific
bundle but remains simulated until an independently reviewed executor is
supplied. FastAPI is read-only and cannot mutate networking.

