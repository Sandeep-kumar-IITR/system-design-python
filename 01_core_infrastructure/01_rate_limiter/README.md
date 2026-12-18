# Rate Limiter

A rate limiter decides whether a request is allowed before the application does expensive work. It protects APIs from accidental bursts and abusive clients.

## 1. Start with the idea

Example: allow a user to make **5 requests in 10 seconds**. The sixth request in the same interval is rejected or asked to retry later.

We will implement two algorithms:
- **Fixed window:** count requests in fixed time buckets. Very simple, but a client can send a burst around a window boundary.
- **Token bucket:** tokens refill over time. Each request consumes one token; a full bucket allows short bursts.

## 2. Requirements

**Functional:** identify a client, check a request, return allow/deny, report remaining capacity and retry time.

**Quality goals:** predictable latency, bounded memory, thread safety, and a clear policy for unknown clients.

**First version:** one Python process and in-memory state. Distributed coordination and Redis are later extensions.

## 3. Main objects

| Object | Responsibility |
|---|---|
| `RateLimiter` | Public interface: check a request |
| `RateLimitPolicy` | Capacity and refill/window settings |
| `TokenBucket` | Tokens and last-refill timestamp for one client |
| `Clock` | Supplies time; injectable for deterministic tests |
| `Decision` | Allowed, remaining tokens, retry-after |

## 4. Class diagram

```mermaid
classDiagram
    class RateLimiter {
      +allow(client_id) Decision
    }
    class RateLimitPolicy {
      +capacity: int
      +refill_rate: float
    }
    class TokenBucket {
      +tokens: float
      +last_refill: float
      +refill(now)
      +consume() bool
    }
    class Clock {
      +now() float
    }
    class Decision {
      +allowed: bool
      +remaining: float
      +retry_after: float
    }
    RateLimiter --> RateLimitPolicy
    RateLimiter --> TokenBucket
    RateLimiter --> Clock
    RateLimiter ..> Decision
```

## 5. Request flow

```mermaid
flowchart TD
    A[Receive request] --> B[Find client bucket]
    B --> C[Read current time]
    C --> D[Refill tokens]
    D --> E{At least one token?}
    E -- Yes --> F[Consume one token]
    F --> G[Allow request]
    E -- No --> H[Calculate retry-after]
    H --> I[Reject request]
```

## 6. Suggested Python interface

```python
@dataclass
class Decision:
    allowed: bool
    remaining: float
    retry_after: float

class RateLimiter:
    def allow(self, client_id: str) -> Decision:
        ...
```

Use a dictionary keyed by client ID for the first implementation. Validate non-empty IDs and positive policy values.

## 7. Numbered implementation roadmap

Implement one stage at a time. Each numbered module is importable Python; the
`step_` prefix is intentional because Python module names cannot start with a
digit.

### Step 1 — Basic in-memory token bucket (implemented)

File: `src/step_01_rate_limiter.py`

- `RateLimitPolicy`: positive bucket capacity and refill rate.
- `Decision`: allow/deny result, remaining tokens, and retry-after duration.
- `Clock`: supplies monotonic time; inject a controllable clock in examples
  and tests.
- `TokenBucket`: starts full, refills by elapsed time, never exceeds capacity,
  and consumes one token per allowed request.
- `RateLimiter`: validates the client ID, keeps one bucket per client, and
  protects the check/refill/consume operation with a lock.
- Retry-after is zero when allowed; when denied, calculate the time until one
  token is available.

`src/rate_limiter.py` remains a compatibility import path for the core classes.

### Step 2 — Idle-client cleanup

File: `src/step_02_idle_client_cleanup.py`

Implement `IdleClientCleanup`:

- Record each client's last access time separately from the bucket's
  `last_refill` time.
- Remove a bucket only after its idle duration reaches the configured timeout.
- Do not remove active clients or alter a bucket's token calculation.
- Synchronize cleanup with request updates so a request cannot lose its bucket
  while it is being used.
- Keep cleanup deterministic by supplying the time rather than sleeping.

### Step 3 — Fixed-window algorithm

File: `src/step_03_fixed_window.py`

Implement `FixedWindowLimiter`:

- Track a request count and window identifier for each client.
- Allow requests while the count is below the policy capacity.
- Start a fresh count when the clock enters the next window.
- On denial, report remaining capacity and time until the next boundary.
- Use an injected clock. Document and demonstrate the boundary-burst trade-off.

### Step 4 — Sliding-window algorithm

File: `src/step_04_sliding_window.py`

Implement `SlidingWindowLimiter`:

- Keep request timestamps per client in time order.
- Before deciding, discard timestamps at or before `now - window_seconds`.
- Allow and record a request if fewer than `capacity` timestamps remain.
- Otherwise deny it; retry-after is the oldest retained timestamp plus the
  window duration minus the current time.
- Ensure state is safe under concurrent requests and can be cleaned when idle.

### Step 5 — Per-route policies

File: `src/step_05_per_route_policy.py`

Implement `PerRoutePolicyResolver`:

- Map a route to its `RateLimitPolicy`.
- Support a required default policy for routes without an explicit entry.
- Make route matching rules deterministic and document whether matching is
  exact or supports patterns.
- Extend the request flow so the selected route policy is used for that
  request, without sharing one route's counters with another.

### Step 6 — Redis-backed shared state

File: `src/step_06_redis_backend.py`

Define a storage contract and implement `RedisRateLimitBackend`:

- Store state under a key that separates clients, routes, and algorithms.
- Make reading state, refilling/counting, and consuming a request atomic.
- Set expiration so inactive keys do not live forever.
- Keep the in-memory backend usable for local development.
- Do not claim multi-instance correctness unless the Redis operation is atomic.

### Step 7 — Metrics

File: `src/step_07_metrics.py`

Implement `RateLimitMetrics`:

- Count allowed and denied decisions.
- Optionally group by bounded dimensions such as route or algorithm.
- Do not use raw client IDs as metric labels; that creates unbounded
  cardinality and may expose identifiers.
- Metrics must not change the allow/deny decision.

### Step 8 — HTTP middleware

File: `src/step_08_middleware.py`

Implement `RateLimitMiddleware` after choosing a web framework:

- Determine the client ID and route using the framework's request API.
- Ask the limiter for a decision before calling the application handler.
- Continue normally when allowed.
- Return HTTP 429 when denied, with a `Retry-After` header derived from the
  decision.
- Keep framework-specific request/response code out of the core limiter.

## 8. Target class diagram

This diagram shows the intended architecture after the stages are complete.
It is a target, not a claim that every class is implemented today.

```mermaid
classDiagram
    class RateLimitMiddleware {
      +handle(request)
    }
    class RateLimiter {
      +allow(client_id, route) Decision
    }
    class RateLimitPolicyResolver {
      +policy_for(route) RateLimitPolicy
    }
    class RateLimitPolicy {
      +capacity: int
      +refill_rate: float
    }
    class Decision {
      +allowed: bool
      +remaining: float
      +retry_after: float
    }
    class Clock {
      +now() float
    }
    class RateLimitStrategy {
      <<interface>>
      +allow(client_id, policy, now) Decision
    }
    class TokenBucketStrategy
    class FixedWindowLimiter
    class SlidingWindowLimiter
    class RateLimitStore {
      <<interface>>
      +get(key)
      +put(key, state)
      +delete_idle(now)
    }
    class InMemoryRateLimitStore
    class RedisRateLimitBackend
    class IdleClientCleanup {
      +cleanup(now)
    }
    class RateLimitMetrics {
      +record(decision, route)
    }

    RateLimitMiddleware --> RateLimiter
    RateLimiter --> RateLimitPolicyResolver
    RateLimiter --> RateLimitStrategy
    RateLimiter --> RateLimitStore
    RateLimiter --> Clock
    RateLimiter --> RateLimitMetrics
    RateLimitPolicyResolver --> RateLimitPolicy
    RateLimitStrategy <|.. TokenBucketStrategy
    RateLimitStrategy <|.. FixedWindowLimiter
    RateLimitStrategy <|.. SlidingWindowLimiter
    RateLimitStore <|.. InMemoryRateLimitStore
    RateLimitStore <|.. RedisRateLimitBackend
    IdleClientCleanup --> RateLimitStore
    RateLimitStrategy ..> Decision
```

## 9. Numbered source files

| Step | File | Responsibility |
|---:|---|---|
| 1 | `src/step_01_rate_limiter.py` | Basic policy, clock, token bucket, and limiter |
| 2 | `src/step_02_idle_client_cleanup.py` | Expire inactive client state |
| 3 | `src/step_03_fixed_window.py` | Fixed-window algorithm |
| 4 | `src/step_04_sliding_window.py` | Sliding-window algorithm |
| 5 | `src/step_05_per_route_policy.py` | Resolve policies by route |
| 6 | `src/step_06_redis_backend.py` | Shared atomic state |
| 7 | `src/step_07_metrics.py` | Allowed/denied metrics |
| 8 | `src/step_08_middleware.py` | Web-framework adapter |

The unnumbered `src/rate_limiter.py` re-exports the Step 1 public classes so
existing imports continue to work.

## 10. Validation checklist

The current tests cover policy validation, token consumption and refill,
per-client isolation, retry-after, and concurrent requests. As you implement
each stage, verify:

- Cleanup removes idle clients but preserves active clients.
- Fixed-window and sliding-window decisions are correct at time boundaries.
- Route-specific and default policies are selected correctly.
- Concurrent requests cannot exceed the limit.
- Redis updates are atomic across multiple limiter instances.
- Metrics and middleware reflect the same decision returned by the core.

## 11. Run the core

From the repository root, install the declared test dependency with
`pip install -r requirements.txt`, then run `pytest`.

Run the numbered core example with:
`python 01_core_infrastructure/01_rate_limiter/src/step_01_rate_limiter.py`

## 12. Design trade-offs

Fixed window is simplest and cheapest, but can allow boundary bursts. Token
bucket supports controlled bursts and smooth refill. Sliding window gives a
more even limit at the cost of retaining timestamp state. In-memory state is
local to one process; Redis only provides distributed correctness when the
state transition is atomic.
