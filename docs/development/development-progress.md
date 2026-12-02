# 开发进度

## 2026-12-02 — Phase 0–4 首轮落地

### 已完成

- 文档包（README / AGENTS / PROJECT_MASTER / docs/**）
- monorepo 骨架：FastAPI、Vue Admin、Docker Compose（pgvector）
- JWT 认证、简历上传解析、列表详情、reindex
- RAG 切片、混合检索、对话查简历
- IMAP 邮箱同步入口
- URL Collector（generic / boss / zhilian）与失败降级

### 测试

- 后端：`from app.main import app` 路由注册正常；`tests/test_parser.py` 本地断言通过
- 前端：`npm install && npm run build` 成功
- Docker 拉取 `pgvector/pgvector:pg16` 因本机访问 Docker Hub 超时失败，需网络恢复后 `infra/docker` 下 `docker compose up -d`，再执行 `alembic upgrade head`

### 已知限制

- Boss/智联选择器为可配置占位，强反爬环境下需人工 Cookie / 选择器校准
- 无 LLM Key 时对话与 embedding 走本地 fallback（关键词/哈希向量），便于开发联调
- 邮箱同步需配置真实 IMAP

### 下一任务

- 配置真实 `.env` 与 pgvector，跑通端到端上传 → 对话检索
- 按实际站点校准 RPA 选择器
