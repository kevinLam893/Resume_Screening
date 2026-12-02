# 开发进度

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
