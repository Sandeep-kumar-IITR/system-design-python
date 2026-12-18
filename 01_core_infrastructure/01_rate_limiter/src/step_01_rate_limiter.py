
"""Step 1: basic in-memory token-bucket rate limiter."""

from dataclasses import dataclass
import time
from threading import Lock
from typing import Dict

@dataclass(frozen = True)
class Decision:
    allowed: bool 
    remaining: float
    retry_after: float

@dataclass(frozen = True)
class RateLimitPolicy:
    capacity:int
    refill_rate: float

    def __post_init__(self) -> None:
        if self.capacity <= 0:
            raise ValueError("capacity must be positive")
        if self.refill_rate <= 0:
            raise ValueError("refill_rate must be positive")


class Clock:

    def now(self)->float:
        return time.monotonic()


class TokenBucket:
    tokens: float
    last_refill: float

    def __init__(self, policy: RateLimitPolicy, now: float) -> None:
        self._capacity = policy.capacity
        self._refill_rate = policy.refill_rate
        self.tokens = float(policy.capacity)
        self.last_refill = now

    def refill(self, now: float) -> None:
        elapsed = now - self.last_refill
        if elapsed <= 0:
            return

        self.tokens = min(
            float(self._capacity),
            self.tokens + elapsed * self._refill_rate,
        )
        self.last_refill = now

    def consume(self) -> bool:
        if self.tokens < 1:
            return False

        self.tokens -= 1
        return True


class RateLimiter:

    def __init__(self, policy: RateLimitPolicy, clock: Clock) -> None:
        self._policy = policy
        self._clock = clock
        self._buckets: Dict[str, TokenBucket] = {}
        self._lock = Lock()

    def allow(self, client_id: str) -> Decision:
        if not client_id or not client_id.strip():
            raise ValueError("client_id must not be empty")

        with self._lock:
            now = self._clock.now()
            bucket = self._buckets.get(client_id)
            if bucket is None:
                bucket = TokenBucket(self._policy, now)
                self._buckets[client_id] = bucket

            bucket.refill(now)
            allowed = bucket.consume()
            retry_after = (
                0.0
                if allowed
                else (1.0 - bucket.tokens) / self._policy.refill_rate
            )
            return Decision(
                allowed=allowed,
                remaining=bucket.tokens,
                retry_after=retry_after,
            )

if __name__ == "__main__":
    class ManualClock:
        def __init__(self) -> None:
            self.current_time = 0.0

        def now(self) -> float:
            return self.current_time

        def advance(self, seconds: float) -> None:
            self.current_time += seconds

    clock = ManualClock()
    limiter = RateLimiter(
        RateLimitPolicy(capacity=2, refill_rate=1.0),
        clock,
    )
    client_id = "demo-client"

    print(f"t={clock.now():.1f}: {limiter.allow(client_id)}")
    print(f"t={clock.now():.1f}: {limiter.allow(client_id)}")
    print(f"t={clock.now():.1f}: {limiter.allow(client_id)}")

    clock.advance(0.5)
    print(f"t={clock.now():.1f}: {limiter.allow(client_id)}")

    clock.advance(0.5)
    print(f"t={clock.now():.1f}: {limiter.allow(client_id)}")

    clock.advance(5.0)
    print(f"t={clock.now():.1f}: {limiter.allow(client_id)}")

    



































