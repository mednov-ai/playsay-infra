#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${LESSON_GUEST_NAMESPACE:-playsay-dev}"
SECRET_NAME="${LESSON_GUEST_SECRET_NAME:-playsay-lesson-guest}"

require() {
  command -v "$1" >/dev/null || { echo "$1 is required" >&2; exit 1; }
}

usage() {
  cat <<USAGE
Usage:
  LESSON_GUEST_NAMESPACE=playsay-dev $0

Creates the environment-local anonymous lesson-guest secret when it is absent:
  admin-client-secret  confidential secret of the guest-realm admin client used by registration-service
  provider-token       token of the guest-realm Keycloak provider to registration-service channel
Existing values are preserved, so a rerun never breaks the configured realm. Values are never
printed and never passed on a command line.
USAGE
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

require kubectl
require openssl

if kubectl -n "$NAMESPACE" get secret "$SECRET_NAME" >/dev/null 2>&1; then
  echo "$SECRET_NAME already exists in namespace $NAMESPACE; preserving it"
  exit 0
fi

workdir="$(mktemp -d)"
trap 'rm -rf "$workdir"' EXIT
chmod 700 "$workdir"
umask 077
openssl rand -hex 32 | tr -d '\n' >"$workdir/admin-client-secret"
openssl rand -hex 32 | tr -d '\n' >"$workdir/provider-token"

kubectl -n "$NAMESPACE" create secret generic "$SECRET_NAME" \
  --from-file=admin-client-secret="$workdir/admin-client-secret" \
  --from-file=provider-token="$workdir/provider-token" >/dev/null

kubectl -n "$NAMESPACE" label secret "$SECRET_NAME" \
  app.kubernetes.io/name=playsay-lesson-guest \
  app.kubernetes.io/managed-by=playsay-infra \
  --overwrite >/dev/null

echo "Provisioned $SECRET_NAME in namespace $NAMESPACE"
