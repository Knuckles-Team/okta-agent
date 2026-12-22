# Usage

## Python API client

```python
from okta_agent import Api
from okta_agent.api.credentials import SswsToken

api = Api(org_url="https://acme.okta.com", credential=SswsToken("<token>"))

active = api.search_users(
    conditions=[{"field": "status", "op": "eq", "value": "ACTIVE"}],
    max_items=500,
)
print(active["count"], active["rate_limit"], active["next_cursor"])
```

Or build from the environment:

```python
from okta_agent.auth import get_client

api = get_client()
api.list_groups(q="eng")
```

## MCP server

```bash
okta-mcp                                  # stdio
okta-mcp --transport streamable-http --host 0.0.0.0 --port 8000
```

### Tool calls

List users by SCIM filter, built safely from conditions (`okta_search_users`): `conditions` = `[{"field": "profile.department", "op": "eq", "value": "Engineering"}]`.

Create an OIDC app from the template (`okta_create_app`): `template` = `oidc`, `label` = `Portal`, `settings` = `{"redirect_uris": ["https://portal.example.com/cb"]}`, `confirm` = true.

Query the system log, capped and resumable (`okta_get_system_log`): `since` = `2026-06-01T00:00:00Z`, `filter_expr` = `eventType eq "user.session.start"`, `limit` = 200.

Every tool that changes Okta needs `confirm` = true and the approval reference of the host. Clear the sessions of a user (`okta_clear_user_sessions`): `user_id` = `00u1`, `oauth_tokens` = true, `confirm` = true.

`okta_update_group`, `okta_update_app` and a repeated `okta_assign_group_to_app` replace the whole object. A call that leaves out a field the object holds is refused with `FIELDS_WOULD_BE_CLEARED` and names it. `okta_create_user` and `okta_create_app` activate at once unless `activate` = false; Okta emails a new user an activation link.
