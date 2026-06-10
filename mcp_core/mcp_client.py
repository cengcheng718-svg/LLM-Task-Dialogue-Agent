# -*- coding: utf-8 -*-
# --------------------------------------------
# 项目名称: LLM任务型对话Agent
# 版权所有  ©2025丁师兄大模型
# 生成时间: 2025-05
# --------------------------------------------

import os
import json
import sys
import asyncio
from typing import Optional
from contextlib import AsyncExitStack
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPClient:
    def __init__(self):
        """Initialize an MCP stdio client with lazy connection reuse."""
        self.exit_stack: Optional[AsyncExitStack] = None
        self.session: Optional[ClientSession] = None
        self._server_script_path: Optional[str] = None
        self._tools = []
        self._lock = asyncio.Lock()

    def _normalize_path(self, server_script_path: str) -> str:
        path = Path(server_script_path)
        if not path.is_absolute():
            path = Path.cwd() / path
        return str(path.resolve())

    async def connect_to_server(self, server_script_path: str):
        """Connect to an MCP server once and reuse it across calls."""
        server_script_path = self._normalize_path(server_script_path)
        is_python = server_script_path.endswith('.py')
        is_js = server_script_path.endswith('.js')
        if not (is_python or is_js):
            raise ValueError("服务器脚本必须是 .py 或 .js 文件")

        async with self._lock:
            if self.session and self._server_script_path == server_script_path:
                return self._tools

            await self.cleanup()

            command = sys.executable if is_python else "node"
            server_params = StdioServerParameters(
                command=command,
                args=[server_script_path],
                env=os.environ.copy()
            )

            self.exit_stack = AsyncExitStack()
            stdio_transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
            self.stdio, self.write = stdio_transport
            self.session = await self.exit_stack.enter_async_context(ClientSession(self.stdio, self.write))

            await self.session.initialize()

            response = await self.session.list_tools()
            self._tools = [tool.name for tool in response.tools]
            self._server_script_path = server_script_path
            print("\nMCP server connected, tools:", self._tools)
            return self._tools
        

    async def process_query(self, query: str) -> str:
        return query
            
    
    async def execute(self, function_name, tool_args):
        if not self.session:
            return json.dumps({"error": "MCP client is not connected"}, ensure_ascii=False)
        try:
            result = await self.session.call_tool(function_name, tool_args)
            print(f"\nCalling MCP tool {function_name} with args {tool_args}\n")
            return result.content[0].text

        except Exception as e:
            await self.cleanup()
            print(f"\nMCP call failed: {str(e)}")
            return json.dumps({"error": str(e)}, ensure_ascii=False)


    async def cleanup(self):
        """Release MCP resources."""
        if self.exit_stack:
            await self.exit_stack.aclose()
        self.exit_stack = None
        self.session = None
        self._server_script_path = None
        self._tools = []


async def main():
    client = MCPClient()
    try:
        await client.connect_to_server("amp_server.py")
        await client.execute("maps_weather", {"city": "北京", "date": "2025-05-02"})
    finally:
        await client.cleanup()


if __name__ == "__main__":
    import sys
    asyncio.run(main())
