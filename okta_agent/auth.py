"""CONCEPT:OK-OS.identity.okta Okta credentials loader and client builder.

Builds an authenticated :class:`okta_agent.api_client.Api` from the
environment. Two auth modes (in precedence order):

1. **SSWS API token** — ``OKTA_API_TOKEN``
   (https://developer.okta.com/docs/guides/create-an-api-token/main/)
2. **OAuth2 private-key-JWT** for Okta API scopes against the org
   authorization server — ``OKTA_CLIENT_ID`` + ``OKTA_PRIVATE_KEY`` (PEM
   string) or ``OKTA_PRIVATE_KEY_FILE`` (PEM path), scopes from
   ``OKTA_SCOPES`` (space-separated)
   (https://developer.okta.com/docs/guides/implement-oauth-for-okta/main/)

Other knobs: ``OKTA_ORG_URL`` (e.g. ``https://acme.okta.com``),
``OKTA_TLS_PROFILE`` / ``OKTA_TLS_PROFILE_REF``, ``OKTA_MAX_RETRIES`` and
``OKTA_BACKOFF_CAP_SECONDS``
(429 backoff). Destructive operations use the SDK's single declaration and guard
(``SCION_ALLOW_DESTRUCTIVE`` for unattended use).

Fail-closed credentials: when no credential is configured, ``get_client``
refuses with ``OKTA_CREDENTIAL_REQUIRED`` (a
``scion_sdk.exceptions.LoginRequiredError``). The operator may explicitly enable
the local-development opt-out with ``OKTA_ALLOW_UNAUTHENTICATED`` (accepts
``1``, ``true``, ``yes``; default ``false``), which warns and proceeds with
``NoCredential``. The opt-out is for local development only.
"""

import logging
import os

from scion_sdk.config import setting
from scion_sdk.exceptions import LoginRequiredError
from scion_sdk.tls.resolve import resolve_tls_profile

from okta_agent.api.api_client_base import (
    DEFAULT_BACKOFF_CAP,
    DEFAULT_MAX_RETRIES,
)
from okta_agent.api.credentials import NoCredential, PrivateKeyJwt, SswsToken
from okta_agent.api_client import Api

logger = logging.getLogger(__name__)

DEFAULT_SCOPES = "okta.users.read okta.groups.read okta.apps.read"


def _load_private_key() -> str | None:
    """Read the private key from OKTA_PRIVATE_KEY or OKTA_PRIVATE_KEY_FILE."""
    pem = setting("OKTA_PRIVATE_KEY", "")
    if pem:
        return pem
    path = setting("OKTA_PRIVATE_KEY_FILE", "")
    if path and os.path.exists(path):
        with open(path) as handle:
            return handle.read()
    return None


def get_client() -> Api:
    """Get an authenticated Okta Management API client from the environment."""
    org_url = setting("OKTA_ORG_URL", "") or setting("OKTA_AGENT_BASE_URL", "")
    if not org_url:
        # Default fallback for testing
        org_url = "https://localhost"

    tls_profile = resolve_tls_profile(
        "okta",
        profile_name=setting("OKTA_TLS_PROFILE", "") or None,
        profile_ref=setting("OKTA_TLS_PROFILE_REF", "") or None,
    )
    max_retries = setting("OKTA_MAX_RETRIES", DEFAULT_MAX_RETRIES)
    backoff_cap = setting("OKTA_BACKOFF_CAP_SECONDS", DEFAULT_BACKOFF_CAP)

    api_token = setting("OKTA_API_TOKEN", "")
    client_id = setting("OKTA_CLIENT_ID", "")
    private_key = _load_private_key()

    credential: SswsToken | PrivateKeyJwt | NoCredential
    if api_token:
        credential = SswsToken(api_token)
    elif client_id and private_key:
        credential = PrivateKeyJwt(
            org_url=org_url,
            client_id=client_id,
            private_key_pem=private_key,
            scopes=setting("OKTA_SCOPES", DEFAULT_SCOPES).split(),
            kid=setting("OKTA_KEY_ID", "") or None,
            tls_profile=tls_profile,
        )
    elif setting("OKTA_ALLOW_UNAUTHENTICATED", False):
        # Explicit local-development opt-out: warn once and proceed
        # unauthenticated rather than refusing.
        logger.warning(
            "No Okta credentials configured (OKTA_API_TOKEN or "
            "OKTA_CLIENT_ID + OKTA_PRIVATE_KEY[_FILE]); requests will be "
            "unauthenticated. This is only for local development — set "
            "OKTA_ALLOW_UNAUTHENTICATED to false (or unset) elsewhere."
        )
        credential = NoCredential()
    else:
        # Fail-closed: a missing credential refuses client construction by
        # default. The operator must explicitly enable the local-development
        # opt-out (OKTA_ALLOW_UNAUTHENTICATED) to proceed unauthenticated.
        raise LoginRequiredError(
            "OKTA_CREDENTIAL_REQUIRED: configure OKTA_API_TOKEN or "
            "OKTA_CLIENT_ID + OKTA_PRIVATE_KEY[_FILE], or set "
            "OKTA_ALLOW_UNAUTHENTICATED for local development only."
        )

    return Api(
        org_url=org_url,
        credential=credential,
        tls_profile=tls_profile,
        max_retries=max_retries,
        backoff_cap=backoff_cap,
    )
