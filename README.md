# aioforgejo

Asynchronous Python client for the Forgejo REST API.

## Installation

```bash
pip install aioforgejo
```

## Usage

```python
import asyncio
import aiohttp
from aioforgejo import ForgejoClient

async def main() -> None:
    async with aiohttp.ClientSession() as session:
        client = ForgejoClient("http://localhost:3000", "your-token", session)
        version = await client.get_version()
        print(f"Forgejo version: {version}")

asyncio.run(main())
```
