"""tools.py — 在任务容器里干活的四个动作（骨架）。

全部经 transport 发请求帧，由评测方在任务容器内执行；harness 不直接碰容器文件系统。

协议注意（docs/protocol.md 定版）：
- exec：bash -c 在 workdir 以任务用户运行；每次新子 shell——cd 与 export 不延续，
  需要状态时写文件或把 cd 写进同一条命令；output 超过 limits.max_output_bytes 会截头尾
  并置 truncated，别指望一次拿回大输出（分段读或写文件再 read_file）。
- read_file / write_file：Base64 传原始字节；单次 ≤ 10 MB，大文件 write 用 append 分片；
  write 自动建父目录；路径相对 workdir 解析。
- http：只能打 task 帧里 mcp_servers 的 URL，MCP 调用细节在 mcp_client.py。
- 请求失败回 ok:false + error 且任务继续——调用方要处理失败而不是崩掉整题。
"""

from __future__ import annotations

from typing import Any

from .transport import Transport


class Tools:
    """骨架占位：四个动作的异步封装。"""

    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def exec(self, command: str, timeout_sec: int | None = None) -> dict[str, Any]:
        """在任务容器执行 shell 命令。返回 {exit_code, output, truncated, timed_out}。TODO(M1)。"""
        raise NotImplementedError

    async def read_file(self, path: str) -> bytes:
        """读文件原始字节（内部处理 content_b64 与 10 MB 分段）。TODO(M1)。"""
        raise NotImplementedError

    async def write_file(self, path: str, data: bytes) -> int:
        """写文件（内部处理 Base64 与 >10 MB 时 append 分片），返回写入字节数。TODO(M1)。"""
        raise NotImplementedError

    async def http(self, method: str, url: str, headers: dict | None = None,
                   body: bytes | None = None) -> dict[str, Any]:
        """向任务 MCP 服务器发 HTTP 请求。返回 {ok, status, headers, body_b64, truncated}。TODO(M1)。"""
        raise NotImplementedError
