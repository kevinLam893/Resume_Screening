# 新对话 / 新开发者交接

请先读 `README.md`、`AGENTS.md`、`PROJECT_MASTER.md`、`docs/governance/decisions.md` 及 `docs/development/development-progress.md`。

我们正在推进「简历 AI 管理系统」：公司内部 HR 工具，支持简历多通道入库、列表管理与自然语言对话检索。

技术基线：

- Admin：Vue 3 + TypeScript + Vite + Element Plus
- Backend：Python + FastAPI
- DB：PostgreSQL + pgvector + Alembic
- 架构：模块化单体
- AI：LLMAdapter / EmbeddingAdapter（OpenAI 兼容）
- 入库：上传 / URL·RPA / 邮箱 IMAP

产品原则：

- AI 仅辅助筛选，录用由 HR 确认。
- 简历 PII 最小权限；密钥不进 Git。
- RPA 失败不得阻塞人工上传。

请勿一次生成整个系统。先读取进度，再选择 backlog 中一个最小任务。每个任务交付需包含修改档案、测试结果、验收证据、风险及文件更新。
