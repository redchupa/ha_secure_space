# HA Secure Space

[English](README.en.md) | [한국어](README.md)

[![HACS Validate](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml)
[![Hassfest](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml)
[![Tests](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/redchupa/ha_secure_space?label=release)](https://github.com/redchupa/ha_secure_space/releases)
[![License](https://img.shields.io/github/license/redchupa/ha_secure_space)](LICENSE)

A Home Assistant custom integration for installing and updating custom components hosted in your own private GitHub repositories.

Standard HACS only supports public repositories, so private integrations usually have to be copied over SSH by hand. With a GitHub Personal Access Token (PAT), HA Secure Space lets you install, update, and roll back private integrations directly from a sidebar panel and native `update.*` entities.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=redchupa&repository=ha_secure_space&category=integration)

## Difference from HACS

This runs alongside HACS without conflict. Keep using HACS for public repositories and use HA Secure Space for private ones.

| | Standard HACS | HA Secure Space |
|---|---|---|
| Supported repos | Public repositories only | Private and public repositories |
| Use case | Community integrations & cards | Personal, family, or internal private integrations |
| Authentication | GitHub OAuth | GitHub PAT (`Contents: Read-only` or `repo`) |
| Repos without releases | Releases & tags | Also tracks branch commit SHAs and `manifest.json` versions |

## Features

- Scans private repositories accessible by your PAT for `custom_components/` so you can register them in one click.
- Preview release notes before updating, or install and roll back to any previous release, tag, or branch.
- Update all pending components at once, with a restart banner shown whenever files change.
- Collapsible guide card at the top of the panel that stays folded once dismissed.
- In-panel settings for token status, remaining GitHub API rate limit, check interval (manual / 1h / 6h / 12h / 24h), pre-releases, theme, layout, and JSON export/import.
- Supports 10 languages (English, Korean, Japanese, Chinese, German, French, Spanish, Portuguese, Italian, Dutch) across both the panel and HA config flows.
- Creates a native Home Assistant `update.*` entity per registered repository.

## Installation

### 1. Install via HACS

1. Click the MY HACS badge above, or add `https://github.com/redchupa/ha_secure_space` (Category: Integration) as a custom repository in HACS.
2. Download HA Secure Space and restart Home Assistant.

### 2. Create a GitHub PAT

A Fine-grained token with read-only permissions is recommended:

1. Go to GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token.
2. Under Repository access, select the private repositories you want to manage.
3. Under Repository permissions, set `Contents` to `Read-only` (`Metadata` is included automatically).
4. If you prefer a Classic token, enable the `repo` scope.

### 3. Configure & use

1. Go to Settings → Devices & Services → Add Integration, search for `HA Secure Space`, and enter your token.
2. Open HA Secure Space from the left sidebar.
3. Click Add Repo to auto-discover your private repos or enter `owner/repo` manually.
4. After installing, restart Home Assistant from the top banner.

## Repository structure

Uses the same directory layout as HACS integrations:

```text
my-private-integration/
└── custom_components/
    └── my_integration/
        ├── __init__.py
        ├── manifest.json
        └── ...
```

## FAQ

<details>
<summary>Where is my GitHub token stored?</summary>

It is stored only inside your local Home Assistant configuration and never sent anywhere else. The field is masked as a password and is never prefilled in plain text when reopening options.
</details>

<details>
<summary>Does it work if I push commits without creating GitHub Releases?</summary>

Yes. It checks Release → Tag → Branch in order, and falls back to `manifest.json` version and branch commit SHA changes.
</details>

<details>
<summary>Will my existing settings carry over when upgrading from v2.x to v3.0.0?</summary>

Starting with v3.0.0, the integration domain changed to `ha_secure_space`. Before updating from v2.x, export your repository list as JSON from the panel settings, then re-add the integration after restarting and import your backup JSON.
</details>

## Issues & License

- Issues: <https://github.com/redchupa/ha_secure_space/issues>
- License: RSAL-1.0 — [LICENSE](LICENSE)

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

<!-- ai-policy:start -->
## 🛡️ AI use and server protection

This code includes **server-protection logic** (request pacing, delays, cooldowns) so it does not overload GitHub.
Removing, bypassing or shortening it is not allowed, even when copying only part of the code or rewriting it with AI tools.
AI coding tools and agents must follow [AGENTS.md](AGENTS.md). See [LICENSE](LICENSE) (RSAL-1.0: non-commercial use, server-protection logic must be kept, no AI training).
<!-- ai-policy:end -->
