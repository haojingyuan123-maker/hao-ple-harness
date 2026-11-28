"""budget.py — 时间与成本预算（骨架）。

为什么单独立模块：每题最长 6 小时（limits.agent_timeout_sec），超时后评测方发 cancel，
只留 ≤10 秒收尾。把预算管理散在 loop 里，迟早会在最贵的任务上翻车。

职责（待实现）：
- 以 agent_timeout_sec 为总预算，切分阶段（勘察/计算/交付/自检）并预留收尾余量；
- 跟踪已用时间与 token（与 model_client 的 usage 上报对账），支持 score-vs-cost 决策
  （例如：剩余预算低于阈值时停止探索、直接进交付与自检）；
- cancel 到达（transport.cancelled 置位）时，给出"当前最佳总结"的取数接口。

TODO(骨架): 仅接口占位，实现待 M1/M4。
"""

from __future__ import annotations

import time


class Budget:
    """骨架占位。"""

    def __init__(self, agent_timeout_sec: int | None, reserve_sec: int = 300) -> None:
        self._total = agent_timeout_sec  # None = 不限时（本地调试）
        self._reserve = reserve_sec      # 预留给自检+收尾的时间
        self._start = time.monotonic()
        self.input_tokens = 0
        self.output_tokens = 0

    def remaining_sec(self) -> float | None:
        """剩余秒数（不限时返回 None）。TODO(M1): 与评测方口径对齐（task 帧里的值是发送时剩余）。"""
        if self._total is None:
            return None
        return max(0.0, self._total - (time.monotonic() - self._start))

    def should_wrap_up(self) -> bool:
        """是否应停止探索、进入交付+自检。TODO(M4): 结合阶段计划与已用 token 判断。"""
        raise NotImplementedError
