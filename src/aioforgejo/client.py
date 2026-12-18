"""Asynchronous Python client for the Forgejo API."""
from __future__ import annotations

import asyncio
from typing import Any

import aiohttp


class ForgejoError(Exception):
    """Base exception for aioforgejo."""


class ForgejoConnectionError(ForgejoError):
    """Exception raised for connection errors."""


class ForgejoAuthError(ForgejoError):
    """Exception raised for authentication errors."""


class ForgejoClient:
    """Client for communicating with a Forgejo instance."""

    def __init__(
        self,
        host: str,
        token: str,
        session: aiohttp.ClientSession,
    ) -> None:
        """Initialize the Forgejo client."""
        self._host = host.rstrip("/")
        self._token = token
        self._session = session

    async def _request(self, endpoint: str) -> Any:
        """Make an authenticated GET request to the Forgejo REST API v1."""
        url = f"{self._host}/api/v1/{endpoint.lstrip('/')}"
        headers = {
            "Authorization": f"token {self._token}",
            "Accept": "application/json",
        }

        try:
            async with asyncio.timeout(10):
                response = await self._session.get(url, headers=headers)
        except TimeoutError as err:
            raise ForgejoConnectionError("Timeout connecting to Forgejo") from err
        except aiohttp.ClientError as err:
            raise ForgejoConnectionError(f"Error connecting to Forgejo: {err}") from err

        if response.status in (401, 403):
            raise ForgejoAuthError("Invalid API token or insufficient permissions")
        if response.status != 200:
            raise ForgejoError(f"Forgejo API returned HTTP {response.status}")

        return await response.json()

    async def get_version(self) -> str:
        """Get the Forgejo instance version."""
        data = await self._request("version")
        return str(data.get("version", "unknown"))

    async def get_repo(self, owner: str, repo: str) -> dict[str, Any]:
        """Get repository metadata (e.g. open_issues_count, open_pr_counter)."""
        return await self._request(f"repos/{owner}/{repo}")

    async def get_latest_commit(self, owner: str, repo: str) -> dict[str, Any] | None:
        """Get the latest commit of a repository."""
        commits = await self._request(f"repos/{owner}/{repo}/commits?limit=1")
        if isinstance(commits, list) and commits:
            return commits[0]
        return None
