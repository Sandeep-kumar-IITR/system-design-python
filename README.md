# System Design in Python

A hands-on collection of Low-Level Design (LLD) and System Design implementations in Python.

The objective is to design each system from first principles, implement a working version, test its behavior, document trade-offs, and progressively evolve it toward production-oriented architecture.

## Chapters

| Chapter | Design | Category |
|---|---|---|
| 04 | [Rate Limiter](01_core_infrastructure/04_rate_limiter/README.md) | Core Infrastructure |
| 05 | [Consistent Hashing](01_core_infrastructure/05_consistent_hashing/README.md) | Core Infrastructure |
| 06 | [Key-Value Store](01_core_infrastructure/06_key_value_store/README.md) | Core Infrastructure |
| 07 | [Unique ID Generator](01_core_infrastructure/07_unique_id_generator/README.md) | Core Infrastructure |
| 08 | [URL Shortener](02_backend_services/08_url_shortener/README.md) | Backend Services |
| 09 | [Web Crawler](02_backend_services/09_web_crawler/README.md) | Backend Services |
| 10 | [Notification System](02_backend_services/10_notification_system/README.md) | Backend Services |
| 11 | [News Feed](03_social_communication/11_news_feed/README.md) | Social & Communication |
| 12 | [Chat System](03_social_communication/12_chat_system/README.md) | Social & Communication |
| 13 | [Search Autocomplete](04_search_discovery/13_search_autocomplete/README.md) | Search & Discovery |
| 14 | [YouTube](05_large_scale_platforms/14_youtube/README.md) | Large-Scale Platforms |
| 15 | [Google Drive](05_large_scale_platforms/15_google_drive/README.md) | Large-Scale Platforms |

## Engineering principles

- **Build incrementally:** start with a minimal working implementation; add complexity only when the core behavior is correct.
- **Separate concerns:** keep domain logic independent from storage, transport, and external infrastructure where practical.
- **Test behavior:** cover normal flows, edge cases, failure scenarios, and concurrency where relevant.
- **Document decisions:** explain assumptions, APIs, data models, complexity, failure modes, and trade-offs.
- **Avoid premature infrastructure:** begin in-memory and local; introduce databases, queues, caches, and distributed components when justified.

## Recommended workflow

1. Clarify functional and non-functional requirements.
2. Identify entities, use cases, and invariants.
3. Define APIs and class responsibilities.
4. Draw UML class and sequence diagrams.
5. Implement the simplest correct version in Python.
6. Add unit tests and edge-case coverage.
7. Analyze time/space complexity and bottlenecks.
8. Introduce concurrency, persistence, and failure handling.
9. Document scaling strategies and trade-offs.

## Quick start

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
pytest
```

Each chapter is intentionally scaffolded, not pre-solved. The implementations are meant to be written and understood step by step.

## Repository structure

```text
01_core_infrastructure/
02_backend_services/
03_social_communication/
04_search_discovery/
05_large_scale_platforms/
docs/
```

## Status

This repository is a learning-in-public project. Chapter implementations, diagrams, benchmarks, and design notes will be added progressively.
