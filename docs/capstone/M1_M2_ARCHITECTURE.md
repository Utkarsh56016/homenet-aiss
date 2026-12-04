# M1/M2 architecture and isolation boundary

This Shot 1 increment implements rootless engineering boundaries only. It
does not authorize a production worker, kernel action, public honeypot, or
protected-network redirect.

```mermaid
flowchart LR
  P[B5 packet observation] --> W[18-feature window]
  W --> D[Operational IF score]
  D --> Q[Policy proposal]
  Q --> G[ActionGateway]
  G --> S[SIMULATED_OFFLINE receipt]
  G -. separately authorized .-> X[S8 worker / namespace executor]

  I[Loopback SSH/Telnet/HTTP provider] --> E[Append-only hashed evidence]
  E --> A[Read-only deception API]
  Q -. event correlation only .-> I
  R[Typed REDIRECT proposal] -. dry-run only .-> G
```

## Trust boundaries

- The operational detector and FastAPI processes are non-privileged and can
  emit only typed proposals or simulated receipts.
- The S8 worker remains a separate supervised boundary. It requires a fresh,
  action-specific namespace identity, interface scope, TTL, watchdog and
  rollback authorization. This prompt does not supply that authorization.
- The rootless deception provider binds to `127.0.0.1` only. It sends a fixed
  SSH/Telnet banner or HTTP response, records bounded payload digests, and
  never executes commands.
- Deception evidence uses `UNKNOWN` ground truth unless an independent
  operator-controlled label is supplied. Interaction is not automatically an
  attack finding and is never fed into trusted-benign training.
- `RedirectProposal` rejects host-like interfaces, protected destinations,
  unbounded TTLs, namespace mismatches and missing authorization. The default
  gateway is `DRY_RUN` with `NO_NETWORK_EFFECT`.

## Residual threat model

The loopback provider is not a network namespace and is not a substitute for
an isolated honeypot qualification. A future M2 lab run must prove namespace
inode ownership, no route to protected resources, resource limits, host
state preservation, restart/cleanup, and redirect rollback before any real
listener or REDIRECT claim is made.
