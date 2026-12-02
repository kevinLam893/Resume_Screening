# 决策纪录（Decision Log）

## 状态定义

- CONFIRMED：已明确确认的基线。
- BASELINE：为落地推进采用的建议。
- PENDING：尚未决定。
- VALIDATION：需要测试后决定。
- DEPRECATED：不再采用。

## 已确认（CONFIRMED）

| ID | 决策 | 说明 |
|---|---|---|
| DEC-001 | 产品名称：简历 AI 管理系统（Resume Screening） | 2026-12-02 |
| DEC-002 | 定位：公司内部 HR 工具，非多租户 SaaS | 2026-12-02 |
| DEC-003 | 后端 Python + FastAPI | 2026-12-02 |
| DEC-004 | 前端 Vue 3 + TypeScript + Vite + Element Plus | 2026-12-02 |
| DEC-005 | 数据库 PostgreSQL + pgvector | 2026-12-02 |
| DEC-006 | 入库通道：人工上传 + URL 抓取 + 邮箱 IMAP | 2026-12-02 |
| DEC-007 | 检索：RAG 切片 + 结构化过滤混合检索 + 对话查简历 | 2026-12-02 |
| DEC-008 | 架构：模块化单体 | 2026-12-02 |
| DEC-009 | 角色：admin / hr | 2026-12-02 |

## 建议基线（BASELINE）

| ID | 建议 | 原因 |
|---|---|---|
| DEC-010 | API 使用 `/api/v1` REST | 前后端契约清晰 |
| DEC-011 | Alembic 管理 schema | 可回溯迁移 |
| DEC-012 | SQLAlchemy 2.x | Python FastAPI 生态主流 |
| DEC-013 | JWT Bearer 登录 | 内部少量账号足够 |
| DEC-014 | 初期不引入 Redis / MQ / K8s | 控制 MVP 复杂度 |
| DEC-015 | LLM / Embedding 经 Adapter，OpenAI 兼容接口 | 可切换 DeepSeek / OpenAI 等 |
| DEC-016 | Embedding 默认经硅基流动 `BAAI/bge-m3`，维度 1024；LLM 用 `deepseek-ai/DeepSeek-V3`；可经环境变量覆盖 | 与 pgvector 列维度一致；对话与向量同平台 |
| DEC-017 | 文档解析：PyMuPDF + python-docx | PDF/Word 覆盖常见简历 |
| DEC-018 | RPA：Playwright Collector；Boss / 智联分适配器；失败降级为保存 URL + 人工补录 | 不稳定站点不能阻塞主流程 |
| DEC-019 | 邮箱：IMAP 轮询；`message_id` 幂等 | 避免重复入库 |
| DEC-020 | 统一响应外壳：`code` / `message` / `traceId` / `data`；分页 `page` 从 1 开始 | 对齐团队习惯 |
| DEC-021 | 主键使用自增 `bigint` | 内部工具简单够用 |
| DEC-022 | 入库状态机：pending → parsing → indexed / failed | 可观测、可重试 |
| DEC-023 | AI 结果仅辅助筛选，不作为录用决定 | 产品原则 |
| DEC-027 | 对话先意图识别；闲聊不检索，仅引导查简历 | 2026-12-02 联调 |
| DEC-028 | PDF 按版面坐标抽取；重新索引强制重读原文件并覆盖错误姓名等字段 | 2026-12-02 联调 |
| DEC-029 | 开发期 LLM/Embedding 使用硅基流动（见 DEC-016）；密钥仅存本地 `.env` | 2026-12-02 |

## 待决策（PENDING）

| ID | 议题 | 需要决定的内容 | 建议决策时点 |
|---|---|---|---|
| DEC-024 | 生产 LLM / Embedding 供应商与预算 | 开发期已用硅基流动（DEC-029）；生产是否沿用、计费与密钥托管 | 上线前 |
| DEC-025 | 生产托管与备份策略 | 服务器、对象存储、备份 | 上线前 |
| DEC-026 | Boss / 智联登录态维护方式 | Cookie 注入 / 账号密码 / 人工导出 | RPA 深化前 |
