from secure_payload.services.cache import InMemoryRedisLikeCache
from secure_payload.services.crypto_service import CryptoService
from secure_payload.services.event_publisher import MockKafkaPublisher
from secure_payload.services.rate_limiter import TokenBucketRateLimiter

cache = InMemoryRedisLikeCache()
crypto_service = CryptoService()
publisher = MockKafkaPublisher()
rate_limiter = TokenBucketRateLimiter(cache=cache, capacity=10, refill_rate_per_second=10.0)
