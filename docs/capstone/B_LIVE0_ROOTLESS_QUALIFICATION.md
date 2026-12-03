# B-LIVE0 rootless qualification harness

[Issue #11](https://github.com/Utkarsh56016/homenet-aiss/issues/11) ·
Baseline `12ee47be618956eb1a40d12763a45f7ad82bb201` ·
[PR #10 static review](https://github.com/Utkarsh56016/homenet-aiss/pull/10#issuecomment-7376402602)

## Discuss and plan

The reviewed B1 receipt validates external assertions. The B5 parser sets
its own processing timestamp and derives length with `len(packet)`.
Neither provides independent event time, original frame length, socket
coverage, or measured kernel loss. Milestone A and S9 remain bounded
passive-observer evidence. B-LIVE0 is a separate future capture-source
contract and offline engineering harness. C0 has a separate branch
based on the same reviewed revision.

```mermaid
flowchart LR
  A[Versioned candidate frames and socket receipt] --> O[Offline parity and coverage oracle]
  R[Separate reference PCAP and socket receipt] --> O
  B[Approved endpoint binding digest] --> O
  O --> P[Fixture report with explicit exclusions]
```

## Execute

- `blive0_contract.py` uses immutable typed versioned evidence records.
  It distinguishes integer kernel event UTC, userspace monotonic enqueue,
  and wall/monotonic/boottime boundary samples. The scope binds boot and
  observer network namespace, interface index/name, timestamp precision,
  capture backend, filter and device binding SHA-256. Only full Ethernet
  IPv4 ICMP between two approved endpoints can satisfy parity.
- `blive0_oracle.py` independently decodes classic PCAP via Scapy raw
  records and validates full frame bytes, original/captured lengths,
  direction, event timestamp bound and exact five-second half-open bin.
  The source and reference must have separate attested socket boundaries.
  Incomplete bins fall outside eligible fixture coverage. Sequence gaps,
  unknown or reported loss, missing telemetry, unsuitable timestamps,
  scope changes and integrity faults are reported or refused.
- `blive0_cli.py` reads bounded local regular fixture files and writes a
  report on stdout, with raw input and actual harness source hashes.
  `FIXTURE_PASS` means fixture consistency. The distinction between
  fixture-reported and unknown packet loss is explicit. A report never
  yields live qualification. Candidate code SHA is declared in the
  receipt. Hashes of bytes do not authenticate the collector, timestamps,
  lifecycle assertions or independence of the reference socket.

Use new local fixture files. The JSON files use complete serialized
dataclasses. Frames are newline-terminated JSONL. Bindings use a B1
binding array. The test suite constructs independent hand-packed PCAPs.

```sh
PYTHONPATH=src python -m homenet_aiss.lab_live.blive0_cli \
  --pcap /path/test-reference.pcap --frames /path/test-frames.jsonl \
  --receipt /path/test-candidate-receipt.json \
  --reference-receipt /path/test-reference-receipt.json \
  --bindings /path/test-bindings.json
```

Supply `--previous-receipt` to verify candidate rotation continuity.
The oracle is capped at 2 MiB, 4,096 records and 128 fixture bins.
Unavailable or invalid input yields a nonzero status. No historical
spool, running socket, model, FastAPI route or policy output is opened.

## Verify and ship

Engineering tests exercise bounds, event-time precision, whole-bin
membership, identity, paired coverage, abstention and errors under
contradictory evidence. The [separate R2 operator procedure](B_LIVE0_R2_OPERATOR_REVIEW.md)
describes expected instrumentation and before/after inspections and
was reviewed independently for scope and stop conditions. It remains
unexecuted. The future collector implementing the instrumented source,
exact command inventory, human approval and independent measurements
are prerequisites for the real lab run.

| Gate | Disposition |
| --- | --- |
| `B-LIVE0_ROOTLESS_ENGINEERING` | Rootless fixture scope only. |
| `LIVE_SOURCE_QUALIFICATION` | Pending instrumented backend, human R2 authorization and independently verified lab evidence. |
| `B2_SCIENTIFIC_EVALUATION` | Pending prospective, independently reviewed data and authorization. |
| Operational B3 / canonical IF/AE | NO-GO. |
| `D_R3_ACTUATION` | NOT_AUTHORIZED. |

Risks and limits include shared clock bias, intermittent clock steps
between samples, timestamp resolution below observed jitter, NIC
offloads/framing, counter semantics that vary by capture backend,
socket rotation gaps and uncertainty about the pair of observations
during capture loss. They require empirical review on an approved
source. V1 and V2 negative results, frozen findings, and S9/A evidence
remain outside this change.

### B-LIVE0 rootless regression record

Code under test is `38aec6eaf18cefa89ed524ae31d1f73ce3417a4c`.
Python 3.14.10 and pytest 9.1.1 reported **416 passed**
in 44.57 s with 21,252 warnings and exit status 0. The local
`~/HN-AISS-ISSUE11-BLIVE0-wxV5y0pN` directory contains `pytest.log`,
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
  tests/test_blive0_*.py \
  tests/test_b1_*.py \
  tests/test_b2_candidate.py \
  tests/test_b3_shadow.py \
  tests/test_monitoring.py \
  tests/test_live_ingestion.py \
  tests/test_live_observer_api.py \
  tests/test_pcap_replay.py \
  tests/test_web_console.py \
  tests/test_service_and_api.py \
  tests/test_capstone_running_service.py \
  tests/test_lab_live_shadow.py \
  tests/test_lab_v2.py \
  tests/test_network_actions.py \
  tests/test_nft_lab.py \
  tests/test_panel_cli.py \
  tests/test_b6a_feature_contract.py \
  tests/test_stream_stats_reference_parity.py \
  tests/test_rq2_policy_primitives.py \
  tests/test_action_simulator.py \
  tests/test_demo_runtime.py \
  tests/test_final_test_protection.py
```
