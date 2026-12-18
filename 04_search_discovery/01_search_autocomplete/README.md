# Search Autocomplete

Autocomplete suggests likely search terms while a user types. The key operation is: given a prefix such as `sys`, return the best matching suggestions quickly.

## 1. Core idea

A **Trie** stores characters along paths. Each node represents a prefix and can point to words that complete that prefix. For a first implementation, store terminal words and rank matches by frequency.

## 2. Requirements

- Add or update a query and its popularity score.
- Return top-k suggestions for a prefix.
- Normalize case and whitespace consistently.
- Handle empty prefixes and limits.
- Support updates without rebuilding the whole index.

Start with a Trie in memory. Optimize top-k retrieval only after measuring it.

## 3. Class diagram

```mermaid
classDiagram
    class AutocompleteService {
      +suggest(prefix, limit) list
      +record_query(query)
    }
    class Trie {
      -root: TrieNode
      +insert(word, score)
      +search(prefix, limit) list
    }
    class TrieNode {
      +children: dict
      +is_terminal: bool
      +score: int
    }
    class QueryNormalizer {
      +normalize(query) str
    }
    class SuggestionRanker {
      +top_k(candidates, limit) list
    }
    AutocompleteService --> Trie
    AutocompleteService --> QueryNormalizer
    AutocompleteService --> SuggestionRanker
    Trie o-- TrieNode
```

## 4. Suggestion flow

```mermaid
flowchart TD
    A[User types prefix] --> B[Normalize prefix]
    B --> C[Traverse Trie characters]
    C --> D{Prefix node exists?}
    D -- No --> E[Return empty list]
    D -- Yes --> F[Collect matching terminal words]
    F --> G[Rank by popularity and tie-break]
    G --> H[Return top k]
```

## 5. Suggested interface

```python
class AutocompleteService:
    def record_query(self, query: str) -> None: ...
    def suggest(self, prefix: str, limit: int = 5) -> list[str]: ...
```

A clear tie-break rule (for example alphabetical order) makes results deterministic.

## 6. Implementation steps

1. Implement TrieNode with a children dictionary.
2. Insert normalized words and mark terminal nodes.
3. Traverse a prefix to find its node.
4. Collect words below that node.
5. Rank by score and return top-k.
6. Add query-frequency updates.
7. Add a cache for popular prefixes if profiling shows value.
8. Consider storing top-k candidates at each node for faster reads.

## 7. Complexity

For a prefix of length `p`, locating its node costs approximately `O(p)`. Collecting and sorting `m` descendants costs more; this is why caching top candidates per node can improve read latency at the cost of memory and update work.

## 8. Tests

- Inserted word appears for its prefixes.
- Unknown prefix returns an empty list.
- Scores update and affect ranking.
- Limit zero returns no suggestions.
- Case/whitespace normalization is consistent.
- Ties follow the documented tie-break.
- Updating a word does not create duplicate suggestions.

## 9. Run and extend

Run `pytest` from the repository root.

**Extensions:** deletion, prefix cache, top-k heap, typo tolerance, trending queries, language-aware tokenization, and distributed index snapshots.

## 10. Trade-offs

A Trie makes prefix lookup natural but can consume substantial memory. A sorted array with binary search is simpler for static datasets. Choose based on update frequency, dataset size, and latency requirements.
