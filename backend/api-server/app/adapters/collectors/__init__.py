from app.adapters.collectors.base import BaseCollector, CollectResult
from app.adapters.collectors.boss import BossCollector
from app.adapters.collectors.generic import GenericUrlCollector
from app.adapters.collectors.zhilian import ZhilianCollector


def get_collector(source_type: str) -> BaseCollector:
    mapping = {
        "generic": GenericUrlCollector,
        "boss": BossCollector,
        "zhilian": ZhilianCollector,
    }
    cls = mapping.get((source_type or "generic").lower(), GenericUrlCollector)
    return cls()


__all__ = ["get_collector", "BaseCollector", "CollectResult"]
