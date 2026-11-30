"""HA Secure Space — manage private GitHub repositories in Home Assistant."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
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
)
from .coordinator import SecureSpaceCoordinator
from .github import GitHubClient
from .panel import async_remove_panel, async_setup_panel
from .services import async_register_services, async_unregister_services
from .store import RepositoryStore
from .websocket import async_register_websocket_commands

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["update"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    token: str | None = entry.data.get(CONF_GITHUB_TOKEN)
    repos: list[dict] = entry.data.get(CONF_REPOS, [])
    scan_hours: int = int(
        entry.data.get(CONF_SCAN_INTERVAL_HOURS, DEFAULT_SCAN_INTERVAL_HOURS)
    )
    include_pre: bool = bool(
        entry.data.get(CONF_INCLUDE_PRERELEASES, DEFAULT_INCLUDE_PRERELEASES)
    )

    session = async_get_clientsession(hass)
    github = GitHubClient(token=token, session=session)

    store = RepositoryStore(hass)
    await store.async_load()

    coordinator = SecureSpaceCoordinator(
        hass,
        repos,
        github,
        store,
        scan_interval_hours=scan_hours,
        include_prereleases=include_pre,
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "coordinator": coordinator,
        "github": github,
        "store": store,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_register_services(hass)
    async_register_websocket_commands(hass)
    await async_setup_panel(hass)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)

    if not hass.data.get(DOMAIN):
        async_unregister_services(hass)
        await async_remove_panel(hass)

    return unload_ok
