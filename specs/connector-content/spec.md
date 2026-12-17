# CONN-OKTA-AGENT-CONNECTOR-CONTENT — The connector serves its packaged content

Owner: okta-agent. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `okta-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Delivery mapping

Component: okta-agent connector
Part: conn.security.okta-agent — okta-agent

Code: ../../okta_agent/__init__.py

## Why a new spec

Searched `specs/` of `okta-agent` with `git grep` for the terms of this spec. No other spec of this repository owns the capability, so this spec owns it.

## User Scenarios & Testing

### User Story 1 - Default content (Priority: P1)

The fleet operator and the engine rely on this behaviour of `okta-agent`: `pyproject.toml` declares `okta-mcp` as the single `scion_sdk.connector` entry point. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `okta-agent` connector built from the default branch, **When** `tests/test_default_content_surfaces.py::test_default_content_surfaces` runs, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.

## Requirements

- **FR-001**: Default content. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R001`.
- **FR-002**: Access manager agent: give the right people the right access and nothing else. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R007`.
- **FR-003**: Identity administrator agent: keep user accounts correct from joiner to leaver. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R008`.
- **FR-004**: Okta operator agent. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R009`.
- **FR-005**: Security auditor agent: report who has access and what happened, without changing anything. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R010`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R001`.
- **SC-002**: The prompt `okta-access-manager` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R007`.
- **SC-003**: The prompt `okta-identity-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R008`.
- **SC-004**: The prompt `okta-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R009`.
- **SC-005**: The prompt `okta-security-auditor` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R010`.

## Assumptions

- The `okta-agent` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R009` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R010` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

The Okta application record anchors the shared application key of the workload-identity link, so it joins the workload records that name the same application id. Each competency question joins it with the classes of at least two other fleet connectors.

### CQ-1 Which deployments and ingresses are protected by an Okta application, and which identity-provider client of another provider covers the same application?

- Join keys: app:{client} from the Okta application id, lower-case (contract workload-identity-link); the container-manager-mcp Deployment and Ingress carry the same key in their application label, and the keycloak-agent Client carries it as its client id
- OWL: Application hasLinkKey LinkKey; Deployment protectedByApp LinkKey; Client hasLinkKey LinkKey; the derived property protectedByApp joins every workload to every application that shares the key node
- SHACL: every application record carries at most one hasLinkKey whose key starts with app:, and the key is lower-case
- UQL: SELECT ?w ?a WHERE { ?w a :Deployment ; core:protectedByApp ?a . ?a a :Application }

### CQ-2 Which stacks of portainer-agent run an application that Okta governs, and who is assigned to it?

- Join keys: app:{client} from the Okta application id and from the portainer-agent stack environment label of the application id
- OWL: Application hasLinkKey LinkKey; Stack protectedByApp LinkKey; the derived protectedByApp reaches the application, whose assignedToApp edges name the assigned users and groups
- SHACL: a stack that names an application id with no application of the same key is reported as an unprotected workload
- UQL: SELECT ?s ?a ?u WHERE { ?s a :Stack ; core:protectedByApp ?a . ?a a :Application . ?u assignedToApp ?a }

### CQ-3 Which application registrations of microsoft-agent and applications of Okta carry the same client id for one workload?

- Join keys: app:{client} from the Okta application id and from the microsoft-agent application (client) id
- OWL: Application hasLinkKey LinkKey; Account protectedByApp LinkKey; the derived protectedByApp joins records that share the key node
- SHACL: two records with the same key node name the same lower-case application id
- UQL: SELECT ?a ?r WHERE { ?r a :Account ; core:protectedByApp ?a . ?a a :Application }
