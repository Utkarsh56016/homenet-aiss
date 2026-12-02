# R3-2C disposable kernel qualification acceptance

**Accepted scope** — A timed nftables rule and exact owned-object cleanup in
one isolated disposable namespace pair. Production containment
authorization remains `NOT_AUTHORIZED`.

| Evidence | Verified value |
| --- | --- |
| Run | `HN-AISS-R3-2C-20261202-c914fcca5c` |
| Runner commit | `fcafbae93c71e868f65553329e7c9fc6c5f6f1f4` |
| Evidence directory | `~/HN-AISS-R3-2C-DISPOSABLE-_g8yhak9` |
| Result | `QUALIFICATION_PASS` |
| Completion UTC | `2026-12-02T13:46:19.825465+00:00` |
| Manifest SHA-256 | `ccb79ff5893a5cb2617561f3f97e1582cfc8f8bfde6ab6e86276a844cb095e99` |
| Result JSON SHA-256 | `ae3265cf5e3fe126703d3cdd66c6daf879971a1914dff6c13e52a44e6fe9e270` |
| Echo replies before / during / after expiry | 3 / 0 / 3 |
| TTL, verifier and cleanup | 20 seconds. Production parser accepted active and expired snapshots with matching handles. Owned deletion and disposable namespace cleanup verified. |
| Host comparison | nftables byte and semantic equality, link semantic equality, and route equality passed. |
| Production worker | Inactive before setup, before the rule install, and after cleanup. `NOT_USED`. |

`sha256sum -c --strict SHA256SUMS` succeeded in the preserved evidence
directory. The launch and PID 1 inodes matched, and the isolated receiver
and sender had distinct namespace identities. The runner used the S8-1B
transaction and verifier in the disposable topology. Production-worker
actuation, watchdog recovery, production emergency rollback and live ML
triggering each remain outside this qualification.

The separate R3-2B evidence at `~/HN-AISS-R3-2B-DISPOSABLE-8kzqgp6o`
retains its raw nftables byte-equality failure and NO-GO. R3-2C Attempt 001
at `~/HN-AISS-R3-2C-DISPOSABLE-firry16n` retains its PID 1 permissions
failure and `NO_GO_PRESERVE_EVIDENCE`. Each evidence directory is retained
outside Git.

The [P3/S9 console and operator runbook](../P3_S9_OPERATOR_RUNBOOK.md)
show this historical qualification separately from production availability,
B5 observations, frozen offline IF/AE and experimental shadow results.
