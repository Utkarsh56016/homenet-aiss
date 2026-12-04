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
- Historical Torch/model-dependent tests need the separate trusted research
  environment.
- No permanent service, host firewall change, Wi-Fi/VPN/DNS change or default
  route mutation is part of the P0 service.

