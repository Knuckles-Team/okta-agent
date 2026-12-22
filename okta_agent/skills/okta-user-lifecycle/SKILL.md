---
name: okta-user-lifecycle
skill_type: skill
description: >-
  Okta user identity and lifecycle via the okta-agent MCP server: search and read users, create or update profiles, run lifecycle, credential and MFA factor actions. Use to provision, deprovision or troubleshoot a user. Do NOT use for group membership (okta-access-management) or KG mirroring (okta-directory-ingestion).
license: MIT
tags: [okta, identity, ciam, lifecycle, users, mcp]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---
# Okta User Lifecycle

Scope: Okta user identity and lifecycle operations via the okta-agent MCP server — list/search users, read one by id or login, create/update profiles, and drive lifecycle transitions (activate, deactivate, suspend, unsuspend, unlock) plus credential actions (expire/reset password, clear sessions) and MFA factor reads. Use when the agent must provision, deprovision, or troubleshoot an Okta user, or read a user's groups/apps/factors. Do NOT use for group membership management (okta-access-management) or bulk KG mirroring (okta-directory-ingestion).

Domain-typed access to the Okta **Users** and **UserLifecycle** APIs for
provisioning, deprovisioning and credential/MFA troubleshooting. Prefer the
typed `okta_*` user tools over raw HTTP — they carry the lifecycle state
machine and gate destructive operations.

## When to use
- List or search users (by `q` prefix or structured SCIM conditions).
- Read one user by id, login, or login shortname.
- Create or partially update a user profile / credentials.
- Drive lifecycle: `activate`, `deactivate`, `suspend`, `unsuspend`, `unlock`.
- Credential / session ops: `expire_password`, `reset_password`, `clear_sessions`.
- Read a user's `list_groups`, `list_apps`, `list_factors`.

## When NOT to use
- Adding/removing users to groups or assigning apps → `okta-access-management`.
- Creating groups, group rules, or application integrations → `okta-access-management`.
- Bulk mirroring users/groups/apps into the knowledge graph → `okta-directory-ingestion`.
- System Log / audit event queries → the `okta_get_system_log` tool.

## Prerequisites & environment
Connect via the `mcp-client` skill against the **`okta-agent`** MCP server.

| Variable | Required | Notes |
|----------|----------|-------|
| `OKTA_ORG_URL` | ✅ | Org base URL, e.g. `https://acme.okta.com` |
| `OKTA_API_TOKEN` | ✅ | SSWS API token (or OAuth client creds below) |
| `OKTA_CLIENT_ID` / `OKTA_PRIVATE_KEY` | optional | OAuth2 service-app auth |

## Steps

1. Locate the user with `okta_search_users` (`conditions`, `joiner`) or `okta_get_user` (`user_id`). Verify the returned login matches the person requested.
2. Check the current status with `okta_get_user` (`user_id`). Verify it permits the transition: activate needs STAGED or DEPROVISIONED, unsuspend needs SUSPENDED, unlock needs LOCKED_OUT.
3. Create or change the user with `okta_create_user` (`profile`, `activate`) or `okta_update_user`. Verify `okta_get_user` shows the new profile values.
4. Apply the lifecycle action with `okta_activate_user`, `okta_suspend_user`, `okta_unlock_user` or `okta_deactivate_user`. Verify `okta_get_user` reports the expected status.
5. For credential problems, call `okta_reset_password` (`user_id`, `send_email`, `confirm`) or `okta_clear_user_sessions`. Verify the response confirms the action.
6. Read access with `okta_list_user_groups`, `okta_list_user_apps` and `okta_list_user_factors`. Verify the lists match the intended state.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| 401 or 403 from Okta | `OKTA_ORG_URL` or `OKTA_API_TOKEN` missing or expired | Set both variables, or the OAuth pair `OKTA_CLIENT_ID` and `OKTA_PRIVATE_KEY`, then call `okta_list_users` with `limit` = 1. |
| Transition rejected | The user is not in the required state | Read the status with `okta_get_user` and choose the transition that matches it. |
| Destructive tool refused | `confirm=true` or the approval reference of the host is missing | Confirm the user id with the requester and call the tool again with `confirm=true`. |

## Tools
| Tool | Purpose |
|------|---------|
| `okta_list_users` | List users (`q` prefix, `filter_expr`, `search`) |
| `okta_search_users` | Structured SCIM search with `conditions` and `joiner` |
| `okta_get_user` | Read one user by id, login or login shortname |
| `okta_create_user` | Create a user and activate the account at once; Okta emails an activation link (destructive) |
| `okta_update_user` | Partially update a profile or credentials (destructive) |
| `okta_activate_user` | Activate a STAGED or DEPROVISIONED user (destructive) |
| `okta_deactivate_user` | Deprovision a user (destructive) |
| `okta_suspend_user` | Suspend an ACTIVE user (destructive) |
| `okta_unsuspend_user` | Return a SUSPENDED user to ACTIVE (destructive) |
| `okta_unlock_user` | Unlock a LOCKED_OUT user (destructive) |
| `okta_expire_password` | Expire a password, optionally with a temp password (destructive) |
| `okta_reset_password` | Start the password-reset flow (destructive) |
| `okta_clear_user_sessions` | Revoke all sessions, optionally OAuth tokens (destructive) |
| `okta_list_user_groups` | Groups a user belongs to |
| `okta_list_user_apps` | Applications assigned to a user |
| `okta_list_user_factors` | MFA factors enrolled by a user |

Every tool that changes Okta is destructive. It refuses to run without `confirm=true`
and the approval reference of the host.

### Key parameters
- `user_id` — required for get, lifecycle, credential and related reads (accepts id, login, or login shortname).
- `profile` — object with at least `firstName`, `lastName`, `email`, `login` for `okta_create_user`.
- `credentials`, `group_ids`, `activate` — optional on `okta_create_user`.
- `send_email`, `temp_password`, `oauth_tokens` — optional flags on lifecycle and credential tools.

## Recipes
List active users (`okta_search_users`): `conditions` = `[{"field":"status","op":"eq","value":"ACTIVE"}]`, `joiner` = `and`, `limit` = 50.

Create and immediately activate a user (`okta_create_user`): `profile` = `{"firstName":"Ada","lastName":"Lovelace","email":"ada@acme.com","login":"ada@acme.com"}`, `activate` = true.

Reset a password without emailing (`okta_reset_password`, destructive): `user_id` = `00u1abc...`, `send_email` = false, `confirm` = true. The response carries a one-time reset URL.

## Gotchas
- Lifecycle transitions are state-gated: `activate` needs STAGED/DEPROVISIONED;
  `unsuspend` needs SUSPENDED; `unlock` needs LOCKED_OUT — a wrong state returns an
  Okta error envelope, not success.
- `update` is a POST (partial merge); a full PUT-style replace is not exposed to
  avoid accidentally wiping profile attributes.
- `reset_password` with `send_email:false` returns a one-time `resetPasswordUrl`
  instead of mailing the user — treat it as a secret.
- Users list page size is capped at 200; use `max_items` for the overall cap and
  the returned `next_cursor` to resume.

## Related
- `okta-access-management` — groups, group rules, and app assignments.
- `okta-directory-ingestion` — mirror users/groups/apps into the knowledge graph.
- Okta Users API: https://developer.okta.com/docs/api/openapi/okta-management/management/tag/User/
