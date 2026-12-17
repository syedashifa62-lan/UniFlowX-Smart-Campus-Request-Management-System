"""Unit tests for CampusFlow DSA structures and core logic."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from dsa import Queue, MaxHeap, HashTable, BST, Graph, dijkstra, quick_sort, merge_sort, linear_search
from logic import calculate_priority, CampusFlowApp
from models import Request


class TestQueue(unittest.TestCase):
    def test_fifo(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        q.enqueue(3)
        self.assertEqual(q.dequeue(), 1)
        self.assertEqual(q.dequeue(), 2)
        self.assertEqual(q.size(), 1)
        self.assertFalse(q.is_empty())
        q.dequeue()
        self.assertTrue(q.is_empty())


class TestMaxHeap(unittest.TestCase):
    def test_extract_order(self):
        h = MaxHeap()
        h.insert(10, 1, "a")
        h.insert(50, 2, "b")
        h.insert(30, 0, "c")
        self.assertEqual(h.extract_max()[2], "b")
        self.assertEqual(h.extract_max()[2], "c")
        self.assertEqual(h.extract_max()[2], "a")

    def test_tie_breaker(self):
        h = MaxHeap()
        h.insert(10, 5, "later")
        h.insert(10, 1, "earlier")
        self.assertEqual(h.extract_max()[2], "earlier")


class TestHashTable(unittest.TestCase):
    def test_put_get(self):
        ht = HashTable(capacity=4)
        ht.put("REQ-1", 100)
        ht.put("REQ-2", 200)
        self.assertEqual(ht.get("REQ-1"), 100)
        self.assertEqual(ht.get("REQ-2"), 200)
        self.assertIsNone(ht.get("REQ-3"))
        self.assertTrue(ht.remove("REQ-1"))
        self.assertIsNone(ht.get("REQ-1"))

    def test_collision_resize(self):
        ht = HashTable(capacity=2, load_factor=0.5)
        for i in range(20):
            ht.put(f"K{i}", i)
        self.assertEqual(ht.size(), 20)
        self.assertEqual(ht.get("K15"), 15)


class TestBST(unittest.TestCase):
    def test_insert_search_delete(self):
        t = BST()
        t.insert("REQ-3", 3)
        t.insert("REQ-1", 1)
        t.insert("REQ-2", 2)
        self.assertEqual(t.search("REQ-2"), 2)
        self.assertIsNone(t.search("REQ-9"))
        self.assertTrue(t.delete("REQ-1"))
        self.assertIsNone(t.search("REQ-1"))
        self.assertEqual(t.size(), 2)

    def test_traversals(self):
        t = BST()
        for k in ["C", "A", "B", "E", "D"]:
            t.insert(k, k)
        self.assertEqual([k for k, _ in t.inorder()], ["A", "B", "C", "D", "E"])
        self.assertEqual([k for k, _ in t.preorder()][0], "C")
        self.assertEqual([k for k, _ in t.postorder()][-1], "C")


class TestGraphDijkstra(unittest.TestCase):
    def test_shortest(self):
        g = Graph()
        g.add_edge("A", "B", 4)
        g.add_edge("A", "C", 2)
        g.add_edge("C", "B", 1)
        g.add_edge("B", "D", 5)
        dist, path = dijkstra(g, "A", "D")
        self.assertEqual(dist, 8)
        self.assertEqual(path, ["A", "C", "B", "D"])

    def test_unreachable(self):
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        dist, path = dijkstra(g, "A", "B")
        self.assertIsNone(dist)
        self.assertEqual(path, [])


class TestSortingSearching(unittest.TestCase):
    def test_quick_merge(self):
        data = [5, 2, 8, 1, 9, 3]
        self.assertEqual(quick_sort(data), [1, 2, 3, 5, 8, 9])
        self.assertEqual(merge_sort(data), [1, 2, 3, 5, 8, 9])

    def test_linear(self):
        arr = ["a", "b", "c"]
        self.assertEqual(linear_search(arr, "b"), 1)
        self.assertEqual(linear_search(arr, "z"), -1)


class TestPriority(unittest.TestCase):
    def test_emergency(self):
        p, s, em = calculate_priority("Emergency", "Minor", 1)
        self.assertTrue(em)
        self.assertEqual(p, "Critical")

    def test_score_bands(self):
        p, s, em = calculate_priority("Low", "Minor", 1)
        self.assertEqual(p, "Low")
        p, _, _ = calculate_priority("High", "Major", 50)
        self.assertIn(p, ("High", "Critical", "Medium"))


class TestAppInvariants(unittest.TestCase):
    def test_unique_ids_and_index(self):
        app = CampusFlowApp()
        ids = [r.request_id for r in app.requests]
        self.assertEqual(len(ids), len(set(ids)))
        for rid in ids:
            self.assertIsNotNone(app.hash_table.get(rid))
            self.assertIsNotNone(app.bst.search(rid))


if __name__ == "__main__":
    unittest.main()
