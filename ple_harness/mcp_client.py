"""mcp_client.py — 任务自带 MCP 应用服务器的客户端（骨架）。

背景：部分任务在 task 帧的 mcp_servers 里给出应用服务器（文档、表格、邮件、CAD 等），
只能从任务容器内部经 tools.http 访问，走 MCP Streamable HTTP 传输。

协议要点（docs/protocol.md 定版）：
- JSON-RPC 顺序：initialize → notifications/initialized → tools/list → tools/call；
- 请求头 Accept: application/json, text/event-stream；回复可能是 JSON 或 SSE，都要能解；
- 复用 initialize 返回的 Mcp-Session-Id，后续请求带回服务端给的 MCP-Protocol-Version；
- 工具目录可能有数百个工具（~500 KB），禁止整表塞进模型上下文——要做检索/筛选；
- http 的 timeout 上限 600 s；3xx 不跟随，Location 在结果头里。

TODO(骨架): 会话管理与工具筛选策略待 M2（先在有 MCP 的 dev 任务上摸清形态）。
"""

from __future__ import annotations

from typing import Any

from .tools import Tools


class McpClient:
    """骨架占位：一个 MCP 服务器 = 一个实例。"""

    def __init__(self, tools: Tools, server: dict[str, Any]) -> None:
        self._tools = tools
        self._name = server.get("name", "")
        self._url = server.get("url", "")
        self._session_id: str | None = None
        self._protocol_version: str | None = None

    async def initialize(self) -> None:
        """完成 initialize 握手并保存会话头。TODO(M2)。"""
        raise NotImplementedError

    async def list_tools(self, query: str | None = None) -> list[dict[str, Any]]:
        """拉工具目录；query 非空时做关键词筛选，避免整表进上下文。TODO(M2)。"""
        raise NotImplementedError

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        """调用一个工具并解包 JSON-RPC 结果（兼容 JSON/SSE 回复）。TODO(M2)。"""
        raise NotImplementedError
