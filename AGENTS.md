# AGENTS.md — AI / 开发代理协作规范

本文件适用于 Cursor、ChatGPT、Claude Code、Copilot 及其他参与本专案的 AI 或工程人员。

## 1. 开工前必读

每次开始任务前，依序阅读：

1. `README.md`
2. `PROJECT_MASTER.md`
3. `docs/governance/decisions.md`
4. `docs/development/development-progress.md`
5. 任务涉及的产品、架构、AI、安全规格

不得只依聊天记忆推测专案状态。若文件与程式码不一致，先报告差异，不要自行大规模重构。

## 2. 决策纪律

- **CONFIRMED**：遵循，不任意推翻。
- **BASELINE**：可以提出替代方案，但先说明成本、收益、迁移影响。
- **PENDING**：不得当作已决定；先提出选项与建议。
- **VALIDATION**：先设计验证方法，再作结论。
- 不得将模型猜测、示例数值或临时 Mock 标成正式规格。

## 3. 技术边界

- Admin：Vue 3 + TypeScript + Vite + Element Plus。
- Backend：Python 3.11+ + FastAPI。
- DB：PostgreSQL + pgvector + Alembic。
- 架构：模块化单体；不为了「看起来先进」拆微服务。
- AI 供应商必须经 `LLMAdapter` / `EmbeddingAdapter`；业务层不得绑定单一供应商。
- 初期不引入 Redis / MQ / Kubernetes（BASELINE）。
- ORM：SQLAlchemy 2.x。

## 4. 任务必须先定义

每个工程任务至少包含：

- 任务 ID、目标与非目标；
- 所属 Phase、优先級；
- 使用者故事 / 使用情境；
- 前端、后端、数据库、API 工作；
- 权限与隐私影响；
- 依赖与风险；
- 验收标准（可测试、可判定）；
- 测试方式；
- 文件更新要求。

若缺少关键资讯，先提出最少且必要的澄清问题；不要自行补造产品决策。

## 5. 简历产品不可违反原则

- AI 检索结果仅辅助筛选，录用决策由 HR 确认。
- 不把 AI 评分或排序当作官方录用结论。
- 简历含 PII：最小权限、可删除、密钥不进 Git。
- RPA / 爬虫仅限公司授权账号与内部使用；Cookie / 密码不进仓库。
- 采集失败不得阻塞人工上传主流程。

## 6. 工程品质

- API 权限由服务端验证；不得信任客户端传入的 userId 作为授权依据。
- 所有 DB schema 变更使用 Alembic migration。
- 不提交 API Key、密码、Cookie 或私密凭证。
- 重要操作有审计或可追踪的 ingest_jobs 日志。
- 有 loading / empty / error / retry 状态。
- 不引入无明确需求的依赖或基础设施。

## 7. 每次交付回报格式

完成任务后更新 `docs/development/development-progress.md`，并回报：

1. 已修改 / 新增档案；
2. 实作内容与对应任务 ID；
3. 执行过的测试及结果（未测试要明说）；
4. 尚未完成、已知限制与风险；
5. 文件是否同步更新；
6. 下一个可执行任务。

禁止只说「已完成」而没有档案、测试或验收证据。
