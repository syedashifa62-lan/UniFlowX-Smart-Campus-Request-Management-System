"""
CampusFlow DSA Module
Custom implementations of Queue, Max-Heap, Hash Table, BST, Graph, Dijkstra,
QuickSort, MergeSort, Linear Search, and recursive traversals.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple
import math


# ---------------------------------------------------------------------------
# 1. Custom FIFO Queue
# ---------------------------------------------------------------------------
class Queue:
    """Simple FIFO queue implemented with a Python list (front at index 0)."""

    def __init__(self) -> None:
        self._items: List[Any] = []

    def enqueue(self, item: Any) -> None:
        self._items.append(item)

    def dequeue(self) -> Any:
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        return self._items.pop(0)

    def peek(self) -> Any:
        if self.is_empty():
            raise IndexError("peek from empty queue")
        return self._items[0]

    def is_empty(self) -> bool:
        return len(self._items) == 0

    def size(self) -> int:
        return len(self._items)

    def clear(self) -> None:
        self._items.clear()

    def to_list(self) -> List[Any]:
        return list(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item: Any) -> bool:
        return item in self._items


# ---------------------------------------------------------------------------
# 2. Custom Max-Heap (Priority Queue)
# ---------------------------------------------------------------------------
class MaxHeap:
    """
    Binary max-heap.
    Items are tuples: (priority_score, tie_breaker, payload)
    Higher priority_score comes first. Lower tie_breaker wins on equal score
    (e.g. earlier submission timestamp ordinal).
    """

    def __init__(self) -> None:
        self._heap: List[Tuple[float, float, Any]] = []

    def _parent(self, i: int) -> int:
        return (i - 1) // 2

    def _left(self, i: int) -> int:
        return 2 * i + 1

    def _right(self, i: int) -> int:
        return 2 * i + 2

    def _swap(self, i: int, j: int) -> None:
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]

    def _sift_up(self, i: int) -> None:
        while i > 0:
            p = self._parent(i)
            # Max-heap: higher score first; if equal, smaller tie_breaker first
            if (self._heap[i][0] > self._heap[p][0] or
                    (self._heap[i][0] == self._heap[p][0] and
                     self._heap[i][1] < self._heap[p][1])):
                self._swap(i, p)
                i = p
            else:
                break

    def _sift_down(self, i: int) -> None:
        n = len(self._heap)
        while True:
            largest = i
            l, r = self._left(i), self._right(i)
            if l < n and (self._heap[l][0] > self._heap[largest][0] or
                          (self._heap[l][0] == self._heap[largest][0] and
                           self._heap[l][1] < self._heap[largest][1])):
                largest = l
            if r < n and (self._heap[r][0] > self._heap[largest][0] or
                          (self._heap[r][0] == self._heap[largest][0] and
                           self._heap[r][1] < self._heap[largest][1])):
                largest = r
            if largest != i:
                self._swap(i, largest)
                i = largest
            else:
                break

    def insert(self, priority: float, tie_breaker: float, payload: Any) -> None:
        self._heap.append((priority, tie_breaker, payload))
        self._sift_up(len(self._heap) - 1)

    def extract_max(self) -> Tuple[float, float, Any]:
        if not self._heap:
            raise IndexError("extract_max from empty heap")
        max_item = self._heap[0]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._sift_down(0)
        return max_item

    def peek(self) -> Tuple[float, float, Any]:
        if not self._heap:
            raise IndexError("peek from empty heap")
        return self._heap[0]

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def size(self) -> int:
        return len(self._heap)

    def heapify(self, items: List[Tuple[float, float, Any]]) -> None:
        self._heap = list(items)
        for i in range(len(self._heap) // 2 - 1, -1, -1):
            self._sift_down(i)

    def clear(self) -> None:
        self._heap.clear()

    def to_list(self) -> List[Tuple[float, float, Any]]:
        return list(self._heap)


# ---------------------------------------------------------------------------
# 3. Custom Hash Table (separate chaining)
# ---------------------------------------------------------------------------
class HashTable:
    """
    Hash table with separate chaining for collision resolution.
    Keys are strings (request IDs). Supports dynamic resizing.
    """

    def __init__(self, capacity: int = 16, load_factor: float = 0.75) -> None:
        self._capacity = max(4, capacity)
        self._load_factor = load_factor
        self._size = 0
        self._buckets: List[List[Tuple[str, Any]]] = [[] for _ in range(self._capacity)]

    def _hash(self, key: str) -> int:
        # Polynomial rolling hash
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % self._capacity
        return h

    def _resize(self) -> None:
        old = self._buckets
        self._capacity *= 2
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0
        for bucket in old:
            for k, v in bucket:
                self.put(k, v)

    def put(self, key: str, value: Any) -> None:
        idx = self._hash(key)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1
        if self._size / self._capacity > self._load_factor:
            self._resize()

    def get(self, key: str) -> Optional[Any]:
        idx = self._hash(key)
        for k, v in self._buckets[idx]:
            if k == key:
                return v
        return None

    def remove(self, key: str) -> bool:
        idx = self._hash(key)
        bucket = self._buckets[idx]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def contains(self, key: str) -> bool:
        return self.get(key) is not None

    def keys(self) -> List[str]:
        result = []
        for bucket in self._buckets:
            for k, _ in bucket:
                result.append(k)
        return result

    def clear(self) -> None:
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

    def size(self) -> int:
        return self._size

    def __len__(self) -> int:
        return self._size


# ---------------------------------------------------------------------------
# 4. Binary Search Tree
# ---------------------------------------------------------------------------
class BSTNode:
    def __init__(self, key: str, value: Any) -> None:
        self.key = key
        self.value = value
        self.left: Optional[BSTNode] = None
        self.right: Optional[BSTNode] = None


class BST:
    """Binary Search Tree indexed by string keys (request IDs)."""

    def __init__(self) -> None:
        self.root: Optional[BSTNode] = None
        self._size = 0

    def insert(self, key: str, value: Any) -> None:
        def _insert(node: Optional[BSTNode], key: str, value: Any) -> BSTNode:
            if node is None:
                self._size += 1
                return BSTNode(key, value)
            if key < node.key:
                node.left = _insert(node.left, key, value)
            elif key > node.key:
                node.right = _insert(node.right, key, value)
            else:
                node.value = value  # update
            return node

        self.root = _insert(self.root, key, value)

    def search(self, key: str) -> Optional[Any]:
        node = self.root
        while node:
            if key == node.key:
                return node.value
            elif key < node.key:
                node = node.left
            else:
                node = node.right
        return None

    def delete(self, key: str) -> bool:
        def _min_node(n: BSTNode) -> BSTNode:
            while n.left:
                n = n.left
            return n

        def _delete(node: Optional[BSTNode], key: str) -> Optional[BSTNode]:
            if node is None:
                return None
            if key < node.key:
                node.left = _delete(node.left, key)
            elif key > node.key:
                node.right = _delete(node.right, key)
            else:
                self._size -= 1
                if node.left is None:
                    return node.right
                if node.right is None:
                    return node.left
                succ = _min_node(node.right)
                node.key = succ.key
                node.value = succ.value
                node.right = _delete(node.right, succ.key)
                self._size += 1  # compensate because _delete will decrement again
            return node

        old_size = self._size
        self.root = _delete(self.root, key)
        return self._size < old_size

    def inorder(self) -> List[Tuple[str, Any]]:
        result: List[Tuple[str, Any]] = []

        def _inorder(node: Optional[BSTNode]) -> None:
            if node is None:
                return
            _inorder(node.left)
            result.append((node.key, node.value))
            _inorder(node.right)

        _inorder(self.root)
        return result

    def preorder(self) -> List[Tuple[str, Any]]:
        result: List[Tuple[str, Any]] = []

        def _preorder(node: Optional[BSTNode]) -> None:
            if node is None:
                return
            result.append((node.key, node.value))
            _preorder(node.left)
            _preorder(node.right)

        _preorder(self.root)
        return result

    def postorder(self) -> List[Tuple[str, Any]]:
        result: List[Tuple[str, Any]] = []

        def _postorder(node: Optional[BSTNode]) -> None:
            if node is None:
                return
            _postorder(node.left)
            _postorder(node.right)
            result.append((node.key, node.value))

        _postorder(self.root)
        return result

    def is_empty(self) -> bool:
        return self.root is None

    def size(self) -> int:
        return self._size

    def clear(self) -> None:
        self.root = None
        self._size = 0


# ---------------------------------------------------------------------------
# 5. Graph (Adjacency List) + Dijkstra
# ---------------------------------------------------------------------------
class Graph:
    """Weighted undirected graph using adjacency list."""

    def __init__(self) -> None:
        self.adj: Dict[str, List[Tuple[str, float]]] = {}

    def add_vertex(self, v: str) -> None:
        if v not in self.adj:
            self.adj[v] = []

    def add_edge(self, u: str, v: str, weight: float) -> None:
        if weight < 0:
            raise ValueError("Edge weight cannot be negative")
        self.add_vertex(u)
        self.add_vertex(v)
        # avoid duplicate edges
        self.adj[u] = [(x, w) for x, w in self.adj[u] if x != v]
        self.adj[v] = [(x, w) for x, w in self.adj[v] if x != u]
        self.adj[u].append((v, weight))
        self.adj[v].append((u, weight))

    def remove_edge(self, u: str, v: str) -> None:
        if u in self.adj:
            self.adj[u] = [(x, w) for x, w in self.adj[u] if x != v]
        if v in self.adj:
            self.adj[v] = [(x, w) for x, w in self.adj[v] if x != u]

    def vertices(self) -> List[str]:
        return list(self.adj.keys())

    def edges(self) -> List[Tuple[str, str, float]]:
        seen = set()
        result = []
        for u, neighbors in self.adj.items():
            for v, w in neighbors:
                edge = tuple(sorted([u, v]))
                if edge not in seen:
                    seen.add(edge)
                    result.append((u, v, w))
        return result

    def to_dict(self) -> Dict[str, Any]:
        return {
            "vertices": self.vertices(),
            "edges": [{"from": u, "to": v, "weight": w} for u, v, w in self.edges()],
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Graph":
        g = cls()
        for v in d.get("vertices", []):
            g.add_vertex(v)
        for e in d.get("edges", []):
            g.add_edge(e["from"], e["to"], float(e["weight"]))
        return g


def dijkstra(graph: Graph, start: str, end: str) -> Tuple[Optional[float], List[str]]:
    """
    Dijkstra's shortest path.
    Returns (total_distance, path_list) or (None, []) if unreachable.
    Uses a simple list-based priority queue for educational clarity.
    """
    if start not in graph.adj or end not in graph.adj:
        return None, []

    dist: Dict[str, float] = {v: math.inf for v in graph.adj}
    prev: Dict[str, Optional[str]] = {v: None for v in graph.adj}
    dist[start] = 0.0
    visited = set()

    # Priority queue as list of (distance, vertex) – educational O(V^2)
    pq = [(0.0, start)]

    while pq:
        # extract min
        pq.sort(key=lambda x: x[0])
        d, u = pq.pop(0)
        if u in visited:
            continue
        visited.add(u)
        if u == end:
            break
        for v, w in graph.adj.get(u, []):
            if v in visited:
                continue
            alt = dist[u] + w
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = u
                pq.append((alt, v))

    if dist[end] == math.inf:
        return None, []

    # reconstruct path
    path = []
    cur: Optional[str] = end
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return dist[end], path


# ---------------------------------------------------------------------------
# 6. Sorting Algorithms
# ---------------------------------------------------------------------------
def quick_sort(arr: List[Any], key: Optional[Callable] = None) -> List[Any]:
    """In-place QuickSort (returns new sorted list). Average O(n log n)."""
    a = list(arr)

    def _key(x):
        return key(x) if key else x

    def _partition(low: int, high: int) -> int:
        pivot = _key(a[high])
        i = low - 1
        for j in range(low, high):
            if _key(a[j]) <= pivot:
                i += 1
                a[i], a[j] = a[j], a[i]
        a[i + 1], a[high] = a[high], a[i + 1]
        return i + 1

    def _qs(low: int, high: int) -> None:
        if low < high:
            p = _partition(low, high)
            _qs(low, p - 1)
            _qs(p + 1, high)

    if a:
        _qs(0, len(a) - 1)
    return a


def merge_sort(arr: List[Any], key: Optional[Callable] = None) -> List[Any]:
    """Merge Sort. Guaranteed O(n log n)."""
    def _key(x):
        return key(x) if key else x

    def _merge(left: List[Any], right: List[Any]) -> List[Any]:
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if _key(left[i]) <= _key(right[j]):
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result

    def _ms(a: List[Any]) -> List[Any]:
        if len(a) <= 1:
            return a
        mid = len(a) // 2
        return _merge(_ms(a[:mid]), _ms(a[mid:]))

    return _ms(list(arr))


# ---------------------------------------------------------------------------
# 7. Search Algorithms
# ---------------------------------------------------------------------------
def linear_search(arr: List[Any], target: Any, key: Optional[Callable] = None) -> int:
    """Linear search. Returns index or -1. O(n)."""
    for i, item in enumerate(arr):
        val = key(item) if key else item
        if val == target:
            return i
    return -1


def hash_lookup(table: HashTable, key: str) -> Optional[Any]:
    """Wrapper for HashTable.get – O(1) average."""
    return table.get(key)
