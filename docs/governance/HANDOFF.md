# 新对话 / 新开发者交接

请先读 `README.md`、`AGENTS.md`、`PROJECT_MASTER.md`、`docs/governance/decisions.md` 及 `docs/development/development-progress.md`。

我们正在推进「简历 AI 管理系统」：公司内部 HR 工具，支持简历多通道入库、列表管理与自然语言对话检索（RAG）。

## 技术基线

- Admin：Vue 3 + TypeScript + Vite + Element Plus
- Backend：Python 3.11+ + FastAPI + SQLAlchemy 2 + Alembic
- DB：PostgreSQL + pgvector（远程库已启用 vector 扩展并完成初始迁移）
- AI：`LLMAdapter` / `EmbeddingAdapter`（OpenAI 兼容）；当前基线为**硅基流动**
  - LLM：`deepseek-ai/DeepSeek-V3`
  - Embedding：`BAAI/bge-m3`（维度 **1024**）
- 入库：上传 / URL·RPA（Playwright）/ 邮箱 IMAP
- 对话：先意图识别（拒闲聊）→ 抽条件 → SQL + 向量混合检索 → LLM 总结

## 换机必做（密钥不在 Git）

1. `git clone` / `git pull` 本仓库 `main`
2. 复制 `backend/api-server/.env.example` → `.env`，填入：
   - `DATABASE_URL`（远程 Postgres）
   - `LLM_*` / `EMBEDDING_*`（硅基流动 API Key）
3. 后端：`python -m venv .venv` → `pip install -r requirements.txt` → `alembic upgrade head` → `uvicorn app.main:app --reload --port 8000`
4. 前端：`cd apps/admin-web` → `npm install` → `npm run dev`（代理到 `127.0.0.1:8000`）
5. 默认账号：见 `.env` 的 `SEED_ADMIN_USERNAME` / `SEED_ADMIN_PASSWORD`（示例为 admin / admin123）

**不要**把真实 `.env`、Cookie、简历原件提交进 Git。`storage/` 已忽略。

## 产品原则

- AI 仅辅助筛选，录用由 HR 确认。
- 简历 PII 最小权限；密钥不进 Git。
- RPA 失败不得阻塞人工上传。
- 「重新索引」会按原文件重解析并覆盖错误结构化字段。

## 工作方式

请勿一次生成整个系统。先读取进度与 backlog，再选一个最小任务。每个任务交付需包含修改档案、测试结果、验收证据、风险及文件更新。
