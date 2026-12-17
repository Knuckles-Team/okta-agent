# Okta

[Pages](https://knuckles-team.github.io/okta-agent/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=okta-agent) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/okta-agent)](https://pypi.org/project/okta-agent/) [![License](https://img.shields.io/pypi/l/okta-agent)](LICENSE) [![CI](https://github.com/Knuckles-Team/okta-agent/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/okta-agent/actions/workflows/connector.yml)

Look up and manage the people, groups, applications and policies in an Okta org, with every destructive call refused until you confirm it.

## What you can ask

- Which users are locked out or suspended right now?
- Add jane.doe to the Engineering group and assign her the Salesforce app.
- Show the last 50 failed sign-in events from the system log.

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Okta tools")`. Arbora serves this connector as the fleet server `okta-agent`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `okta-agent`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install okta-agent
OKTA_ORG_URL=https://example.okta.com okta-agent --transport stdio
```

## Example

Returns users whose name or login starts with jane; nothing in the org changes.

```python
act(
    op="fleet.call",
    params={
        "server": "okta-agent",
        "tool": "okta_list_users",
        "arguments": {"q": "jane"},
    },
)
```

## Tools by purpose

58 tools; 24 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Users | Find, read, create and update users, and activate, deactivate, suspend, unsuspend or unlock them. | `okta_activate_user`, `okta_create_user`, `okta_deactivate_user`, `okta_suspend_user`, `okta_unlock_user`, `okta_unsuspend_user`, `okta_update_user` |
| Sign-in security | Revoke a user's sessions, expire or reset a password, and list a user's MFA factors. | `okta_clear_user_sessions`, `okta_expire_password`, `okta_reset_password` |
| Groups | Find, read, create, rename and delete groups, and manage who is in them. | `okta_add_group_member`, `okta_create_group`, `okta_delete_group`, `okta_remove_group_member`, `okta_update_group` |
| Group rules | List, create, activate and deactivate rules that put users into groups automatically. | `okta_activate_group_rule`, `okta_create_group_rule`, `okta_deactivate_group_rule` |
| Applications | Find, read, create, update, activate and deactivate applications, and assign or remove users and groups. | `okta_activate_app`, `okta_assign_group_to_app`, `okta_assign_user_to_app`, `okta_create_app`, `okta_deactivate_app`, `okta_unassign_group_from_app`, `okta_unassign_user_from_app`, `okta_update_app` |
| Policies | List and read policies and their rules, and activate or deactivate them. | `okta_activate_policy`, `okta_activate_policy_rule`, `okta_deactivate_policy`, `okta_deactivate_policy_rule` |
| Org and audit | Read the org settings, the audit log, authenticators, authorization servers, network zones and MFA factor settings. | none |
| Knowledge graph | Load Okta users, groups and applications into the knowledge graph as typed nodes. | `okta_ingest_all`, `okta_ingest_apps`, `okta_ingest_groups`, `okta_ingest_users` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `OKTA_ORG_URL` | yes | Your Okta org URL, without a trailing slash. |
| `OKTA_API_TOKEN` | no | An API token; one of the two ways to sign in, and it wins if both are set. |
| `OKTA_CLIENT_ID` | no | Client id of a service app, the other way to sign in (used with a private key). |
| `OKTA_PRIVATE_KEY_FILE` | no | Path to the PEM private key of that service app (OKTA_PRIVATE_KEY takes the key inline). |
| `OKTA_SCOPES` | no | OAuth scopes requested when signing in with the service app. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
