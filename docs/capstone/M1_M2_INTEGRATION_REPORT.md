# M1 + M2 integration report — Shot 1

## Result

**Combined engineering gate: `TESTED_ROOTLESS`; live qualification:
`NOT_AUTHORIZED` / `NOT_VALIDATED`.**

The rootless integration test exercises:

```text
PacketMetadata fixture
  → LIVE_OPERATIONAL_V1 feature window
  → genuine fixture-trained operational IF score
  → explicit policy proposal
  → SIMULATED_OFFLINE action receipt
  → loopback deception interaction
  → hashed interaction evidence
```

The action receipt remains `NO_NETWORK_EFFECT` and `NOT_AUTHORIZED`. The
deception interaction is correlated by independently visible session/evidence
identity; it is not treated as a confirmed attack. No detector-triggered
kernel action, namespace redirect, or protected-network access was run.

## Verification command

```bash
PYTHONPATH="$PWD/src" /tmp/homenet-aiss-sklearn190-20261204/bin/python -m pytest -q \
  tests/test_deception.py tests/test_operational_evaluation_workflow.py \
  tests/test_m1_m2_integration.py tests/test_operational_v1_api.py \
  tests/test_operational_actions.py --disable-warnings
```

The Shot 1 focused set passed rootlessly with **185 passed and 5 warnings**.
The compatible full suite then completed with **496 passed, 33 failed and 8
warnings in 191.05s**. The exact console log is preserved at
`evidence/final-observability/test-logs/HN-AISS-shot1-full-suite-sklearn190-20261204.txt`
with SHA-256
`39bf13bb704e7a1667464beb72e773539f5bc6a3f9aa933c9ab9ba8165ff5dc3`.
The 33 failures are unchanged frozen-artifact/workload blockers from the
baseline-compatible run; no tests were weakened and no frozen artifacts were
regenerated.

## Explicit non-claims

- No detector effectiveness or false-containment rate is claimed.
- No autonomous defence or production enforcement is claimed.
- No isolated honeypot, namespace containment, REDIRECT effect, or internet
  exposure test is claimed.
- RQ3 adaptation remains deferred and honeypot evidence is not training data.
