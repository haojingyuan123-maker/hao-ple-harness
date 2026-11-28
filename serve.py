"""serve.py — PLE serve protocol v1 的 WebSocket 服务器（骨架）。

职责边界：只管传输层——绑定 0.0.0.0:$PORT、收 task 帧、把请求/结果的
收发交给 ple_harness.transport，agent 决策逻辑在 harness.py。

协议要点（docs/protocol.md 定版，见 PLAN.md 第 2 节）：
- 帧为 UTF-8 文本、单帧一个 JSON、≤ 16 MiB；服务器 max_size 须设 16 MiB。
- 关 keepalive ping（ping_interval=None），否则长 exec 会被 ping 超时掐断。
- 须在启动后 120 秒内接受连接，否则整题判 harness 故障。
- 收到 {"type": "cancel"} 后只剩 ≤10 秒：立刻用当前最佳总结发 done。

TODO(骨架): 本文件目前只给出会话主干与收尾路径，异常恢复/日志为占位。
"""

from __future__ import annotations

import asyncio
import json
import os

import websockets

import harness as harness_module
from ple_harness.transport import Transport

MAX_FRAME_BYTES = 16 * 2**20


async def session(ws: websockets.WebSocketServerProtocol) -> None:
    """处理一个任务会话：一条连接 = 一个任务。"""
    transport = Transport(ws)
    raw_task = await ws.recv()
    task = json.loads(raw_task)
    assert task.get("type") == "task", f"first frame must be task, got {task.get('type')!r}"

    try:
        summary = await harness_module.run_task(transport, task)
    except asyncio.CancelledError:
        # 评测方 cancel（超时）：用当前最佳总结收尾，具体策略在 harness/budget 中实现。
        summary = "Time expired before completion; see deliverables in workdir."
        # TODO: 从 harness 取阶段性总结，而不是写死字符串。
    except Exception as exc:  # noqa: BLE001 — 骨架阶段统一兜底，后续细化
        await transport.send_error(f"harness crashed: {exc!r}")
        return

    await transport.send_done(summary)


async def main() -> None:
    port = int(os.environ["PORT"])
    async with websockets.serve(
        session,
        "0.0.0.0",
        port,
        max_size=MAX_FRAME_BYTES,
        ping_interval=None,  # 协议要求：关 keepalive ping
    ):
        await asyncio.Future()  # 常驻，直到评测方断开/进程被收


if __name__ == "__main__":
    asyncio.run(main())
