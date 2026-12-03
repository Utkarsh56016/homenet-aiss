# B-LIVE1 engineering status

Issue #14 remains incomplete. The independently hashed candidate event
artifact and reference PCAP can be compared through versioned offline
envelopes. The compatibility adapter creates temporary B-LIVE0 receipt
objects only after verifying each artifact digest. Digest matching does
not authenticate a collector, receipt, socket or clock.

The experimental injected collector in the worktree is not part of this
commit. It has no production backend, guarded executable, namespace
verification, persistent output or independently enforced deadline.
Its endpoint and filter scope, periodic clock uncertainty, pre-enqueue
ordinals, loss accounting and failure recovery need implementation and
independent review. A backend read can block indefinitely. R2 is NO-GO.

Read-only local inventory recorded tcpdump 4.99.7 at /usr/bin/tcpdump,
SHA-256 fa55684867833af00470e439920c0bf6b5981a8019a7daa0e24cbeaa7af503df,
and dumpcap 4.7.4 at /usr/bin/dumpcap,
SHA-256 a7252fee4ea20c5f369e7b7a00ac0248ee5746c087b37890f0a867af7d242614.
Both use libpcap 1.11.0, a shared failure source. Interface timestamp
support and socket loss counters remain unverified. The candidate command,
reference command, process supervision and operator authorization remain
unresolved. No capture procedure is approved.

Rootless regression command:

```sh
PYTHONPATH=src /home/mishaz/Documents/homenet-aiss/.venv/bin/python -m pytest -q --disable-warnings tests/test_blive1_provenance.py tests/test_blive0_*.py tests/test_b1_*.py tests/test_b2_candidate.py tests/test_b3_shadow.py tests/test_live_ingestion.py tests/test_pcap_replay.py tests/test_monitoring.py
```

Result: 244 passed, 1 warning. LIVE_SOURCE_QUALIFICATION remains pending.

## Continued review

The V2 candidate and reference envelopes bind canonical receipt metadata
to each source artifact. V3 additionally binds candidate instrumentation
and checks its embedded receipt against the independently sealed receipt.
V1 remains available for fixture compatibility and is labelled
UNBOUND_LEGACY_V1. These are integrity checks and do not authenticate a
capture source.

A separate untracked prototype now contains a libpcap wrapper, guarded
runner and rootless adversarial tests. Independent review reproduced and
fixed a userspace-buffered packet read defect. Remaining blockers are the
stop-time buffered-packet accounting and lack of a separately reviewed
real-source comparison stage. The B-LIVE0 fixture oracle refuses actual
OFFLINE_REVIEW receipts, and the prototype records unknown queue loss.
The operator-provided commit identity, PID 1 host identity under nested
PID namespaces, timestamp support and loss-counter semantics require
independent verification. The prototype is not part of this commit and
is not accepted for R2.

The working-tree regression below included the untracked prototype. It
reported 310 passed and one warning. The broader prior working-tree run
reported 384 passed and 4,843 warnings.

```sh
PYTHONPATH=src /home/mishaz/Documents/homenet-aiss/.venv/bin/python -m pytest -q --disable-warnings tests/test_blive1_provenance.py tests/test_blive1_independent.py tests/test_blive1_binding_input.py tests/test_blive1_collector.py tests/test_blive1_adversarial.py tests/test_blive0_*.py tests/test_b1_*.py tests/test_b2_candidate.py tests/test_b3_shadow.py tests/test_monitoring.py tests/test_live_ingestion.py tests/test_pcap_replay.py
```

B-LIVE1_ROOTLESS_ENGINEERING is BLOCKED and R2_PROCEDURE_REVIEW is
BLOCKED. LIVE_SOURCE_QUALIFICATION and B2_SCIENTIFIC_EVALUATION remain
PENDING. OPERATIONAL_B3 remains NO-GO and D_R3_ACTUATION remains
NOT_AUTHORIZED. See [R2 review draft](B_LIVE1_R2_REVIEW_DRAFT.md).
