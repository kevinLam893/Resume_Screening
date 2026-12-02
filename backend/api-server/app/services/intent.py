"""Detect whether a chat message is a resume-search request or casual chitchat."""
from __future__ import annotations

import re

from app.adapters.llm import LLMAdapter
from app.adapters.prompts import INTENT_CLASSIFY_PROMPT, SCOPE_REFUSAL_REPLY

# Short greetings / identity / small talk — never trigger resume retrieval.
_CHITCHAT_EXACT = {
    "你好",
    "您好",
    "嗨",
    "哈喽",
    "hello",
    "hi",
    "hey",
    "早上好",
    "中午好",
    "下午好",
    "晚上好",
    "在吗",
    "在不在",
    "谢谢",
    "谢谢你",
    "感谢",
    "拜拜",
    "再见",
    "ok",
    "好的",
    "嗯",
    "嗯嗯",
}

_CHITCHAT_PATTERNS = [
    r"^(你是谁|你叫什么|你能做什么|你会什么)[?？！!。.]*$",
    r"^(讲个笑话|聊天|陪我聊|今天天气).*$",
    r"^(how are you|what'?s up).*$",
]

_SEARCH_HINTS = [
    "简历",
    "候选人",
    "找",
    "搜",
    "查",
    "需要",
    "招聘",
    "岗位",
    "工程师",
    "开发",
    "前端",
    "后端",
    "测试",
    "产品",
    "经理",
    "java",
    "python",
    "年",
    "经验",
]


def is_obvious_chitchat(text: str) -> bool:
    cleaned = re.sub(r"\s+", "", (text or "").strip()).lower()
    cleaned = re.sub(r"[！!。.?？~～、，,]+$", "", cleaned)
    if not cleaned:
        return True
    if cleaned in {x.lower() for x in _CHITCHAT_EXACT}:
        return True
    for pat in _CHITCHAT_PATTERNS:
        if re.match(pat, cleaned, flags=re.IGNORECASE):
            return True
    # Very short message without any search hint → treat as chitchat
    if len(cleaned) <= 6 and not any(h.lower() in cleaned for h in _SEARCH_HINTS):
        return True
    return False


def looks_like_resume_search(text: str) -> bool:
    t = (text or "").lower()
    return any(h.lower() in t for h in _SEARCH_HINTS)


async def classify_intent(text: str, llm: LLMAdapter | None = None) -> str:
    """Return resume_search | chitchat | other."""
    if is_obvious_chitchat(text):
        return "chitchat"
    if looks_like_resume_search(text):
        return "resume_search"

    adapter = llm or LLMAdapter()
    if not adapter.enabled:
        # Conservative: unknown short/non-hint text → chitchat refusal
        return "chitchat"

    raw = await adapter.chat(
        "你只输出合法 JSON。",
        INTENT_CLASSIFY_PROMPT.format(query=text),
    )
    data = adapter._parse_json(raw) or {}
    intent = str(data.get("intent") or "other").strip()
    if intent not in {"resume_search", "chitchat", "other"}:
        intent = "other"
    # For "other", still refuse open chat; only search when clearly resume_search
    return intent


def scope_refusal_reply() -> str:
    return SCOPE_REFUSAL_REPLY
