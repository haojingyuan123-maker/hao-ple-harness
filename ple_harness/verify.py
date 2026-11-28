"""verify.py — 交付前自检（骨架）。

Stage 2 的定量部分由验证脚本判分（计算结果、CAD/IFC 几何、约束），
所以交付前自检不是可选项：复算关键数字、核对单位与约束、确认文件落在
instruction 指定的确切路径、确认格式属于评分方可直接抽取的集合
（.txt/.md/.csv/.json/.yaml/.yml/.py/.html/.xml/.docx/.xlsx/.pptx/.pdf）。

同时这里也是 rubric 第 4 项（Efficiency）里"并行验证"的落点：
自检跑了什么、花了多少预算，要留痕给 Writeup 用。

TODO(骨架): 检查项清单为占位，实现待 M2 起随 dev 失败分类逐步补全。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .tools import Tools

EXTRACTABLE_SUFFIXES = {
    ".txt", ".md", ".csv", ".json", ".yaml", ".yml", ".py", ".html", ".xml",
    ".docx", ".xlsx", ".pptx", ".pdf",
}


@dataclass
class CheckResult:
    ok: bool
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


async def check_deliverables(tools: Tools, task: dict[str, Any],
                             expected_paths: list[str]) -> CheckResult:
    """核对交付清单：文件存在、路径确切、格式可抽取。TODO(M2) 实现。"""
    raise NotImplementedError


async def recompute_key_numbers(tools: Tools, script_paths: list[str]) -> CheckResult:
    """复算：重跑生成交付数字的脚本并比对结果，防手改/心算漂移。TODO(M2) 实现。"""
    raise NotImplementedError
