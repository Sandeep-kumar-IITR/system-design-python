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

## 7. Implement in this order

1. Implement a fixed-window counter using an injected clock.
2. Test requests just before and after a window boundary.
3. Implement token refill: `tokens = min(capacity, tokens + elapsed * refill_rate)`.
4. Consume one token only when available.
5. Add a lock around read-modify-write operations.
6. Add idle-client cleanup so the dictionary does not grow forever.

## 8. Tests to write

- First request is allowed; request over capacity is denied.
- Tokens refill after time advances; bucket never exceeds capacity.
- A full bucket permits a burst up to capacity.
- Invalid policy and empty client ID are rejected.
- Two threads cannot consume the same final token.
- Retry-after is zero for allowed requests and positive when denied.

## 9. Run and extend

From the repository root: `pip install -r requirements.txt`, then `pytest`. Run the module using the entry point documented in `src/`.

**Next extensions:** sliding-window log/counter, per-route policies, Redis-backed atomic operations, metrics, and HTTP middleware.

## 10. Design trade-offs

Fixed window is easiest to explain and cheap to store; token bucket offers smoother control and intentional bursts. A local dictionary is not globally accurate across multiple application instances. Do not claim distributed guarantees until shared atomic storage is added.
