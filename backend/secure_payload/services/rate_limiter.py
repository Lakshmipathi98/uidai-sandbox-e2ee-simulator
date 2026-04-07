import time
from dataclasses import dataclass

from secure_payload.services.cache import DistributedCache


@dataclass(frozen=True)
class RateLimitResult:
    allowed: bool
    tokens_remaining: float
    retry_after_seconds: float


class TokenBucketRateLimiter:
    def __init__(self, cache: DistributedCache, capacity: int = 10, refill_rate_per_second: float = 10.0) -> None:
        self.cache = cache
        self.capacity = float(capacity)
        self.refill_rate_per_second = refill_rate_per_second

    def allow(self, partner_id: str) -> RateLimitResult:
        now = time.time()
        key = f'rate-limit:{partner_id}'
        state = self.cache.get(key) or {'tokens': self.capacity, 'last_refill': now}

        elapsed = max(0.0, now - float(state['last_refill']))
        refilled = min(self.capacity, float(state['tokens']) + elapsed * self.refill_rate_per_second)

        if refilled < 1.0:
            retry_after = (1.0 - refilled) / self.refill_rate_per_second
            self.cache.set(key, {'tokens': refilled, 'last_refill': now}, ttl_seconds=2)
            return RateLimitResult(False, refilled, retry_after)

        remaining = refilled - 1.0
        self.cache.set(key, {'tokens': remaining, 'last_refill': now}, ttl_seconds=2)
        return RateLimitResult(True, remaining, 0.0)
