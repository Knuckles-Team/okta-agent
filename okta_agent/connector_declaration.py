"""What Okta provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration(
    title="Okta",
    capabilities=(CapabilityClaim(id="identity", tool="okta_get_user"),),
    dashboard=DashboardCard(
        widget_type="okta",
        name="Okta",
        category="Security",
        icon="key-round",
        env_prefix="OKTA",
    ),
)
