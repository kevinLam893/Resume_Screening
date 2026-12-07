# 简历 AI 管理系统（Resume Screening）

> 先通过本 README 找到对应端的文档，不需要让所有 AI 工具一次读取全部文件。  
> **换机 / 新 AI 对话**：务必先读 `docs/governance/HANDOFF.md` 与 `docs/development/development-progress.md`。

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
| 换机交接 | `docs/governance/HANDOFF.md` |
| 静态 UI Demo（导师确认稿） | `UI/README.md`、直接打开 `UI/index.html` |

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
# 1) 后端环境
cd backend/api-server
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
# 编辑 .env：DATABASE_URL、LLM_*、EMBEDDING_*（密钥不进 Git）

alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# 2) 前端（另开终端）
cd apps/admin-web
npm install
npm run dev
```

- 前端：http://127.0.0.1:5173 （Vite 代理 `/api` → `127.0.0.1:8000`）
- 健康检查：`GET http://127.0.0.1:8000/api/v1/health`
- 可选本地 Postgres：`cd infra/docker && docker compose up -d`（需能拉 `pgvector/pgvector` 镜像）；当前联调也可用已建好的远程库

### AI 配置提示（硅基流动基线）

```env
LLM_BASE_URL=https://api.siliconflow.cn/v1
LLM_API_KEY=sk-...
LLM_MODEL=deepseek-ai/DeepSeek-V3
EMBEDDING_BASE_URL=https://api.siliconflow.cn/v1
EMBEDDING_API_KEY=sk-...
EMBEDDING_MODEL=BAAI/bge-m3
EMBEDDING_DIMENSIONS=1024
```

切片默认：`CHUNK_SIZE=800`、`CHUNK_OVERLAP=120`（可在 `.env` 覆盖）。

## 5. 技术基线摘要

- 后端：Python + FastAPI，模块化单体
- 前端：Vue 3 + TypeScript + Vite + Element Plus
- 数据库：PostgreSQL + pgvector + Alembic（向量维度 1024）
- 入库：人工上传 / URL（Boss·智联 RPA / Playwright）/ 邮箱 IMAP
- 检索：意图识别 → 结构化过滤 + 向量混合检索 + 对话总结
- 定位：公司内部 HR 工具（少量账号），非多租户 SaaS
