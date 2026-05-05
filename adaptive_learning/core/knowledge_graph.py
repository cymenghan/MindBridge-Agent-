"""
Knowledge Graph Module

Implements a directed graph of learning topics (knowledge points) where
edges represent prerequisite relationships (``from -> to`` means *from*
must be mastered before *to*).

The implementation uses a pure-Python adjacency-list representation with
no external dependencies, supporting:

* Direct / transitive prerequisite queries
* Topological path planning
* Difficulty estimation based on prior mastery
* Serialisation via ``to_dict`` / ``from_dict``

Usage::

    kg = KnowledgeGraph()
    kg.add_node("addition", {"name": "Addition", "difficulty": 0.2, ...})
    kg.add_edge("addition", "multiplication")
    print(kg.get_topological_path("addition", "algebra"))
"""

from __future__ import annotations

from collections import deque
from copy import deepcopy
from typing import Any, Dict, List, Optional, Set


class KnowledgeGraph:
    """Directed graph of knowledge points with prerequisite edges.

    Each node (knowledge point) stores metadata such as ``name``,
    ``difficulty`` (0–1), ``category``, and ``estimated_hours``.
    Each directed edge ``A -> B`` indicates that *A* is a prerequisite
    for *B*.

    Attributes:
        _nodes (dict): ``node_id -> node_data``.
        _edges (dict): ``node_id -> list[(target_id, weight)]`` outgoing edges.
        _reverse (dict): ``node_id -> list[(source_id, weight)]`` incoming edges.
    """

    def __init__(self) -> None:
        """Initialise an empty knowledge graph."""
        self._nodes: Dict[str, Dict[str, Any]] = {}
        self._edges: Dict[str, List[tuple[str, float]]] = {}
        self._reverse: Dict[str, List[tuple[str, float]]] = {}

    # ------------------------------------------------------------------
    # Node & Edge CRUD
    # ------------------------------------------------------------------
    def add_node(self, node_id: str, data: dict) -> None:
        """Add or update a knowledge-point node.

        *data* should contain at least the following keys (others are
        permitted and preserved):

        - ``name`` (str): Human-readable name.
        - ``difficulty`` (float): Base difficulty in [0, 1].
        - ``category`` (str): Topic category.
        - ``estimated_hours`` (float): Estimated study time.

        Args:
            node_id: Unique identifier for the node.
            data: Dictionary of node attributes.
        """
        self._nodes[node_id] = deepcopy(data)
        self._edges.setdefault(node_id, [])
        self._reverse.setdefault(node_id, [])

    def add_edge(self, from_id: str, to_id: str, weight: float = 1.0) -> None:
        """Add a prerequisite edge *from_id* → *to_id*.

        If either endpoint does not yet exist, it is auto-created with an
        empty attribute dictionary.

        Args:
            from_id: The prerequisite knowledge point.
            to_id: The dependent knowledge point.
            weight: Edge weight (defaults to ``1.0``).

        Raises:
            ValueError: If *from_id* and *to_id* are identical.
        """
        if from_id == to_id:
            raise ValueError("Self-loops are not allowed in the knowledge graph.")

        for nid in (from_id, to_id):
            if nid not in self._nodes:
                self.add_node(nid, {})

        self._edges.setdefault(from_id, []).append((to_id, weight))
        self._reverse.setdefault(to_id, []).append((from_id, weight))

    # ------------------------------------------------------------------
    # Query: Prerequisites
    # ------------------------------------------------------------------
    def get_prerequisites(self, node_id: str) -> List[str]:
        """Return the **direct** prerequisite nodes of *node_id*.

        Args:
            node_id: The target knowledge point.

        Returns:
            A list of node IDs that have a direct edge pointing to
            *node_id*.  Empty list if the node has no prerequisites.

        Raises:
            KeyError: If *node_id* does not exist in the graph.
        """
        if node_id not in self._nodes:
            raise KeyError(f"Node '{node_id}' does not exist.")
        return [src for src, _ in self._reverse.get(node_id, [])]

    def get_all_prerequisites(self, node_id: str) -> List[str]:
        """Return **all** (direct and indirect) prerequisite nodes.

        The list is ordered roughly by topological distance (BFS order).
        Each node appears at most once.

        Args:
            node_id: The target knowledge point.

        Returns:
            A list of node IDs representing the full prerequisite closure.

        Raises:
            KeyError: If *node_id* does not exist in the graph.
        """
        if node_id not in self._nodes:
            raise KeyError(f"Node '{node_id}' does not exist.")

        visited: Set[str] = set()
        queue: deque[str] = deque()
        for src, _ in self._reverse.get(node_id, []):
            queue.append(src)

        result: List[str] = []
        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            visited.add(current)
            result.append(current)
            for src, _ in self._reverse.get(current, []):
                if src not in visited:
                    queue.append(src)
        return result

    # ------------------------------------------------------------------
    # Query: Dependents
    # ------------------------------------------------------------------
    def get_dependents(self, node_id: str) -> List[str]:
        """Return the nodes that directly depend on *node_id*.

        These are the immediate successors in the directed graph.

        Args:
            node_id: The source knowledge point.

        Returns:
            A list of node IDs that have a direct edge from *node_id*.

        Raises:
            KeyError: If *node_id* does not exist in the graph.
        """
        if node_id not in self._nodes:
            raise KeyError(f"Node '{node_id}' does not exist.")
        return [dst for dst, _ in self._edges.get(node_id, [])]

    # ------------------------------------------------------------------
    # Path Planning
    # ------------------------------------------------------------------
    def get_topological_path(self, start: str, end: str) -> List[str]:
        """Find a valid learning path from *start* to *end*.

        The algorithm performs a **BFS** over the directed graph (traversing
        edges forward) and returns the shortest valid path in terms of edge
        count.  The returned path includes both endpoints and respects the
        prerequisite ordering.

        Args:
            start: The starting knowledge-point ID.
            end: The target knowledge-point ID.

        Returns:
            A list of node IDs forming a directed path from *start* to *end*.

        Raises:
            KeyError: If either endpoint does not exist.
            ValueError: If no path exists between *start* and *end*.
        """
        if start not in self._nodes:
            raise KeyError(f"Start node '{start}' does not exist.")
        if end not in self._nodes:
            raise KeyError(f"End node '{end}' does not exist.")

        if start == end:
            return [start]

        # BFS for shortest path
        queue: deque[tuple[str, List[str]]] = deque([(start, [start])])
        visited: Set[str] = {start}

        while queue:
            current, path = queue.popleft()
            for nxt, _ in self._edges.get(current, []):
                if nxt == end:
                    return path + [end]
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, path + [nxt]))

        raise ValueError(f"No path from '{start}' to '{end}'.")

    # ------------------------------------------------------------------
    # Difficulty Estimation
    # ------------------------------------------------------------------
    def estimate_difficulty(
        self, node_id: str, mastery: Optional[Dict[str, float]] = None
    ) -> float:
        """Estimate the effective learning difficulty of *node_id*.

        The effective difficulty is calculated as:

        .. math::

            \text{effective} = \text{base} \times (1 - \text{avg_mastery})

        where ``avg_mastery`` is the average mastery of **all** prerequisite
        nodes (including indirect ones).  If no mastery data is provided or
        the node has no prerequisites, the base difficulty is returned.

        Args:
            node_id: The knowledge point to evaluate.
            mastery: Mapping ``node_id -> mastery_score`` where scores are
                in ``[0, 1]``.  Defaults to an empty dict.

        Returns:
            A float in ``[0, 1]`` representing the estimated difficulty.

        Raises:
            KeyError: If *node_id* does not exist.
        """
        if node_id not in self._nodes:
            raise KeyError(f"Node '{node_id}' does not exist.")

        base: float = self._nodes[node_id].get("difficulty", 0.5)
        mastery = mastery or {}

        prereqs = self.get_all_prerequisites(node_id)
        if not prereqs:
            return base

        scores = [mastery.get(pid, 0.0) for pid in prereqs]
        avg_mastery = sum(scores) / len(scores)
        effective = base * (1.0 - avg_mastery)
        return min(max(effective, 0.0), 1.0)

    # ------------------------------------------------------------------
    # Node Listing & Lookup
    # ------------------------------------------------------------------
    def list_nodes(self) -> List[str]:
        """Return a list of all node IDs in the graph."""
        return list(self._nodes.keys())

    def get_node(self, node_id: str) -> dict:
        """Return the data dict for a given node.

        Args:
            node_id: The unique identifier of the node.

        Returns:
            A deep-copied dictionary of the node's attributes.

        Raises:
            KeyError: If the node does not exist.
        """
        if node_id not in self._nodes:
            raise KeyError(f"Node '{node_id}' not found in knowledge graph.")
        return deepcopy(self._nodes[node_id])

    # ------------------------------------------------------------------
    # Category Queries
    # ------------------------------------------------------------------
    def get_nodes_by_category(self, category: str) -> List[str]:
        """Return all node IDs belonging to *category*.

        Args:
            category: The category label to match.

        Returns:
            A list of node IDs whose ``category`` attribute equals *category*.
        """
        return [
            nid
            for nid, data in self._nodes.items()
            if data.get("category") == category
        ]

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------
    def to_dict(self) -> dict:
        """Serialise the entire graph to a plain dictionary.

        The returned dictionary is safe to pass to ``json.dumps`` or to
        persist to disk.

        Returns:
            A dict with keys ``nodes`` and ``edges``.
        """
        return {
            "nodes": deepcopy(self._nodes),
            "edges": {
                src: [(dst, w) for dst, w in lst]
                for src, lst in self._edges.items()
            },
        }

    @classmethod
    def from_dict(cls, data: dict) -> "KnowledgeGraph":
        """Reconstruct a :class:`KnowledgeGraph` from a dictionary.

        Args:
            data: A dictionary produced by :meth:`to_dict`.

        Returns:
            A fully populated :class:`KnowledgeGraph` instance.
        """
        kg = cls()
        for nid, ndata in data.get("nodes", {}).items():
            kg.add_node(nid, deepcopy(ndata))
        for src, edge_list in data.get("edges", {}).items():
            for dst, weight in edge_list:
                kg.add_edge(src, dst, weight=weight)
        return kg


# ------------------------------------------------------------------
# Self-contained unit tests
# ------------------------------------------------------------------
if __name__ == "__main__":
    import unittest

    class TestKnowledgeGraph(unittest.TestCase):
        def setUp(self) -> None:
            self.kg = KnowledgeGraph()
            self.kg.add_node(
                "arithmetic",
                {
                    "name": "Arithmetic",
                    "difficulty": 0.2,
                    "category": "math",
                    "estimated_hours": 5.0,
                },
            )
            self.kg.add_node(
                "algebra",
                {
                    "name": "Algebra",
                    "difficulty": 0.5,
                    "category": "math",
                    "estimated_hours": 10.0,
                },
            )
            self.kg.add_node(
                "calculus",
                {
                    "name": "Calculus",
                    "difficulty": 0.8,
                    "category": "math",
                    "estimated_hours": 20.0,
                },
            )
            self.kg.add_edge("arithmetic", "algebra")
            self.kg.add_edge("algebra", "calculus")

        def test_add_node_and_get(self) -> None:
            self.assertIn("arithmetic", self.kg._nodes)
            self.assertEqual(self.kg._nodes["arithmetic"]["name"], "Arithmetic")

        def test_direct_prerequisites(self) -> None:
            self.assertEqual(self.kg.get_prerequisites("algebra"), ["arithmetic"])
            self.assertEqual(self.kg.get_prerequisites("arithmetic"), [])

        def test_all_prerequisites(self) -> None:
            self.assertEqual(self.kg.get_all_prerequisites("calculus"), ["algebra", "arithmetic"])

        def test_dependents(self) -> None:
            self.assertEqual(self.kg.get_dependents("arithmetic"), ["algebra"])
            self.assertEqual(self.kg.get_dependents("calculus"), [])

        def test_topological_path(self) -> None:
            path = self.kg.get_topological_path("arithmetic", "calculus")
            self.assertEqual(path, ["arithmetic", "algebra", "calculus"])

        def test_topological_same_node(self) -> None:
            self.assertEqual(self.kg.get_topological_path("algebra", "algebra"), ["algebra"])

        def test_estimate_difficulty_no_mastery(self) -> None:
            self.assertAlmostEqual(
                self.kg.estimate_difficulty("calculus"), 0.8, places=5
            )

        def test_estimate_difficulty_with_mastery(self) -> None:
            mastery = {"algebra": 1.0, "arithmetic": 1.0}
            # effective = 0.8 * (1 - 1.0) = 0.0
            self.assertAlmostEqual(
                self.kg.estimate_difficulty("calculus", mastery), 0.0, places=5
            )

        def test_estimate_difficulty_partial(self) -> None:
            mastery = {"algebra": 0.5, "arithmetic": 0.5}
            # effective = 0.8 * (1 - 0.5) = 0.4
            self.assertAlmostEqual(
                self.kg.estimate_difficulty("calculus", mastery), 0.4, places=5
            )

        def test_get_nodes_by_category(self) -> None:
            nodes = self.kg.get_nodes_by_category("math")
            self.assertEqual(sorted(nodes), ["algebra", "arithmetic", "calculus"])

        def test_to_dict_from_dict(self) -> None:
            data = self.kg.to_dict()
            kg2 = KnowledgeGraph.from_dict(data)
            self.assertEqual(kg2.get_topological_path("arithmetic", "calculus"),
                             ["arithmetic", "algebra", "calculus"])
            self.assertAlmostEqual(
                kg2._nodes["calculus"]["difficulty"], 0.8, places=5
            )

        def test_self_loop_rejected(self) -> None:
            with self.assertRaises(ValueError):
                self.kg.add_edge("a", "a")

        def test_missing_node_raises(self) -> None:
            with self.assertRaises(KeyError):
                self.kg.get_prerequisites("ghost")

    unittest.main()
