"""model_client.py — 赞助模型客户端（骨架）。

配置只从环境变量读（评测方注入，仓库里不许有 key）：
- 通用（每个模型都给）：MODEL_API、MODEL_NAME、MODEL_BASE_URL、MODEL_API_KEY
  （并镜像为 OPENAI_BASE_URL / OPENAI_API_KEY）——OpenAI 兼容面，优先走这条。
- Claude 模型另给：ANTHROPIC_BASE_URL / ANTHROPIC_API_KEY（原生面，可选）。
- Gemini 模型另给：GOOGLE_GEMINI_BASE_URL / GEMINI_API_KEY（原生面，可选）。

硬约束（协议定版）：
- 出站只有 egress proxy 一条路，只许去声明的模型端点；禁止 web 搜索/外部 API；
- 连接 30 分钟无字节会被代理掐断 → 长调用必须流式；
- 每次调用后必须经 transport.send_usage 如实上报 token（成本核算 + Pareto 排名）；
- 避免无效请求（HTTP 400 算选手分）：请求体构造要严格按端点格式校验。

TODO(骨架): 只给配置承载与接口，调用实现待 M1。
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class ModelConfig:
    model_api: str  # submission.yaml 里的 google-cloud/<id>
    model_name: str  # API 请求里实际传的模型名
    base_url: str
    api_key: str

    @classmethod
    def from_env(cls) -> "ModelConfig":
        """从评测方注入的环境变量构造。TODO(M1): 补原生面（Anthropic/Gemini）的选择逻辑。"""
        return cls(
            model_api=os.environ.get("MODEL_API", ""),
            model_name=os.environ.get("MODEL_NAME", ""),
            base_url=os.environ.get("MODEL_BASE_URL", ""),
            api_key=os.environ.get("MODEL_API_KEY", ""),
        )


class ModelClient:
    """骨架占位：流式对话调用 + 用量回报。"""

    def __init__(self, config: ModelConfig, transport) -> None:  # transport: Transport
        self._config = config
        self._transport = transport

    async def chat(self, messages: list[dict], **kwargs) -> str:
        """发一轮对话（流式），返回文本；内部负责 send_usage。TODO(M1) 实现。"""
        raise NotImplementedError
