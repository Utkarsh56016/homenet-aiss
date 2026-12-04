#!/usr/bin/env bash
set -euo pipefail

# Review-only emergency cleanup for the approved disposable namespace.
# It is deliberately dry-run unless BOTH an exact flag and an operator gate
# are supplied. This script was not executed as part of engineering work.

namespace="hn-aiss-receiver"
if [[ "${1:-}" != "--execute" ]]; then
  echo "DRY_RUN: would inspect and, only after authorization, clean ${namespace}" >&2
  echo "DRY_RUN: no namespace, route, firewall, or host state changed" >&2
  exit 0
fi

if [[ "${HOMENET_AISS_R3_AUTHORIZED:-}" != "YES" ]]; then
  echo "REFUSED: set HOMENET_AISS_R3_AUTHORIZED=YES only after independent review" >&2
  exit 2
fi

if [[ "${HOMENET_AISS_NAMESPACE:-}" != "${namespace}" ]]; then
  echo "REFUSED: namespace identity is not pinned to ${namespace}" >&2
  exit 2
fi

echo "AUTHORIZED CLEANUP REQUEST: ${namespace}" >&2
echo "Operator must verify the pre/post snapshots and owned-object receipt before continuing." >&2
echo "No automatic host firewall deletion is provided by this script." >&2
exit 3
