# 开发进度

## 2026-12-07 — 按 UI Demo 落地 Vue + API 增强

### 任务目标

把静态稿中的「条件回显 / 命中未命中 / 追问 chips / 列表结果数与空态 / 查询进度」落到 `apps/admin-web`，并扩展对话 API。

### 已修改 / 新增

- 后端：`search.py`（hits/misses/highlights/rank + followUps）、`chat.py`、`schemas/chat.py`、`models/chat.py`
- 迁移：`alembic/versions/0002_chat_criteria_followups.py`（`criteria` / `follow_ups` JSONB）
- 前端：`ChatView.vue`、`ResumeListView.vue`、`src/types/chat.ts`
- 文档：`API_CONTRACTS.md`、`CHAT_SEARCH_SPEC.md`

### 验收要点

1. 对话发送出现分步「正在查询」；返回后显示条件 chips、命中/未命中、亮点、追问 chips
2. 列表显示「共 N 人 · 库内 M 人」、筛选回显；无结果有放宽建议；卡片/列表可切换
3. 需执行 `alembic upgrade head` 后再测历史消息中的 criteria/followUps

### 测试

- 未在本机跑通联调（需本地后端 + DB migration）；模块导入与静态改动已完成

### 下一步

- 启动后端执行 migration，用真实简历测 hits/highlights 质量
- 可选：详情页过渡动效、Aurora 视觉全面迁移

## 2026-12-07 — 静态 UI Demo（导师反馈）

### 已完成

- 新增 [`UI/`](../../UI/) 静态稿，不接 API，不删除现有 `apps/admin-web`
- 页面：登录入口、简历卡片列表、详情、导入、AI 对话检索
- 对话 Demo：每人一张卡、亮点列表、详情链接、Top 排序与权重说明；支持输入「你好」看拒闲聊
- 列表/对话 → 详情：点击「查看详情」全屏光球展开过渡 + 详情页入场揭示动画（`UI/assets/transition.js`）
- 对话发送：分步「正在查询」进度（意图解析 → 混合检索 → 硬条件过滤 → 排序亮点），发送中禁用输入；闲聊也会先跑意图判定步骤
- 对话 UX：条件回显、候选人命中/未命中标签、追问 chips；列表 UX：筛选结果数回显、空态建议与清空筛选

### 怎么验收

- 浏览器打开 `UI/index.html`，重点看 `UI/chat.html` 与 `UI/resumes.html`
- 在简历卡片点「查看详情」，应看到光球展开再进入详情，详情内容依次浮现
- 说明见 `UI/README.md`

### 下一步

- 等你 / 导师确认视觉与信息结构
- 再按稿重做 Vue；同步后端 matches 增加 `highlights` 与更清晰权重排序

## 2026-12-02 — 联调加固与换机交接

### 已完成（相对首轮骨架）

- 远程 Postgres（`resumescreening`）已安装 **pgvector 0.8.7** 并 `alembic upgrade head`
- AI 基线改为硅基流动：DeepSeek-V3 对话 + bge-m3（1024 维）embedding
- 对话意图识别：闲聊（如「你好」）不检索，引导用户描述查简历条件
- PDF 版面感知抽取 + 姓名抽取跳过「基本信息」等标题；重新索引会重读原文件并覆盖错误字段
- 前端 Vite 代理默认指向 `http://127.0.0.1:8000`
- 示例脚本：`scripts/generate_sample_resumes.py`、`scripts/check_db.py`；远程检查脚本 `infra/scripts/check_pgvector_remote.sh`

### 测试

- 健康检查 / 登录 / 上传入库 / 对话检索（含拒闲聊）已在本机联调通过
- 简历 #1 重新索引后姓名可正确解析为「林凯」（真实简历，勿提交仓库）
- 前端 `npm run build` 曾通过

### 已知限制

- Boss/智联 Playwright 选择器仍为可校准占位；强反爬需 Cookie / 人工导出兜底
- IMAP 需配置真实邮箱后才有生产价值
- 本地 Docker Hub 拉 pgvector 镜像可能失败；**当前以远程库为准**，家用机也可继续连同一远程库
- `.env` 不在 Git：换机必须手动重建

### 下一可执行任务（建议挑一个）

- 校准 Boss/智联采集选择器与登录态方案（DEC-026）
- 简历列表/详情体验与批量重新索引
- 对话多轮澄清条件（仍保持不做开放闲聊）
- 补充集成测试（上传 → indexed → chat matches）
- 家用机按 `HANDOFF.md` 跑通环境后继续上述任一任务

## 2026-12-02 — Phase 0–4 首轮落地

### 已完成

- 文档包（README / AGENTS / PROJECT_MASTER / docs/**）
- monorepo 骨架：FastAPI、Vue Admin、Docker Compose（pgvector）
- JWT 认证、简历上传解析、列表详情、reindex
- RAG 切片、混合检索、对话查简历
- IMAP 邮箱同步入口
- URL Collector（generic / boss / zhilian）与失败降级
