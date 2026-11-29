# HA Secure Space

🇺🇸 **English (this page)** · 🇰🇷 [한국어 README](README.md)

[![HACS Validate](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml)
[![Hassfest](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml)
[![Tests](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/redchupa/ha_secure_space?label=release)](https://github.com/redchupa/ha_secure_space/releases)
[![License](https://img.shields.io/github/license/redchupa/ha_secure_space)](LICENSE)

Install, update, and roll back your **private GitHub custom integrations** inside Home Assistant — without copying files over SSH.

Standard HACS only supports public repositories. If you maintain private integrations for your own home, family, or team, you usually end up uploading files manually every time you push a fix. **HA Secure Space** connects to your private repositories with a GitHub Personal Access Token (PAT) and gives you a clean sidebar panel plus native Home Assistant `update.*` entities.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=redchupa&repository=ha_secure_space&category=integration)

---

## How is this different from HACS?

It doesn't replace HACS — it sits right next to it and handles the private repositories that HACS doesn't support.

| | Standard HACS | HA Secure Space |
|---|---|---|
| **Repository visibility** | Public repositories only | **Private** + Public repositories |
| **Best for** | Community integrations & cards | Personal, family, or internal private integrations |
| **Authentication** | GitHub OAuth (public access) | GitHub PAT (`Contents: Read-only` or `repo`) |
| **Repos without releases** | Release / tag focused | Also tracks branch commit SHAs & `manifest.json` changes |

---

## What's included

- **Auto-discover private repos**: Uses your PAT to scan private repositories containing `custom_components/` so you can add them in one click instead of typing URLs.
- **Release notes & version rollback**: Read release notes before updating, or install/roll back to any previous release, tag, or branch.
- **Update All & restart banner**: Update multiple components at once, with a one-click Home Assistant restart banner whenever files change.
- **Collapsible onboarding guide**: Explains the app and 3-step workflow on first visit, then folds away cleanly once you've read it.
- **In-panel settings**: Check PAT validity and remaining GitHub API rate limit, change polling interval (Manual / 1h / 6h / 12h / 24h), toggle pre-releases, switch between 5 themes (including Auto HA sync) and Card/Compact layouts, and export/import your repo list as JSON.
- **10 languages**: English, 한국어, 日本語, 中文, Deutsch, Français, Español, Português, Italiano, Nederlands — for both the sidebar panel and Home Assistant's config/options flow.
- **Zero external CDN dependencies**: Everything runs locally inside Home Assistant.

---

## Getting started

### 1. Install via HACS
1. Click the **MY HACS** badge above, or add `https://github.com/redchupa/ha_secure_space` (Category: `Integration`) as a Custom Repository in HACS.
2. Download **HA Secure Space** and **restart Home Assistant**.

### 2. Create a GitHub PAT
A Fine-grained token with read-only access is recommended:

1. Go to GitHub → **Settings → Developer settings → Personal access tokens → Fine-grained tokens** → **Generate new token**.
2. **Repository access**: select only the private repositories you want to manage (or all repositories).
3. **Repository permissions**: set `Contents` to **Read-only** (`Metadata` is added automatically).
4. *(If using a Classic token, check the `repo` scope.)*

### 3. Set up & install
1. In Home Assistant, go to **Settings → Devices & Services → + Add Integration → `HA Secure Space`** and paste your PAT.
2. Open **HA Secure Space** in the left sidebar.
3. Click **＋ Add Repo** → **Auto-Discover Private Repos** (or enter `owner/repo` manually), then install and restart Home Assistant from the top banner.

---

## Expected repository layout

Same standard structure as HACS integrations:

```text
my-private-integration/
└── custom_components/
    └── my_integration/
        ├── __init__.py
        ├── manifest.json
        └── ...
```

---

## FAQ

<details>
<summary><b>Is my GitHub token safe?</b></summary>

Yes. Your PAT is stored only inside your local Home Assistant configuration, masked as a password field, and never prefilled in plain text when reopening options. Using a Fine-grained `Contents: Read-only` token keeps permissions minimal.
</details>

<details>
<summary><b>Do I have to create GitHub Releases for every change?</b></summary>

No. HA Secure Space checks Release → Tag → Branch in order. If a repo has no releases or tags, it automatically detects `manifest.json` version bumps and branch commit SHA changes.
</details>

---

## ☕ Support

If HA Secure Space is useful to you, a coffee helps a lot ☕

<table>
  <tr>
    <td align="center"><b>Toss</b><br/><img src="https://raw.githubusercontent.com/redchupa/ha_secure_space/main/images/toss-donation.png" alt="Toss QR" width="200"/></td>
    <td align="center"><b>PayPal</b><br/><img src="https://raw.githubusercontent.com/redchupa/ha_secure_space/main/images/paypal-donation.png" alt="PayPal QR" width="200"/></td>
  </tr>
</table>

<p align="center">
  <a href="https://github.com/sponsors/redchupa"><img src="https://img.shields.io/badge/GitHub_Sponsors-❤️-pink?style=for-the-badge&logo=githubsponsors" alt="GitHub Sponsors"></a>
  <a href="https://www.paypal.com/redchupa"><img src="https://img.shields.io/badge/PayPal-donate-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="PayPal"></a>
</p>

If it worked for you, a ⭐ on the repository helps others find it.

## Issues & License

- Bug reports & feature requests: <https://github.com/redchupa/ha_secure_space/issues>
- License: MIT — [LICENSE](LICENSE)
