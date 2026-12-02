# Prompt 管理

Prompt 文本放在 `backend/api-server/app/adapters/prompts.py`，重大变更记入 `decisions.md`。

## 用途

1. **条件抽取**：用户自然语言 → JSON 条件
2. **结果汇总**：候选简历摘要 → 给 HR 的回复与 reason

## 原则

- 要求只输出约定 JSON / 字段，减少胡编
- 明确「不得捏造简历中不存在的信息」
- 温度偏低（抽取用接近 0）
