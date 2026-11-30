"""WebSocket API commands for the HA Secure Space sidebar panel."""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.http.auth import async_sign_path
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_GITHUB_TOKEN,
    CONF_INCLUDE_PRERELEASES,
    CONF_REPOS,
    CONF_SCAN_INTERVAL_HOURS,
    DEFAULT_INCLUDE_PRERELEASES,
    DEFAULT_SCAN_INTERVAL_HOURS,
    DOMAIN,
    VALID_SCAN_INTERVALS,
    VERSION,
)
from .github import GitHubClient
from .services import (
    _do_add_repo,
    _do_install,
    _do_update_all,
    _get_entry,
    _get_entry_data,
)

_LOGGER = logging.getLogger(__name__)


def async_register_websocket_commands(hass: HomeAssistant) -> None:
    """Register admin-only WebSocket commands for HA Secure Space."""
    websocket_api.async_register_command(hass, ws_get_state)
    websocket_api.async_register_command(hass, ws_get_token_status)
    websocket_api.async_register_command(hass, ws_save_settings)
    websocket_api.async_register_command(hass, ws_discover_repos)
    websocket_api.async_register_command(hass, ws_list_versions)
    websocket_api.async_register_command(hass, ws_install_version)
    websocket_api.async_register_command(hass, ws_update_all)
    websocket_api.async_register_command(hass, ws_export_repos)
    websocket_api.async_register_command(hass, ws_import_repos)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_state"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_get_state(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return full repository state, settings, and pending restart info."""
    entry = _get_entry(hass)
    ed = _get_entry_data(hass)
    if entry is None or ed is None:
        connection.send_error(msg["id"], "not_loaded", "HA Secure Space is not loaded.")
        return

    coordinator = ed["coordinator"]
    github: GitHubClient = ed["github"]
    coord_data = coordinator.data or {}

    repos_out: list[dict[str, Any]] = []
    for cfg in entry.data.get(CONF_REPOS, []):
        cid = cfg["component_id"]
        info = coord_data.get(cid) or {}
        latest = info.get("latest") or {}
        repos_out.append({
            "component_id": cid,
            "repo": cfg["repo"],
            "name": cfg.get("name", cfg["repo"]),
            "branch": cfg.get("branch", "main"),
            "installed_version": info.get("installed_version"),
            "installed_commit_sha": info.get("installed_commit_sha"),
            "latest_version": latest.get("version"),
            "latest_type": latest.get("type"),
            "release_url": latest.get("release_url"),
            "release_summary": latest.get("release_summary"),
            "release_notes": latest.get("release_notes"),
            "prerelease": bool(latest.get("prerelease", False)),
            "published_at": latest.get("published_at"),
            "has_update": bool(info.get("has_update", False)),
            "is_installed": bool(info.get("is_installed", False)),
            "has_icon": bool(info.get("has_icon", False)),
            "icon_url": (
                async_sign_path(
                    hass,
                    f"/api/ha_secure_space/icons/{cid}",
                    timedelta(minutes=5),
                )
                if info.get("has_icon", False)
                else None
            ),
            "pending_restart": bool(info.get("pending_restart", False)),
            "version_source": info.get("version_source", "none"),
            "error": info.get("error"),
        })

    connection.send_result(
        msg["id"],
        {
            "version": VERSION,
            "repos": repos_out,
            "pending_restart_ids": sorted(coordinator.pending_restart_ids),
            "settings": {
                "token_configured": github.has_token,
                "scan_interval_hours": int(
                    entry.data.get(CONF_SCAN_INTERVAL_HOURS, DEFAULT_SCAN_INTERVAL_HOURS)
                ),
                "include_prereleases": bool(
                    entry.data.get(CONF_INCLUDE_PRERELEASES, DEFAULT_INCLUDE_PRERELEASES)
                ),
                "rate_limit_remaining": github.rate_limit_remaining,
                "rate_limit_limit": github.rate_limit_limit,
                "rate_limit_reset": github.rate_limit_reset,
            },
        },
    )


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/get_token_status"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_get_token_status(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Query live GitHub account identity, token validity, and rate limit."""
    ed = _get_entry_data(hass)
    if ed is None:
        connection.send_error(msg["id"], "not_loaded", "HA Secure Space is not loaded.")
        return
    status = await ed["github"].get_token_status()
    connection.send_result(msg["id"], status)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/save_settings",
        vol.Optional("github_token"): str,
        vol.Optional("clear_token", default=False): bool,
        vol.Optional("scan_interval_hours"): int,
        vol.Optional("include_prereleases"): bool,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save_settings(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Save HA Secure Space configuration directly from the sidebar panel."""
    entry = _get_entry(hass)
    ed = _get_entry_data(hass)
    if entry is None or ed is None:
        connection.send_error(msg["id"], "not_loaded", "HA Secure Space is not loaded.")
        return

    new_token = (msg.get("github_token") or "").strip()
    clear_token = bool(msg.get("clear_token", False))
    scan_hours = msg.get(
        "scan_interval_hours",
        int(entry.data.get(CONF_SCAN_INTERVAL_HOURS, DEFAULT_SCAN_INTERVAL_HOURS)),
    )
    if scan_hours not in VALID_SCAN_INTERVALS:
        connection.send_error(
            msg["id"], "invalid_interval", f"Unsupported scan interval: {scan_hours}"
        )
        return

    include_pre = bool(
        msg.get(
            "include_prereleases",
            entry.data.get(CONF_INCLUDE_PRERELEASES, DEFAULT_INCLUDE_PRERELEASES),
        )
    )

    if clear_token:
        final_token = None
    elif new_token:
        session = async_get_clientsession(hass)
        test_client = GitHubClient(token=new_token, session=session)
        if not await test_client.validate_token():
            connection.send_error(
                msg["id"], "invalid_token", "GitHub Personal Access Token is invalid."
            )
            return
        final_token = new_token
    else:
        final_token = entry.data.get(CONF_GITHUB_TOKEN)

    hass.config_entries.async_update_entry(
        entry,
        data={
            **entry.data,
            CONF_GITHUB_TOKEN: final_token,
            CONF_SCAN_INTERVAL_HOURS: scan_hours,
            CONF_INCLUDE_PRERELEASES: include_pre,
        },
    )

    ed["github"].set_token(final_token)
    ed["coordinator"].apply_settings(scan_hours, include_pre)
    await ed["coordinator"].async_request_refresh()

    token_status = await ed["github"].get_token_status()
    connection.send_result(
        msg["id"],
        {
            "ok": True,
            "token_status": token_status,
            "scan_interval_hours": scan_hours,
            "include_prereleases": include_pre,
        },
    )


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/discover_repos"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_discover_repos(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Scan user's private GitHub repositories containing custom_components/."""
    entry = _get_entry(hass)
    ed = _get_entry_data(hass)
    if entry is None or ed is None:
        connection.send_error(msg["id"], "not_loaded", "HA Secure Space is not loaded.")
        return

    github: GitHubClient = ed["github"]
    if not github.has_token:
        connection.send_error(
            msg["id"],
            "no_token",
            "Configure a GitHub Personal Access Token first to scan private repositories.",
        )
        return

    try:
        candidates = await github.discover_private_ha_repos()
    except Exception as err:
        connection.send_error(msg["id"], "discover_failed", str(err))
        return

    registered_repos = {r["repo"].lower() for r in entry.data.get(CONF_REPOS, [])}
    registered_cids = {r["component_id"] for r in entry.data.get(CONF_REPOS, [])}

    for item in candidates:
        item["already_registered"] = (
            item["repo"].lower() in registered_repos
            or any(cid in registered_cids for cid in item["component_ids"])
        )

    connection.send_result(msg["id"], {"repos": candidates})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/list_versions",
        vol.Required("component_id"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_list_versions(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List available releases, tags, and branch HEAD for a registered component."""
    entry = _get_entry(hass)
    ed = _get_entry_data(hass)
    if entry is None or ed is None:
        connection.send_error(msg["id"], "not_loaded", "HA Secure Space is not loaded.")
        return

    cid = msg["component_id"]
    repo_cfg = next(
        (r for r in entry.data.get(CONF_REPOS, []) if r["component_id"] == cid),
        None,
    )
    if repo_cfg is None:
        connection.send_error(msg["id"], "not_found", f"Unknown component: {cid}")
        return

    include_pre = bool(
        entry.data.get(CONF_INCLUDE_PRERELEASES, DEFAULT_INCLUDE_PRERELEASES)
    )
    try:
        versions = await ed["github"].list_versions(
            repo_cfg["repo"],
            branch=repo_cfg.get("branch", "main"),
            include_prereleases=include_pre,
        )
    except Exception as err:
        connection.send_error(msg["id"], "list_failed", str(err))
        return

    connection.send_result(
        msg["id"],
        {
            "component_id": cid,
            "repo": repo_cfg["repo"],
            "name": repo_cfg.get("name", repo_cfg["repo"]),
            "versions": versions,
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/install_version",
        vol.Required("component_id"): str,
        vol.Optional("version"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_install_version(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Install a specific version/ref (or latest) for a component."""
    try:
        await _do_install(
            hass, msg["component_id"], version=msg.get("version") or None
        )
    except Exception as err:
        connection.send_error(msg["id"], "install_failed", str(err))
        return
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/update_all"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_update_all(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Update all components that have pending updates."""
    try:
        result = await _do_update_all(hass)
    except Exception as err:
        connection.send_error(msg["id"], "update_all_failed", str(err))
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/export_repos"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_export_repos(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Export registered repository list as portable JSON (no secrets)."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HA Secure Space is not loaded.")
        return

    connection.send_result(
        msg["id"],
        {
            "schema_version": 1,
            "repositories": list(entry.data.get(CONF_REPOS, [])),
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/import_repos",
        vol.Required("repositories"): list,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_import_repos(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Import repository list from backup JSON (skips duplicates)."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HA Secure Space is not loaded.")
        return

    existing_cids = {r["component_id"] for r in entry.data.get(CONF_REPOS, [])}
    added: list[str] = []
    skipped: list[str] = []

    for item in msg["repositories"]:
        if not isinstance(item, dict):
            continue
        repo = str(item.get("repo", "")).strip()
        cid = str(item.get("component_id", "")).strip()
        name = str(item.get("name") or repo).strip()
        branch = str(item.get("branch") or "main").strip()
        if not repo or not cid:
            continue
        if cid in existing_cids:
            skipped.append(cid)
            continue
        try:
            await _do_add_repo(hass, repo=repo, name=name, component_id=cid, branch=branch)
            existing_cids.add(cid)
            added.append(cid)
        except Exception as err:
            _LOGGER.warning("Import skipped %s: %s", cid, err)
            skipped.append(cid)

    connection.send_result(msg["id"], {"added": added, "skipped": skipped})
