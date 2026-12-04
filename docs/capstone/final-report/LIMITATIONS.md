# Limitations

- The operational 18-feature model is an engineering baseline and explicitly
  not an N-BaIoT reproduction.
- Benign/suspicious/held-out operational sessions are not independently sealed;
  detector effectiveness is `NOT_VALIDATED`.
- Genuine detector-triggered containment has not been accepted.
- The canonical B6-B2 115-feature compatibility gate remains NO-GO.
- BLOCK watchdog recovery mechanics passed, but its short containment probe was
  1/3 rather than a clean 0/3.
- Kernel packet/drop counters are `UNKNOWN` when the backend does not expose
  them; API responses never coerce unsupported values to zero.
- Deployment is Linux x86_64 laptop-only. Jetson and physical IoT/hotspot
  validation are deferred.
- Namespace enforcement is restricted to the reviewed disposable topology.
- Historical research tests require sealed model/workload artifacts that are
  not present in this checkout. An isolated CPU-only Torch environment ran the
  full suite (475 passed, 41 failed); the failures are classified in
  `FULL_SUITE_RESULTS.md`, including the panel's scikit-learn 1.9.0 pin versus
  the installed 1.9.1.
- No permanent service, host firewall change, Wi-Fi/VPN/DNS change or default
  route mutation is part of the P0 service.

