# Kaggle 本地评测落点决策（2026-11-28 早，待用户定）

> 背景见 `M0_ENV_VERDICT.md`（2026-11-27 晚实测）与 `PLAN.md` §5 M0（12-03 前）。
> 结论一句话：**本机跑不了 Docker 评测；首选 GitHub Codespaces 免费档验证，
> 阿里云 ECS 作后备；Uppcoder 已排除。**

## 已实测的本机状况（2026-11-27 晚）

- Docker / uv / podman 均未安装；`docker: command not found`。
- 内存总 7.7 GiB，检查时可用仅约 350–415 MiB，swap 已在用；PLAN 要求每题
  2 CPU / 4 GB，本机根本达不到单题配置。
- 磁盘 `/home/hatch` 可用 144 GiB——磁盘不是瓶颈（2026-11-28 早复核仍为 144G 可用）。
- 协议层开发不依赖 Docker，已先行跑通（Transport + 假评测方冒烟测试 0.2 秒通过）。

## 四个落点对比

| 落点 | 能跑 Docker/Harbor 吗 | 配置 | 费用/门槛 | 结论 |
|---|---|---|---|---|
| **GitHub Codespaces（首选）** | **能**：默认镜像支持 Docker-in-Docker（privileged sidecar 跑 `docker:dind`，`/var/run/docker.sock` 挂进工作容器） | 免费档可选 **4 核 / 16 GB**，120 核时/月 = 4 核机约 **30 小时/月**（2 核机 60 小时） | **$0**；已有 GitHub 账号 @haojingyuan123（刚合并绑定过），无需绑卡、无需实名 | **先试这个**：零新注册、配置超单题要求（2 CPU/4 GB），够跑 kit check、冒烟和少量 dev 题 |
| 阿里云 ECS 免费试用（后备） | 能：真虚拟机，可装 Docker（轻量应用服务器还有预装 Docker CE 镜像） | 个人版 300 元额度/3 个月，最高 4 核 8G；学生认证（学信网）可领 2 核 2G 1 个月 + 续领 6 个月 | $0 额度内；需**实名认证**；额度用完/到期后**不会自动停，会转按量扣费**——必须开「用完即停」、选「按使用流量」 | 可行但有花钱风险：4 核 8G 烧额度很快（官方建议 2 核 2G 才撑满 3 个月），而 2 核 2G 又低于单题 4 GB 要求；只在 Codespaces 不够用时再考虑 |
| Uppcoder（已排除） | **不能**：它本身就是 Swarm 上的一个隔离 Docker 容器（给 VS Code + 运行时），不是虚拟机，没有 Docker daemon 可用 | 免费 Spark 档：内存 2 GB、磁盘 2 GB | $0、免绑卡 | 配置连单题 4 GB 都不到，且跑不了 Harbor 任务容器；只适合放 demo，不适合做评测机 |
| 电信 TeleAgent 云电脑（未验，不推荐先试） | 未知：是台 Windows 云电脑，Docker Desktop 需要虚拟化支持，云电脑上是否开得了没验过 | 4 核 8G、约 140 GB 磁盘，手机号注册 | $0 | 留作备选，不作为第一落点；要试也得先验 Docker Desktop 能不能装 |

来源：Codespaces Docker-in-Docker 与免费额度（GitHub 官方文档转述的 2026-11-28 检索结果，
见 shedix.dev 对比表与 aiunplugged.in / nathanonn.com 的实测记录）；
Uppcoder 为容器而非虚拟机（websson-doo.com 介绍：每个 Code Lab 是 Swarm 上的隔离 Docker 容器，
免费档 2 GB 内存/2 GB 磁盘）；阿里云额度与避坑口径（developer.aliyun.com 2026-11-21 文章：
个人 300 元/3 个月、学生 2 核 2G、必须开「用完即停」）。

## Codespaces 的限制（先说清楚）

- 30 分钟无操作自动停止；单次最长 12 小时；停止 30 天后删除——**长跑要分批、
  跑完立刻把 artifacts 推回 GitHub**，别把成果只留在 Codespace 里。
- 30 小时/月（4 核机）只够 M0 验证 + 少量 dev 题；29 题全量 + 跨模型复跑
  远远不够，届时再定是续 Codespaces、还是上阿里云 ECS、还是只在本地做开发、
  把全量实跑留到官方 Stage 2（官方实跑不花我们的钱）。
- HF 门控数据集仍需用户一步：去数据集页接受条款 + 建一个 read token（`HF_TOKEN`），
  否则 29 题 dev 集下不下来。

## 落地步骤（Codespaces 路线，用户只需做第 1 步）

1. **用户（手机，约 2 分钟）：在 github.com/new 建一个空仓库**（名字如 `hao-ple-harness`，
   公开/私有都行，比赛期间私有须装 ple-submission GitHub App，结束时转公开）。
   注意：小王的 GitHub App 集成没有建仓权限（`create_repository` 返回 403，2026-11-27 实测），
   这一步只能用户本人建。
2. 小王把 `~/workspace/kaggle-harness/` 现有骨架（PLAN、submission.yaml、serve.py、
   ple_harness、tests、writeup 大纲）push 到该仓库，并补一个 `.devcontainer/devcontainer.json`
   （Ubuntu 基础镜像 + docker-in-docker feature），让 Codespace 开箱就有 Docker。
3. 小王在 Codespace（选 4 核 / 16 GB 机型）里装 uv 与 Harbor 0.20.0，clone
   `google-research/ple`，拷官方样例跑 `kit check`（含冒烟）——这就是 M0 的出口标准。
4. 用户在 HF 数据集页接受条款并建 read token 后，小王再跑 3–5 个 dev 任务验证 M1。

## 时间线

- M0 环境打通：**2026-12-03 前**（PLAN 里程碑）。
- 最终提交目标：**2027-01-04**（截止 2027-01-06 07:59 CST，留 2 天缓冲）。
- 今天是周六（2026-11-28），额度已于 04:20 重置，正好用周末时间把第 1 步办了，
  M0 就不至于拖到最后一刻。
