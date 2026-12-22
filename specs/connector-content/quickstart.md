# CONN-OKTA-AGENT-CONNECTOR-CONTENT — Quickstart

Governing spec: [spec.md](spec.md).

## Scenario: the served surface accounts for the whole Okta universe

Rows: `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R004` to
`CONN-OKTA-AGENT-CONNECTOR-CONTENT-R004.118`.

```bash
pytest -v tests/test_surface_contracts.py
```

Expected: every test passes (planned: the regenerating change adds
`tests/test_surface_contracts.py`; the scenario is red until then). The
client's `(verb, path)` set covers the pinned Okta Management API
universe, every operation is served by exactly one typed tool with its
contract, link and location, and a second generation pass is
byte-identical to the committed surface.

## Scenario: every change to Okta asks first

Run `pytest tests/test_reviewed_effects.py -q` (`CONN-OKTA-AGENT-CONNECTOR-CONTENT-R013`). It needs no Okta org. Run `pytest tests/test_replacing_calls.py -q` for `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R014`. Run `pytest tests/test_request_paths.py -q` for `CONN-OKTA-AGENT-CONNECTOR-CONTENT-R015`.
