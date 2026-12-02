EXTRACT_FILTERS_PROMPT = """你是招聘助手。根据用户的中文需求，抽取简历筛选条件，只输出 JSON，不要 markdown。
字段：
- years_min: number|null 最低工作年限
- skills: string[] 技能关键词
- education: string|null 学历关键词
- keywords: string[] 其他关键词
- semantic_query: string 用于语义检索的短句
用户输入：
{query}
"""

SUMMARIZE_MATCHES_PROMPT = """你是 HR 助手。根据用户需求与候选简历摘要，用中文回复：
1) 简短说明找到了哪些人
2) 每人一句话理由
禁止捏造简历中不存在的信息。若无候选人，说明并建议放宽条件。
用户需求：{query}
候选人 JSON：{candidates}
"""
