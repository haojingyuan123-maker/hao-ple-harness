# artifacts/ — 由官方工具生成，禁止手改

这个目录是 harness 在 29 个公开 dev 任务上的产物与清单，
由官方仓库（google-research/ple）的命令生成并自动哈希：

```bash
uv run python eval/run.py ../kaggle-harness        # 跑 dev 集并写本目录
uv run python -m kit artifacts ../kaggle-harness   # 按评测方口径校验
```

校验红线（kit artifacts / 比赛规则）：
- 总大小 ≤ 512 MiB、文件数 ≤ 10,000；
- 无 Git LFS、无符号链接、必须是解包目录；
- Stage 2 会复核本目录并随机抽 dev 任务实跑复现，对不上或硬编码 → 取消资格。

当前状态：**尚未生成**（只有本说明与 .gitkeep 占位）。首次生成在里程碑 M2。
