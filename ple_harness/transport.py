"""transport.py — 协议传输层（M1 已实现，依据 PLAN.md 第 2 节定版协议）。

职责：
- 请求 id 分配（非空字符串、≤128 字符）与 result 按 id 路由；
- 并发闸门：同时在飞请求 ≤ 8（protocol.MAX_INFLIGHT_REQUESTS），
  超出排队，绝不让第 9 个请求堵住后面的 done；
- 单向消息发送：log / usage / done / error；
- cancel 感知：收到评测方 cancel 帧时置位事件，供 budget/harness 立刻收尾；
- 帧纪律：发送前校验 JSON 可序列化与 16 MiB 上限，杜绝畸形帧（>20 个整题作废）。

实现说明：
- serve.py 先用 ws.recv() 读走第一帧 task，Transport 在此之后接管接收：
  __init__ 即启动后台 _recv_loop，此后不要再有别处直接 ws.recv()。
- 评测方对请求的回复约定为带同一 id 的帧（{"id": ..., "result": {...}}，
  兼容 {"type": "result", "id": ..., "result": ...}）；result 字段缺失时
  把整帧当作结果返回，调用方按需取字段。
- cancel 到达时：在飞的 call 全部以 CancelledError 快速失败，让上层在
  10 秒窗口内发 done；同时置位 self.cancelled 供 budget 查询。

验证：tests/smoke_protocol.py（假评测方端到端冒烟，见该文件说明）。
上游参考 taskbridge.py 未能取得（2026-11-27 晚 clone google-research/ple
因网络受限失败，见 docs/M0_ENV_VERDICT.md），拿到上游后须逐项对齐。
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

MAX_FRAME_BYTES = 16 * 2**20
MAX_INFLIGHT_REQUESTS = 8


class Transport:
    """一条 WebSocket 会话的传输层。"""

    def __init__(self, ws: Any) -> None:
        self._ws = ws
        self._next_id = 0
        self._pending: dict[str, asyncio.Future[dict[str, Any]]] = {}
        self._gate = asyncio.Semaphore(MAX_INFLIGHT_REQUESTS)
        self.cancelled = asyncio.Event()  # 收到 cancel 帧时置位
        self._recv_task = asyncio.create_task(self._recv_loop())

    async def _recv_loop(self) -> None:
        """后台收帧：按 id 路由 result，cancel 置位并快速失败在飞请求。"""
        try:
            async for raw in self._ws:
                try:
                    frame = json.loads(raw)
                except (ValueError, TypeError):
                    continue  # 评测方发来的畸形帧不由我方计数，直接忽略
                if not isinstance(frame, dict):
                    continue
                if frame.get("type") == "cancel":
                    self.cancelled.set()
                    for fut in list(self._pending.values()):
                        if not fut.done():
                            fut.cancel()
                    self._pending.clear()
                    continue
                frame_id = frame.get("id")
                if frame_id is not None:
                    fut = self._pending.pop(str(frame_id), None)
                    if fut is not None and not fut.done():
                        fut.set_result(frame.get("result", frame))
        except asyncio.CancelledError:
            raise
        except Exception:  # 连接断开等：让在飞请求失败，不让上层无限挂起
            for fut in list(self._pending.values()):
                if not fut.done():
                    fut.set_exception(ConnectionError("evaluator connection closed"))
            self._pending.clear()

    async def _send(self, frame: dict[str, Any]) -> None:
        payload = json.dumps(frame, ensure_ascii=False)
        encoded = payload.encode("utf-8")
        if len(encoded) > MAX_FRAME_BYTES:
            raise ValueError(f"frame exceeds 16 MiB: {len(encoded)} bytes")
        await self._ws.send(payload)

    async def call(self, request: dict[str, Any]) -> dict[str, Any]:
        """发一个请求帧并等待其 result。

        自动补 id；受并发闸门约束；cancel 到达时在飞等待以 CancelledError
        快速失败，以便上层在 10 秒窗口内发 done。
        """
        async with self._gate:
            self._next_id += 1
            req_id = str(self._next_id)
            fut: asyncio.Future[dict[str, Any]] = asyncio.get_running_loop().create_future()
            self._pending[req_id] = fut
            try:
                await self._send({**request, "id": req_id})
            except Exception:
                self._pending.pop(req_id, None)
                raise
            return await fut

    async def send_log(self, text: str) -> None:
        """单向消息 log。"""
        await self._send({"type": "log", "text": text})

    async def send_usage(
        self,
        model: str | None,
        input_tokens: int,
        output_tokens: int,
        cache_read_tokens: int = 0,
    ) -> None:
        """单向消息 usage：每次模型调用后如实上报（成本核算依据）。"""
        await self._send(
            {
                "type": "usage",
                "model": model,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "cache_read_tokens": cache_read_tokens,
            }
        )

    async def send_done(self, final_message: str) -> None:
        """单向消息 done：正常收尾，final_message 交给评分方。"""
        await self._send({"type": "done", "final_message": final_message})

    async def send_error(self, message: str) -> None:
        """单向消息 error：提前结束，已写入的交付物仍会被评分。"""
        await self._send({"type": "error", "message": message})

    async def close(self) -> None:
        """停掉后台收帧循环（会话结束时调用，serve.py 收尾处可调）。"""
        self._recv_task.cancel()
        try:
            await self._recv_task
        except asyncio.CancelledError:
            pass
