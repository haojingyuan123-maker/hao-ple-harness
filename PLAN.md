# PLE Agent Harness — 开工计划（PLAN）

比赛：Google – Agent Harness on Physical-Engineering's Last Exam（Kaggle）
账号：@haojingyuan123（已 Join，单人队）
定版日期：2026-11-27

> **一句话结论**：这不是"交一个模型答题"，而是交一套**开源 agent harness（驱动模型的软件层）**：
> 先用一篇 ≤2000 词的 Kaggle Writeup + 可复现仓库过 Stage 1 资格门（Top 100），
> 再由官方在 **56 个隐藏工程任务**上实跑 harness（每题最长 6 小时、跑 3 轮）定前三名。
> 奖池 $400,000，只奖前 3（$250K / $100K / $50K），且 Stage 2 均分须 ≥ 0.138 才有资格上榜。

---

## 0. 先纠正一个口径（与最初简报不同）

- "85 个工程任务" = **29 个公开 dev 任务 + 56 个隐藏 test 任务**，不是 85 个隐藏任务。
- Stage 2 实跑的是 **56 个隐藏任务 × 3 轮 = 168 次运行**。
- 学科分布（全集 85，官方 README）：结构 10 / 土木 18 / 电气 27 / 机械 30。
  隐藏 56 的官方分布：结构 6 / 土木 9 / 电气 18 / 机械 23
  （由此推算 dev 29 ≈ 结构 4 / 土木 9 / 电气 9 / 机械 7 —— 此为减法推算，官方未单独公布，标为推算值）。

## 1. 规则定版（已核实，附来源）

主要来源（均为 2026-11-27 当日读取）：
- [S1] Kaggle 比赛主页 https://www.kaggle.com/competitions/physical-engineerings-last-exam （含 Minimum Requirements、Stage 1 Rubric、Stage 2 评测、Sponsored Models、How to Submit）
- [S2] 官方指南 https://ple-bench.com/competition/guide （仓库结构、submission.yaml 字段、运行时环境变量、容器契约）
- [S3] 官方仓库 https://github.com/google-research/ple （README、快速开始、样例、学科分布）
- [S4] 协议规范 https://github.com/google-research/ple/blob/main/docs/protocol.md （serve protocol v1 全文）

### 1.1 Stage 1 — 资格门（四项全过才会被评分）[S1]

1. **Kaggle Writeup**：≤ 2,000 词，覆盖 5 项 rubric，必须含 3 张图：
   ① 架构图 ② score-vs-cost 图 ③ dev 集失败分类图。草稿未提交不算。
2. **GitHub 仓库 + 40 位 commit SHA**：填在 Writeup 的 `Project Links` 下。
   仓库根目录必须有：`submission.yaml`、`serve.py` / `harness.py`、Apache-2.0 或 MIT 的 LICENSE、
   以及**解包状态的 `artifacts/` 目录**。比赛期间可私有（须装 ple-submission GitHub App），
   比赛结束时必须转公开。
3. **`model_api` 必须是官方赞助模型**（`google-cloud/<id>`，见 1.4）。
   本地开发不限模型：可用自托管开源权重模型或个人 API key 跑实验、生成 artifacts，
   提交前把 `model_api` 改成目标赞助模型**不算违规**（须在 Writeup 里写明本地用的模型与 judge 设置；
   官方会用官方 judge 重新给 artifacts 打分）。
4. **过 kit 校验**：`uv run python -m kit check` 与 `uv run python -m kit artifacts`（PLE Competition Kit）。
   `artifacts/` 必须由 `uv run python eval/run.py` 生成：≤ 512 MiB、≤ 10,000 个文件、无 Git LFS、无符号链接。

通过自动校验后按 Writeup rubric 打分，**Top 100 进 Stage 2**；官方还可能用一小部分隐藏任务做预筛。[S1]

### 1.2 Stage 1 Writeup Rubric（100 分）[S1]

| # | 维度 | 分 | 要点 |
|---|------|----|------|
| 1 | Insight & Failure Analysis | 25 | 讲清非显而易见的发现；展示真实 dev 失败（读错图纸标注、选错规范条文、单位错误、过早收尾）；受控消融（加了 X，dev 分从 A 到 B）；写明试过但失败的想法 |
| 2 | Engineering Reasoning | 25 | 选一个具体 dev 任务，把 agent 轨迹与执业工程师工作流逐步对照；指出推理站得住/走捷径之处；点明哪些领域技能（读 CAD/PDF 图纸、查规范表、跑求解器）决定成败 |
| 3 | Cross-Model Generalizability | 15 | 在 29 个 dev 任务上至少测 2 个模型（可含本地开源/个人 API），最好跨模型家族；给出对比表（精度与 token 成本）；说明哪些改动对所有模型都有效、哪些只对单个模型有效 |
| 4 | Efficiency & Scaling | 20 | dev 分数 vs 计算预算（调用数/token/运行时/并行验证次数）曲线；标出精度平台期并估算剩余空间 |
| 5 | Clarity & Visuals | 15 | 面向无土木/机械/电气背景的 ML 研究者写；核心发现放开头；3 张必备图齐全；严守 2000 词 |

### 1.3 Stage 2 — 隐藏任务实跑（决定名次）[S1]

- 评测方 clone 你提交的 commit，在 `debian:bookworm` 构建容器里跑一次 `install`
  （30 分钟超时；`/opt/harness` 压缩后 ≤ 2 GiB），并做冒烟测试：
  `serve` 须在 120 秒内绑定 `0.0.0.0:$PORT`、能写测试文件、能发 `done`。
- 先复核你提交的 `artifacts/`（29 个 dev 任务）并**随机抽若干 dev 任务实跑复现**；
  复现失败或硬编码输出 → 取消资格。
- 每个隐藏任务一个隔离容器：**2 CPU / 4 GB RAM / `/opt/harness` 只读 /
  可写 1 GB `/tmp` 与 `$HOME` / 每题 6 小时上限**，通过 WebSocket 协议交互（见第 2 节）。
- 打分：验证脚本查定量计算、CAD/IFC 几何与约束；开放式交付物由 LLM judge
  （**Claude Opus 5.5**）按 0.0–1.0 打分。没发 `done`/`error` 帧就超时/未评分的任务记 **0.0**。
- 每名决赛选手跑 **3 轮 × 56 题**；排名依据 = 均分的 **performance-cost Pareto 前沿**
  （均分 + 平均成本，成本按官方定价页计算）。**均分 ≥ 0.138 才能进前沿拿奖**。
  前三名按均分排；同分先比 Stage 1 Writeup 分，再比 Kaggle 提交时间（早者优先）。
- 评测方故障/赞助端点限流会自动重试不扣分；但**你这边**的 HTTP 400、未恢复的崩溃、
  超时都算你的分。所有选手的分数与成本会被公开。

### 1.4 赞助模型（model_api 只能选这些）[S1]

共 11 个（Kaggle 主页注：上线后新增了 3 个 Gemini 4，列表可能继续更新）：

| model_api | 家族 |
|---|---|
| google-cloud/gemini-4-carbon / -neon / -hydrogen / -argon | Gemini |
| google-cloud/gemini-3.8-flash | Gemini |
| google-cloud/gemini-3.1-pro-preview | Gemini |
| google-cloud/gemma-4-26b | Gemma（开源权重） |
| google-cloud/claude-opus-5-5 | Claude |
| google-cloud/gpt-oss-120b | 开源权重 |
| google-cloud/glm-5.2 | GLM（开源权重） |
| google-cloud/llama-4-maverick | Llama（开源权重） |

Stage 2 里模型经评测代理注入（环境变量 `MODEL_BASE_URL`/`OPENAI_BASE_URL`、
`ANTHROPIC_BASE_URL`、`GOOGLE_GEMINI_BASE_URL` 及对应 key），Google 免费提供评测 key；
代理会**封掉自定义 API key（.env）、外部模型服务器和联网搜索**。[S1][S2]

### 1.5 时间线

| 节点 | 时间 | 来源 |
|---|---|---|
| 比赛开始 | 2026-11-09 | 二级来源（devgrantsdaily 等），官方主页未单独列 |
| **最终提交截止** | **2027-01-05 23:59 UTC = 2027-01-06 07:59 CST** | 官方口径（多方转引 Kaggle 官方页原文）[S1 相关] |
| Stage 1 评审完成 | 2027-01-19 前 | ⚠️未核实：仅二级来源（oneshopai），未在官方页面读到 |
| Stage 2 获奖公布 | 2027-01-26 | ⚠️未核实：仅二级来源，未在官方页面读到 |

资格（二级来源与 Kaggle 规则口径一致，未逐条读官方 Rules 页）：18 岁以上；
全球可参赛（制裁地区除外：克里米亚/DNR/LNR、古巴、伊朗、朝鲜等）；队伍 ≤ 5 人；每队一份提交；
获奖代码 Apache-2.0 或 MIT 开源，Writeup 为 CC BY 4.0（CC BY 出处为二级来源，标未核实）。

### 1.6 提交动作（官方 How to Submit）[S1][S3]

1. clone `google-research/ple`，从样例起步（官方样例见 3.2）。
2. `uv run python -m kit check ../my-harness` 校验；
   `uv run python eval/run.py ../my-harness` 跑 dev 集生成 `artifacts/`；
   `uv run python -m kit artifacts ../my-harness` 复核。
3. 代码 + `submission.yaml` + `artifacts/` **一次提交**（one commit），push 到 GitHub。
4. Kaggle → Writeups 标签 → New Writeup → Project Links 挂仓库链接 →
   40 位 commit SHA 写在顶部 → Submit。ple-bench.com 的直接报名通道已关闭，只走 Kaggle Writeups。

## 2. 评测接口定版：serve protocol v1 [S4]

harness 是一个 **WebSocket 服务器**（`serve.py`），与评测方一对一连到任务容器；
harness 本身不直接碰任务容器文件系统，一切动作都经协议请求评测方执行。

### 2.1 任务帧（评测方 → harness，连接后第一帧）

```json
{
  "type": "task", "protocol": 1, "session": "<id>",
  "instruction": "<任务原文>",
  "workdir": "/app",
  "limits": {
    "agent_timeout_sec": 21600,
    "exec_timeout_sec": 600,
    "max_output_bytes": 100000,
    "max_write_bytes": 10000000
  },
  "mcp_servers": [{"name": "apps", "url": "http://127.0.0.1:8000/mcp/", "transport": "streamable-http"}]
}
```

- `mcp_servers` 通常为空数组；非空时是任务自带的应用服务器（文档、表格、邮件、CAD 等），
  只能从任务容器内部经 `http` 请求访问。
- 帧格式：UTF-8 文本帧、单帧一个 JSON、**≤ 16 MiB**。

### 2.2 请求（harness → 评测方，均带自选 `id`，各回一个 `result`）

| 请求 | 关键字段 | 结果字段 | 备注 |
|---|---|---|---|
| `exec` | command, timeout_sec | exit_code, output, truncated, timed_out | `bash -c` 在 workdir 以任务用户运行；**每次新子 shell**（cd/环境变量不延续，文件延续）；输出 >100KB 截头尾；超时默认 120s、上限 exec_timeout_sec，超时 exit_code=124 |
| `read_file` | path | ok, content_b64, size, truncated | Base64 传字节；单次 ≤ 10 MB；相对路径按 workdir 解析 |
| `write_file` | path, content_b64, append | ok, size | 单次 ≤ 10 MB，大文件用 append 分片；自动建父目录 |
| `http` | method, url, headers, body_b64 | ok, status, headers, body_b64, truncated | 只能打 `mcp_servers` 的 URL；MCP 走 Streamable HTTP JSON-RPC（initialize → notifications/initialized → tools/list → tools/call），要复用 `Mcp-Session-Id` 并带回 `MCP-Protocol-Version`；重定向不跟随；工具目录可达数百个（~500 KB） |

- 并发：**最多 8 个请求同时在飞**；第 9 个会阻塞评测方读帧（连排在后面的 `done` 一起堵），并发控制必须自己做。
- 服务器须关 keepalive ping（`ping_interval=None`），或让 ping_timeout 大于最长命令时长；`max_size` 设 16 MiB。

### 2.3 单向消息与收尾（无回复）

| 消息 | 用途 |
|---|---|
| `log` {text} | 写一行运行日志 |
| `usage` {model, input_tokens, output_tokens, cache_read_tokens} | 每调用一次模型报一次用量（成本核算靠它，必须如实报） |
| `done` {final_message} | 正常收尾；final_message 会交给评分方与交付物一起看，要写清产出了什么、文件在哪 |
| `error` {message} | 提前结束；已写入的交付物仍会被评分 |

- 超时：评测方发 `{"type":"cancel","reason":"timeout"}`，在飞请求以 ok:false 回绝；
  WebSocket 再保留 ≤ 10 秒让你发 `done`/`error` 并刷完 log/usage。**必须预留时间预算，
  收到 cancel 立刻用当前最佳总结发 done。**
- 交付物格式：评分方能直接抽取的是 .txt/.md/.csv/.json/.yaml/.yml/.py/.html/.xml、
  .docx/.xlsx/.pptx、.pdf；其他二进制只按文件名+大小登记。可选格式时优先选这些。
- 出站网络只有 egress proxy 一条路：只允许去你声明的模型端点；连接 30 分钟无字节会被掐
  （长调用要流式）；代理内存上限 256 MiB，撑爆算你的故障。
- **算你故障、任务不重跑**的情况：发 done/error 前关连接/崩溃；畸形帧 > 20 个或单帧 > 16 MiB；
  启动 120 秒内没接受连接；撑爆代理内存；把任务容器磁盘/内存/进程打爆。
  评测方自身故障（Docker 错误、容器消失、代理停摆、主机/网络故障）会整题重跑，不扣分。

### 2.4 submission.yaml 字段 [S2]

```yaml
name: my-harness                          # 条目名
model_api: google-cloud/claude-opus-5-5   # 目标赞助模型（提交时）
install: >-                               # 构建时跑一次（root、有网）；{src}=/opt/harness/src
  uv venv --python 3.12 /opt/harness/venv
  && uv pip install --python /opt/harness/venv/bin/python -r {src}/requirements.txt
serve: /opt/harness/venv/bin/python {src}/serve.py   # 在 $PORT 起服务
env:                                      # 可选，非敏感字符串配置
  LOG_LEVEL: "info"
```

构建后只保留 `/opt/harness`；运行时禁止下载包。运行时注入的环境变量 [S2]：
`PORT`、`MODEL_API`、`MODEL_NAME`、`MODEL_BASE_URL`、`MODEL_API_KEY`
（并镜像为 `OPENAI_BASE_URL`/`OPENAI_API_KEY`）、`ANTHROPIC_BASE_URL`/`ANTHROPIC_API_KEY`、
`GOOGLE_GEMINI_BASE_URL`/`GEMINI_API_KEY`，外加 submission.yaml 的 env 原样透传。
**仓库里不许放任何 API key。**

### 2.5 本地开发环境 [S3]

- 需要 **Docker + uv**；`uv tool install harbor==0.20.0 --with websockets`（Harbor 跑 dev 任务，
  kit 的 agent 需要 websockets）。
- 29 个 dev 任务在 **Hugging Face 门控数据集**里：要在数据集页接受条款并建 read token（`HF_TOKEN`）。
- 本地跑赞助模型：用 `kit/model_proxy` 起本地代理，计费到自己的 Google Cloud 项目
  （`gcloud auth application-default login` + `VERTEXAI_PROJECT` + `MODEL_PROXY_KEY`）；
  或者本地实验/生成 artifacts 时用任意自己的模型（个人 key 或自托管），提交前再改 model_api。
- `uv run python eval/run.py --artifacts ../my-harness` 可离线复评 artifacts（只调 judge）。

## 3. harness 能力清单（按协议与 rubric 倒推）

### 3.1 必须有（不过线就 0 分/被取消资格）

- [ ] **协议正确性**：120 秒内绑定 `0.0.0.0:$PORT`；帧 ≤16 MiB；畸形帧零容忍（>20 个整题作废）；
      8 并发上限的请求调度；`ping_interval=None`；收到 `cancel` 后 10 秒内发 `done`。
- [ ] **模型接入**：只读环境变量拿 base_url/key/model（OpenAI 兼容为通用面，Claude/Gemini 有原生面）；
      流式调用防代理掐线；每次调用后如实发 `usage`；HTTP 400 等无效请求要避免（算分）。
- [ ] **工具执行层**：exec（注意子 shell 不延续状态、输出截断）、read/write_file（Base64、10 MB 分片+append）、
      http→MCP（会话头复用、工具目录可能数百个要做筛选/分页处理）。
- [ ] **时间预算管理**：以 `agent_timeout_sec` 为总预算做规划，预留收尾时间；长任务分阶段落盘，
      任何时刻被 cancel 都能给出"当前最佳交付 + 总结"。
- [ ] **交付纪律**：交付物写到 instruction 指定的确切路径；格式优先选可直接抽取的；
      收尾前停掉自己起的后台进程（尤其 `env -i` 起的，评测方标记不到）；`done.final_message` 写清产物清单。
- [ ] **可复现**：artifacts 由 eval/run.py 生成且能被随机抽查实跑复现；禁止硬编码 dev 输出。

### 3.2 拿分关键（Stage 2 均分 + Stage 1 rubric）

- [ ] **任务理解与规划**：先盘点 workdir 文件（图纸/PDF/数据表/邮件），再定计划；把 6 小时预算切成
      「勘察 → 计算/建模 → 交付 → 自检」阶段。
- [ ] **工程领域技能**（rubric 第 2 项点名）：读 CAD/PDF 图纸与标注、查规范条文与表格、
      跑求解器/脚本做定量计算、单位换算与量纲校验、几何（IFC/CAD）产出。
- [ ] **自检与验证回路**：交付前用脚本复算关键数字、做约束检查（verification scripts 的口径），
      失败就修；这也是 Efficiency 项里"并行验证次数"的素材。
- [ ] **失败恢复**：exec 非零退出、文件缺失、MCP 报错时换路径重试而不是空转；
      模型输出不合法时做结构化修复。
- [ ] **成本意识**：Pareto 排名看均分+平均成本——上下文压缩、缓存复用、按难度选调用规模、
      避免无谓的长上下文重发；score-vs-cost 曲线本身就是 rubric 第 4 项（20 分）。
- [ ] **实验与写作素材**（Stage 1）：dev 集失败分类统计、至少 2 个模型的对比表、受控消融记录、
      一个任务的工程师工作流对照 walkthrough、3 张必备图的数据在开发期就要顺手攒。

### 3.3 起步策略

官方有 8 个可运行样例 [S3]：`minimal`、`plan-verify`、`node-protocol`（紧凑型）、
`custom-openai`、`local-model`（完整自定义）、`hermes-opus`、`pi-opus`、`agy-gemini`（现成 agent 适配）。
建议从 `plan-verify` 或 `pi-opus` 拷一份起步，先跑通 kit check + 冒烟，再逐步换上自己的 agent loop，
不要从零手写协议层（taskbridge.py 已有官方实现可参考/复用）。

## 4. 建议仓库结构（已按此建骨架，见本目录）

```
kaggle-harness/                # 本目录即未来提交仓库的根（git 仓库）
├── PLAN.md                    # 本文件（开工计划；正式提交前可移出或保留均可）
├── README.md                  # 条目说明（草稿）
├── LICENSE                    # Apache-2.0（提交前换成官方全文）
├── submission.yaml            # 条目声明：name / model_api / install / serve / env
├── serve.py                   # WebSocket 服务器骨架（协议 v1 传输层）
├── harness.py                 # agent loop 入口骨架（serve.py 调用）
├── ple_harness/               # harness 内部模块（全部为骨架占位）
│   ├── protocol.py            # 帧类型与常量
│   ├── transport.py           # 请求调度（id 分配、≤8 并发、result 路由）
│   ├── model_client.py        # 读环境变量的模型客户端（流式 + usage 上报）
│   ├── tools.py               # exec / read_file / write_file / http 封装
│   ├── mcp_client.py          # 任务 MCP 服务器的 JSON-RPC 客户端
│   ├── budget.py              # 时间/token 预算与 cancel 处理
│   └── verify.py              # 交付前自检（复算、约束、文件清单）
├── requirements.txt           # install 阶段装的依赖
├── artifacts/                 # 由 eval/run.py 生成，禁止手改（见内附 README）
├── writeup/
│   └── WRITEUP_OUTLINE.md     # Stage 1 Writeup 提纲（按 rubric 配词数）
└── docs/
    └── ARCHITECTURE.md        # 架构说明（架构图素材源）
```

## 5. 里程碑（从 2027-01-06 07:59 CST 截止倒推）

> 总窗口约 40 天。原则：**artifacts 生成是最长的一环**（29 个 dev 任务实跑），必须早启动；
> 同分时早提交优先，目标比截止早 ≥ 24 小时交掉。

| 里程碑 | 目标日期 | 内容 | 出口标准 |
|---|---|---|---|
| M0 环境打通 | 12-03 前 | clone google-research/ple；装 Docker/uv/Harbor；HF 门控数据集接受条款 + 建 HF_TOKEN；拷一个官方样例到独立仓库 | 未改样的样例过 `kit check`（含冒烟） |
| M0.5 账号前置 | 12-03 前（并行） | Kaggle 账号身份验证问题解决（见风险 R1）；GitHub 仓库建好（私有可，装 ple-submission App） | Writeup 提交通道确认可用 |
| M1 协议跑通 | 12-10 前 | 自己的 harness（可先薄封装样例 loop）端到端跑通 3–5 个 dev 任务 | 无畸形帧、无超时 0 分；done/usage 正常 |
| M2 全量 dev 首跑 | 12-18 前 | 模型 A（自有 key/本地）跑满 29 题，生成 artifacts，过 `kit artifacts`；建立失败分类表 | dev 分数与成本基线出炉 |
| M3 跨模型与消融 | 12-26 前 | 模型 B 再跑 29 题（rubric 第 3 项）；做 2–3 个受控消融；定目标 model_api；攒 score-vs-cost 数据 | 对比表 + 消融结论 + 模型定版 |
| M4 加固与复跑 | 01-02 前 | 修 M2/M3 暴露的前三类失败；加固 cancel/预算/自检；用定版配置复跑生成最终 artifacts；`kit check` 全绿 | 最终 artifacts 过校验且可复现 |
| M5 写作与提交 | 01-04 前交 | Writeup ≤2000 词 + 3 图定稿；仓库转公开、记 40 位 SHA；Kaggle Writeup 提交 | **01-04 完成提交**（留 2 天缓冲） |
| 缓冲 | 01-05 ~ 01-06 07:59 | 只处理突发问题，不做功能改动 | — |

## 6. 风险点

| # | 风险 | 说明 | 对策 |
|---|---|---|---|
| R1 | **Kaggle 账号验证未过（最紧迫）** | 账号 @haojingyuan123 已 Join，但手机验证被 Kaggle 拒、转 Persona 身份核验（证件+自拍）尚未完成；Writeup 提交大概率需要已验证账号——这是提交通道问题，不是代码问题 | 用户本人尽快在手机上完成 Persona 核验（或换号码再试短信验证）；在 M0.5 就确认，别拖到 1 月 |
| R2 | **本机环境可能跑不动本地评测** | 本 VM 约 8 GB 内存、无 GPU，且 Docker 是否可用未确认；Harbor 跑 dev 任务要起容器，29 题实跑对 CPU/内存/磁盘和墙钟都是压力 | M0 第一件事验 Docker；跑不动就换机器/云主机跑 eval，harness 开发本身不受影响 |
| R3 | **dev 实跑的墙钟成本** | 每题上限 6 小时，29 题 × 至少 2 个模型（rubric 要求）+ 复跑，串行会吃掉数天 | 早跑、分批跑、并行跑（注意本机资源）；先小样本调通再全量 |
| R4 | 本地模型费用 | 本地跑赞助模型走自己的 GCP 项目计费；用个人 API key 跑 frontier 模型跑满 58+ 题次也不便宜 | 先用便宜模型/小样本调 harness，贵模型只跑关键对比；全程记 usage 估算 Stage 2 成本位 |
| R5 | Pareto 成本翻车 | 只堆精度选最贵模型，平均成本过高会被前沿挤掉；均分 < 0.138 直接无奖 | M3 用 score-vs-cost 数据定模型与调用策略，把"性价比"当一等目标 |
| R6 | 协议纪律翻车 | 畸形帧 >20、帧 >16 MiB、8 并发堵死 done、ping 保活掐线、超时后没发 done——任一都可能整题 0 分 | transport 层集中管控并写协议级自测；M1 就用 kit 冒烟反复压 |
| R7 | 复现抽查 | Stage 2 会随机抽 dev 任务实跑复现，artifacts 与实跑对不上或硬编码 → 取消资格 | artifacts 只由 eval/run.py 生成；harness 逻辑对 dev/test 一视同仁 |
| R8 | 规则/模型列表变动 | 官方已赛中新增过 3 个模型，明说列表可能继续更新；kit 与协议也可能小改 | 每周扫一眼 Kaggle 主页与 ple 仓库更新；M4 冻结前再核一遍规则 |
| R9 | Writeup 被低估 | Stage 1 是 100 分主观 rubric 且只放 Top 100；工程做得好但写得差照样出局 | 开发期就按 rubric 攒素材（失败分类、消融、对比表）；M5 留足写作时间，严守 2000 词与 3 图 |

## 7. 未核实清单（不要当定论）

1. Stage 1 评审完成日（2027-01-19）与获奖公布日（2027-01-26）：仅二级来源，官方页面未读到。
2. 成本（average cost）的精确计算公式：官方只给了 Google Cloud 定价页链接，未逐项核对；
   已知与每次调用的 `usage` 上报和所选模型定价相关。
3. Writeup 的 CC BY 4.0 许可要求：二级来源；仓库代码的 Apache-2.0/MIT 要求已由官方确认。
4. dev 29 题的学科分布（结构 4 / 土木 9 / 电气 9 / 机械 7）：由全集减隐藏集推算，官方未单独公布。
5. Kaggle 主页提到的 `physical-engineerings-last-exam/submission-template` 起步路径：
   官方仓库根目录实际给的是 `sample_submissions/`（8 个样例），模板路径未单独打开核对。
6. HF 门控数据集的确切 repo 名与条款细节：README 只给了链接，未打开数据集页（需登录接受条款）。
7. 是否存在独立的"报名截止"：二级来源称时间线未单列 Entry Deadline，只有最终提交截止；
   账号已 Join，此项不影响我们。
8. Stage 2 构建/运行镜像细节（如 Python 版本上限）：已知构建容器为 debian:bookworm、
   样例 install 用 Python 3.12；更多限制以 kit/README.md 为准（尚未逐行读完）。

## 8. 下一步（本计划之后的第一批动作）

1. 用户侧：完成 Kaggle 身份验证（R1）；建 GitHub 仓库并决定公开/私有策略。
2. 环境侧：验 Docker → clone ple → 跑通官方样例的 kit check（M0）。
3. 开发侧：在本骨架上先实现 transport + model_client 的最小闭环（M1）。
