"""Read the granted native workspace through the official MCP client over HTTP."""
import asyncio
import json
import sys

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def check():
    config = json.load(sys.stdin)
    async with httpx.AsyncClient(headers={"Authorization": "Bearer " + config["token"]}) as http:
        async with streamable_http_client(config["url"], http_client=http) as (read, write, _):
            async with ClientSession(read, write) as session:
                result = await session.initialize()
                assert result.protocolVersion == "2025-11-25"
                tools = (await session.list_tools()).tools
                resources = (await session.list_resources()).resources
                prompts = (await session.list_prompts()).prompts
                assert len(tools) == len(resources) == len(prompts) == 1
                tool = await session.call_tool(tools[0].name, {})
                resource = await session.read_resource(resources[0].uri)
                assert not tool.isError
                data = json.loads(tool.content[0].text)
                assert data["id"] == config["workspace"] and data["status"] == "active"
                assert json.loads(resource.contents[0].text) == data
                assert (await session.get_prompt(prompts[0].name)).messages


if __name__ == "__main__":
    asyncio.run(check())
