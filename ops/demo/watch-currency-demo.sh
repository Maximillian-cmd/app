#!/usr/bin/env bash
set -Eeuo pipefail

KUBECONFIG_PATH="${KUBECONFIG:-/etc/kubernetes/admin.conf}"
NAMESPACE="${NAMESPACE:-currency}"
LABEL_SELECTOR="${LABEL_SELECTOR:-app.kubernetes.io/instance=currency-app}"
APP_URL="${APP_URL:-http://127.0.0.1:8000}"
CONVERT_QUERY="${CONVERT_QUERY:-amount=100&from=USD&to=RUB}"
SLEEP_SECONDS="${SLEEP_SECONDS:-2}"

while true; do
  printf '\n===== %s =====\n' "$(date -Is)"
  /usr/bin/kubectl --kubeconfig "$KUBECONFIG_PATH" get nodes -o wide || true
  printf '\n--- currency pods ---\n'
  /usr/bin/kubectl --kubeconfig "$KUBECONFIG_PATH" \
    -n "$NAMESPACE" get pods -l "$LABEL_SELECTOR" -o wide || true
  printf '\n--- HTTP /info ---\n'
  curl --connect-timeout 2 --max-time 5 -fsS "${APP_URL}/info" || true
  printf '\n--- HTTP /info/convert ---\n'
  curl --connect-timeout 2 --max-time 8 -fsS "${APP_URL}/info/convert?${CONVERT_QUERY}" || true
  printf '\n'
  sleep "$SLEEP_SECONDS"
done
