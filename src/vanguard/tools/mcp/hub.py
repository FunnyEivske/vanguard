"""V.A.N.G.U.A.R.D. Dynamic MCP Hub."""

from __future__ import annotations

import asyncio
import os
import yaml
from pathlib import Path
from typing import Any

from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client
from mcp.client.sse import sse_client
from vanguard.core.event_bus import EventBus

class MCPHub:
    """Manages MCP Server connections (Stdio & SSE) and provides dynamic tool loading."""

    def __init__(self, config_path: Path, event_bus: EventBus) -> None:
        self.config_path = config_path
        self.event_bus = event_bus
        self.servers: dict[str, dict[str, Any]] = {}
        self.sessions: dict[str, ClientSession] = {}
        self._stdio_contexts: dict[str, Any] = {}
        self.available_tools: list[Any] = []

    def reload_config(self) -> None:
        if not self.config_path.exists():
            return
        with open(self.config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
            self.servers = data.get("servers", {})

    async def connect_server(self, server_id: str) -> None:
        cfg = self.servers.get(server_id)
        if not cfg or not cfg.get("enabled"):
            return

        if cfg["type"] == "stdio":
            cmd = cfg["command"]
            args = cfg.get("args", [])
            env = os.environ.copy()
            env.update(cfg.get("env", {}))

            ctx = stdio_client({
                "command": cmd,
                "args": args,
                "env": env
            })
            # Handle API depending on mcp version
            try:
                read, write = await ctx.__aenter__()
                self._stdio_contexts[server_id] = ctx

                session = ClientSession(read, write)
                await session.__aenter__()
                await session.initialize()
                self.sessions[server_id] = session

                tools_resp = await session.list_tools()
                for t in tools_resp.tools:
                    self.available_tools.append((server_id, t))
            except Exception as e:
                print(f"[MCPHub] Failed to initialize stdio server {server_id}: {e}")

    async def initialize_all(self) -> None:
        self.reload_config()
        for s_id in self.servers:
            try:
                await self.connect_server(s_id)
            except Exception as e:
                print(f"Failed to connect MCP server {s_id}: {e}")

    async def shutdown(self) -> None:
        for s_id, session in list(self.sessions.items()):
            try:
                await session.__aexit__(None, None, None)
            except Exception:
                pass
        for s_id, ctx in list(self._stdio_contexts.items()):
            try:
                await ctx.__aexit__(None, None, None)
            except Exception:
                pass
        self.sessions.clear()
        self._stdio_contexts.clear()
