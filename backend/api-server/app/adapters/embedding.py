import hashlib
import math
from typing import List

import httpx

from app.core.config import get_settings


class EmbeddingAdapter:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def enabled(self) -> bool:
        return bool(self.settings.embedding_api_key)

    async def embed(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        if not self.enabled:
            return [self._fallback_vector(t) for t in texts]
        url = f"{self.settings.embedding_base_url.rstrip('/')}/embeddings"
        headers = {
            "Authorization": f"Bearer {self.settings.embedding_api_key}",
            "Content-Type": "application/json",
        }
        payload = {"model": self.settings.embedding_model, "input": texts}
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            items = sorted(data["data"], key=lambda x: x["index"])
            return [item["embedding"] for item in items]

    def _fallback_vector(self, text: str) -> List[float]:
        dim = self.settings.embedding_dimensions
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        vals = []
        seed = digest
        while len(vals) < dim:
            seed = hashlib.sha256(seed).digest()
            for b in seed:
                vals.append((b / 255.0) * 2 - 1)
                if len(vals) >= dim:
                    break
        norm = math.sqrt(sum(v * v for v in vals)) or 1.0
        return [v / norm for v in vals]
