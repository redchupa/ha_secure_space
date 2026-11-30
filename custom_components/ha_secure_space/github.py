"""GitHub API client for HA Secure Space."""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import os
import re
import shutil
import tempfile
import zipfile
from typing import TYPE_CHECKING, Any

import aiohttp

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

_GITHUB_API = "https://api.github.com"
_COMPONENT_ID_PATTERN = r"^[a-z0-9_]{1,64}\Z"


class GitHubClient:
    """Authenticated GitHub API client using HA's shared aiohttp session."""

    def __init__(self, token: str | None, session: aiohttp.ClientSession) -> None:
        self._token = token or None
        self._session = session
        self.rate_limit_remaining: int | None = None
        self.rate_limit_limit: int | None = None
        self.rate_limit_reset: int | None = None

    @property
    def has_token(self) -> bool:
        return bool(self._token)

    def set_token(self, token: str | None) -> None:
        self._token = token or None

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "HomeAssistant-SecureSpace/3.0",
        }
        if self._token:
            headers["Authorization"] = f"token {self._token}"
        return headers

    def _capture_rate_limit(self, resp: aiohttp.ClientResponse) -> None:
        try:
            rem = resp.headers.get("X-RateLimit-Remaining")
            lim = resp.headers.get("X-RateLimit-Limit")
            rst = resp.headers.get("X-RateLimit-Reset")
            if rem is not None:
                self.rate_limit_remaining = int(rem)
            if lim is not None:
                self.rate_limit_limit = int(lim)
            if rst is not None:
                self.rate_limit_reset = int(rst)
        except (ValueError, TypeError):
            pass

    # ------------------------------------------------------------------
    # Token & Account status
    # ------------------------------------------------------------------

    async def validate_token(self) -> bool:
        """Return True if the token is valid (or no token is set)."""
        if not self._token:
            return True
        async with self._session.get(
            f"{_GITHUB_API}/user", headers=self._headers()
        ) as resp:
            self._capture_rate_limit(resp)
            return resp.status == 200

    async def get_token_status(self) -> dict[str, Any]:
        """Return live GitHub token validity, user identity, scopes, and rate limit."""
        if not self._token:
            # Query unauthenticated rate limit
            try:
                async with self._session.get(
                    f"{_GITHUB_API}/rate_limit", headers=self._headers()
                ) as resp:
                    self._capture_rate_limit(resp)
            except Exception as err:
                _LOGGER.debug("Could not fetch rate_limit: %s", err)
            return {
                "configured": False,
                "valid": True,
                "login": None,
                "name": None,
                "scopes": [],
                "rate_limit_remaining": self.rate_limit_remaining,
                "rate_limit_limit": self.rate_limit_limit,
                "rate_limit_reset": self.rate_limit_reset,
            }

        try:
            async with self._session.get(
                f"{_GITHUB_API}/user", headers=self._headers()
            ) as resp:
                self._capture_rate_limit(resp)
                scopes_raw = resp.headers.get("X-OAuth-Scopes", "")
                scopes = [s.strip() for s in scopes_raw.split(",") if s.strip()]
                if resp.status == 200:
                    data = await resp.json()
                    return {
                        "configured": True,
                        "valid": True,
                        "login": data.get("login"),
                        "name": data.get("name"),
                        "scopes": scopes,
                        "rate_limit_remaining": self.rate_limit_remaining,
                        "rate_limit_limit": self.rate_limit_limit,
                        "rate_limit_reset": self.rate_limit_reset,
                    }
                return {
                    "configured": True,
                    "valid": False,
                    "login": None,
                    "name": None,
                    "scopes": scopes,
                    "rate_limit_remaining": self.rate_limit_remaining,
                    "rate_limit_limit": self.rate_limit_limit,
                    "rate_limit_reset": self.rate_limit_reset,
                }
        except Exception as err:
            _LOGGER.warning("Failed to check GitHub token status: %s", err)
            return {
                "configured": True,
                "valid": False,
                "login": None,
                "name": None,
                "scopes": [],
                "error": str(err),
                "rate_limit_remaining": self.rate_limit_remaining,
                "rate_limit_limit": self.rate_limit_limit,
                "rate_limit_reset": self.rate_limit_reset,
            }

    # ------------------------------------------------------------------
    # Repository info & discovery
    # ------------------------------------------------------------------

    async def get_repo_info(self, repo: str) -> dict | None:
        url = f"{_GITHUB_API}/repos/{repo}"
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status == 200:
                return await resp.json()
            _LOGGER.debug("get_repo_info %s -> %s", repo, resp.status)
            return None

    async def get_contents(self, repo: str, path: str = "") -> list | dict | None:
        url = f"{_GITHUB_API}/repos/{repo}/contents/{path}"
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status == 200:
                return await resp.json()
            return None

    async def get_readme(self, repo: str, branch: str = "main") -> str | None:
        """Fetch README content (decoded from base64)."""
        url = f"{_GITHUB_API}/repos/{repo}/readme?ref={branch}"
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status == 200:
                data = await resp.json()
                if data.get("encoding") == "base64":
                    return base64.b64decode(data["content"]).decode("utf-8")
            elif resp.status != 404:
                _LOGGER.debug("get_readme %s -> %s", repo, resp.status)
            return None

    async def discover_private_ha_repos(self, max_repos: int = 40) -> list[dict[str, Any]]:
        """Discover private repositories accessible by the PAT that contain custom_components/."""
        if not self._token:
            return []

        url = (
            f"{_GITHUB_API}/user/repos"
            f"?visibility=private&affiliation=owner,collaborator,organization_member"
            f"&sort=updated&per_page={min(max_repos, 100)}"
        )
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status != 200:
                raise RuntimeError(f"GitHub API returned {resp.status} while listing private repos")
            raw_repos = await resp.json()

        sem = asyncio.Semaphore(5)

        async def _inspect(r: dict[str, Any]) -> dict[str, Any] | None:
            full_name = r.get("full_name")
            if not full_name or r.get("archived"):
                return None
            async with sem:
                contents = await self.get_contents(full_name, "custom_components")
            if not isinstance(contents, list):
                return None
            comp_ids = [
                f["name"] for f in contents
                if isinstance(f, dict) and f.get("type") == "dir" and f.get("name")
            ]
            if not comp_ids:
                return None
            return {
                "repo": full_name,
                "name": r.get("name") or full_name.split("/")[-1],
                "description": r.get("description") or "",
                "default_branch": r.get("default_branch") or "main",
                "private": bool(r.get("private", True)),
                "updated_at": r.get("pushed_at") or r.get("updated_at") or "",
                "component_ids": comp_ids,
            }

        inspected = await asyncio.gather(*(_inspect(r) for r in raw_repos))
        return [item for item in inspected if item is not None]

    # ------------------------------------------------------------------
    # Version resolution & listing
    # ------------------------------------------------------------------

    async def resolve_latest(
        self,
        repo: str,
        component_id: str,
        branch: str = "main",
        include_prereleases: bool = False,
    ) -> dict | None:
        """
        Resolve the latest available version.

        Priority:
          1. GitHub Release  -> type="release"
          2. Git Tag         -> type="tag"
          3. Branch HEAD     -> type="branch" (includes commit SHA + remote manifest version)
        """
        # 1. Release
        if include_prereleases:
            url = f"{_GITHUB_API}/repos/{repo}/releases?per_page=10"
            async with self._session.get(url, headers=self._headers()) as resp:
                self._capture_rate_limit(resp)
                if resp.status == 200:
                    releases = await resp.json()
                    for data in releases:
                        if data.get("draft"):
                            continue
                        body = (data.get("body") or "").strip()
                        return {
                            "type": "release",
                            "version": data["tag_name"],
                            "download_ref": data["tag_name"],
                            "release_url": data["html_url"],
                            "release_summary": body[:255] or None,
                            "release_notes": body or None,
                            "prerelease": bool(data.get("prerelease", False)),
                            "published_at": data.get("published_at"),
                            "commit_sha": None,
                            "remote_manifest_version": None,
                        }
        else:
            url = f"{_GITHUB_API}/repos/{repo}/releases/latest"
            async with self._session.get(url, headers=self._headers()) as resp:
                self._capture_rate_limit(resp)
                if resp.status == 200:
                    data = await resp.json()
                    body = (data.get("body") or "").strip()
                    return {
                        "type": "release",
                        "version": data["tag_name"],
                        "download_ref": data["tag_name"],
                        "release_url": data["html_url"],
                        "release_summary": body[:255] or None,
                        "release_notes": body or None,
                        "prerelease": bool(data.get("prerelease", False)),
                        "published_at": data.get("published_at"),
                        "commit_sha": None,
                        "remote_manifest_version": None,
                    }

        # 2. Tag
        url = f"{_GITHUB_API}/repos/{repo}/tags?per_page=10"
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status == 200:
                tags = await resp.json()
                if tags:
                    tag_name = tags[0]["name"]
                    return {
                        "type": "tag",
                        "version": tag_name,
                        "download_ref": tag_name,
                        "release_url": f"https://github.com/{repo}/releases/tag/{tag_name}",
                        "release_summary": None,
                        "release_notes": None,
                        "prerelease": False,
                        "published_at": None,
                        "commit_sha": None,
                        "remote_manifest_version": None,
                    }

        # 3. Branch HEAD
        url = f"{_GITHUB_API}/repos/{repo}/branches/{branch}"
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status == 200:
                data = await resp.json()
                commit_sha: str = data["commit"]["sha"]
                commit_msg: str = (data["commit"].get("commit", {}).get("message") or "").strip()
                remote_version = await self._get_remote_manifest_version(
                    repo, commit_sha, component_id
                )
                return {
                    "type": "branch",
                    "version": remote_version or commit_sha[:7],
                    "download_ref": branch,
                    "release_url": f"https://github.com/{repo}/commits/{branch}",
                    "release_summary": commit_msg[:255] or None,
                    "release_notes": commit_msg or None,
                    "prerelease": False,
                    "published_at": data["commit"].get("commit", {}).get("committer", {}).get("date"),
                    "commit_sha": commit_sha,
                    "remote_manifest_version": remote_version,
                }

        _LOGGER.warning("resolve_latest: no version info found for %s", repo)
        return None

    async def list_versions(
        self,
        repo: str,
        branch: str = "main",
        include_prereleases: bool = False,
        limit: int = 15,
    ) -> list[dict[str, Any]]:
        """List recent releases, tags, and branch HEAD for version selection / rollback."""
        versions: list[dict[str, Any]] = []
        seen_refs: set[str] = set()

        # 1. Releases
        url = f"{_GITHUB_API}/repos/{repo}/releases?per_page={limit}"
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status == 200:
                releases = await resp.json()
                for rel in releases:
                    if rel.get("draft"):
                        continue
                    if rel.get("prerelease") and not include_prereleases:
                        continue
                    tag = rel.get("tag_name")
                    if not tag or tag in seen_refs:
                        continue
                    seen_refs.add(tag)
                    versions.append({
                        "type": "release",
                        "version": tag,
                        "ref": tag,
                        "name": rel.get("name") or tag,
                        "prerelease": bool(rel.get("prerelease", False)),
                        "published_at": rel.get("published_at") or "",
                        "notes": (rel.get("body") or "").strip(),
                        "url": rel.get("html_url") or f"https://github.com/{repo}/releases/tag/{tag}",
                    })

        # 2. Tags not already listed as releases
        url = f"{_GITHUB_API}/repos/{repo}/tags?per_page={limit}"
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status == 200:
                tags = await resp.json()
                for t in tags:
                    tag = t.get("name")
                    if not tag or tag in seen_refs:
                        continue
                    seen_refs.add(tag)
                    versions.append({
                        "type": "tag",
                        "version": tag,
                        "ref": tag,
                        "name": tag,
                        "prerelease": False,
                        "published_at": "",
                        "notes": "",
                        "url": f"https://github.com/{repo}/releases/tag/{tag}",
                    })
                    if len(versions) >= limit:
                        break

        # 3. Branch HEAD option
        versions.append({
            "type": "branch",
            "version": f"branch:{branch}",
            "ref": branch,
            "name": f"{branch} (HEAD)",
            "prerelease": False,
            "published_at": "",
            "notes": "",
            "url": f"https://github.com/{repo}/commits/{branch}",
        })

        return versions

    async def _get_remote_manifest_version(
        self, repo: str, ref: str, component_id: str
    ) -> str | None:
        """Return version from remote manifest.json at the given ref."""
        url = (
            f"{_GITHUB_API}/repos/{repo}/contents"
            f"/custom_components/{component_id}/manifest.json?ref={ref}"
        )
        async with self._session.get(url, headers=self._headers()) as resp:
            self._capture_rate_limit(resp)
            if resp.status != 200:
                return None
            data = await resp.json()
            if data.get("encoding") != "base64":
                return None
            try:
                manifest = json.loads(base64.b64decode(data["content"]).decode("utf-8"))
                version = manifest.get("version")
                return str(version) if version else None
            except Exception as err:
                _LOGGER.debug("Could not parse remote manifest for %s: %s", repo, err)
                return None

    # ------------------------------------------------------------------
    # Install / uninstall
    # ------------------------------------------------------------------

    async def download_and_install(
        self, hass: HomeAssistant, repo: str, component_id: str, ref: str
    ) -> None:
        """
        Download the repo archive for `ref` and extract
        custom_components/<component_id>/ into HA's config directory.
        """
        if not re.fullmatch(_COMPONENT_ID_PATTERN, component_id):
            raise ValueError("Invalid component_id")
        content = await self._download_archive(repo, ref)

        dest_dir = hass.config.path("custom_components", component_id)
        await hass.async_add_executor_job(
            self._extract_component, content, component_id, dest_dir
        )

    async def _download_archive(self, repo: str, ref: str) -> bytes:
        """Download zip archive via API zipball (works for branches, tags, SHAs) with archive fallbacks."""
        urls = [
            f"{_GITHUB_API}/repos/{repo}/zipball/{ref}",
            f"https://github.com/{repo}/archive/refs/tags/{ref}.zip",
            f"https://github.com/{repo}/archive/refs/heads/{ref}.zip",
        ]
        for url in urls:
            async with self._session.get(
                url, headers=self._headers(), allow_redirects=True
            ) as resp:
                if resp.status == 200:
                    return await resp.read()
        raise RuntimeError(
            f"Could not download archive for {repo}@{ref} "
            "(tried zipball, tag, and branch URLs)"
        )

    @staticmethod
    def _extract_component(content: bytes, component_id: str, dest_dir: str) -> None:
        """Extract custom_components/<component_id>/ from zip to dest_dir (blocking)."""
        if not re.fullmatch(_COMPONENT_ID_PATTERN, component_id):
            raise ValueError("Invalid component_id")
        with tempfile.TemporaryDirectory() as tmp_dir:
            zip_path = os.path.join(tmp_dir, "repo.zip")
            with open(zip_path, "wb") as f:
                f.write(content)

            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(tmp_dir)

            extracted_roots = [
                d for d in os.listdir(tmp_dir)
                if os.path.isdir(os.path.join(tmp_dir, d)) and d != "__MACOSX"
            ]
            if not extracted_roots:
                raise RuntimeError("No extracted directory found in archive")

            source_dir = os.path.join(
                tmp_dir, extracted_roots[0], "custom_components", component_id
            )
            if not os.path.isdir(source_dir):
                raise RuntimeError(
                    f"custom_components/{component_id}/ not found in archive"
                )

            if os.path.exists(dest_dir):
                shutil.rmtree(dest_dir)
            shutil.copytree(source_dir, dest_dir)

    async def uninstall(self, hass: HomeAssistant, component_id: str) -> None:
        """Remove custom_components/<component_id>/ from HA config (blocking-safe)."""
        if not re.fullmatch(_COMPONENT_ID_PATTERN, component_id):
            raise ValueError("Invalid component_id")
        dest_dir = hass.config.path("custom_components", component_id)
        await hass.async_add_executor_job(self._remove_dir, dest_dir)

    @staticmethod
    def _remove_dir(path: str) -> None:
        if os.path.isdir(path):
            shutil.rmtree(path)
            _LOGGER.info("Uninstalled component at %s", path)
