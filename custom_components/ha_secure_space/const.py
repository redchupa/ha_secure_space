"""Constants for HA Secure Space."""

DOMAIN = "ha_secure_space"
VERSION = "3.0.1"
COMPONENT_ID_PATTERN = r"^[a-z0-9_]{1,64}\Z"

# Storage
STORAGE_KEY = f"{DOMAIN}.repositories"
STORAGE_VERSION = 1

# Config entry keys
CONF_GITHUB_TOKEN = "github_token"
CONF_REPOS = "repositories"
CONF_SCAN_INTERVAL_HOURS = "scan_interval_hours"
CONF_INCLUDE_PRERELEASES = "include_prereleases"
CONF_CLEAR_TOKEN = "clear_token"

# Per-repo keys
CONF_REPO = "repo"                   # "owner/repo-name"
CONF_NAME = "name"                   # Friendly name
CONF_COMPONENT_ID = "component_id"   # snake_case domain
CONF_BRANCH = "branch"               # default branch override (optional)

# GitHub API
GITHUB_API_BASE = "https://api.github.com"

# Install state values
INSTALL_STATE_NOT_INSTALLED = "not_installed"
INSTALL_STATE_INSTALLED = "installed"
INSTALL_STATE_PENDING_RESTART = "pending_restart"

# Polling & defaults
DEFAULT_SCAN_INTERVAL_HOURS = 6
DEFAULT_INCLUDE_PRERELEASES = False
VALID_SCAN_INTERVALS = (0, 1, 6, 12, 24)

# Panel
PANEL_URL = "ha-secure-space"
PANEL_TITLE = "HA Secure Space"
PANEL_ICON = "mdi:shield-lock"
