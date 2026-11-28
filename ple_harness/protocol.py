"""protocol.py — serve protocol v1 的帧类型与常量（骨架）。

规范来源：google-research/ple/docs/protocol.md（见 PLAN.md 第 2 节）。
所有帧都是 dict（JSON 对象）；这里只放常量与轻量结构，不放收发逻辑。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

PROTOCOL_VERSION = 1

# 帧大小与畸形帧红线（越线 = 整题判 harness 故障）
MAX_FRAME_BYTES = 16 * 2**20
MAX_MALFORMED_FRAMES = 20
# 同时在飞的请求上限；第 9 个会堵住评测方读帧（连 done 一起堵）
MAX_INFLIGHT_REQUESTS = 8

# harness → 评测方：请求类（各回一个 result）
TYPE_EXEC = "exec"
TYPE_READ_FILE = "read_file"
TYPE_WRITE_FILE = "write_file"
TYPE_HTTP = "http"

# harness → 评测方：单向消息（无回复、不占并发槽）
TYPE_LOG = "log"
TYPE_USAGE = "usage"
TYPE_DONE = "done"
TYPE_ERROR = "error"

# 评测方 → harness
TYPE_TASK = "task"
TYPE_RESULT = "result"
TYPE_CANCEL = "cancel"

# 单次文件读写上限（协议定版：10 MB），大文件用 append 分片
MAX_FILE_CHUNK_BYTES = 10_000_000


@dataclass
class TaskFrame:
    """评测方 task 帧的结构化视图（骨架：只做字段承载，解析待实现）。"""

    session: str
    instruction: str
    workdir: str
    agent_timeout_sec: int | None  # None 表示不限时
    exec_timeout_sec: int = 600
    max_output_bytes: int = 100_000
    max_write_bytes: int = 10_000_000
    mcp_servers: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, frame: dict[str, Any]) -> "TaskFrame":
        # TODO(M1): 按 protocol.md 第 1 节做严格解析与缺省值处理。
        raise NotImplementedError
