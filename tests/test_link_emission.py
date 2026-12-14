"""The application record anchors the workload-identity link (CONN-OKTA-AGENT-CONNECTOR-CONTENT-R005)."""

from __future__ import annotations

import pytest
from scion_sdk.ingest import load_declaration
from scion_sdk.links import get_contract, normalize_key

from tests.link_support import sync_source

PACKAGE = "okta_agent"
SOURCE = "okta-apps"
CONTRACT = "workload-identity-link"


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R005")
def test_the_application_source_declares_an_anchor_edge_of_the_contract() -> None:
    spec = load_declaration(PACKAGE).source(SOURCE)
    assert spec is not None and spec.record_type == "Application"
    (edge,) = spec.edges
    assert (edge.contract, edge.role) == (CONTRACT, "anchor")
    assert (edge.relationship, edge.target_field) == ("hasLinkKey", "id")


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R005")
async def test_an_application_mints_the_shared_app_key_through_the_contract() -> None:
    contract = get_contract(CONTRACT)
    records = [
        {"id": "0oaBilling01", "label": "Billing", "lastUpdated": "2026-11-01"},
        {"id": "0oaPayroll02", "label": "Payroll", "lastUpdated": "2026-11-02"},
    ]
    report, batches = await sync_source(PACKAGE, SOURCE, records)
    assert report.state == "completed" and report.link_refusals == 0
    (changes,) = batches
    expected = {r["id"]: normalize_key(contract, r["id"]) for r in records}
    assert expected == {
        "0oaBilling01": "app:0oabilling01",
        "0oaPayroll02": "app:0oapayroll02",
    }
    keys = {e.id: e.properties for e in changes.entities if e.node_type == "LinkKey"}
    assert keys == {
        f"linkkey:{CONTRACT}:{key}": {"contract": CONTRACT, "key": key}
        for key in expected.values()
    }
    links = {
        (r.source.id, r.target)
        for r in changes.relationships
        if r.relationship == "hasLinkKey"
    }
    assert links == {
        (rid, f"linkkey:{CONTRACT}:{key}") for rid, key in expected.items()
    }


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R005")
async def test_an_unusable_application_id_is_refused_for_that_edge_not_the_run() -> (
    None
):
    records = [
        {"id": "bad id!", "label": "Broken", "lastUpdated": "2026-11-01"},
        {"id": "0oaOk03", "label": "Ok", "lastUpdated": "2026-11-02"},
    ]
    report, batches = await sync_source(PACKAGE, SOURCE, records)
    assert report.state == "completed" and report.submitted == 2
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code, sample.contract) == (
        "bad id!",
        "LINK_KEY_INVALID",
        CONTRACT,
    )
    (changes,) = batches
    assert {e.id for e in changes.entities if e.node_type == "LinkKey"} == {
        f"linkkey:{CONTRACT}:app:0oaok03"
    }


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R005")
async def test_the_served_resources_declaration_carries_the_edge_end_to_end() -> None:
    import json

    from fastmcp import Client
    from scion_sdk.connector import build_server
    from scion_sdk.manifest.sources import IngestSourceDeclaration

    server = build_server(
        PACKAGE, command_args=["--transport", "stdio", "--auth-type", "none"]
    )[1]
    async with Client(server) as client:
        served = await client.read_resource("connector://resources")
    declaration = IngestSourceDeclaration.model_validate(json.loads(served[0].text))
    spec = next(s for s in declaration.sources if s.source_id == SOURCE)
    (edge,) = spec.edges
    assert (edge.contract, edge.role, edge.target_field) == (CONTRACT, "anchor", "id")
