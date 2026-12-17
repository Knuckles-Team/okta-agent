# Overview

`okta-agent` wraps the Okta Management API in one typed
MCP tool per operation, backed by a raw `httpx` client (no Okta SDK).

## Architecture

```mermaid
flowchart LR
    A["MCP client / agent"] --> B["FastMCP server"]
    B --> C["Typed operation tools"]
    C --> D["Api facade"]
    D --> E["httpx base client"]
    E --> F["Okta org"]
    G["Credential strategy"] --> E
```

- **Credential strategies** (`okta_agent/api/credentials.py`): SSWS API token
  or OAuth2 private-key-JWT against the org authorization server. Tokens are
  cached and refreshed before expiry; secret material is registered for
  redaction.
- **Base client** (`okta_agent/api/api_client_base.py`): auth-header
  injection, `X-Rate-Limit-*` tracking, capped 429 backoff, `Link`-header
  cursor pagination, Okta error-envelope mapping, secret redaction.
- **Domain clients** (`api_client_users/groups/apps/policies/system.py`): one
  method per endpoint, the API reference cited in each docstring.
- **MCP tools**: the SDK derives one typed tool per client method; `okta_agent/mcp_server.py` adds the graph-ingest tools. The destructive-operation gate lives in the base client.

## Safety model

Destructive operations — deactivations, deletes, session clears, password
operations, assignment removals — return a structured refusal unless the call
carries `confirm=true` or the operator sets `SCION_ALLOW_DESTRUCTIVE=true`.
System-log queries are hard-capped at 1000 events per call with a resumable
cursor. Credential material (SSWS tokens, bearer tokens, private keys) never
appears in logs or error envelopes.

## Response envelope

Every success carries the latest rate-limit snapshot; paginated calls add
`count`, `truncated`, and `next_cursor`:

```json
{"data": [...], "rate_limit": {"limit": 600, "remaining": 599, "reset": 1700000000}, "count": 5, "truncated": false, "next_cursor": null}
```

A failed call returns the Okta error envelope instead of `data`, with the same
rate-limit snapshot:

```json
{"error": {"status": 429, "error_code": "E0000047", "error_summary": "API call exceeded rate limit due to too many requests.", "error_id": "oae...", "error_causes": [], "rate_limit": {"limit": 600, "remaining": 0, "reset": 1700000000}}}
```

## Relation to keycloak-agent

The verbs mirror `keycloak-agent` where the concepts overlap, so an agent that
knows one identity-provider connector can drive the other. The mapping on the
Okta side:

| Concept | Okta tools |
|---------|------------|
| Users: list, get, create, update | `okta_list_users`, `okta_get_user`, `okta_create_user`, `okta_update_user` |
| Password reset | `okta_reset_password` (and `okta_expire_password`) |
| A user's groups | `okta_list_user_groups` |
| OAuth and SAML clients | `okta_list_apps` and the other application tools (a Keycloak client is an Okta app) |
| Authentication policies | `okta_list_policies`, with activate and deactivate |
| Org information and events | `okta_get_org`, `okta_get_system_log` |

Okta-only surface: user lifecycle states (suspend, unsuspend, unlock), group
rules, application assignments, network zones, and Okta API scopes through
private-key-JWT.
