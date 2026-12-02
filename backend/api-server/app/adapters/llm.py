import json
import re
from typing import Any

import httpx

from app.adapters.prompts import EXTRACT_FILTERS_PROMPT, SUMMARIZE_MATCHES_PROMPT
from app.core.config import get_settings


class LLMAdapter:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def enabled(self) -> bool:
        return bool(self.settings.llm_api_key)

    async def chat(self, system: str, user: str) -> str:
        if not self.enabled:
            return ""
        url = f"{self.settings.llm_base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.llm_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.settings.llm_model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    async def extract_filters(self, query: str) -> dict[str, Any]:
        if not self.enabled:
            return self._heuristic_filters(query)
        raw = await self.chat(
            "你只输出合法 JSON。",
            EXTRACT_FILTERS_PROMPT.format(query=query),
        )
        return self._parse_json(raw) or self._heuristic_filters(query)

    async def summarize_matches(self, query: str, candidates: list[dict[str, Any]]) -> str:
        if not candidates:
            return "没有找到符合条件的简历，建议放宽年限或技能关键词后再试。"
        if not self.enabled:
            lines = [f"找到 {len(candidates)} 份相关简历："]
            for c in candidates:
                lines.append(f"- #{c['id']} {c.get('name') or '未知'}：{c.get('reason')}")
            return "\n".join(lines)
        return await self.chat(
            "你是严谨的 HR 助手。",
            SUMMARIZE_MATCHES_PROMPT.format(query=query, candidates=json.dumps(candidates, ensure_ascii=False)),
        )

    def _heuristic_filters(self, query: str) -> dict[str, Any]:
        years_min = None
        m = re.search(r"(\d+)\s*年", query)
        if m:
            years_min = float(m.group(1))
        skills = []
        for token in ["java", "python", "go", "react", "vue", "spring", "后端", "前端", "测试", "运维"]:
            if token.lower() in query.lower() or token in query:
                skills.append(token)
        return {
            "years_min": years_min,
            "skills": skills,
            "education": None,
            "keywords": skills,
            "semantic_query": query,
        }

    def _parse_json(self, raw: str) -> dict[str, Any] | None:
        raw = raw.strip()
        if raw.startswith("```"):
            raw = re.sub(r"^```(?:json)?\s*", "", raw)
            raw = re.sub(r"\s*```$", "", raw)
        try:
            data = json.loads(raw)
            return data if isinstance(data, dict) else None
        except json.JSONDecodeError:
            return None
