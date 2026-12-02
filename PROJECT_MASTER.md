# PROJECT_MASTER — 简历 AI 管理系统主规划

## 1. 专案定位

面向公司内部 HR 的简历 AI 管理与筛选工具。支持多通道入库、简历列表管理，以及自然语言对话检索候选人。不是公开招聘门户，也不是多租户 SaaS。

## 2. 产品目标

1. 快速将 PDF / Word / 邮箱附件 / 招聘站点 URL 中的简历纳入统一库。
2. 通过结构化字段 + RAG 切片，支持「找 5 年以上 Java」类自然语言查询。
3. 提供可管理的简历列表、详情、状态与重新解析能力。
4. 保证入库任务可观测；RPA 失败时人工上传仍可用。
5. 以少量内部账号完成登录与权限隔离。

## 3. 角色与入口

| 角色 | 入口 | 核心能力 |
|---|---|---|
| HR | Vue Admin | 导入简历、列表、对话检索、备注归档 |
| 系统管理员 | Vue Admin | 用户管理、系统配置说明、任务日志 |

## 4. 技术基线

| 层 | 技术 | 状态 |
|---|---|---|
| Admin | Vue 3 + TS + Vite + Element Plus | CONFIRMED |
| Admin 状态 / 路由 / HTTP | Pinia / Vue Router / Axios | CONFIRMED |
| Backend | Python 3.11+ + FastAPI | CONFIRMED |
| DB | PostgreSQL + pgvector | CONFIRMED |
| Migration | Alembic | CONFIRMED |
| API | REST `/api/v1` | BASELINE |
| Security | JWT + 角色 admin/hr | BASELINE |
| 架构 | Modular Monolith | CONFIRMED |
| ORM | SQLAlchemy 2.x | BASELINE |
| Cache / Queue | 初期不引入 Redis / MQ | BASELINE |
| AI | LLMAdapter / EmbeddingAdapter（OpenAI 兼容；开发期硅基流动 DeepSeek-V3 + bge-m3/1024） | BASELINE |
| 文档解析 | PyMuPDF（版面坐标）+ python-docx | BASELINE |
| RPA | Playwright Collector 适配器 | BASELINE |
| 邮箱 | IMAP 定时拉取 | BASELINE |
| 对话 | 意图识别后混合检索 | BASELINE |

## 5. 核心模块

**前端**：登录、简历列表/详情、导入（上传/URL/邮箱状态）、AI 对话、用户管理。

**后端模块**：auth、resumes、ingest、parse、rag、chat、collectors、email_worker、admin、settings。

## 6. 交付策略

按垂直切片推进：

`文档与骨架 → 登录+上传入库+列表 → RAG+对话检索 → 邮箱入库 → URL/RPA 采集`

## 7. 重要风险

- 招聘站点反爬与服务条款；
- 简历 PII 与访问控制；
- RPA 不稳定与失败降级；
- embedding / LLM 成本与供应商切换；
- 解析质量导致检索不准。

## 8. 详细规格入口

以 `README.md` 文件地图为入口。决策状态以 `docs/governance/decisions.md` 为准。
