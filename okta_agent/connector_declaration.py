"""What Okta provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Look up and manage the people, groups, applications and policies in an Okta org, "
        "with every destructive call refused until you confirm it."
    ),
    asks=(
        "Which users are locked out or suspended right now?",
        "Add jane.doe to the Engineering group and assign her the Salesforce app.",
        "Show the last 50 failed sign-in events from the system log.",
    ),
    example=ProfileExample(
        tool="okta_list_users",
        arguments={"q": "jane"},
        text="Returns users whose name or login starts with jane; nothing in the org changes.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Users",
            can_do="Find, read, create and update users, and activate, deactivate, suspend, unsuspend or unlock them.",
            tools=(
                "okta_list_users",
                "okta_search_users",
                "okta_get_user",
                "okta_create_user",
                "okta_update_user",
                "okta_activate_user",
                "okta_deactivate_user",
                "okta_suspend_user",
                "okta_unsuspend_user",
                "okta_unlock_user",
            ),
        ),
        ProfilePurpose(
            purpose="Sign-in security",
            can_do="Revoke a user's sessions, expire or reset a password, and list a user's MFA factors.",
            tools=(
                "okta_clear_user_sessions",
                "okta_expire_password",
                "okta_reset_password",
                "okta_list_user_factors",
            ),
        ),
        ProfilePurpose(
            purpose="Groups",
            can_do="Find, read, create, rename and delete groups, and manage who is in them.",
            tools=(
                "okta_list_groups",
                "okta_search_groups",
                "okta_get_group",
                "okta_create_group",
                "okta_update_group",
                "okta_delete_group",
                "okta_list_group_members",
                "okta_add_group_member",
                "okta_remove_group_member",
                "okta_list_user_groups",
            ),
        ),
        ProfilePurpose(
            purpose="Group rules",
            can_do="List, create, activate and deactivate rules that put users into groups automatically.",
            tools=(
                "okta_list_group_rules",
                "okta_create_group_rule",
                "okta_activate_group_rule",
                "okta_deactivate_group_rule",
            ),
        ),
        ProfilePurpose(
            purpose="Applications",
            can_do="Find, read, create, update, activate and deactivate applications, and assign or remove users and groups.",
            tools=(
                "okta_list_apps",
                "okta_get_app",
                "okta_create_app",
                "okta_update_app",
                "okta_activate_app",
                "okta_deactivate_app",
                "okta_list_app_users",
                "okta_list_app_groups",
                "okta_list_user_apps",
                "okta_assign_user_to_app",
                "okta_assign_group_to_app",
                "okta_unassign_user_from_app",
                "okta_unassign_group_from_app",
            ),
        ),
        ProfilePurpose(
            purpose="Policies",
            can_do="List and read policies and their rules, and activate or deactivate them.",
            tools=(
                "okta_list_policies",
                "okta_get_policy",
                "okta_list_policy_rules",
                "okta_activate_policy",
                "okta_deactivate_policy",
                "okta_activate_policy_rule",
                "okta_deactivate_policy_rule",
            ),
        ),
        ProfilePurpose(
            purpose="Org and audit",
            can_do="Read the org settings, the audit log, authenticators, authorization servers, network zones and MFA factor settings.",
            tools=(
                "okta_get_org",
                "okta_get_system_log",
                "okta_list_authenticators",
                "okta_list_authorization_servers",
                "okta_list_network_zones",
                "okta_list_org_factors",
            ),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load Okta users, groups and applications into the knowledge graph as typed nodes.",
            tools=("okta_ingest_*",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="OKTA_ORG_URL",
            required=True,
            meaning="Your Okta org URL, without a trailing slash.",
            example="https://example.okta.com",
        ),
        ProfileSetting(
            name="OKTA_API_TOKEN",
            required=False,
            meaning="An API token; one of the two ways to sign in, and it wins if both are set.",
            example="<your-api-token>",
        ),
        ProfileSetting(
            name="OKTA_CLIENT_ID",
            required=False,
            meaning="Client id of a service app, the other way to sign in (used with a private key).",
            example="0oa1abcd2EFGH3ijk4l5",
        ),
        ProfileSetting(
            name="OKTA_PRIVATE_KEY_FILE",
            required=False,
            meaning="Path to the PEM private key of that service app (OKTA_PRIVATE_KEY takes the key inline).",
            example="/path/to/okta-key.pem",
        ),
        ProfileSetting(
            name="OKTA_SCOPES",
            required=False,
            meaning="OAuth scopes requested when signing in with the service app.",
            example="okta.users.read okta.groups.read",
        ),
    ),
)

DECLARATION = ConnectorDeclaration(
    title="Okta",
    profile=PROFILE,
    capabilities=(CapabilityClaim(id="identity", tool="okta_get_user"),),
    dashboard=DashboardCard(
        widget_type="okta",
        name="Okta",
        category="Security",
        icon="key-round",
        env_prefix="OKTA",
    ),
)
