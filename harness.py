"""harness.py — agent loop 入口（骨架占位，未实现决策逻辑）。

目标形态（见 PLAN.md 3.2）：
  1. 勘察：列 workdir 文件、读任务附件（图纸/PDF/表格/邮件），识别交付物要求与确切路径；
  2. 规划：把 agent_timeout_sec 切成「勘察 → 计算/建模 → 交付 → 自检」阶段预算（budget.py）；
  3. 执行：模型决策 + tools.py 干活（exec / read_file / write_file / MCP），
     工程计算尽量落成可复算的脚本而不是心算；
  4. 自检：verify.py 复算关键数字、查约束、核对交付清单，失败则回炉；
  5. 收尾：停掉自起的后台进程，返回总结文本，由 serve.py 发 done。

约束：任何时刻被 cancel 都要能返回"当前最佳总结"，所以阶段成果要边做边落盘、
总结文本要增量维护，不能等最后才生成。
"""

from __future__ import annotations

from typing import Any

from ple_harness.transport import Transport


async def run_task(transport: Transport, task: dict[str, Any]) -> str:
    """跑一个任务并返回 final_message 总结。骨架阶段未实现。

    Args:
        transport: 已绑定本会话的协议传输层（用它发 exec/read_file/... 请求）。
        task: 评测方的 task 帧（含 instruction / workdir / limits / mcp_servers）。

    Returns:
        写给评分方的总结：产出了什么、文件在哪、有哪些未尽事项。
    """
    # TODO(M1): 勘察阶段——exec("ls -la") + 读 instruction 指明的附件清单。
    # TODO(M1): 初始化 Budget(limits["agent_timeout_sec"]) 与 ModelClient（读环境变量）。
    # TODO(M2): 主循环——模型调用（每次调用后 transport.send_usage 上报）、工具执行、错误恢复。
    # TODO(M4): 自检回路——verify.check_deliverables(...) 不过则回炉，直到预算耗尽前收尾。
    raise NotImplementedError("agent loop is a skeleton — see PLAN.md milestones M1–M4")
