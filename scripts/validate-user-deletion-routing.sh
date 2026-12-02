#!/bin/sh
# Render the API exactly with the local values files selected by each Argo CD app.
set -eu
cd "$(dirname "$0")/.."

for environment in dev prod; do
  app="argocd-apps/$environment/apps/api-gateway.yaml"
  namespace="playsay-$environment"
  if ! NAMESPACE="$namespace" yq -e '
    .spec.destination.namespace == strenv(NAMESPACE) and
    .spec.source.path == "helm-charts/api-gateway" and
    ((.spec.source.helm | keys) - ["valueFiles", "releaseName"] | length) == 0
  ' "$app" >/dev/null; then
    echo "$environment: cannot verify API deletion routes with these Argo CD render settings" >&2
    exit 1
  fi
  release=$(yq -r '.spec.source.helm.releaseName // .metadata.name' "$app")
  files=$(yq -r '.spec.source.helm.valueFiles[]' "$app")
  chart=helm-charts/api-gateway
  set -- "$release" "$chart" --namespace "$namespace" --show-only templates/deployment.yaml
  while IFS= read -r file; do
    [ -z "$file" ] || set -- "$@" -f "$chart/$file"
  done <<EOF
$files
EOF
  deployment=$(helm template "$@")
  for service in ai-tutor vocabulary keyboard; do
    field=$(printf '%s' "$service" | tr 'a-z-' 'A-Z_')
    variable="PLAYSAY_${field}_SERVICE_BASE_URL"
    url="http://$service-service.$namespace.svc.cluster.local"
    if ! printf '%s\n' "$deployment" | VARIABLE="$variable" URL="$url" yq -e '
      select(.kind == "Deployment") |
      [.spec.template.spec.containers[] | select(.name == "api-gateway") |
       .env[] | select(.name == strenv(VARIABLE))] |
      ((length == 1) and (.[0].value == strenv(URL)) and (.[0].valueFrom == null))
    ' - >/dev/null; then
      echo "$environment: invalid deletion route for $service-service ($variable)" >&2
      exit 1
    fi
  done
done
echo 'API deletion routes verified for DEV and PROD.'
