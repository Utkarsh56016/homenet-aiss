# M5 raw evidence index

| Experiment | Location | Manifest SHA-256 | Contents |
|---|---|---|---|
| `HN-AISS-M5-20261204-001` | `/home/mishaz/HN-AISS-M5-20261204-001` | `53947268f369340112fa8cb6438001393774d2e0d696bd5f6a0b6da95c6287de` | Environment, raw JSONL/CSV samples, derived-run command, stdout, scope and SHA-256 manifest |
| `HN-AISS-M5-L1-20261204-a473beb` (low) | `/home/mishaz/HN-AISS-M5-L1-20261204-a473beb-cleanlow-230107` | `a10b15e1ad0a6ed1ffa55408c7c955cdbd5b806ae1c6e4999439a5fbff7592fc` | Five bounded passive-capture sessions, watchdog receipt, per-session B5 events, SQLite/runtime records and host snapshots |
| `HN-AISS-M5-L1-20261204-a473beb` (medium) | `/home/mishaz/HN-AISS-M5-L1-20261204-a473beb-cleanmedium-230603` | `9ad62347fb9bd126b7c97bd7cc6e8f2cd0da39c78843590e79b6776c5f01ddc4` | Five bounded passive-capture sessions, watchdog receipt, per-session B5 events, SQLite/runtime records and host snapshots |
| `HN-AISS-M5-L1-20261204-a473beb` (high) | `/home/mishaz/HN-AISS-M5-L1-20261204-a473beb-cleanhigh-230633` | `8af47e4070af2883979bc0445db3666bd58baefa4932dbc131d1cbe10c8ca4c1` | Five bounded passive-capture sessions, watchdog receipt, per-session B5 events, SQLite/runtime records and host snapshots |
| `HN-AISS-M5-L1-20261204-a473beb` (aggregate) | `/home/mishaz/HN-AISS-M5-L1-20261204-a473beb-final-aggregate-230730` | `590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf` | Aggregate summary plus per-level host-restoration records and manifest |

The directory is intentionally outside Git because it contains host/runtime
metadata. Reproduce the manifest with:

```bash
(cd /home/mishaz/HN-AISS-M5-20261204-001 && sha256sum -c SHA256SUMS)
```

Derived CSV tables and SVG figures are tracked under `docs/capstone/m5/derived/`
and are generated only from the sealed raw samples.
