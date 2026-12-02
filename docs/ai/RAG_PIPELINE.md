# RAG 流水线

## 步骤

1. 取得 `raw_text`（解析器输出）
2. 清洗空白与页眉页脚噪声（轻量）
3. 按字符窗口切片：默认 chunk_size=800，overlap=120
4. 调用 `EmbeddingAdapter.embed(texts)`
5. 写入 `resume_chunks`；替换旧切片采用先删后插（同事务）
6. 更新 `resumes.status=indexed`

## 混合检索

1. LLM 从用户问题抽取：`years_min`、`skills[]`、`education`、`keywords`、`semantic_query`
2. SQL：对 `years_experience`、`skills`、`status=indexed` 过滤
3. 向量：对候选或全局 topK 按 `semantic_query` embedding 做余弦相似度
4. 融合排序后取 topN 交给 LLM 生成理由与回复

## 失败

embedding 失败 → resume `failed`，job 记错误；支持 `/reindex`。
