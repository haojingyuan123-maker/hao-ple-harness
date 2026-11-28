# M0 环境验证结论（2026-11-27 晚，实测）

> 对应 PLAN.md §5 里程碑 M0（12-03 前）与风险 R2。
> 结论一句话：**本机跑 Docker 本地评测目前不可行；但 harness 的协议开发
> 不依赖 Docker，已先行跑通。**

## 实测结果（2026-11-27 21:00 左右，Asia/Shanghai）

| 项 | 结果 |
|---|---|
| Docker | 未安装：`docker: command not found`，`/var/lib/docker` 不存在 |
| uv | 未安装：`uv: command not found` |
| podman / nerdctl | 均未安装 |
| Python | 3.12.3（系统自带）；`python3 -m venv` 可用 |
| 内存 | 总 7.7 GiB，检查时可用仅约 350–415 MiB，swap 已在用（417–428 MiB） |
| 磁盘 | `/home/hatch` 可用 144 GiB——磁盘不是瓶颈 |
| CPU | nproc 4（共享 VM，配额约 1.5 核） |
| venv 验证 | `.venv/` 已建（gitignored，仅本地），`websockets 17.4` + `httpx 0.29.0` 安装成功 |

## 已完成的工作（本机、无 Docker）

1. **Transport 传输层已实现**（`ple_harness/transport.py`，M1 核心）：
   请求 id 分配与 result 路由、≤8 并发闸门、log/usage/done/error 发送、
   16 MiB 帧校验、cancel 置位并快速失败在飞请求。
2. **假评测方冒烟测试通过**（`tests/smoke_protocol.py`，0.2 秒）：
   - serve.py 能绑定 `0.0.0.0:$PORT`、收 task 帧；harness 仍是骨架时
     error 帧正常送达（`harness crashed: NotImplementedError...`，符合预期）。
   - Transport.call 的 exec 请求往返、log/usage/done 三帧全部 round-trip。
   - 运行：`.venv/bin/python tests/smoke_protocol.py`，退出码 0。
3. **上游参考未拿到**：`git clone --depth 1 https://github.com/google-research/ple`
   失败（curl 56，连接中断；后台准备阶段网络受限）。Transport 是按
   PLAN.md 第 2 节协议定版实现的，拿到上游 `sample_submissions/taskbridge.py`
   后须逐项对齐，尤其 result 回复帧格式与 cancel 语义。

## 待决定的事（需要用户/主代理定）

- **A. 在本机装 Docker 再试**：有 root、apt 可用，装得上；但内存只剩
  约 400 MiB 可用，Docker daemon + Harbor 任务容器很可能 OOM，
  且 PLAN 要求每题 2 CPU / 4 GB——本机根本达不到单题配置。
  建议：先只做安装可行性验证，别直接拿它跑 29 题。
- **B. 换地方跑 eval，本机只做 harness 开发**：协议开发、serve、
  Transport、model_client 都不需要 Docker；dev 任务实跑（29 题）
  放到另一台机器/云主机上跑。这是 PLAN.md R2 原定的后备路线。
  候选机器可复用之前已调研的免费 4 核 8G 选项（Uppcoder / 电信
  TeleAgent 云电脑 / 阿里云 ECS 免费试用），但三者均无 GPU 且
  是否装得下 Docker + Harbor 需另验。
- **C. 时间点**：M0 截止 12-03，离 2027-01-06 07:59 CST 最终提交
  还有约 40 天；artifacts 生成是最长的一环，eval 落点越早定越好。

## 已过时的记录（别再当真）

- PLAN.md 风险 R1 写着“Kaggle 手机验证未过”——已过时：用户已于
  2026-11-27 20:06 在自己手机上完成验证（主聊天已确认，看板已更新）。
  下次改 PLAN 时把 R1 划掉。
- 华为×小红书 Skill 创新赛已于 2026-11-27 取消，不要再按“11 月 28 日
  前定去不去”去提醒用户。
