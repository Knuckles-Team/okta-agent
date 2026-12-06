# CONN-OKTA-AGENT-CONNECTOR-IDENTITY — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-OKTA-AGENT-CONNECTOR-IDENTITY-R001` | `tests/test_fleet_name.py::test_connector_name_is_the_fleet_name` | Every connector name in the package is `okta-mcp`. |
| T-002 | `CONN-OKTA-AGENT-CONNECTOR-IDENTITY-R002` | `tests/test_fail_closed.py::test_missing_credentials_refuse_unless_dev_opt_out` (planned) | A missing credential refuses with `OKTA_CREDENTIAL_REQUIRED`; the explicit opt-out warns and proceeds unauthenticated. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.
