"""Config flow and Options flow for Private HACS."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import (
    CONF_CLEAR_TOKEN,
    CONF_GITHUB_TOKEN,
    CONF_INCLUDE_PRERELEASES,
    CONF_REPOS,
    CONF_SCAN_INTERVAL_HOURS,
    DEFAULT_INCLUDE_PRERELEASES,
    DEFAULT_SCAN_INTERVAL_HOURS,
    DOMAIN,
)
from .github import GitHubClient

_LOGGER = logging.getLogger(__name__)

_PASSWORD_SELECTOR = TextSelector(
    TextSelectorConfig(type=TextSelectorType.PASSWORD)
)

_SCAN_INTERVAL_SELECTOR = SelectSelector(
    SelectSelectorConfig(
        options=[
            SelectOptionDict(value="1", label="1h"),
            SelectOptionDict(value="6", label="6h"),
            SelectOptionDict(value="12", label="12h"),
            SelectOptionDict(value="24", label="24h"),
            SelectOptionDict(value="0", label="manual"),
        ],
        mode=SelectSelectorMode.DROPDOWN,
        translation_key="scan_interval_hours",
    )
)


class PrivateHacsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Initial setup flow for Private HACS."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            token = (user_input.get(CONF_GITHUB_TOKEN) or "").strip()
            scan_hours = int(
                user_input.get(CONF_SCAN_INTERVAL_HOURS, DEFAULT_SCAN_INTERVAL_HOURS)
            )
            include_pre = bool(
                user_input.get(CONF_INCLUDE_PRERELEASES, DEFAULT_INCLUDE_PRERELEASES)
            )

            if token:
                session = async_get_clientsession(self.hass)
                client = GitHubClient(token=token, session=session)
                if not await client.validate_token():
                    errors[CONF_GITHUB_TOKEN] = "invalid_token"

            if not errors:
                await self.async_set_unique_id(DOMAIN)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="HACS Secure Space",
                    data={
                        CONF_GITHUB_TOKEN: token or None,
                        CONF_REPOS: [],
                        CONF_SCAN_INTERVAL_HOURS: scan_hours,
                        CONF_INCLUDE_PRERELEASES: include_pre,
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_GITHUB_TOKEN): _PASSWORD_SELECTOR,
                    vol.Optional(
                        CONF_SCAN_INTERVAL_HOURS,
                        default=str(DEFAULT_SCAN_INTERVAL_HOURS),
                    ): _SCAN_INTERVAL_SELECTOR,
                    vol.Optional(
                        CONF_INCLUDE_PRERELEASES,
                        default=DEFAULT_INCLUDE_PRERELEASES,
                    ): BooleanSelector(),
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return PrivateHacsOptionsFlow(config_entry)


class PrivateHacsOptionsFlow(config_entries.OptionsFlow):
    """Options flow for Private HACS (never prefills stored PAT)."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}
        current_hours = int(
            self._entry.data.get(CONF_SCAN_INTERVAL_HOURS, DEFAULT_SCAN_INTERVAL_HOURS)
        )
        current_pre = bool(
            self._entry.data.get(CONF_INCLUDE_PRERELEASES, DEFAULT_INCLUDE_PRERELEASES)
        )

        if user_input is not None:
            new_token = (user_input.get(CONF_GITHUB_TOKEN) or "").strip()
            clear_token = bool(user_input.get(CONF_CLEAR_TOKEN, False))
            scan_hours = int(
                user_input.get(CONF_SCAN_INTERVAL_HOURS, current_hours)
            )
            include_pre = bool(
                user_input.get(CONF_INCLUDE_PRERELEASES, current_pre)
            )

            # Determine final token: clear_token overrides, else new_token if provided, else keep existing
            if clear_token:
                final_token = None
            elif new_token:
                session = async_get_clientsession(self.hass)
                client = GitHubClient(token=new_token, session=session)
                if not await client.validate_token():
                    errors[CONF_GITHUB_TOKEN] = "invalid_token"
                final_token = new_token
            else:
                final_token = self._entry.data.get(CONF_GITHUB_TOKEN)

            if not errors:
                self.hass.config_entries.async_update_entry(
                    self._entry,
                    data={
                        **self._entry.data,
                        CONF_GITHUB_TOKEN: final_token,
                        CONF_SCAN_INTERVAL_HOURS: scan_hours,
                        CONF_INCLUDE_PRERELEASES: include_pre,
                    },
                )
                # Apply live to running coordinator & GitHub client
                ed = self.hass.data.get(DOMAIN, {}).get(self._entry.entry_id)
                if ed:
                    ed["github"].set_token(final_token)
                    ed["coordinator"].apply_settings(scan_hours, include_pre)
                    await ed["coordinator"].async_request_refresh()
                return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_GITHUB_TOKEN): _PASSWORD_SELECTOR,
                    vol.Optional(CONF_CLEAR_TOKEN, default=False): BooleanSelector(),
                    vol.Optional(
                        CONF_SCAN_INTERVAL_HOURS,
                        default=str(current_hours),
                    ): _SCAN_INTERVAL_SELECTOR,
                    vol.Optional(
                        CONF_INCLUDE_PRERELEASES,
                        default=current_pre,
                    ): BooleanSelector(),
                }
            ),
            errors=errors,
        )
