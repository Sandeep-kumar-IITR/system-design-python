# Key-Value Store

Build a tiny database that stores a value against a key. The goal is to understand the path from a dictionary to a durable storage engine.

## 1. What should it do?

- `put(key, value)`: insert or replace a value.
- `get(key)`: return the value or a not-found result.
- `delete(key)`: remove a key.
- Optional `scan(prefix)`: list matching keys.

Start with an in-memory dictionary. Then add a write-ahead log (WAL) so data can survive a process restart.

## 2. Main objects

| Object | Responsibility |
|---|---|
| `KeyValueStore` | Public operations and validation |
| `StorageEngine` | Abstract storage contract |
| `MemoryStorage` | Dictionary-backed implementation |
| `FileStorage` | Append-only log implementation |
| `WriteAheadLog` | Records mutations before acknowledging them |

## 3. Class diagram

```mermaid
classDiagram
    class KeyValueStore {
      +put(key, value)
      +get(key)
      +delete(key)
    }
    class StorageEngine {
      <<interface>>
      +put(key, value)
      +get(key)
      +delete(key)
    }
    class MemoryStorage {
      -data: dict
    }
    class FileStorage {
      -path: str
      +recover()
    }
    class WriteAheadLog {
      +append(record)
      +replay()
    }
    KeyValueStore --> StorageEngine
    StorageEngine <|.. MemoryStorage
    StorageEngine <|.. FileStorage
    FileStorage --> WriteAheadLog
```

## 4. Put/get flow

```mermaid
flowchart TD
    A[Client calls put] --> B[Validate key and value]
    B --> C{Valid?}
    C -- No --> D[Raise validation error]
    C -- Yes --> E[Append mutation to WAL]
    E --> F[Apply mutation to memory index]
    F --> G[Return success]
    H[Client calls get] --> I[Read from index]
    I --> J{Key exists?}
    J -- Yes --> K[Return value]
    J -- No --> L[Return not found]
```

## 5. Data rules

Keys should be non-empty strings. Decide whether values may be `None`; avoid using `None` to mean both “missing” and a stored value. A delete of a missing key can be idempotent.

For a WAL, use one record per mutation (for example JSON lines). Recovery replays records in order. A production log also needs checksums, partial-write handling, compaction, and careful fsync policy.

## 6. Suggested interface

```python
class KeyValueStore:
    def put(self, key: str, value: str) -> None: ...
    def get(self, key: str) -> str: ...
    def delete(self, key: str) -> bool: ...
```

Raise a dedicated `KeyNotFoundError` for missing keys, or return `None` with a documented restriction on stored values.

## 7. Build incrementally

1. Implement dictionary-backed put/get/delete.
2. Add validation and explicit not-found behavior.
3. Define a storage interface and inject its implementation.
4. Implement append-only mutation records.
5. Replay the log at startup to rebuild the dictionary.
6. Test recovery after closing and reopening the store.
7. Add a lock so concurrent operations do not corrupt shared state.

## 8. Tests

- Insert, overwrite, read, and delete.
- Missing-key behavior is consistent.
- Invalid keys are rejected.
- Reopening file storage restores the latest values.
- A delete record remains deleted after recovery.
- Malformed/truncated final log record is handled safely.
- Concurrent writes preserve valid records.

## 9. Run and extend

From the root, install requirements and run `pytest`. Keep persistence tests isolated with temporary directories.

**Extensions:** snapshots, compaction, checksums, TTL, LRU cache, sorted indexes, transactions, replication, and partitioning.

## 10. Trade-offs

A dictionary gives fast average lookup but uses memory proportional to all keys. An append-only log makes writes simple but grows forever without compaction. This learning store is not a transactional or distributed database.
