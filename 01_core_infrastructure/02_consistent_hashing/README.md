# Consistent Hashing

Consistent hashing assigns keys to nodes on a circular hash space. When a node joins or leaves, only a small portion of keys should move.

## 1. Simple mental model

Imagine a clock numbered from 0 to 359. Hash each server onto a point on the clock. Hash a key too, then move clockwise until reaching the first server. That server owns the key.

A server can be placed at several points using **virtual nodes**. This improves balance when there are only a few physical servers.

## 2. Requirements

- Add and remove a node.
- Find the node responsible for a key.
- Support configurable virtual nodes.
- Handle an empty ring and duplicate node names.
- Keep lookup efficient using a sorted list and binary search.

First version: deterministic in-memory ring; no network calls or data replication.

## 3. Main objects

| Object | Responsibility |
|---|---|
| `HashRing` | Owns ring points and public operations |
| `HashFunction` | Converts a string to a stable integer |
| `Node` | Physical server identity |
| `VirtualNode` | One point representing a physical node |

## 4. Class diagram

```mermaid
classDiagram
    class HashRing {
      -positions: list
      -owners: dict
      +add_node(node)
      +remove_node(node)
      +get_node(key) Node
    }
    class HashFunction {
      +hash(value) int
    }
    class Node {
      +node_id: str
    }
    class VirtualNode {
      +position: int
      +node_id: str
    }
    HashRing --> HashFunction
    HashRing o-- VirtualNode
    VirtualNode --> Node
```

## 5. Lookup and membership flow

```mermaid
flowchart TD
    A[Input key] --> B[Hash key]
    B --> C{Ring empty?}
    C -- Yes --> D[Raise no-node error]
    C -- No --> E[Binary search first point >= hash]
    E --> F{Found end of ring?}
    F -- Yes --> G[Wrap to position zero]
    F -- No --> H[Use matched position]
    G --> I[Return physical node]
    H --> I
```

## 6. Suggested interface

```python
class HashRing:
    def add_node(self, node_id: str) -> None: ...
    def remove_node(self, node_id: str) -> None: ...
    def get_node(self, key: str) -> str: ...
```

Use a stable hash such as SHA-256, not Python's built-in `hash()`, whose result may vary between processes. Convert a digest to an integer.

## 7. Implementation steps

1. Write and test the stable hash function.
2. Store sorted ring positions and a mapping from position to node ID.
3. On add, create `virtual_nodes` points for that node and sort positions.
4. On remove, delete only points owned by that node.
5. Use `bisect_left` for clockwise lookup and wrap around.
6. Compare key ownership before and after adding/removing a node.

## 8. Tests

- One node owns every key.
- Empty ring raises a clear exception.
- Same input always hashes to the same position.
- Adding/removing a node changes only a subset of assignments.
- Duplicate add and unknown remove follow documented behavior.
- More virtual nodes generally improve distribution across many sample keys.

## 9. Run and extend

Install dependencies from the repository root and run `pytest`. Keep the first implementation in memory.

**Extensions:** weighted nodes, replication factor (next clockwise distinct nodes), node health, ring snapshots, and consistent-hash-based sharding.

## 10. Trade-offs

More virtual nodes improve balance but increase ring size and membership-update work. Consistent hashing reduces remapping; it does not itself replicate data, detect failed nodes, or move the actual data.
