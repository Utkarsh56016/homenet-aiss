# M5 raw evidence index

| Experiment | Location | Manifest SHA-256 | Contents |
|---|---|---|---|
| `HN-AISS-M5-20261204-001` | `/home/mishaz/HN-AISS-M5-20261204-001` | `53947268f369340112fa8cb6438001393774d2e0d696bd5f6a0b6da95c6287de` | Environment, raw JSONL/CSV samples, derived-run command, stdout, scope and SHA-256 manifest |

The directory is intentionally outside Git because it contains host/runtime
metadata. Reproduce the manifest with:

```bash
(cd /home/mishaz/HN-AISS-M5-20261204-001 && sha256sum -c SHA256SUMS)
```

Derived CSV tables and SVG figures are tracked under `docs/capstone/m5/derived/`
and are generated only from the sealed raw samples.
