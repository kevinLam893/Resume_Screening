# RAG 流水线

## 步骤

1. 取得 `raw_text`（优先从原文件解析；PDF 按版面坐标排序抽取）
2. 结构化抽取姓名/技能/年限等（跳过「基本信息」等章节标题）
3. 按字符窗口切片：默认 `CHUNK_SIZE=800`，`CHUNK_OVERLAP=120`（`.env` 可覆盖）
4. 调用 `EmbeddingAdapter.embed(texts)`（基线：硅基流动 `BAAI/bge-m3`，维度 1024）
5. 写入 `resume_chunks`；替换旧切片采用先删后插（同事务）
6. 更新 `resumes.status=indexed`

## 混合检索（对话）

0. 意图识别：非 `resume_search` 不进入本流水线
1. LLM 从用户问题抽取：`years_min`、`skills[]`、`education`、`keywords`、`semantic_query`
2. SQL：对 `years_experience`、`skills`、`status=indexed` 过滤
3. 向量：对候选或全局 topK 按 `semantic_query` embedding 做余弦相似度
4. 融合排序后取 topN 交给 LLM 生成理由与回复

## 失败与重跑

- embedding 失败 → resume `failed`，job 记错误
- `POST /resumes/{id}/reindex`：强制重读原文件、重解析、重切片向量化，并覆盖错误结构化字段
