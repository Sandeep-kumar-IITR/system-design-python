# URL Shortener

Build a service that converts a long URL into a short code and redirects users back to the original URL.

## 1. User journey

A user submits a URL. The service validates it, creates a unique short code, stores the mapping, and returns a short link. A visitor opens that link; the service looks up the code and redirects.

## 2. Requirements

**Functional:** create short link, resolve code, optional custom alias, expiration, and click count.

**Quality:** low-latency redirects, high read availability, collision safety, abuse protection.

**Scope:** begin with an in-memory map and a deterministic interface. Add a database and cache later.

## 3. Data model

`UrlMapping(code, original_url, created_at, expires_at, owner_id)`. Make `code` unique. Validate allowed schemes (normally HTTP/HTTPS); reject javascript/data schemes.

## 4. Class diagram

```mermaid
classDiagram
    class UrlShortener {
      +create(url, options) UrlMapping
      +resolve(code) str
    }
    class UrlRepository {
      <<interface>>
      +save(mapping)
      +find_by_code(code)
    }
    class CodeGenerator {
      +generate() str
    }
    class UrlValidator {
      +validate(url) bool
    }
    class UrlMapping {
      +code: str
      +original_url: str
      +expires_at: datetime
    }
    UrlShortener --> UrlRepository
    UrlShortener --> CodeGenerator
    UrlShortener --> UrlValidator
    UrlRepository ..> UrlMapping
```

## 5. Create and redirect flow

```mermaid
flowchart TD
    A[POST long URL] --> B[Validate URL]
    B --> C{Valid?}
    C -- No --> D[Return 400]
    C -- Yes --> E[Generate short code]
    E --> F[Save unique mapping]
    F --> G{Collision?}
    G -- Yes --> E
    G -- No --> H[Return short URL]
    I[GET code] --> J[Lookup mapping]
    J --> K{Exists and active?}
    K -- No --> L[Return 404 or 410]
    K -- Yes --> M[Record click asynchronously]
    M --> N[Redirect to original URL]
```

## 6. Suggested interface

```python
class UrlShortener:
    def create(self, url: str, expires_at=None) -> str: ...
    def resolve(self, code: str) -> str: ...
```

Use `UrlNotFoundError`, `UrlExpiredError`, and `InvalidUrlError` rather than ambiguous return values.

## 7. Build in small steps

1. Validate URLs and normalize only what is safe to normalize.
2. Generate random URL-safe codes.
3. Store code-to-URL mappings.
4. Handle collisions by retrying; enforce uniqueness in persistent storage.
5. Resolve codes and check expiry.
6. Add a repository interface and database implementation.
7. Add a cache for hot codes and asynchronous analytics.

## 8. Tests

- Valid URL creates a short code and resolves correctly.
- Invalid scheme and malformed URL are rejected.
- Generated code collision retries safely.
- Unknown code returns not found.
- Expired link returns the documented response.
- Custom alias conflicts are rejected.
- Redirect does not allow an attacker-controlled unsafe scheme.

## 9. Run and extend

Install root requirements and run `pytest`. Keep the service independent from the HTTP framework; add a thin API layer afterward.

**Extensions:** Base62 IDs, custom aliases, rate limits, QR codes, analytics pipeline, cache invalidation, and sharding.

## 10. Trade-offs

Random codes are easy but need collision checks. Sequential IDs are efficient but may reveal traffic volume. Redirects are read-heavy, so caching helps, but expiry and deletion must invalidate stale entries.
