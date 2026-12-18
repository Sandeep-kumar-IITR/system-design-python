# Web Crawler

A crawler starts from seed URLs, downloads pages, extracts links, and schedules new pages while avoiding duplicate work and overloading websites.

## 1. Beginner mental model

Think of a queue of URLs waiting to be visited. A worker takes one URL, checks whether it is allowed, downloads it, extracts links, and adds unseen links back to the queue.

## 2. Requirements

- Accept seed URLs and a maximum page count/depth.
- Deduplicate URLs.
- Respect robots.txt and per-host crawl delays.
- Retry temporary failures with a limit.
- Restrict schemes and optionally allowed domains.
- Store fetched page metadata and discovered links.

Start with a single worker and in-memory queue. Do not build a distributed crawler first.

## 3. Class diagram

```mermaid
classDiagram
    class Crawler {
      +crawl(seeds, max_pages)
    }
    class Frontier {
      +enqueue(url)
      +dequeue() URL
    }
    class UrlNormalizer {
      +normalize(url) str
    }
    class RobotsPolicy {
      +can_fetch(url) bool
    }
    class Fetcher {
      +fetch(url) Page
    }
    class Parser {
      +extract_links(page) list
    }
    class VisitedStore {
      +contains(url) bool
      +mark(url)
    }
    Crawler --> Frontier
    Crawler --> UrlNormalizer
    Crawler --> RobotsPolicy
    Crawler --> Fetcher
    Crawler --> Parser
    Crawler --> VisitedStore
```

## 4. Crawl flow

```mermaid
flowchart TD
    A[Seed URLs] --> B[Normalize URL]
    B --> C[Add unseen URL to frontier]
    C --> D[Take next URL]
    D --> E{Page limit reached?}
    E -- Yes --> Z[Stop]
    E -- No --> F[Check robots and host delay]
    F --> G{Allowed?}
    G -- No --> D
    G -- Yes --> H[Fetch with timeout]
    H --> I{Successful response?}
    I -- No --> J[Retry if transient and under limit]
    J --> D
    I -- Yes --> K[Parse page and extract links]
    K --> L[Mark visited and store metadata]
    L --> M[Normalize and enqueue new links]
    M --> D
```

## 5. Suggested interface

```python
class Crawler:
    def crawl(self, seeds: list[str], max_pages: int = 100) -> list:
        ...
```

Keep network fetching behind a `Fetcher` interface so tests can use a fake fetcher and never access the public internet.

## 6. Implementation steps

1. Normalize URLs (scheme/host casing, fragments, default ports).
2. Implement a FIFO frontier and visited set.
3. Create a fake fetcher and prove the traversal works.
4. Add a real HTTP fetcher with connect/read timeouts and response-size limits.
5. Parse links and resolve relative URLs against the page URL.
6. Add robots.txt checks, per-host delay, and user-agent identification.
7. Add bounded retries with exponential backoff and jitter.
8. Add depth/page limits and structured crawl results.

## 7. Tests

- Cycles do not cause repeated fetches.
- Relative links resolve correctly.
- Fragments are removed during normalization.
- Page/depth limits stop traversal.
- Disallowed domains and robots rules are respected.
- Timeouts retry only up to the configured limit.
- HTML with malformed markup does not crash the crawler.

## 8. Run and extend

Run `pytest` from the root. Unit tests should use fixtures and fake responses; keep live network tests opt-in.

**Extensions:** multiple workers, per-host queues, persistent frontier, content fingerprints, distributed deduplication, and crawl scheduling.

## 9. Safety and trade-offs

A crawler can create load and fetch untrusted content. Respect robots.txt, terms, rate limits, and legal requirements. Block private/loopback/link-local IP ranges to reduce SSRF risk. A single queue is simple but does not guarantee fairness across hosts.
