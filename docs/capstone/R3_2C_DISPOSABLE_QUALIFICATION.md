# R3-2C disposable kernel qualification

**Status** — Attempt 001 is preserved as NO-GO. A separate operator decision
is required before executing the repaired revision.

## Discuss

R3-2B remains **NO-GO**. Its evidence is preserved at
`~/HN-AISS-R3-2B-DISPOSABLE-8kzqgp6o`. The archived runner SHA-256 is
`2a9d93140ab7d23fe81c577b69bb591ff389a29d36f5a9c47a8dc6d5f9f850f0`.
It observed 3/0/3 echo replies and passed the production parser, owned-table
deletion, namespace cleanup, host link and host route checks. Host nftables
byte equality failed. Both raw JSON files contain 176 entries. The only
changed values are in the anonymous counter on the Docker NAT PREROUTING
rule with handle 3. Packets changed from 800 to 804 and bytes from 189187 to
190947. A read-only comparison of those files exercised the new comparator.

R3-2C Attempt 001 stopped before namespace creation when the unprivileged
runner could not stat `/proc/1/ns/net`. Its `NO_GO_PRESERVE_EVIDENCE` record
and manifest remain at `~/HN-AISS-R3-2C-DISPOSABLE-firry16n`. The repair
keeps the qualification criteria and records both launch and PID 1 inodes
in the new run's evidence.

## Plan

Version `R3-2C-HOST-NFT-COUNTER-ONLY-V1` retains host snapshots and reports
byte equality for audit. Host nftables acceptance requires structural
equality after normalizing only nonnegative integer `packets` and `bytes`
values on direct anonymous rule counters and top-level named counters. Both
fields must exist in each counter. Named references, object identities,
metadata, handles, other attributes, and array order are compared.
Unsupported nested accounting forms are compared as captured. Changes in
values such as a limit's `bytes`, or additions of counter objects, fail the
comparison. Invalid snapshots fail closed. Whitespace and JSON object key
order have no structural effect. The report records the first differing
path and both values of each changed counter field. The documented counter
forms are in the [libnftables JSON schema](https://sources.debian.org/src/nftables/1.1.3-1/doc/libnftables-json.5/).

The runner retains the archived R3-2B experiment design and uses the
S8-1B transaction and verifier from the reviewed source tree. It creates
two fresh named namespaces joined by one veth pair with no external uplink
or default route. A 20-second timed set limits the ICMP echo-request rule
to `10.250.42.10 → 10.250.42.20` on receiver `ha-r0`. The existing lab
namespaces stay outside the command scope. Host nftables, links and routes
are queried for snapshots. The production worker must be inactive before
setup, before installation, and after cleanup.

## Execute

Use the dedicated worktree and a local host console. Review the exact
commit independently and confirm that PID 1 represents the intended host.
Keep the production worker inactive throughout the run. Do not run during
concurrent lab or firewall administration. Namespace names are checked
against recorded inodes, and the name-based disposable operations assume
there is no concurrent privileged namespace replacement.

Run the following preflight as the ordinary operator. It checks the
reviewed clean checkout, tool versions and worker status, and prints the
launch namespace inode and candidate transaction. This mode uses no sudo.

```sh
cd /home/mishaz/Documents/homenet-aiss-r3-2c
R3_2C_SHA='<full independently reviewed R3-2C commit SHA>'
R3_2C_PY=/home/mishaz/Documents/homenet-aiss/.venv/bin/python
PYTHONPATH="$PWD/src" "$R3_2C_PY" scripts/qualification/r3_2c.py \
  --expected-commit "$R3_2C_SHA" --preflight
```

Only after separate authorization for this exact disposable run and after
`PREFLIGHT_COMPLETE_NO_MUTATION`, use the following command from the same
shell. The runner requests sudo itself for its fixed command inventory.
Do not invoke the Python runner as root. After `sudo -v` succeeds, the
runner reads `/proc/self/ns/net` as the ordinary user and obtains the PID 1
inode via `sudo -n /usr/bin/stat -Lc %i /proc/1/ns/net`. A failed lookup,
malformed inode, or mismatch stops the run before host snapshots or
namespace creation. The same verified PID 1 inode is used for the later
disposable namespace alias check.

```sh
PYTHONPATH="$PWD/src" "$R3_2C_PY" scripts/qualification/r3_2c.py \
  --expected-commit "$R3_2C_SHA" --execute-disposable
```

Record the printed `EVIDENCE_DIR`. Each execution uses a new
`~/HN-AISS-R3-2C-DISPOSABLE-*` directory. If the runner fails, preserve the
directory and review `result.json` and `commands.log` before any retry.
If normal cleanup is interrupted and the generated `emergency.sh` exists,
review its exact names and inode guards before executing it as the operator
via `bash "$R3_2C_EVIDENCE/emergency.sh"`. It deletes only the identified
disposable namespaces. If a name or inode is uncertain, or the script was
never written, stop for manual ownership review. A hard interruption can
leave incomplete or unsealed evidence and can require manual teardown.

## Verify

```sh
R3_2C_EVIDENCE='<exact printed EVIDENCE_DIR>'
cd "$R3_2C_EVIDENCE"
sha256sum -c --strict SHA256SUMS
cat result.json
```

Require exit zero and `QUALIFICATION_PASS`, a verified manifest, an
isolated empty baseline, successful nft syntax check and install, 3/0/3
replies, successful production parser checks with matching active and
expired handles, verified owned-table removal, and both disposable
namespaces absent. Host semantic nftables, host link and host route
comparisons must pass, with no cleanup or postcheck errors. Review the raw
host snapshots and any counter deltas. The unchanged host link comparator
allows only the previously declared docker0 and virbr0 countdown timers.

A finalized directory is made read-only and contains SHA-256 hashes of
the runner, raw outputs, command log and result. File permissions do not
provide storage-level immutability. Record the manifest digest externally
if an independent evidence anchor is required. Before/after snapshots
cannot detect transient changes reverted between observations.

R3-2C evidence applies only to this disposable experiment. Production
worker use and production containment authorization remain separate gates.
