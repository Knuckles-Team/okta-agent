"""A call that replaces a whole object in Okta never drops a field in silence."""

import asyncio
import json

import httpx
import pytest
from scion_sdk.connector import build_server
from scion_sdk.exceptions import RefusalError

from tests.conftest import RequestRecorder, json_response

APP = {
    "id": "a1",
    "status": "ACTIVE",
    "label": "Portal",
    "signOnMode": "OPENID_CONNECT",
    "features": None,
    "settings": {"oauthClient": {"client_uri": "https://e.com", "logo_uri": "l"}},
    "_links": {"self": {}},
}
GROUP = {"id": "g1", "profile": {"name": "Eng", "description": "d", "costCentre": "7"}}
ASSIGNED = {"id": "g1", "priority": 3, "profile": {"role": "admin"}, "_links": {}}


def okta(make_api, current, status=200):
    """A client whose reads answer ``current``, with every request it sends."""
    recorder = RequestRecorder(
        lambda request: (
            json_response(current, status)
            if request.method == "GET"
            else json_response({})
        )
    )
    return make_api(recorder), recorder


def body_of(request: httpx.Request) -> dict:
    return json.loads(request.content)


def writes(recorder) -> list:
    return [request for request in recorder.requests if request.method != "GET"]


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R014")
@pytest.mark.parametrize(
    "current,call,named",
    [
        (GROUP, lambda api: api.update_group("g1", "Eng"), "description"),
        (GROUP, lambda api: api.update_group("g1", "Eng", "d"), "costCentre"),
        (APP, lambda api: api.update_app("a1", {"label": "New"}), "signOnMode"),
        (
            APP,
            lambda api: api.update_app(
                "a1",
                {
                    "label": "New",
                    "signOnMode": "OPENID_CONNECT",
                    "settings": {"oauthClient": {"client_uri": "https://e.com"}},
                },
            ),
            "settings.oauthClient.logo_uri",
        ),
        (ASSIGNED, lambda api: api.assign_group_to_app("a1", "g1"), "priority"),
        (
            ASSIGNED,
            lambda api: api.assign_group_to_app("a1", "g1", 3, {"team": "x"}),
            "profile.role",
        ),
    ],
)
def test_a_call_that_drops_a_field_is_refused(make_api, current, call, named) -> None:
    api, recorder = okta(make_api, current)
    with pytest.raises(RefusalError, match=f"replaces the whole.*{named}") as refused:
        call(api)
    assert refused.value.reason == "FIELDS_WOULD_BE_CLEARED"
    assert writes(recorder) == []


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R014")
def test_a_whole_object_is_sent_as_given(make_api) -> None:
    api, recorder = okta(make_api, APP)
    api.update_app("a1", {**APP, "label": "New"})
    assert body_of(writes(recorder)[0])["label"] == "New"
    cleared = {**APP, "settings": None}
    api.update_app("a1", cleared)
    assert body_of(writes(recorder)[1])["settings"] is None

    api, recorder = okta(make_api, GROUP)
    api.update_group("g1", "Eng", "", {"costCentre": "7"})
    profile = {"name": "Eng", "description": "", "costCentre": "7"}
    assert body_of(writes(recorder)[0]) == {"profile": profile}

    api, recorder = okta(make_api, ASSIGNED)
    api.assign_group_to_app("a1", "g1", 1, {"role": "user"})
    assert body_of(writes(recorder)[0]) == {"priority": 1, "profile": {"role": "user"}}


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R014")
def test_a_first_group_assignment_needs_no_field(make_api) -> None:
    api, recorder = okta(make_api, {}, status=404)
    api.assign_group_to_app("a1", "g1")
    assert body_of(writes(recorder)[0]) == {}


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-CONTENT-R014")
def test_the_description_says_first_that_creation_activates() -> None:
    server = build_server("okta_agent", command_args=[])[1]
    tools = {tool.name: tool for tool in asyncio.run(server.list_tools())}
    user = tools["okta_create_user"].description
    assert "activate the account at once" in user.splitlines()[0]
    assert "emails the user an activation link" in user
    app = tools["okta_create_app"].description
    assert "active at once" in app.splitlines()[0]
