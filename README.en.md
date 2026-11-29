# HA Secure Space

🇺🇸 **English (this page)** · 🇰🇷 [한국어 README](README.md)

[![HACS Validate](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml)
[![Hassfest](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml)
[![Tests](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/redchupa/ha_secure_space?label=release)](https://github.com/redchupa/ha_secure_space/releases)
[![License](https://img.shields.io/github/license/redchupa/ha_secure_space)](LICENSE)

> **Manage your own private GitHub custom integrations inside Home Assistant — just like HACS, with PAT authentication, auto-discovery, version rollback, and native `update.*` entities.**

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=redchupa&repository=ha_secure_space&category=integration)

---

## How It Differs from Standard HACS Marketplace

| Feature | Standard HACS Marketplace | HA Secure Space |
|---|---|---|
| **Repository Visibility** | Public repositories only | **Private** + Public repositories |
| **Primary Purpose** | Discover & install public community integrations | Manage personal, family, or internal private integrations |
| **Authentication** | GitHub OAuth (public read) | GitHub PAT (`repo` or Fine-grained `Contents: Read-only`) |
| **Repos Without Releases** | Release / tag focused | Tracks branch commit SHA & `manifest.json` version changes |

---

## Key Features (v2.2.0)

- **🧭 Collapsible Onboarding Guide**: Explains what the app does, how it differs from standard HACS, and a 3-step quickstart — folds away cleanly once read and remembers its state.
- **🌐 10-Language Support**: English, 한국어, 日本語, 中文, Deutsch, Français, Español, Português, Italiano, Nederlands (auto-detected from Home Assistant language + instant switcher + full native Config/Options Flow translations).
- **⚙️ Full Configuration & Settings**:
  - Password-masked GitHub PAT input (never prefilled in options), live `@account` verification, and real-time GitHub API Rate Limit gauge.
  - Configurable automatic update check interval (Manual / 1h / 6h / 12h / 24h) and Pre-release (beta) toggle.
  - 5 Themes (Auto HA Sync, Slate Dark, Clean Light, Midnight Indigo, Forest Teal) + Card / Compact list layout.
- **🔍 Auto-Discover Private Repositories**: Scans private repositories accessible by your PAT that contain `custom_components/` for 1-click registration.
- **📜 Version Picker, Rollback & Update All**: Preview release notes before updating, install or roll back to any release/tag/branch, or update all components at once.
- **🔁 Restart Banner & JSON Backup**: Shows a one-click Home Assistant restart banner when components change, plus JSON export/import for repository lists.
- **🛡️ Zero External CDN Dependencies**: Built-in XSS-safe Markdown renderer; your GitHub PAT never leaves your local Home Assistant instance.

---

## 3-Step Quick Start

### 1. Install via HACS
1. Click the **MY HACS** badge above, or add `https://github.com/redchupa/ha_secure_space` (Category: `Integration`) as a Custom Repository in HACS.
2. Download **HA Secure Space** and **restart Home Assistant**.

### 2. Create a GitHub PAT & Add Integration
1. In GitHub, open **Settings → Developer settings → Personal access tokens → Fine-grained tokens** and create a token:
   - **Repository access**: select the private repositories you want to manage
   - **Repository permissions**: `Contents: Read-only` (`Metadata: Read-only` is included automatically)
   - *(Or Classic token with `repo` scope)*
2. In Home Assistant, go to **Settings → Devices & Services → + Add Integration → `HA Secure Space`** and enter your PAT.

### 3. Add & Install Private Repositories
1. Open **HA Secure Space** from the Home Assistant sidebar.
2. Click **＋ Add Repo** to auto-discover your private repos with one click, or enter `owner/repo` manually.
3. Click **Install / Update** on any card, then restart Home Assistant via the top banner.

---

## Required Repository Structure

```text
my-private-integration/
└── custom_components/
    └── my_integration/
        ├── __init__.py
        ├── manifest.json
        └── ...
```

---

## License

[MIT License](LICENSE)

---

## Issues & Support

Please open an issue at [GitHub Issues](https://github.com/redchupa/ha_secure_space/issues) for bug reports or suggestions. Pull requests for translations and documentation are welcome.

If you find this integration useful, you can support maintenance via PayPal:

<table>
  <tr>
    <td align="center">
      <b>PayPal</b><br/>
      <img src="https://raw.githubusercontent.com/redchupa/ha_secure_space/main/images/paypal-donation.png" alt="PayPal QR" width="180"/>
    </td>
  </tr>
</table>
