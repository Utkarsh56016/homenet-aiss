# Full live-system integration gate report

Date: 2026-12-04
Baseline: `e0a0f3af7783a1c9444a56fdbb4e833a211ee218`
Branch: `recovery/live-integration-gated`

## Reconciliation

| Module | Current implementation | Required live interface | Defect/blocker | Gate | Decision |
| --- | --- | --- | --- | --- | --- |
| B5 ingestion | `ingestion/sniffer.py`, packet metadata, bounded lifecycle | Capture event source for feature windows | Produces observations only; no governed 115-vector adapter | B5 accepted separately | Reuse only after B6-B2 approval |
| B6-B1 statistics | `ingestion/stream_stats.py` | Primitive stream-stat operations | 674 primitive comparisons accepted; full vector semantics still unresolved | B6-B1 accepted | Safe to test as oracle only |
| B6-B2 adapter | No `packet_feature_adapter.py` | Packet-to-canonical-115 mapping | Authoritative test requires the adapter to be absent; N-BaIoT extractor provenance, H family, std/variance and radius semantics unresolved | `NOT_AUTHORIZED` | **BLOCKED** |
| Frozen IF/AE | `demo/engine.py`, `ArtifactResolver` | Validated live feature vector input | Works only with governed offline vectors; no live source binding | B6-B2 prerequisite | Keep offline-only |
| Decision service | `service/decision_service.py` | Live detector event to policy | Accepts explicit 115-feature requests and demo fixtures only | No live source authorization | Keep offline-only |
| Executor | Absent from recovery branch; implementations exist only in separate S8 worktrees | Namespace-local kernel action | No integrated, authorized worker on this branch | S8 `NOT_AUTHORIZED` | Do not merge/activate |
| Dashboard | FastAPI/static console | Live event stream and enforcement receipt | Current labels correctly describe offline simulation; no live event transport | Depends on B6/S8 | No live labels added |
| Lab topology | No owned namespaces on this branch | Reproducible source→gateway→target path | Creating namespaces/traffic is unnecessary while B6-B2 is blocked | Separate R3/S8 procedure | Not executed |

## Verified facts

* `.planning/STATE.md` records B6-B1 parity accepted and B6-B2 **NOT_AUTHORIZED**.
* `research/compatibility/b6b1-reference-parity-contract.md` explicitly says no
  full 115-vector adapter and no live detector inference.
* `tests/test_stream_stats_reference_parity.py::test_b6b2_and_live_inference_not_implemented`
  explicitly fails if `packet_feature_adapter.py` is introduced in this state.
* `research/gates/` contains no B6-B2 authorization record.
* The recovery branch contains no live executor or lab topology integration.
* The supported offline runtime remains intact and its API advertises
  `live_capture_available=false` and `network_enforcement_available=false`.

## Permitted verification

From a clean worktree, the following rootless suite passed:

```sh
PYTHONPATH=src .venv/bin/pytest -q \
  tests/test_stream_stats_reference_parity.py \
  tests/test_runtime_launcher.py tests/test_demo_runtime.py \
  tests/test_capstone_running_service.py tests/test_service_and_api.py \
  tests/test_web_console.py tests/test_panel_cli.py tests/test_pcap_replay.py
```

Result: **86 passed**. This verifies the B6-B1 primitive oracle, offline frozen
IF/AE path, persistence, dashboard/API behavior, replay metadata, and the
fail-closed absence of a B6-B2 adapter. No root, sudo, namespace, firewall,
traffic-generation, live capture, or model-inference operation was run.

## Gate matrix

| Gate | Result | Reason |
| --- | --- | --- |
| Offline engineering regression | **PASS** | 86 rootless tests passed |
| B5 passive observation | **PRESERVED** | Existing accepted implementation untouched |
| B6-B1 primitive parity | **PASS** | Existing 674-comparison oracle suite passed |
| B6-B2 canonical live adapter | **BLOCKED** | Formal human authorization absent; semantics unresolved |
| Frozen-model live inference | **BLOCKED** | Depends on B6-B2 adapter |
| Decision-to-executor integration | **BLOCKED** | No authorized live detector command source |
| S8 namespace-local enforcement | **NOT AUTHORIZED** | Existing S8 worker must remain inactive |
| Live dashboard qualification | **BLOCKED** | Depends on blocked live events |
| Full milestone | **NO-GO / BLOCKED** | Mandatory live gates are not satisfied |

## Safety result

No privileged operation was needed. No host networking, namespaces, firewall,
routes, Docker/VPN state, or external endpoints were changed. No prior evidence,
frozen model, manuscript file, or research result was modified.
