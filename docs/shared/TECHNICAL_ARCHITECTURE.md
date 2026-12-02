# 技术架构

## 形态

单一 FastAPI 进程 + 单一 Vue Admin + 单一 PostgreSQL（含 pgvector）。模块化单体，不拆微服务。

## 数据流

1. **入库**：upload / url / email → 原始文件落盘 → `ingest_jobs` → 解析结构化 → `resumes` → 切片 embedding → `resume_chunks`
2. **对话检索**：用户自然语言 → LLM 抽条件 + 语义 query → SQL 过滤 + 向量检索 → LLM 汇总候选 → 返回可跳转列表
3. **管理**：列表筛选、详情、重解析、归档删除、用户管理

## 适配器

- `LLMAdapter` / `EmbeddingAdapter`：OpenAI 兼容 HTTP
- `Collector`：Playwright；`boss` / `zhilian` / `generic_url`
- `EmailIngestor`：IMAP

## 非目标（初期）

- Redis / MQ / K8s
- 多租户
- 公开候选人门户
