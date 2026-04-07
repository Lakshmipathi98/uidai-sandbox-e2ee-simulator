import threading
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional


class DistributedCache:
    def get(self, key: str) -> Optional[dict]:
        raise NotImplementedError

    def set(self, key: str, value: dict, ttl_seconds: int) -> None:
        raise NotImplementedError

    def increment(self, key: str, field: str, amount: float) -> dict:
        raise NotImplementedError


@dataclass
class CacheRecord:
    value: Dict[str, Any]
    expires_at: float


class InMemoryRedisLikeCache(DistributedCache):
    def __init__(self) -> None:
        self._store: Dict[str, CacheRecord] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> Optional[dict]:
        with self._lock:
            record = self._store.get(key)
            if record is None:
                return None
            if record.expires_at < time.time():
                del self._store[key]
                return None
            return dict(record.value)

    def set(self, key: str, value: dict, ttl_seconds: int) -> None:
        with self._lock:
            self._store[key] = CacheRecord(value=dict(value), expires_at=time.time() + ttl_seconds)

    def increment(self, key: str, field: str, amount: float) -> dict:
        with self._lock:
            record = self._store.get(key)
            now = time.time()
            if record is None or record.expires_at < now:
                record = CacheRecord(value={}, expires_at=now + 2)
                self._store[key] = record
            record.value[field] = float(record.value.get(field, 0.0)) + amount
            return dict(record.value)
