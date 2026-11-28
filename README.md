# hao-ple-harness（暂名）

一个开源 **agent harness**：驱动 Google 赞助模型完成 Physical-Engineering's Last Exam（PLE）
的工程任务——结构、土木、电气、机械四类真实工程交付（计算书、设计审查、图纸、技术备忘录）。

参赛：Kaggle「Google – Agent Harness on Physical-Engineering's Last Exam」
（Stage 1 Writeup + 仓库资格门 → Stage 2 在 56 个隐藏任务上实跑）。

> 当前状态：**骨架阶段**。协议层与模块边界已定，agent loop 为占位实现。
> 开工计划与规则定版见 [PLAN.md](PLAN.md)。

## 它是怎么跑的

```
serve.py (WebSocket server) <--协议 v1--> 评测方 --> 任务容器（项目文件、bash、MCP 应用）
        |
        +---- egress proxy ----> 赞助模型 API（唯一出站）
```

- 评测方连入后发 `task` 帧（任务原文、workdir、时限、MCP 服务器列表）。
- harness 通过 `exec` / `read_file` / `write_file` / `http`(MCP) 请求在任务容器里干活。
- 每次模型调用后发 `usage` 上报 token；干完发 `done`（附总结，评分方会看）。

## 仓库结构

| 路径 | 说明 |
|---|---|
| `submission.yaml` | 条目声明：name / model_api / install / serve / env |
| `serve.py` | WebSocket 服务器（协议 v1 传输层骨架） |
| `harness.py` | agent loop 入口（骨架） |
| `ple_harness/` | 内部模块：protocol / transport / model_client / tools / mcp_client / budget / verify |
| `artifacts/` | dev 集产物，由官方 `eval/run.py` 生成，**禁止手改** |
| `writeup/` | Stage 1 Writeup 提纲与素材 |
| `docs/` | 架构说明 |

## 本地开发

前置：Docker、uv、Harbor（`uv tool install harbor==0.20.0 --with websockets`）、
Hugging Face 门控数据集的 read token。流程（在官方 `google-research/ple` 仓库里执行）：

```bash
uv run python -m kit check ../kaggle-harness        # 容器与冒烟校验
uv run python eval/run.py ../kaggle-harness         # 跑 29 个 dev 任务并生成 artifacts/
uv run python -m kit artifacts ../kaggle-harness    # 按评测方口径复核 artifacts/
```

## License

Apache-2.0（见 LICENSE；正式提交前替换为官方全文）。
