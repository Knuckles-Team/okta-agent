"""An id never leads a call to another object than its operation names."""

import ast
import asyncio
from pathlib import Path

import httpx
import pytest
from fastmcp import Client
from scion_sdk.connector import build_server
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.call_context import APPROVAL_META_KEY

import okta_agent
from okta_agent.api.api_client_base import ApiClientBase

BENT = [
    "../users/u1",
    "..",
    ".",
    "",
    " ",
    "g1/users/u1",
    "..\\users\\u1",
    "%2e%2e",
    "%2E%2e/users/u1",
    "%2e%2e%2fusers%2fu1",
    "g1%2Fusers%2Fu1",
    "%252e%252e%252fusers",
    "%5c",
]
CALLS = {
    "GET": lambda api, value: api.get_user(value),
    "GET pages": lambda api, value: api.list_group_members(value),
    "POST": lambda api, value: api.activate_user(value),
    "PUT": lambda api, value: api.add_group_member("g1", value),
    "DELETE": lambda api, value: api.delete_group(value),
    "DELETE member": lambda api, value: api.remove_group_member(value, "u1"),
}


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R015")
@pytest.mark.parametrize("value", BENT)
@pytest.mark.parametrize("call", CALLS)
def test_an_id_that_bends_the_path_sends_nothing(recorded_api, call, value) -> None:
    api, recorder = recorded_api
    with pytest.raises(RefusalError) as refused:
        CALLS[call](api, value)
    assert refused.value.reason == "INVALID_ARGUMENT"
    assert recorder.requests == []


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R015")
@pytest.mark.parametrize(
    "value,sent",
    [
        ("00g1Ab", "00g1Ab"),
        ("ada.b@example.com", "ada.b%40example.com"),
        ("a+b", "a%2Bb"),
        ("u?activate=true#x", "u%3Factivate%3Dtrue%23x"),
        ("a..b", "a..b"),
    ],
)
def test_an_id_is_sent_as_one_segment(recorded_api, value, sent) -> None:
    api, recorder = recorded_api
    api.get_user(value)
    assert recorder.last.url.raw_path == f"/api/v1/users/{sent}".encode()


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R015")
def test_the_served_delete_refuses_the_id_of_another_object(monkeypatch) -> None:
    sent: list[str] = []

    def request(self, method, url, **kwargs):
        sent.append(f"{method} {url}")
        return httpx.Response(204)

    monkeypatch.setenv("OKTA_ORG_URL", "https://example.okta.com")
    monkeypatch.setenv("OKTA_API_TOKEN", "test")
    monkeypatch.setattr(ApiClientBase, "_request_raw", request)

    async def delete(group_id: str):
        async with Client(build_server("okta_agent", command_args=[])[1]) as client:
            return await client.call_tool(
                "okta_delete_group",
                {"group_id": group_id, "confirm": True},
                raise_on_error=False,
                meta={APPROVAL_META_KEY: "approval:1"},
            )

    reply = asyncio.run(delete("../users/u1"))
    assert reply.is_error and "dot segment" in reply.content[0].text
    assert sent == []
    assert not asyncio.run(delete("g1")).is_error
    assert sent == ["DELETE /api/v1/groups/g1"]


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R015")
def test_every_address_with_an_id_is_built_in_one_place() -> None:
    root = Path(okta_agent.__file__).parent
    found = [
        f"{file.name}:{node.lineno}"
        for file in sorted(root.rglob("*.py"))
        for node in ast.walk(ast.parse(file.read_text()))
        if isinstance(node, ast.JoinedStr)
        and any(
            isinstance(part, ast.Constant) and "/api/v1" in str(part.value)
            for part in node.values
        )
    ]
    assert found == []
