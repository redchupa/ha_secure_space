"""Custom panel registration for HA Secure Space (zero external CDN dependencies)."""
from __future__ import annotations

import logging
import os
import re
import time
from pathlib import Path

from aiohttp import web

from homeassistant.components.frontend import async_remove_panel as frontend_remove_panel
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.components.http.decorators import require_admin
from homeassistant.components.panel_custom import async_register_panel
from homeassistant.core import HomeAssistant

from .const import (
    COMPONENT_ID_PATTERN,
    CONF_REPOS,
    DOMAIN,
    PANEL_ICON,
    PANEL_TITLE,
    PANEL_URL,
)

_LOGGER = logging.getLogger(__name__)

_REGISTERED_HASS_IDS: set[int] = set()


class ComponentIconView(HomeAssistantView):
    """Serve only registered component icons to administrators."""

    url = "/api/ha_secure_space/icons/{component_id}"
    name = "api:ha_secure_space:icons"
    requires_auth = True

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    @require_admin
    async def get(self, request: web.Request, component_id: str) -> web.FileResponse:
        if not re.fullmatch(COMPONENT_ID_PATTERN, component_id):
            raise web.HTTPNotFound

        entries = self.hass.config_entries.async_entries(DOMAIN)
        if not entries or component_id not in {
            repo["component_id"] for repo in entries[0].data.get(CONF_REPOS, [])
        }:
            raise web.HTTPNotFound

        icon_path = Path(
            self.hass.config.path(
                "custom_components", component_id, "brand", "icon.png"
            )
        )
        if not await self.hass.async_add_executor_job(icon_path.is_file):
            raise web.HTTPNotFound
        return web.FileResponse(icon_path, headers={"Cache-Control": "no-store"})

_PANEL_JS = r"""
if (!customElements.get('ha-secure-space-panel')) {
  customElements.define('ha-secure-space-panel', class extends HTMLElement {
    connectedCallback() {
      if (this._initialized) return;
      this._initialized = true;
      this.style.cssText = 'display:block;width:100%;height:100%;overflow:auto;';
      this._loadHTML();
    }
    set hass(hass) {
      this._hass = hass;
      window.__haSecureSpaceHass = hass;
      if (!this._tokenSent && hass && hass.auth && hass.auth.data && hass.auth.data.access_token) {
        this._tokenSent = true;
        if (this._resolveToken) this._resolveToken(hass.auth.data.access_token);
      }
      if (typeof window.__haSecureSpaceOnHassUpdate === 'function') {
        window.__haSecureSpaceOnHassUpdate(hass);
      }
    }
    async _loadHTML() {
      try {
        const resp = await fetch('/ha_secure_space_panel/panel.html?t=' + Date.now());
        if (!resp.ok) throw new Error('panel.html fetch failed');
        const html = await resp.text();
        const self = this;
        window.__haSecureSpaceGetToken = function() {
          return new Promise(function(resolve, reject) {
            if (self._hass && self._hass.auth && self._hass.auth.data && self._hass.auth.data.access_token) {
              resolve(self._hass.auth.data.access_token);
            } else {
              self._resolveToken = resolve;
              setTimeout(() => reject(new Error('timeout')), 5000);
            }
          });
        };
        const styleMatch = html.match(/<style>([\s\S]*?)<\/style>/);
        if (styleMatch) {
          const style = document.createElement('style');
          style.textContent = styleMatch[1];
          this.appendChild(style);
        }
        const bodyMatch = html.match(/<body[^>]*>([\s\S]*?)<\/body>/);
        if (bodyMatch) {
          const div = document.createElement('div');
          div.innerHTML = bodyMatch[1].replace(/<script[\s\S]*?<\/script>/gi, '');
          this.appendChild(div);
        }
        window.__haSecureSpacePanel = this;
        if (!window.__haSecureSpaceScriptLoaded) {
          window.__haSecureSpaceScriptLoaded = true;
          const scriptRe = /<script\b([^>]*)>([\s\S]*?)<\/script>/gi;
          let m;
          while ((m = scriptRe.exec(html)) !== null) {
            const attrs = m[1];
            const content = m[2];
            const script = document.createElement('script');
            const srcMatch = attrs.match(/src=["']([^"']+)["']/);
            if (srcMatch) {
              script.src = srcMatch[1];
            } else {
              script.textContent = content;
            }
            document.head.appendChild(script);
          }
        } else {
          setTimeout(() => {
            if (typeof window.__haSecureSpaceInit === 'function') {
              window.__haSecureSpaceInit();
            }
          }, 80);
        }
      } catch(err) {
        this.innerHTML = '<p style="color:#ef4444;padding:24px">Failed to load HA Secure Space panel: ' + err.message + '</p>';
      }
    }
  });
}
"""


def _write_panel_js_sync(js_dir: str, path: str) -> None:
    os.makedirs(js_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(_PANEL_JS)


async def async_setup_panel(hass: HomeAssistant) -> None:
    hass_id = id(hass)
    if hass_id in _REGISTERED_HASS_IDS:
        return

    panel_dir = os.path.join(os.path.dirname(__file__), "frontend")
    js_dir = os.path.join(panel_dir, "js")

    await hass.async_add_executor_job(
        _write_panel_js_sync, js_dir, os.path.join(js_dir, "panel.js")
    )

    await hass.http.async_register_static_paths(
        [
            StaticPathConfig("/ha_secure_space_panel", panel_dir, False),
            StaticPathConfig("/ha_secure_space_panel/js", js_dir, False),
        ]
    )

    hass.http.register_view(ComponentIconView(hass))

    await async_register_panel(
        hass,
        webcomponent_name="ha-secure-space-panel",
        sidebar_title=PANEL_TITLE,
        sidebar_icon=PANEL_ICON,
        frontend_url_path=PANEL_URL,
        js_url=f"/ha_secure_space_panel/js/panel.js?t={int(time.time())}",
        require_admin=True,
    )

    _REGISTERED_HASS_IDS.add(hass_id)


async def async_remove_panel(hass: HomeAssistant) -> None:
    hass_id = id(hass)
    if hass_id not in _REGISTERED_HASS_IDS:
        return
    frontend_remove_panel(hass, PANEL_URL)
    _REGISTERED_HASS_IDS.discard(hass_id)
