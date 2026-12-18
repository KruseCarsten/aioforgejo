"""Tests for the ForgejoClient."""
import aiohttp
from aioresponses import aioresponses
import pytest

from aioforgejo import ForgejoAuthError, ForgejoClient

HOST = "http://localhost:3000"
TOKEN = "test-token"

async def test_get_version() -> None:
    """Test fetching the Forgejo version."""
    with aioresponses() as mocked:
        mocked.get(f"{HOST}/api/v1/version", payload={"version": "10.0.0"})

        async with aiohttp.ClientSession() as session:
            client = ForgejoClient(HOST, TOKEN, session)
            version = await client.get_version()

        assert version == "10.0.0"

async def test_auth_error() -> None:
    """Test handling of 401 unauthorized response."""
    with aioresponses() as mocked:
        mocked.get(f"{HOST}/api/v1/version", status=401)

        async with aiohttp.ClientSession() as session:
            client = ForgejoClient(HOST, TOKEN, session)
            with pytest.raises(ForgejoAuthError):
                await client.get_version()
