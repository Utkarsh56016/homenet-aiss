# Phase B6-B1 AfterImage Core Reference Parity Contract

## 1. Overview
This document establishes the governed reference parity contract for the clean-room Python implementation of the AfterImage incremental damped statistics engine ([`stream_stats.py`](file:///home/mishaz/Documents/homenet-aiss/src/homenet_aiss/ingestion/stream_stats.py)).

- **Phase**: B6-B1 (Clean-Room AfterImage Core + Independent Reference Oracle)
- **Status**: **`B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED`**
- **B6-B2 Authorization**: **`NOT_AUTHORIZED`**
- **Live Detector Inference**: **`NOT_AUTHORIZED`**

---

## 2. Governed Reference Baseline
- **Upstream Repository**: `ymirsky/Kitsune-py`
- **AfterImage.py Commit**: [`28a654b5813936380d264c0934136efda672174a`](https://github.com/ymirsky/Kitsune-py/blob/28a654b5813936380d264c0934136efda672174a/AfterImage.py)
- **netStat.py Commit**: [`f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0`](https://github.com/ymirsky/Kitsune-py/blob/f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0/netStat.py)
- **Oracle Harness**: [`scripts/compatibility/run_afterimage_reference.py`](file:///home/mishaz/Documents/homenet-aiss/scripts/compatibility/run_afterimage_reference.py) executing pinned reference copy [`tests/reference/AfterImage.py`](file:///home/mishaz/Documents/homenet-aiss/tests/reference/AfterImage.py).

---

## 3. Predeclared Numerical Tolerance Contract
- **Relative Tolerance (`rtol`)**: `1e-12`
- **Absolute Tolerance (`atol`)**: `1e-12`
- **Rule**: Tolerance was predeclared before running candidate parity evaluation and was not modified post-hoc.

---

## 4. Evaluated Primitives & Equations

### 4.1 1D Damped Statistics (`DampedStat1D`)
- **Initialization**: $CF_1 = 0.0, CF_2 = 0.0, w = 10^{-20}, t_{\text{last}} = t_{\text{init}}$
- **Decay**: If $\Delta t = t - t_{\text{last}} > 0$:
  $$\text{factor} = 2^{-\lambda \Delta t}$$
  $$CF_1 \gets CF_1 \cdot \text{factor}, \quad CF_2 \gets CF_2 \cdot \text{factor}, \quad w \gets w \cdot \text{factor}, \quad t_{\text{last}} \gets t$$
- **Insertion**: $CF_1 \gets CF_1 + v, \quad CF_2 \gets CF_2 + v^2, \quad w \gets w + 1$
- **Jitter Mode (`is_type_diff=True`)**: $v = \Delta t$ if $\Delta t > 0$ else $0.0$.
- **Outputs**:
  - $\text{weight} = w$
  - $\text{mean} = \frac{CF_1}{w}$
  - $\text{variance} = \left| \frac{CF_2}{w} - \text{mean}^2 \right|$
  - $\text{std} = \sqrt{\text{variance}}$

### 4.2 2D Damped Covariance & Derived Statistics (`DampedCovariance`)
- **Initialization**: $CF_3 = 0.0, w_3 = 10^{-20}, t_{\text{last},CF3} = t_{\text{init}}$
- **Residual Covariance Update**:
  $$\text{factor} = 2^{-\lambda \Delta t} \quad (\text{if } \Delta t > 0)$$
  $$CF_3 \gets CF_3 \cdot \text{factor}, \quad w_3 \gets w_3 \cdot \text{factor}$$
  $$\text{res}_A = v_A - \mu_{A,\text{new}}, \quad \text{res}_B = v_B - \mu_{B,\text{old}}$$
  $$CF_3 \gets CF_3 + \text{res}_A \cdot \text{res}_B, \quad w_3 \gets w_3 + 1$$
- **Derived Outputs**:
  - $\text{covariance} = \frac{CF_3}{w_3}$
  - $\text{PCC} = \frac{\text{covariance}}{\text{std}_A \cdot \text{std}_B}$ if $\text{std}_A \cdot \text{std}_B > 0$ else $0.0$
  - $\text{radius} = \sqrt{\text{var}_A^2 + \text{var}_B^2}$
  - $\text{magnitude} = \sqrt{\text{mean}_A^2 + \text{mean}_B^2}$

---

## 5. Unresolved Items Preserved
- `N_BAIOT_EXACT_EXTRACTOR_VERSION = UNRESOLVED`
- `HH_HPHP_STD_VS_VAR_SEMANTIC = UNRESOLVED`

---

## 6. Scope Boundaries & Non-Claims
- **No full 115-vector claim**: Full packet-to-115-vector routing (`packet_feature_adapter.py`) is NOT implemented in B6-B1.
- **No live detector inference**: Detector model inference remains disconnected.
- **B6-B2 remains human-gated**.
