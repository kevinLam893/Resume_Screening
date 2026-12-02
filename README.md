# 简历 AI 管理系统（Resume Screening）

> 先通过本 README 找到对应端的文档，不需要让所有 AI 工具一次读取全部文件。

## 1. 端与目录导航

| 你要做什么 | 先读哪些文件 |
|---|---|
| Web 端（Vue 管理后台） | `docs/web/WEB_SCOPE.md`、`docs/shared/PROJECT_BOUNDARIES.md`、`docs/backend/API_CONTRACTS.md` |
| 后端（Python / FastAPI） | `docs/backend/BACKEND_SCOPE.md`、`docs/backend/API_CONTRACTS.md`、`docs/backend/DATABASE_DESIGN.md` |
| AI / RAG / 对话检索 | `docs/ai/RAG_PIPELINE.md`、`docs/ai/CHAT_SEARCH_SPEC.md`、`docs/ai/PROMPT_MANAGEMENT.md` |
| 产品原则 | `docs/product/PRODUCT_PRINCIPLES.md` |
| 跨端架构 / 公共决策 | `docs/shared/`、`docs/governance/` |
| 开发进度 / 任务 | `docs/development/backlog.md`、`docs/development/development-progress.md`、`docs/development/DEVELOPMENT_ROADMAP.md` |
| 运维 | `docs/ops/SERVER_COMMANDS.md` |

## 2. 项目根目录

- `README.md`：导航入口
- `AGENTS.md`：给编程 AI 的协作规则
- `PROJECT_MASTER.md`：项目主定义
- `apps/admin-web/`：Vue 3 管理端
- `backend/api-server/`：FastAPI 后端
- `infra/`：Docker 与脚本
- `docs/`：规格与治理文档

## 3. 文档目录结构

```text
docs/
├── product/       # 产品原则
├── shared/        # 公共架构、边界、目录结构
├── backend/       # 后端范围、API、数据库
├── web/           # Web 端范围
├── ai/            # RAG、对话检索、Prompt
├── security/      # 安全与隐私
├── development/   # 路线图、backlog、进度
├── ops/           # 运维命令
└── governance/    # 决策、交接
```

## 4. 本地快速启动

```text
# 启动 Postgres（含 pgvector）
cd infra/docker
docker compose up -d

# 后端
cd backend/api-server
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# 前端
cd apps/admin-web
npm install
npm run dev
```

健康检查：`GET http://localhost:8000/api/v1/health`

## 5. 技术基线摘要

- 后端：Python + FastAPI，模块化单体
- 前端：Vue 3 + TypeScript + Vite + Element Plus
- 数据库：PostgreSQL + pgvector + Alembic
- 入库：人工上传 / URL（Boss·智联 RPA）/ 邮箱 IMAP
- 检索：结构化过滤 + 向量混合检索 + 对话式查简历
- 定位：公司内部 HR 工具（少量账号），非多租户 SaaS
