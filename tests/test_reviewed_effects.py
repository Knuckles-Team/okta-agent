"""The reviewed effect of every served tool, and what a refused call sends."""

import asyncio

import httpx
import pytest
from fastmcp import Client
from mcp.shared.exceptions import MCPError
from scion_sdk.connector import build_server
from scion_sdk.mcp.call_context import APPROVAL_META_KEY

from okta_agent.connector_contracts import EFFECTS
from tests.conftest import RequestRecorder, json_response

#: Each entry was read in the code: a read sends only GET, ``write`` changes the
#: graph and nothing in Okta, and ``destructive`` changes something in Okta.
REVIEWED = {
    "okta_activate_app": "destructive",
    "okta_activate_group_rule": "destructive",
    "okta_activate_policy": "destructive",
    "okta_activate_policy_rule": "destructive",
    "okta_activate_user": "destructive",
    "okta_add_group_member": "destructive",
    "okta_assign_group_to_app": "destructive",
    "okta_assign_user_to_app": "destructive",
    "okta_clear_user_sessions": "destructive",
    "okta_create_app": "destructive",
    "okta_create_group": "destructive",
    "okta_create_group_rule": "destructive",
    "okta_create_user": "destructive",
    "okta_deactivate_app": "destructive",
    "okta_deactivate_group_rule": "destructive",
    "okta_deactivate_policy": "destructive",
    "okta_deactivate_policy_rule": "destructive",
    "okta_deactivate_user": "destructive",
    "okta_delete_group": "destructive",
    "okta_expire_password": "destructive",
    "okta_get_app": "read",
    "okta_get_group": "read",
    "okta_get_org": "read",
    "okta_get_policy": "read",
    "okta_get_system_log": "read",
    "okta_get_user": "read",
    "okta_ingest_all": "write",
    "okta_ingest_apps": "write",
    "okta_ingest_groups": "write",
    "okta_ingest_users": "write",
    "okta_list_app_groups": "read",
    "okta_list_app_users": "read",
    "okta_list_apps": "read",
    "okta_list_authenticators": "read",
    "okta_list_authorization_servers": "read",
    "okta_list_group_members": "read",
    "okta_list_group_rules": "read",
    "okta_list_groups": "read",
    "okta_list_network_zones": "read",
    "okta_list_org_factors": "read",
    "okta_list_policies": "read",
    "okta_list_policy_rules": "read",
    "okta_list_user_apps": "read",
    "okta_list_user_factors": "read",
    "okta_list_user_groups": "read",
    "okta_list_users": "read",
    "okta_remove_group_member": "destructive",
    "okta_reset_password": "destructive",
    "okta_search_groups": "read",
    "okta_search_users": "read",
    "okta_suspend_user": "destructive",
    "okta_unassign_group_from_app": "destructive",
    "okta_unassign_user_from_app": "destructive",
    "okta_unlock_user": "destructive",
    "okta_unsuspend_user": "destructive",
    "okta_update_app": "destructive",
    "okta_update_group": "destructive",
    "okta_update_user": "destructive",
}
HINTS = {"read": (True, False), "write": (False, False), "destructive": (False, True)}

#: One call per operation that changes Okta and used to run without a confirmation.
CHANGES = {
    "okta_activate_app": {"app_id": "a1"},
    "okta_activate_group_rule": {"rule_id": "r1"},
    "okta_activate_policy": {"policy_id": "p1"},
    "okta_activate_policy_rule": {"policy_id": "p1", "rule_id": "r1"},
    "okta_activate_user": {"user_id": "u1"},
    "okta_add_group_member": {"group_id": "g1", "user_id": "u1"},
    "okta_assign_group_to_app": {"app_id": "a1", "group_id": "g1"},
    "okta_assign_user_to_app": {"app_id": "a1", "user_id": "u1"},
    "okta_create_app": {
        "template": "bookmark",
        "label": "L",
        "settings": {"url": "https://example.com"},
    },
    "okta_create_group": {"name": "n"},
    "okta_create_group_rule": {
        "name": "n",
        "expression": "true",
        "assign_group_ids": ["g1"],
    },
    "okta_create_user": {"profile": {"login": "a@example.com"}},
    "okta_unlock_user": {"user_id": "u1"},
    "okta_unsuspend_user": {"user_id": "u1"},
    "okta_update_app": {"app_id": "a1", "app": {"label": "L"}},
    "okta_update_group": {"group_id": "g1", "name": "n", "description": ""},
    "okta_update_user": {"user_id": "u1", "profile": {"title": "t"}},
}


@pytest.fixture
def okta(monkeypatch):
    """The served connector and every request it would send to Okta."""
    server = build_server("okta_agent", command_args=[])[1]
    recorder = RequestRecorder(lambda request: json_response({}))
    real = httpx.Client

    def client(*args, **kwargs):
        return real(*args, **{**kwargs, "transport": httpx.MockTransport(recorder)})

    monkeypatch.setattr("okta_agent.api.api_client_base.httpx.Client", client)
    monkeypatch.setenv("OKTA_ORG_URL", "https://example.okta.com")
    monkeypatch.setenv("OKTA_API_TOKEN", "x")
    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)
    return server, recorder


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R013")
def test_every_served_tool_has_its_reviewed_effect(okta) -> None:
    """A new, renamed or changed tool fails here until somebody has read its code."""
    server, _ = okta
    tools = {tool.name: tool for tool in asyncio.run(server.list_tools())}
    hints = {
        name: (tool.annotations.read_only_hint, tool.annotations.destructive_hint)
        for name, tool in tools.items()
    }
    assert hints == {name: HINTS[effect] for name, effect in REVIEWED.items()}
    assert {name: REVIEWED[name] for name in EFFECTS} == EFFECTS
    asks = {
        name
        for name, tool in tools.items()
        if "confirm" in tool.parameters["properties"]
    }
    assert asks == {
        name for name, effect in REVIEWED.items() if effect == "destructive"
    }


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R013")
@pytest.mark.parametrize("name", sorted(CHANGES))
def test_a_change_is_sent_only_after_approval_and_confirmation(name, okta) -> None:
    server, recorder = okta
    approved = {APPROVAL_META_KEY: "approval:1"}

    async def run():
        async with Client(server) as client:
            for arguments in (CHANGES[name], {**CHANGES[name], "confirm": True}):
                with pytest.raises(MCPError, match="approval_required"):
                    await client.call_tool(name, arguments)
            await client.call_tool(
                name, CHANGES[name], raise_on_error=False, meta=approved
            )
            assert recorder.requests == []
            await client.call_tool(
                name, {**CHANGES[name], "confirm": True}, meta=approved
            )

    asyncio.run(run())
    assert len([r for r in recorder.requests if r.method != "GET"]) == 1
