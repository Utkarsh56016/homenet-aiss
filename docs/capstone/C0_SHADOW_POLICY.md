# C0 test-only shadow policy engineering

[Issue #11](https://github.com/Utkarsh56016/homenet-aiss/issues/11) ·
Baseline `12ee47be618956eb1a40d12763a45f7ad82bb201`

## Discuss and plan

A B3 score may describe a TEST_ONLY candidate and replay window. It
provides neither independently validated live context nor authority to
change a network. C0 is isolated from B-LIVE0, existing decision endpoints,
and production enforcement.

```mermaid
flowchart LR
  B[Explicit TEST_ONLY B3 receipt] --> V[Strict receipt and provenance validation]
  A[Approved fixture context] --> V
  V --> L[Private bounded proposal ledger]
  L --> R[Review or suppression record]
```

## Execute

`src/homenet_aiss/lab_live/c0_policy.py` provides `ApprovedContext`,
`CandidateReceipt.from_b3`, and `ProposalLedger.submit`. Callers must
explicitly supply `purpose="TEST_ONLY"` and a synthetic B3 replay receipt.
Accepted context matches device ID, binding, model, and calibration
threshold hashes. The replay must remain fresh, carry a consistent
lineage, and agree with the recorded strict score comparator. Unknown,
stale, unbound and abstained inputs are suppressed or rejected.

An eligible anomalous fixture can produce `REVIEW_CONTEXT` only.
The 30 s TTL is additionally bounded by source freshness and the per-device
10 s cooldown persists in the same ledger across reopen. Window identity,
input digest, context, and stored output digest support idempotent
replay and explicit conflicts. The ledger uses dedicated private
rollback-journal SQLite, a 1,024-receipt bound and a page ceiling.
Retention exhaustion is explicit. The ledger's clock high-water
prevents a later replay with a rolled-back timestamp from reviving
a previously expired proposal.

Existing P0 and P1 labels are offline comparison fields. They do not
describe proposed executable actions. The source supplies no detector
consensus and no calibrated confidence. C0 leaves both unset and does not
evaluate P2 with an invented consensus value. In the governed terminology
`BLOCK_CONTAIN` is a policy category, not VLAN quarantine.

## Verify and ship

The rootless suite exercises approved context, time bounds and rewind,
duplicate receipts, conflicting identities, source omissions, malformed
or internally inconsistent score receipts, model/threshold/binding
changes, failure recovery, ledger bounds and no automatic action route.
One independently reviewed defect allowed an expired receipt to be
resurrected by a backwards time input. The durable clock high-water
and replay checks close that path. Integration review also reproduced
three failures when modified thresholds or calibration lineage retained
the original calibration digest. C0 now reconstructs the calibration
manifest from the receipt and refuses mismatches before creating a ledger.

The caller controls the fixture corpus and the approved fixture context.
Their digests bind replay identity and bytes but cannot authenticate a
newly fabricated receipt or establish trustworthy real-world context.
Cooldown and replay guarantees are scoped to an intact, dedicated ledger.
The per-device duration and TTL are software-test settings, with no
claim of an approved operational policy. No FastAPI control route, S8
worker dependency or traffic side effect is introduced.

| Gate | Disposition |
| --- | --- |
| `C0_SHADOW_POLICY_ENGINEERING` | Rootless TEST_ONLY review/suppression path. |
| Operational contextual policy | Pending separate qualified inputs, scientific validation and scope review. |
| `D_R3_ACTUATION` | NOT_AUTHORIZED. |

### C0 rootless regression record

Code under test is `ae80fe7176ebc9fc7f6d5a41f9b3bc86831ac4c4`.
Python 3.14.10 and pytest 9.1.1 reported **166 passed**
in 8.91 s with 6,057 warnings and exit status 0. The local
`~/HN-AISS-ISSUE11-C0-EF25fhXl` directory contains `pytest.log`,
`code-commit.txt` and their `SHA256SUMS`.

Run from this branch's worktree. The shared resource root supplies
existing read-only test fixtures and model resources. The runtime is new
and private to the test run.

```sh
BASE=/home/mishaz/Documents/homenet-aiss
RUN=$(mktemp -d)
unset HOMENET_AISS_DEMO_LIVE_LOG HOMENET_AISS_DEMO_SHADOW_LOG
PYTHONPATH="$PWD/src" HOMENET_AISS_RESOURCE_ROOT="$BASE" \
  HOMENET_AISS_RUNTIME_DIR="$RUN/runtime" \
  "$BASE/.venv/bin/python" -m pytest -q --disable-warnings \
  tests/test_c0_policy.py \
  tests/test_b3_shadow.py \
  tests/test_b2_candidate.py \
  tests/test_rq2_policy_primitives.py \
  tests/test_action_simulator.py \
  tests/test_network_actions.py \
  tests/test_nft_lab.py \
  tests/test_web_console.py \
  tests/test_service_and_api.py
```
