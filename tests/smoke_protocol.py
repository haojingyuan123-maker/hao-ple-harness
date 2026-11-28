"""假评测方冒烟测试（无 Docker、无官方 kit 也能跑）。

测两件事：
1. serve.py：能绑定 0.0.0.0:$PORT、收 task 帧；harness 还是骨架
   （run_task 抛 NotImplementedError）时，error 帧能正常发到评测方。
2. Transport.call / send_log / send_usage / send_done：假评测方回 result
   帧后 call 正确返回，并发闸门与 cancel 路径不在本冒烟覆盖（M1 后补）。

运行：.venv/bin/python tests/smoke_protocol.py（仓库根目录下）
退出码 0 = 两项都过。只依赖 websockets，不碰 Docker / HF / 模型。
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import time

import websockets

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASK = {
    "type": "task",
    "protocol": 1,
    "session": "smoke",
    "instruction": "smoke test only",
    "workdir": "/app",
    "limits": {"agent_timeout_sec": 60, "exec_timeout_sec": 120,
               "max_output_bytes": 100000, "max_write_bytes": 10000000},
    "mcp_servers": [],
}


async def test_serve_error_path() -> None:
    port = 18711
    env = dict(os.environ, PORT=str(port))
    proc = subprocess.Popen(
        [os.path.join(ROOT, ".venv", "bin", "python"), "serve.py"],
        cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    try:
        uri = f"ws://127.0.0.1:{port}"
        ws = None
        last = None
        for _ in range(50):  # 最多等 5 秒让 serve 绑定
            try:
                ws = await websockets.connect(uri, max_size=16 * 2**20)
                break
            except OSError as exc:
                last = exc
                await asyncio.sleep(0.1)
        assert ws is not None, f"serve did not bind in 5s: {last}"
        async with ws:
            await ws.send(json.dumps(TASK))
            raw = await asyncio.wait_for(ws.recv(), timeout=10)
            frame = json.loads(raw)
            assert frame.get("type") == "error", f"expected error frame, got {frame}"
            assert "NotImplementedError" in frame.get("message", ""), frame
            print("PASS test_serve_error_path:", frame["message"][:80])
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


async def test_transport_call() -> None:
    """直接测 Transport：假评测方回 result，call 返回；log/usage/done 依次到达。"""
    sys.path.insert(0, ROOT)
    from ple_harness.transport import Transport  # noqa: E402

    port = 18712
    received: list[dict] = []

    async def handler(ws: websockets.WebSocketServerProtocol) -> None:
        raw_task = await ws.recv()
        assert json.loads(raw_task).get("type") == "task"
        transport = Transport(ws)
        result = await transport.call(
            {"type": "exec", "command": "echo hi", "timeout_sec": 30})
        assert result.get("exit_code") == 0, result
        assert result.get("output") == "hi\n", result
        await transport.send_log("hello log")
        await transport.send_usage("test-model", 10, 5, 2)
        await transport.send_done("smoke done: exec ok")
        await transport.close()

    server = await websockets.serve(handler, "127.0.0.1", port,
                                    max_size=16 * 2**20, ping_interval=None)
    try:
        async with websockets.connect(f"ws://127.0.0.1:{port}",
                                      max_size=16 * 2**20) as ws:
            await ws.send(json.dumps(TASK))
            # 1) exec 请求帧
            raw = await asyncio.wait_for(ws.recv(), timeout=10)
            req = json.loads(raw)
            assert req.get("type") == "exec" and "id" in req, req
            await ws.send(json.dumps({"id": req["id"], "result": {
                "exit_code": 0, "output": "hi\n", "truncated": False,
                "timed_out": False}}))
            # 2) log / usage / done 三帧
            for want in ("log", "usage", "done"):
                raw = await asyncio.wait_for(ws.recv(), timeout=10)
                frame = json.loads(raw)
                assert frame.get("type") == want, f"expected {want}, got {frame}"
                received.append(frame)
        assert received[2].get("final_message") == "smoke done: exec ok"
        print("PASS test_transport_call: exec/log/usage/done all round-tripped")
    finally:
        server.close()
        await server.wait_closed()


async def main() -> int:
    t0 = time.monotonic()
    await test_serve_error_path()
    await test_transport_call()
    print(f"ALL PASS in {time.monotonic() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
