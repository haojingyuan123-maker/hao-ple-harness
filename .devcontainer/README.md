# .devcontainer 说明

Kaggle Agent Harness（PLE）评测机配置，依据 `docs/EVAL_LOCATION_DECISION.md`（2026-11-28）：
本机无 Docker、内存仅约 400M 可用，首选 GitHub Codespaces 免费档（4 核 / 16 GB，
免费 120 核时/月，约 30 小时/月）跑评测。

- 基础镜像：Python 3.12（与 `submission.yaml` 的 `uv venv --python 3.12` 一致）。
- `docker-in-docker` feature：Codespaces 里以 privileged sidecar 跑 `docker:dind`，
  `/var/run/docker.sock` 挂进工作容器，Harbor 才能起任务容器。
- `postCreateCommand`：装 uv，再装 Harbor 0.20.0（`--with websockets`，PLAN §2.5 口径），
  最后打印 docker / uv / harbor 版本自检。
- 仓库内禁止放任何 API key；HF 门控数据集的 read token（`HF_TOKEN`）另行由用户在
  数据集页接受条款后创建，不进仓库。

限制（决策文档原话）：30 分钟无操作自动停止，单次最长 12 小时；30 小时/月只够
M0 验证 + 少量 dev 题；跑完立刻把 artifacts 推回 GitHub，别只留在 Codespace 里。
