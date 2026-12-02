# 专案端边界

| 标记 | 范围 | 可改 | 不可改 |
|---|---|---|---|
| `[WEB]` | `apps/admin-web` | 前端页面、路由、Pinia、Axios 客户端 | 后端业务逻辑、DB schema |
| `[BACKEND]` | `backend/api-server` | API、服务、模型、迁移、适配器 | Vue 页面实现细节 |
| `[DOCS]` | `docs/`、根 md | 规格与决策 | 不得假装已写程式 |
| `[INFRA]` | `infra/` | Docker、脚本 | 业务规则 |

跨端任务需在 backlog 拆成可独立验收的子任务，并声明依赖顺序。
