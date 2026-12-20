import pytest

from src.step_02_idle_client_cleanup import RateLimitPolicy, RateLimiter


class FakeClock:
    def __init__(self):
        self.current_time = 0.0

    def now(self):
        return self.current_time

    def advance(self, seconds):
        self.current_time += seconds


def make_limiter(clock, idle_timeout=5.0, refill_rate=1.0):
    return RateLimiter(
        RateLimitPolicy(capacity=1, refill_rate=refill_rate),
        clock,
        idle_timeout=idle_timeout,
    )


@pytest.mark.parametrize("idle_timeout", [0.0, -1.0, float("inf"), float("nan")])
def test_idle_timeout_must_be_positive_and_finite(idle_timeout):
    with pytest.raises(ValueError, match="idle_timeout"):
        make_limiter(FakeClock(), idle_timeout)


def test_cleanup_removes_client_at_timeout_and_next_request_gets_fresh_bucket():
    clock = FakeClock()
    limiter = make_limiter(clock)
    assert limiter.allow("client-1").allowed
    assert not limiter.allow("client-1").allowed

    clock.advance(5.0)
    assert limiter.cleanup(clock.now()) == 1
    assert limiter.allow("client-1").allowed


def test_cleanup_preserves_recently_active_clients_and_does_not_run_early():
    clock = FakeClock()
    limiter = make_limiter(clock, refill_rate=0.1)
    assert limiter.allow("client-1").allowed
    assert not limiter.allow("client-1").allowed

    clock.advance(4.0)
    assert limiter.cleanup(clock.now()) == 0
    assert not limiter.allow("client-1").allowed

    clock.advance(4.0)
    assert limiter.cleanup(clock.now()) == 0
    assert not limiter.allow("client-1").allowed


def test_cleanup_requires_an_idle_timeout():
    limiter = RateLimiter(RateLimitPolicy(capacity=1, refill_rate=1.0), FakeClock())

    with pytest.raises(RuntimeError, match="idle_timeout"):
        limiter.cleanup(0.0)
