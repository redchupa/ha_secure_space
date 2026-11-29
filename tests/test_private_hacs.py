"""Unit tests for Private HACS v2.0.0."""
from __future__ import annotations

import ast
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

ROOT = Path(__file__).resolve().parent.parent
COMP_DIR = ROOT / "custom_components" / "private_hacs"


def test_manifest_and_translations_parity() -> None:
    manifest = json.loads((COMP_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["domain"] == "private_hacs"
    assert manifest["name"] == "HACS Secure Space"
    assert manifest["version"] == "2.0.1"
    assert manifest["config_flow"] is True
    for dep in ("frontend", "http", "panel_custom", "websocket_api"):
        assert dep in manifest["dependencies"]

    strings = json.loads((COMP_DIR / "strings.json").read_text(encoding="utf-8"))
    en = json.loads((COMP_DIR / "translations" / "en.json").read_text(encoding="utf-8"))
    ko = json.loads((COMP_DIR / "translations" / "ko.json").read_text(encoding="utf-8"))

    assert strings == en
    assert set(ko.keys()) == set(en.keys())
    assert set(ko["config"]["step"]["user"]["data"].keys()) == set(
        en["config"]["step"]["user"]["data"].keys()
    )
    assert set(ko["options"]["step"]["init"]["data"].keys()) == set(
        en["options"]["step"]["init"]["data"].keys()
    )


def test_config_flow_uses_password_selector_and_no_prefilled_secret() -> None:
    src = (COMP_DIR / "config_flow.py").read_text(encoding="utf-8")
    assert "TextSelectorType.PASSWORD" in src
    assert "default=current_token" not in src
    # Ensure no bare str field for CONF_GITHUB_TOKEN
    assert "vol.Optional(CONF_GITHUB_TOKEN, default=" not in src
    ast.parse(src)


def test_no_external_cdn_downloads() -> None:
    panel_py = (COMP_DIR / "panel.py").read_text(encoding="utf-8")
    panel_html = (COMP_DIR / "frontend" / "panel.html").read_text(encoding="utf-8")
    assert "jsdelivr" not in panel_py
    assert "jsdelivr" not in panel_html
    assert "marked.min.js" not in panel_py
    assert "marked.min.js" not in panel_html
    # Collapsible guide & settings modal present
    assert 'id="guideCard"' in panel_html
    assert 'id="settingsModal"' in panel_html
    assert 'id="versionsModal"' in panel_html
    assert 'id="restartBanner"' in panel_html


def test_brand_assets_exist_and_valid_rgba() -> None:
    from PIL import Image

    for fname, expected in [
        ("icon.png", (256, 256)),
        ("icon@2x.png", (512, 512)),
    ]:
        p = COMP_DIR / "brand" / fname
        assert p.is_file(), f"Missing {p}"
        with Image.open(p) as im:
            assert im.size == expected
            assert im.mode == "RGBA"

    logo = COMP_DIR / "brand" / "logo.png"
    assert logo.is_file()
    with Image.open(logo) as im:
        assert im.height == 256
        assert im.mode == "RGBA"


def test_all_python_modules_compile() -> None:
    for py_file in COMP_DIR.glob("*.py"):
        ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))


@pytest.mark.asyncio
async def test_github_client_rate_limit_and_token_status() -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location("ph_github", COMP_DIR / "github.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)

    class _FakeResp:
        def __init__(self, status: int, payload: dict, headers: dict | None = None):
            self.status = status
            self._payload = payload
            self.headers = headers or {}

        async def json(self):
            return self._payload

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

    session = MagicMock()
    session.get = MagicMock(
        return_value=_FakeResp(
            200,
            {"login": "redchupa", "name": "Redchupa"},
            {
                "X-RateLimit-Remaining": "4990",
                "X-RateLimit-Limit": "5000",
                "X-RateLimit-Reset": "1700000000",
                "X-OAuth-Scopes": "repo",
            },
        )
    )

    client = mod.GitHubClient(token="ghp_test", session=session)
    status = await client.get_token_status()
    assert status["configured"] is True
    assert status["valid"] is True
    assert status["login"] == "redchupa"
    assert status["rate_limit_remaining"] == 4990
    assert status["rate_limit_limit"] == 5000
    assert status["scopes"] == ["repo"]
