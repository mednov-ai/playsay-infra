#!/usr/bin/env bash
# Idempotently configures the isolated anonymous lesson-guest realm.
#
# The realm has no passwords, registration, password reset, remember-me or direct grants. Its only
# browser authenticator is the lesson assertion provider with expectedAccountKind=LESSON_GUEST, so a
# guest can sign in only through a one-time assertion issued by registration-service after the
# gateway admitted the guest. Secrets come from environment-local Kubernetes secrets and are never
# printed or passed on a command line of a child process.
set -Eeuo pipefail
# Report where a step failed without printing request data, tokens or secrets.
trap 'echo "configure-keycloak-lesson-guest: failed in ${FUNCNAME[0]:-main} at line $LINENO" >&2' ERR

KEYCLOAK_URL="${KEYCLOAK_URL:-http://127.0.0.1:32084/keycloak}"
KEYCLOAK_NAMESPACE="${KEYCLOAK_NAMESPACE:-keycloak}"
KEYCLOAK_ADMIN_SECRET="${KEYCLOAK_ADMIN_SECRET:-keycloak-admin}"
GUEST_REALM="${LESSON_GUEST_REALM:-playsay-lesson-guest}"
GUEST_CLIENT_ID="${LESSON_GUEST_CLIENT_ID:-playsay-lesson-guest}"
GUEST_ADMIN_CLIENT_ID="${LESSON_GUEST_ADMIN_CLIENT_ID:-playsay-guest-admin}"
GUEST_ROLE="LESSON_GUEST"
GUEST_FLOW="${LESSON_GUEST_BROWSER_FLOW:-lesson-guest-browser}"
GUEST_ORIGINS="${LESSON_GUEST_APP_ORIGINS:-https://dev.online.honey.school,https://dev.online.honeyschool.ru}"
GUEST_ISSUER="${LESSON_GUEST_ISSUER:-https://dev.ops.honey.school/keycloak/realms/playsay-lesson-guest}"
GUEST_REDEEM_URL="${LESSON_GUEST_REDEEM_URL:-http://registration-service.playsay-dev.svc.cluster.local/api/provider/lesson-auth/assertions/redeem}"
GUEST_SECRET_NAMESPACE="${LESSON_GUEST_NAMESPACE:-playsay-dev}"
GUEST_SECRET_NAME="${LESSON_GUEST_SECRET_NAME:-playsay-lesson-guest}"
KEYCLOAK_INSECURE_TLS="${KEYCLOAK_INSECURE_TLS:-false}"

ACCESS_TOKEN_SECONDS=300
SSO_IDLE_SECONDS=7200
SSO_MAX_SECONDS=43200
GUEST_ATTRIBUTES=(playsay_account_kind playsay_lesson_id)

CURL_TLS_ARGS=()
if [[ "$KEYCLOAK_INSECURE_TLS" == "true" ]]; then
  CURL_TLS_ARGS=(-k)
fi

usage() {
  cat <<USAGE
Usage (on the matching environment guest, after provision-lesson-guest-secret.sh):
  KEYCLOAK_URL=http://127.0.0.1:32084/keycloak \\
  LESSON_GUEST_NAMESPACE=<environment-namespace> \\
  LESSON_GUEST_APP_ORIGINS=<comma-separated application origins> \\
  LESSON_GUEST_ISSUER=https://<environment-auth-origin>/keycloak/realms/playsay-lesson-guest \\
  LESSON_GUEST_REDEEM_URL=http://registration-service.<environment-namespace>.svc.cluster.local/api/provider/lesson-auth/assertions/redeem \\
  $0
USAGE
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

require_tool() {
  command -v "$1" >/dev/null 2>&1 || { echo "Missing required tool: $1" >&2; exit 1; }
}

secret_value() {
  kubectl -n "$1" get secret "$2" -o "jsonpath={.data.$3}" | base64 -d
}

TOKEN=""
api() {
  # api METHOD PATH [json-on-stdin]
  local method="$1" path="$2"
  if [[ "$method" == "GET" || "$method" == "DELETE" ]]; then
    curl "${CURL_TLS_ARGS[@]}" -fsS -X "$method" -H "Authorization: Bearer $TOKEN" "$KEYCLOAK_URL$path"
  else
    curl "${CURL_TLS_ARGS[@]}" -fsS -X "$method" -H "Authorization: Bearer $TOKEN" \
      -H 'Content-Type: application/json' --data-binary @- "$KEYCLOAK_URL$path"
  fi
}

admin_login() {
  local password
  password=$(secret_value "$KEYCLOAK_NAMESPACE" "$KEYCLOAK_ADMIN_SECRET" admin-password)
  TOKEN=$(ADMIN_PASSWORD_VALUE="$password" jq -jn '"client_id=admin-cli&username=admin&grant_type=password&password=" + (env.ADMIN_PASSWORD_VALUE | @uri)' \
    | curl "${CURL_TLS_ARGS[@]}" -fsS -X POST --data-binary @- \
      "$KEYCLOAK_URL/realms/master/protocol/openid-connect/token" \
    | jq -er .access_token)
  unset password
}

R() { printf '/admin/realms/%s%s' "$GUEST_REALM" "${1:-}"; }

origins_json() {
  jq -cn --arg o "$GUEST_ORIGINS" '$o | split(",") | map(gsub("^\\s+|\\s+$"; "") | rtrimstr("/")) | map(select(length > 0))'
}

ensure_realm() {
  if ! api GET "$(R)" >/dev/null 2>&1; then
    jq -nc --arg realm "$GUEST_REALM" '{realm: $realm, enabled: true}' | api POST /admin/realms >/dev/null
  fi
  api GET "$(R)" | jq -c \
    --argjson access "$ACCESS_TOKEN_SECONDS" --argjson idle "$SSO_IDLE_SECONDS" --argjson max "$SSO_MAX_SECONDS" \
    '. + {
      enabled: true,
      displayName: "Honey School",
      registrationAllowed: false,
      registrationEmailAsUsername: false,
      resetPasswordAllowed: false,
      rememberMe: false,
      loginWithEmailAllowed: false,
      editUsernameAllowed: false,
      verifyEmail: false,
      bruteForceProtected: true,
      accessTokenLifespan: $access,
      ssoSessionIdleTimeout: $idle,
      ssoSessionMaxLifespan: $max,
      offlineSessionMaxLifespanEnabled: true,
      offlineSessionMaxLifespan: $max
    }' | api PUT "$(R)" >/dev/null
}

configure_user_profile() {
  # Guest identities carry admin-managed attributes only; users can neither see nor edit them.
  api GET "$(R /users/profile)" | jq -c '. + {unmanagedAttributePolicy: "ADMIN_EDIT"}' \
    | api PUT "$(R /users/profile)" >/dev/null
  # A guest has no name or email; the profile form must never interrupt the assertion login.
  local action current
  current=$(mktemp)
  for action in VERIFY_PROFILE UPDATE_PROFILE VERIFY_EMAIL UPDATE_PASSWORD CONFIGURE_TOTP webauthn-register-passwordless; do
    if api GET "$(R "/authentication/required-actions/$action")" >"$current" 2>/dev/null; then
      jq -c '. + {enabled: false, defaultAction: false}' <"$current" \
        | api PUT "$(R "/authentication/required-actions/$action")" >/dev/null
    fi
  done
  rm -f "$current"
}

ensure_role() {
  if ! api GET "$(R "/roles/$GUEST_ROLE")" >/dev/null 2>&1; then
    jq -nc --arg name "$GUEST_ROLE" '{name: $name, description: "Anonymous participant admitted to exactly one lesson"}' \
      | api POST "$(R /roles)" >/dev/null
  fi
}

client_uuid() {
  api GET "$(R "/clients?clientId=$1")" | jq -r '.[0].id // empty'
}

attribute_mapper() {
  jq -nc --arg name "$1" '{
    name: $name, protocol: "openid-connect", protocolMapper: "oidc-usermodel-attribute-mapper",
    config: {"user.attribute": $name, "claim.name": $name, "jsonType.label": "String",
      "access.token.claim": "true", "id.token.claim": "true", "userinfo.token.claim": "true",
      "introspection.token.claim": "true", "multivalued": "false"}
  }'
}

ensure_guest_client() {
  local origins redirects id desired attribute mappers scope_id
  origins=$(origins_json)
  redirects=$(jq -c 'map(. + "/lesson-guest/callback")' <<<"$origins")
  desired=$(jq -nc --arg clientId "$GUEST_CLIENT_ID" --argjson redirects "$redirects" --argjson origins "$origins" '{
    clientId: $clientId, name: "Honey School lesson guest", enabled: true, protocol: "openid-connect",
    publicClient: true, standardFlowEnabled: true, implicitFlowEnabled: false,
    directAccessGrantsEnabled: false, serviceAccountsEnabled: false, consentRequired: false,
    fullScopeAllowed: false, frontchannelLogout: true,
    redirectUris: $redirects, webOrigins: $origins,
    attributes: {"pkce.code.challenge.method": "S256", "post.logout.redirect.uris": "+",
      "oauth2.device.authorization.grant.enabled": "false", "oidc.ciba.grant.enabled": "false"}
  }')
  id=$(client_uuid "$GUEST_CLIENT_ID")
  if [[ -z "$id" ]]; then
    api POST "$(R /clients)" <<<"$desired" >/dev/null
    id=$(client_uuid "$GUEST_CLIENT_ID")
  else
    api GET "$(R "/clients/$id")" | jq -c --argjson d "$desired" '. + ($d | del(.attributes)) + {attributes: ((.attributes // {}) + $d.attributes)}' \
      | api PUT "$(R "/clients/$id")" >/dev/null
  fi
  mappers=$(api GET "$(R "/clients/$id/protocol-mappers/models")")
  for attribute in "${GUEST_ATTRIBUTES[@]}"; do
    if ! jq -e --arg n "$attribute" 'any(.[]; .name == $n)' <<<"$mappers" >/dev/null; then
      attribute_mapper "$attribute" | api POST "$(R "/clients/$id/protocol-mappers/models")" >/dev/null
    fi
  done
  # No offline tokens: a guest identity must die with its lesson.
  scope_id=$(api GET "$(R "/clients/$id/optional-client-scopes")" | jq -r '.[] | select(.name == "offline_access") | .id' | head -1)
  if [[ -n "$scope_id" ]]; then
    api DELETE "$(R "/clients/$id/optional-client-scopes/$scope_id")" >/dev/null
  fi
}

ensure_admin_client() {
  local id desired sa_user rm_id roles admin_scope
  desired=$(jq -nc --arg clientId "$GUEST_ADMIN_CLIENT_ID" '{
    clientId: $clientId, name: "registration-service lesson-guest admin", enabled: true,
    protocol: "openid-connect", publicClient: false, clientAuthenticatorType: "client-secret",
    standardFlowEnabled: false, implicitFlowEnabled: false, directAccessGrantsEnabled: false,
    serviceAccountsEnabled: true, consentRequired: false, fullScopeAllowed: false,
    redirectUris: [], webOrigins: []
  }')
  id=$(client_uuid "$GUEST_ADMIN_CLIENT_ID")
  if [[ -z "$id" ]]; then
    api POST "$(R /clients)" <<<"$desired" >/dev/null
    id=$(client_uuid "$GUEST_ADMIN_CLIENT_ID")
  else
    api GET "$(R "/clients/$id")" | jq -c --argjson d "$desired" '. + $d' | api PUT "$(R "/clients/$id")" >/dev/null
  fi
  # Set the confidential secret from the environment-local Kubernetes secret.
  api GET "$(R "/clients/$id")" \
    | ADMIN_SECRET_VALUE=$(secret_value "$GUEST_SECRET_NAMESPACE" "$GUEST_SECRET_NAME" admin-client-secret) \
      jq -c '. + {secret: env.ADMIN_SECRET_VALUE}' \
    | api PUT "$(R "/clients/$id")" >/dev/null

  sa_user=$(api GET "$(R "/clients/$id/service-account-user")" | jq -er .id)
  rm_id=$(client_uuid realm-management)
  roles=$(api GET "$(R "/clients/$rm_id/roles")" \
    | jq -c '[.[] | select(.name == "manage-users" or .name == "view-users" or .name == "query-users" or .name == "view-realm")]')
  [[ $(jq length <<<"$roles") == 4 ]] || { echo "realm-management roles are incomplete" >&2; exit 1; }
  api POST "$(R "/users/$sa_user/role-mappings/clients/$rm_id")" <<<"$roles" >/dev/null
  # Without full scope the token carries only these four roles.
  api POST "$(R "/clients/$id/scope-mappings/clients/$rm_id")" <<<"$roles" >/dev/null
  # Keycloak 26.8 admits Admin REST calls only with the admin-API audience scope.
  admin_scope=$(api GET "$(R /client-scopes)" | jq -r '.[] | select(.name == "kc-admin-api") | .id' | head -1)
  if [[ -n "$admin_scope" ]]; then
    api PUT "$(R "/clients/$id/default-client-scopes/$admin_scope")" </dev/null >/dev/null
  fi
}

ensure_browser_flow() {
  local flows executions execution_id config_id payload
  flows=$(api GET "$(R /authentication/flows)")
  if ! jq -e --arg a "$GUEST_FLOW" 'any(.[]; .alias == $a)' <<<"$flows" >/dev/null; then
    jq -nc --arg alias "$GUEST_FLOW" '{alias: $alias, description: "Lesson-guest assertion only", providerId: "basic-flow", topLevel: true, builtIn: false}' \
      | api POST "$(R /authentication/flows)" >/dev/null
  fi
  executions=$(api GET "$(R "/authentication/flows/$GUEST_FLOW/executions")")
  if jq -e 'any(.[]; .providerId != "playsay-lesson-assertion")' <<<"$executions" >/dev/null; then
    echo "Flow $GUEST_FLOW contains executions other than the lesson assertion; refusing to continue" >&2
    exit 1
  fi
  execution_id=$(jq -r '.[] | select(.providerId == "playsay-lesson-assertion") | .id' <<<"$executions" | head -1)
  if [[ -z "$execution_id" ]]; then
    printf '{"provider":"playsay-lesson-assertion"}' | api POST "$(R "/authentication/flows/$GUEST_FLOW/executions/execution")" >/dev/null
    executions=$(api GET "$(R "/authentication/flows/$GUEST_FLOW/executions")")
    execution_id=$(jq -er '.[] | select(.providerId == "playsay-lesson-assertion") | .id' <<<"$executions" | head -1)
  fi
  jq -c --arg id "$execution_id" '.[] | select(.id == $id) | . + {requirement: "REQUIRED"}' <<<"$executions" \
    | api PUT "$(R "/authentication/flows/$GUEST_FLOW/executions")" >/dev/null

  payload=$(PROVIDER_TOKEN_VALUE=$(secret_value "$GUEST_SECRET_NAMESPACE" "$GUEST_SECRET_NAME" provider-token) \
    jq -nc --arg redeemUrl "$GUEST_REDEEM_URL" --arg issuer "$GUEST_ISSUER" '{
      alias: "honey-school-lesson-guest",
      config: {redeemUrl: $redeemUrl, issuer: $issuer, providerToken: env.PROVIDER_TOKEN_VALUE, expectedAccountKind: "LESSON_GUEST"}
    }')
  config_id=$(jq -r --arg id "$execution_id" '.[] | select(.id == $id) | .authenticationConfig // empty' <<<"$executions" | head -1)
  if [[ -n "$config_id" ]]; then
    api PUT "$(R "/authentication/config/$config_id")" <<<"$payload" >/dev/null
  else
    api POST "$(R "/authentication/executions/$execution_id/config")" <<<"$payload" >/dev/null
  fi
  unset payload

  api GET "$(R)" | jq -c --arg flow "$GUEST_FLOW" '. + {browserFlow: $flow}' | api PUT "$(R)" >/dev/null
}

verify() {
  local id admin_id executions config_id
  api GET "$(R)" | jq -e --arg flow "$GUEST_FLOW" \
    '.enabled and .browserFlow == $flow and (.registrationAllowed | not) and (.resetPasswordAllowed | not) and (.rememberMe | not)' >/dev/null
  api GET "$(R /users/profile)" | jq -e '.unmanagedAttributePolicy == "ADMIN_EDIT"' >/dev/null
  api GET "$(R /authentication/required-actions/VERIFY_PROFILE)" | jq -e '.enabled | not' >/dev/null
  api GET "$(R "/roles/$GUEST_ROLE")" >/dev/null
  id=$(client_uuid "$GUEST_CLIENT_ID")
  api GET "$(R "/clients/$id")" | jq -e \
    '.publicClient and .standardFlowEnabled and (.directAccessGrantsEnabled | not) and (.implicitFlowEnabled | not)
     and .attributes["pkce.code.challenge.method"] == "S256" and (.redirectUris | all(endswith("/lesson-guest/callback")))' >/dev/null
  api GET "$(R "/clients/$id/protocol-mappers/models")" \
    | jq -e '[.[].name] | index("playsay_account_kind") != null and index("playsay_lesson_id") != null' >/dev/null
  admin_id=$(client_uuid "$GUEST_ADMIN_CLIENT_ID")
  api GET "$(R "/clients/$admin_id")" | jq -e '.serviceAccountsEnabled and (.publicClient | not) and (.standardFlowEnabled | not) and (.fullScopeAllowed | not)' >/dev/null
  executions=$(api GET "$(R "/authentication/flows/$GUEST_FLOW/executions")")
  jq -e 'length == 1 and .[0].providerId == "playsay-lesson-assertion" and .[0].requirement == "REQUIRED" and .[0].authenticationConfig != null' \
    <<<"$executions" >/dev/null
  config_id=$(jq -r '.[0].authenticationConfig' <<<"$executions")
  api GET "$(R "/authentication/config/$config_id")" \
    | jq -e --arg issuer "$GUEST_ISSUER" '.config.expectedAccountKind == "LESSON_GUEST" and .config.issuer == $issuer' >/dev/null
}

main() {
  require_tool base64
  require_tool curl
  require_tool jq
  require_tool kubectl
  kubectl -n "$GUEST_SECRET_NAMESPACE" get secret "$GUEST_SECRET_NAME" >/dev/null \
    || { echo "Run provision-lesson-guest-secret.sh for namespace $GUEST_SECRET_NAMESPACE first" >&2; exit 1; }
  admin_login
  ensure_realm
  configure_user_profile
  ensure_role
  ensure_guest_client
  ensure_admin_client
  ensure_browser_flow
  verify
  echo "Configured lesson-guest realm '$GUEST_REALM' (assertion-only browser flow, no passwords, no offline tokens)."
}

main "$@"
