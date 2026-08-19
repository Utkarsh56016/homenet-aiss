# Live Demo Engineering Dependency Graph

```mermaid
graph TD
    B4[Phase B4: Completion Lock] --> B5[Phase B5: Ingestion & Device Discovery]
    B5 --> B6[Phase B6: Flow Builder & Detection Adapter]
    B4 --> B7[Phase B7: Network Action Executor]
    B4 --> B8[Phase B8: Deception Honeypot]
    B6 --> B9[Phase B9: Live Service & Dashboard Integration]
    B7 --> B9
    B8 --> B9
    B9 --> B10[Phase B10: Controlled Testbed Rehearsal]
    B10 --> B11[Phase B11: Demo Evidence Lock]
    B11 --> B12[Phase B12: Paper & Final Submission]
```
