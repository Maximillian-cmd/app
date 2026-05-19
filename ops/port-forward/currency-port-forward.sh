#!/usr/bin/env bash
set -Eeuo pipefail

KUBECONFIG_PATH="${KUBECONFIG:-/etc/kubernetes/admin.conf}"
NAMESPACE="${NAMESPACE:-currency}"
RELEASE_INSTANCE="${RELEASE_INSTANCE:-currency-app}"
APP_NAME="${APP_NAME:-my-currency-app-helm}"
SERVICE_NAME="${SERVICE_NAME:-}"
LOCAL_ADDRESS="${LOCAL_ADDRESS:-0.0.0.0}"
LOCAL_PORT="${LOCAL_PORT:-8000}"
REMOTE_PORT="${REMOTE_PORT:-80}"

if [[ -z "$SERVICE_NAME" ]]; then
  SERVICE_NAME="$(
    /usr/bin/kubectl --kubeconfig "$KUBECONFIG_PATH" \
      -n "$NAMESPACE" get svc \
      -l "app.kubernetes.io/instance=${RELEASE_INSTANCE},app.kubernetes.io/name=${APP_NAME}" \
      -o jsonpath='{.items[0].metadata.name}'
  2>/dev/null || true)"
fi

if [[ -z "$SERVICE_NAME" ]]; then
  echo "ERROR: service not found in namespace '${NAMESPACE}'. Set SERVICE_NAME explicitly." >&2
  exit 1
fi

exec /usr/bin/kubectl --kubeconfig "$KUBECONFIG_PATH" \
  -n "$NAMESPACE" \
  port-forward \
  --address "$LOCAL_ADDRESS" \
  "svc/${SERVICE_NAME}" \
  "${LOCAL_PORT}:${REMOTE_PORT}"
