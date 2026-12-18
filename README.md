# System Design in Python

<p align="center">
  <strong>Learn system design by building real-world systems from the ground up.</strong>
  <br />
  Beginner-friendly explanations · UML diagrams · Request flows · Python implementation roadmaps · Tests
</p>

<p align="center">
  <a href="#-system-designs">Explore systems</a> ·
  <a href="#-how-to-use-this-repository">How to use</a> ·
  <a href="#-recommended-learning-path">Learning path</a>
</p>

---

## What is this repository?

This repository is a practical guide to understanding and implementing commonly used software systems with Python.

Rather than jumping directly into complex distributed architectures, each system starts with a simple explanation and a minimal design. You then work through its components, request flow, implementation steps, tests, and the trade-offs involved in making it scale.

**The goal is not just to read system-design answers. It is to understand the design well enough to build it.**

## ✨ What each system guide includes

Every system has its own README with a consistent, implementation-focused structure:

| Section | What you will learn |
|---|---|
| Problem overview | What the system does and why it exists |
| Requirements | Functional requirements and quality goals |
| Core concepts | Main entities, responsibilities, and data models |
| UML class diagram | How the main classes and components relate |
| Flow diagram | How a request moves through the system |
| Python interface | Suggested classes, methods, and contracts |
| Implementation roadmap | Small, ordered steps to build the system |
| Test cases | Normal behavior, edge cases, and failure scenarios |
| Trade-offs | Complexity, limitations, and scaling decisions |
| Extensions | Ideas for taking the basic version further |

Diagrams use Mermaid and can be viewed directly on GitHub.

## 📚 System designs

Explore the systems in the suggested order below. Each title opens its implementation guide.

### 01 · Core Infrastructure

Foundational building blocks used by many backend and distributed systems.

| # | System | Main concepts |
|---|---|---|
| 01 | [Rate Limiter](01_core_infrastructure/01_rate_limiter/README.md) | Fixed window, token bucket, concurrency |
| 02 | [Consistent Hashing](01_core_infrastructure/02_consistent_hashing/README.md) | Hash ring, virtual nodes, partitioning |
| 03 | [Key-Value Store](01_core_infrastructure/03_key_value_store/README.md) | Storage engines, WAL, recovery |
| 04 | [Unique ID Generator](01_core_infrastructure/04_unique_id_generator/README.md) | Distributed IDs, timestamps, sequence numbers |

### 02 · Backend Services

Common services that power web applications and backend platforms.

| # | System | Main concepts |
|---|---|---|
| 01 | [URL Shortener](02_backend_services/01_url_shortener/README.md) | Code generation, redirects, caching |
| 02 | [Web Crawler](02_backend_services/02_web_crawler/README.md) | Queues, deduplication, workers, crawl policies |
| 03 | [Notification System](02_backend_services/03_notification_system/README.md) | Queues, providers, retries, idempotency |

### 03 · Social & Communication

Systems that manage user-generated content and real-time communication.

| # | System | Main concepts |
|---|---|---|
| 01 | [News Feed](03_social_communication/01_news_feed/README.md) | Fan-out, ranking, cursor pagination |
| 02 | [Chat System](03_social_communication/02_chat_system/README.md) | Messaging, ordering, delivery, WebSockets |

### 04 · Search & Discovery

Systems that help users find information quickly.

| # | System | Main concepts |
|---|---|---|
| 01 | [Search Autocomplete](04_search_discovery/01_search_autocomplete/README.md) | Trie, prefix search, ranking, top-k |

### 05 · Large-Scale Platforms

End-to-end platforms combining multiple infrastructure and backend concepts.

| # | System | Main concepts |
|---|---|---|
| 01 | [YouTube-Style Video Platform](05_large_scale_platforms/01_youtube/README.md) | Uploads, transcoding, object storage, CDN |
| 02 | [Google Drive-Style File Storage](05_large_scale_platforms/02_google_drive/README.md) | File metadata, permissions, versioning, object storage |

## 🧭 Recommended learning path

If you are new to system design, follow this progression:

1. **Start with simple state and algorithms:** Rate Limiter, Consistent Hashing.
2. **Understand persistence and identity:** Key-Value Store, Unique ID Generator.
3. **Build common backend services:** URL Shortener, Web Crawler, Notification System.
4. **Explore user-facing systems:** News Feed, Chat System, Search Autocomplete.
5. **Combine the concepts:** YouTube-Style Video Platform, Google Drive-Style File Storage.

You do not need to implement every advanced extension before moving to the next system. First make the basic version correct and testable.

## 🛠️ How to use this repository

For each system:

1. Read the problem statement and requirements.
2. Study the class diagram and request-flow diagram.
3. Identify the responsibilities of each class.
4. Implement the suggested interfaces in small steps.
5. Write tests for normal cases and edge cases.
6. Run the tests and fix failures.
7. Review the trade-offs and attempt the extensions.

### Quick start

Requirements: Python 3.10+ recommended.

```bash
git clone https://github.com/Sandeep-kumar-IITR/system-design-python.git
cd system-design-python

python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
pytest
```

Run commands from the repository root unless a system guide says otherwise.

## 🧱 Engineering principles

- **Start simple:** build a working local version before introducing distributed infrastructure.
- **Keep responsibilities clear:** separate domain logic from APIs, storage, and external services.
- **Design for testability:** inject clocks, repositories, queues, and providers where useful.
- **Handle failure deliberately:** think about retries, timeouts, duplicate requests, and partial writes.
- **Measure before optimizing:** identify actual bottlenecks before adding caches or complex architecture.
- **Explain trade-offs:** every design choice has benefits, costs, and limitations.

## 🗂️ Repository structure

```text
system-design-python/
├── 01_core_infrastructure/
│   ├── 01_rate_limiter/
│   ├── 02_consistent_hashing/
│   ├── 03_key_value_store/
│   └── 04_unique_id_generator/
├── 02_backend_services/
│   ├── 01_url_shortener/
│   ├── 02_web_crawler/
│   └── 03_notification_system/
├── 03_social_communication/
│   ├── 01_news_feed/
│   └── 02_chat_system/
├── 04_search_discovery/
│   └── 01_search_autocomplete/
├── 05_large_scale_platforms/
│   ├── 01_youtube/
│   └── 02_google_drive/
├── docs/
├── requirements.txt
└── README.md
```

Each system directory contains its own guide and implementation workspace.

## 📈 Project status

- [x] Organize 12 system-design topics into learning categories.
- [x] Create beginner-friendly guides for all 12 systems.
- [x] Add UML class diagrams and request-flow diagrams to each guide.
- [x] Document implementation roadmaps and test scenarios.
- [ ] Complete the Python implementations system by system.
- [ ] Add architecture benchmarks and advanced distributed-system extensions.

This is a learning-in-public project. The guides describe the intended designs and implementation path; a design guide should not be mistaken for a completed production implementation.

## 🤝 Contributions

Suggestions, corrections, and improvements are welcome. If you find an unclear explanation or a missing edge case, feel free to open an issue or submit a pull request.

When contributing, keep explanations approachable, include tests for behavior changes, and update relevant diagrams when the design changes.

## 📄 License

This project is licensed under the [MIT License](LICENSE).
