# Stage 1 Writeup 提纲（骨架）

硬约束：**总长 ≤ 2,000 词**；覆盖 5 项 rubric；含 3 张必备图；
核心发现放最前面；面向无土木/机械/电气背景的 ML 研究者写。
提交方式：Kaggle Writeups → New Writeup，Project Links 挂 GitHub 仓库，40 位 commit SHA 写顶部。

| 节 | 对应 rubric | 分 | 词数预算 | 素材来源（开发期就要攒） |
|---|---|---|---|---|
| 标题 + Headline finding | #5 Clarity | 15 | ~120 | M3/M4 的最强一条结论 |
| 1. Insight & Failure Analysis | #1 | 25 | ~550 | dev 失败分类表（图 3）、消融记录（加 X：A→B）、失败过的想法清单 |
| 2. Engineering Reasoning | #2 | 25 | ~550 | 选 1 个 dev 任务做轨迹 vs 执业工程师工作流对照；点明决定成败的领域技能 |
| 3. Cross-Model Generalizability | #3 | 15 | ~330 | ≥2 个模型 × 29 题对比表（精度 + token 成本）；哪些改动普适/哪些单模型有效 |
| 4. Efficiency & Scaling | #4 | 20 | ~330 | score-vs-cost 曲线（图 2）：平台期位置、剩余空间估算、自检/并行验证的性价比 |
| 5. 复现与设置说明 | （资格门） | — | ~120 | 本地模型与 judge 设置、artifacts 生成方式、目标 model_api 的选定理由 |

## 必备图清单

- [ ] 图 1 架构图：serve/transport/agent loop/verify 与评测方、任务容器、模型的关系（源：docs/ARCHITECTURE.md）
- [ ] 图 2 score-vs-cost 图：dev 分数 vs 预算（调用数/token/运行时），标平台期
- [ ] 图 3 dev 集失败分类图：按失败类型（读图错误/规范条文/单位/过早收尾/工具错误…）统计 29 题

## 待填数据（跑完 M2/M3 后回填）

- [ ] 模型 A / 模型 B 的 dev 均分与平均成本
- [ ] 消融实验至少 2 组（有 A→B 数字）
- [ ] walkthrough 任务编号与关键轨迹摘录
