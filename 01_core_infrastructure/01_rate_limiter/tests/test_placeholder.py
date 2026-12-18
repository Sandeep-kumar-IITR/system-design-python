from concurrent.futures import ThreadPoolExecutor

import pytest

from src.rate_limiter import RateLimitPolicy, RateLimiter, TokenBucket


class FakeClock:
    def __init__(self):
        self.current_time = 0.0

    def now(self):
        return self.current_time

    def advance(self, seconds):
        self.current_time += seconds


def test_policy_rejects_zero_capacity():
    with pytest.raises(ValueError):
        RateLimitPolicy(capacity=0, refill_rate=1.0)


def test_policy_rejects_zero_refill_rate():
    with pytest.raises(ValueError):
        RateLimitPolicy(capacity=1, refill_rate=0.0)


def test_token_bucket_starts_full_and_denies_when_empty():
    bucket = TokenBucket(RateLimitPolicy(capacity=2, refill_rate=1.0), now=0.0)

    assert bucket.consume()
    assert bucket.consume()
    assert not bucket.consume()


def test_token_bucket_refills_over_time_without_exceeding_capacity():
    bucket = TokenBucket(RateLimitPolicy(capacity=2, refill_rate=1.0), now=0.0)
    assert bucket.consume()

    bucket.refill(now=10.0)
    bucket.refill(now=20.0)

    assert bucket.consume()
    assert bucket.consume()
    assert not bucket.consume()


def test_rate_limiter_reports_allowance_remaining_and_retry_time():
    limiter = RateLimiter(
        RateLimitPolicy(capacity=1, refill_rate=2.0),
        FakeClock(),
    )

    allowed = limiter.allow("client-1")
    denied = limiter.allow("client-1")

    assert allowed.allowed
    assert allowed.remaining == 0.0
    assert allowed.retry_after == 0.0
    assert not denied.allowed
    assert denied.remaining == 0.0
    assert denied.retry_after == 0.5


def test_rate_limiter_tracks_clients_independently():
    limiter = RateLimiter(
        RateLimitPolicy(capacity=1, refill_rate=1.0),
        FakeClock(),
    )

    assert limiter.allow("client-1").allowed
    assert limiter.allow("client-2").allowed


def test_rate_limiter_rejects_empty_client_id():
    limiter = RateLimiter(
        RateLimitPolicy(capacity=1, refill_rate=1.0),
        FakeClock(),
    )

    with pytest.raises(ValueError):
        limiter.allow(" ")


def test_rate_limiter_allows_request_after_refill():
    clock = FakeClock()
    limiter = RateLimiter(
        RateLimitPolicy(capacity=1, refill_rate=1.0),
        clock,
    )
    limiter.allow("client-1")

    clock.advance(1.0)

    assert limiter.allow("client-1").allowed


def test_concurrent_requests_cannot_consume_the_same_final_token():
    limiter = RateLimiter(
        RateLimitPolicy(capacity=1, refill_rate=1.0),
        FakeClock(),
    )

    with ThreadPoolExecutor(max_workers=16) as executor:
        decisions = list(executor.map(limiter.allow, ["client-1"] * 64))

    assert sum(decision.allowed for decision in decisions) == 1
