from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class CollectResult:
    success: bool
    text: str = ""
    title: str = ""
    error: str = ""
    degraded: bool = False


class BaseCollector(ABC):
    source_type: str = "generic"

    @abstractmethod
    async def collect(self, url: str) -> CollectResult:
        raise NotImplementedError
