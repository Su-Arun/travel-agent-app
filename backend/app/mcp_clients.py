"""The only place that talks to MCP servers."""
import asyncio

from mcp import Client

from app import config


async def _call(url: str, tool: str, args: dict, timeout: float) -> dict:
    # shortcut: one connection per call; keep a session open if latency targets are missed.
    async with asyncio.timeout(timeout):
        async with Client(url) as client:
            result = await client.call_tool(tool, args)
    if result.is_error:
        raise RuntimeError(f"MCP tool {tool} failed")
    return result.structured_content


async def inventory(tool: str, args: dict) -> dict:
    return await _call(config.INVENTORY_MCP_URL, tool, args, 1.0)


async def places(tool: str, args: dict) -> dict:
    return await _call(config.PLACES_MCP_URL, tool, args, 2.0)
