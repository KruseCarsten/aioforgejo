"""Tests for the ForgejoClient."""
import aiohttp
from aiohttp import web
from aiohttp.test_utils import TestServer
import pytest

from aioforgejo import (
    ForgejoAuthError,
    ForgejoClient,
    ForgejoConnectionError,
    ForgejoError,
)


async def test_get_version() -> None:
    """Test fetching the Forgejo version."""
    async def handler(request: web.Request) -> web.Response:
        assert request.headers["Authorization"] == "token test-token"
        return web.json_response({"version": "10.0.0"})

    app = web.Application()
    app.router.add_get("/api/v1/version", handler)

    async with TestServer(app) as server, aiohttp.ClientSession() as session:
        client = ForgejoClient(str(server.make_url("/")), "test-token", session)
        assert await client.get_version() == "10.0.0"


async def test_get_repo_and_commit() -> None:
    """Test fetching repository metadata and latest commit."""
    async def repo_handler(_: web.Request) -> web.Response:
        return web.json_response({"name": "homelab", "open_issues_count": 2})

    async def commit_handler(_: web.Request) -> web.Response:
        return web.json_response([{"sha": "abc1234", "commit": {"message": "Update"}}])

    app = web.Application()
    app.router.add_get("/api/v1/repos/max/homelab", repo_handler)
    app.router.add_get("/api/v1/repos/max/homelab/commits", commit_handler)

    async with TestServer(app) as server, aiohttp.ClientSession() as session:
        client = ForgejoClient(str(server.make_url("/")), "test-token", session)
        repo = await client.get_repo("max", "homelab")
        commit = await client.get_latest_commit("max", "homelab")

        assert repo["open_issues_count"] == 2
        assert commit is not None
        assert commit["sha"] == "abc1234"


async def test_empty_commits() -> None:
    """Test repository without commits."""
    async def commit_handler(_: web.Request) -> web.Response:
        return web.json_response([])

    app = web.Application()
    app.router.add_get("/api/v1/repos/max/empty/commits", commit_handler)

    async with TestServer(app) as server, aiohttp.ClientSession() as session:
        client = ForgejoClient(str(server.make_url("/")), "test-token", session)
        assert await client.get_latest_commit("max", "empty") is None


async def test_errors() -> None:
    """Test auth, HTTP, and connection errors."""
    async def unauth_handler(_: web.Request) -> web.Response:
        return web.Response(status=401)

    async def server_error_handler(_: web.Request) -> web.Response:
        return web.Response(status=500)

    app = web.Application()
    app.router.add_get("/api/v1/version", unauth_handler)
    app.router.add_get("/api/v1/repos/max/err", server_error_handler)

    async with TestServer(app) as server, aiohttp.ClientSession() as session:
        client = ForgejoClient(str(server.make_url("/")), "bad-token", session)
        with pytest.raises(ForgejoAuthError):
            await client.get_version()
        with pytest.raises(ForgejoError):
            await client.get_repo("max", "err")

    async with aiohttp.ClientSession() as session:
        unreachable = ForgejoClient("http://127.0.0.1:9", "token", session)
        with pytest.raises(ForgejoConnectionError):
            await unreachable.get_version()
