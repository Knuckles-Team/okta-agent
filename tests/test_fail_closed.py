"""Fail-closed credential gate for the Okta client builder.

Row ``CONN-OKTA-AGENT-CONNECTOR-IDENTITY-R002``: a missing credential refuses
client construction with ``OKTA_CREDENTIAL_REQUIRED`` unless the operator
explicitly enables the local-development opt-out, which warns and proceeds
unauthenticated.
"""

import logging

import pytest
from scion_sdk.exceptions import LoginRequiredError

from okta_agent.api.credentials import NoCredential
from okta_agent.auth import get_client


@pytest.mark.spec("CONN-OKTA-AGENT-CONNECTOR-IDENTITY-R002")
def test_missing_credentials_refuse_unless_dev_opt_out(monkeypatch, caplog):
    # A missing credential refuses client construction by default.
    for key in ("OKTA_API_TOKEN", "OKTA_CLIENT_ID", "OKTA_PRIVATE_KEY",
                "OKTA_PRIVATE_KEY_FILE", "OKTA_ALLOW_UNAUTHENTICATED"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(LoginRequiredError, match="OKTA_CREDENTIAL_REQUIRED"):
        get_client()

    # The opt-out knob defaults to false: an explicit false still refuses.
    monkeypatch.setenv("OKTA_ALLOW_UNAUTHENTICATED", "false")
    with pytest.raises(LoginRequiredError, match="OKTA_CREDENTIAL_REQUIRED"):
        get_client()

    # An unrecognized value is not an opt-out: it refuses.
    monkeypatch.setenv("OKTA_ALLOW_UNAUTHENTICATED", "maybe")
    with pytest.raises(LoginRequiredError, match="OKTA_CREDENTIAL_REQUIRED"):
        get_client()

    # The explicit opt-out warns and proceeds unauthenticated. Each accepted
    # true token (1, true, yes) builds a NoCredential client.
    for token in ("1", "true", "yes"):
        monkeypatch.setenv("OKTA_ALLOW_UNAUTHENTICATED", token)
        with caplog.at_level(logging.WARNING, logger="okta_agent.auth"):
            client = get_client()
        assert isinstance(client.credential, NoCredential)
        assert "unauthenticated" in caplog.text
        caplog.clear()
