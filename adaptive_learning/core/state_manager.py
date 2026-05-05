"""
State Manager Module

Provides the ``StateManager`` class which acts as the central state-sharing
mechanism for the multi-agent collaborative teaching system.  It supports
key-value storage, change history, snapshot/restore, and a pub/sub pattern
for cross-agent observation.

Usage::

    sm = StateManager()
    sm.set_state("student_id", "S001", agent="orchestrator")
    print(sm.get_state("student_id"))  # "S001"
    print(sm.get_history("student_id"))  # list of ChangeRecord
"""

from __future__ import annotations

import copy
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List


@dataclass
class ChangeRecord:
    """A single historical change entry for a state key.

    Attributes:
        key: The state key that was modified.
        value: The value after the change.
        agent: Identifier of the agent that performed the change.
        timestamp: Unix timestamp (float) when the change occurred.
    """
    key: str
    value: Any
    agent: str
    timestamp: float = field(default_factory=time.time)


class StateManager:
    """Centralised state manager for multi-agent collaborative workflows.

    ``StateManager`` maintains a global key-value store, records a full
    history of every change, supports snapshot/restore for rollback, and
    provides a lightweight publish/subscribe mechanism so that agents can
    react to state changes asynchronously.

    Attributes:
        _store (dict): The current mutable state mapping.
        _history (dict): Mapping ``key -> list[ChangeRecord]``.
        _subscribers (dict): Mapping ``key -> list[Callable]``.
    """

    def __init__(self) -> None:
        """Initialise an empty ``StateManager`` instance."""
        self._store: Dict[str, Any] = {}
        self._history: Dict[str, List[ChangeRecord]] = {}
        self._subscribers: Dict[str, List[Callable[[str, Any], None]]] = {}

    # ------------------------------------------------------------------
    # Core read / write
    # ------------------------------------------------------------------
    def get_state(self, key: str) -> Any:
        """Retrieve the current value associated with *key*.

        Args:
            key: The state key to look up.

        Returns:
            The stored value, or ``None`` if *key* does not exist.

        Raises:
            KeyError: If the key does not exist and strict mode were enabled
            (currently returns ``None`` for ergonomics).
        """
        return self._store.get(key)

    def set_state(self, key: str, value: Any, agent: str) -> None:
        """Assign *value* to *key* and persist the change in history.

        All callbacks registered via :meth:`subscribe` for *key* are
        invoked **after** the store is updated.

        Args:
            key: The state key to update or create.
            value: The new value (any type; deep-copied on snapshot).
            agent: Identifier of the agent performing the write.
        """
        self._store[key] = value
        record = ChangeRecord(key=key, value=value, agent=agent)
        self._history.setdefault(key, []).append(record)

        # Publish to subscribers
        for callback in self._subscribers.get(key, []):
            try:
                callback(key, value)
            except Exception:
                # Subscribers must not break the core flow.
                pass

    # ------------------------------------------------------------------
    # Snapshot / Restore
    # ------------------------------------------------------------------
    def snapshot(self) -> dict:
        """Return a deep-copy snapshot of the entire current state.

        The returned dictionary can be passed to :meth:`restore` to
        roll back to an earlier configuration.

        Returns:
            A ``dict`` mapping every key to its deep-copied value.
        """
        return copy.deepcopy(self._store)

    def restore(self, snapshot: dict) -> None:
        """Replace the current state with a previously captured snapshot.

        The internal history is **preserved** (restoration itself is not
        recorded); subscribers are **not** notified.

        Args:
            snapshot: A dict produced by a prior call to :meth:`snapshot`.
        """
        self._store = copy.deepcopy(snapshot)

    # ------------------------------------------------------------------
    # Pub / Sub
    # ------------------------------------------------------------------
    def subscribe(self, key: str, callback: Callable[[str, Any], None]) -> None:
        """Register *callback* to be called whenever *key* changes.

        The callback receives two positional arguments:
        ``(key: str, new_value: Any)``.

        Args:
            key: The state key to observe.
            callback: A callable ``(str, Any) -> None``.
        """
        self._subscribers.setdefault(key, []).append(callback)

    # ------------------------------------------------------------------
    # History introspection
    # ------------------------------------------------------------------
    def get_history(self, key: str) -> List[ChangeRecord]:
        """Return the full chronological history for *key*.

        Args:
            key: The state key whose history is requested.

        Returns:
            A list of :class:`ChangeRecord` ordered from oldest to newest.
            Returns an empty list if the key has never been written.
        """
        return list(self._history.get(key, []))

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def clear(self) -> None:
        """Reset the manager to a pristine empty state.

        All stored values, history, and subscriber registrations are
        removed.  Use with caution.
        """
        self._store.clear()
        self._history.clear()
        self._subscribers.clear()


# ------------------------------------------------------------------
# Self-contained unit tests
# ------------------------------------------------------------------
if __name__ == "__main__":
    import unittest

    class TestStateManager(unittest.TestCase):
        def setUp(self) -> None:
            self.sm = StateManager()

        def test_get_set_basic(self) -> None:
            self.assertIsNone(self.sm.get_state("foo"))
            self.sm.set_state("foo", 42, agent="test")
            self.assertEqual(self.sm.get_state("foo"), 42)

        def test_history(self) -> None:
            self.sm.set_state("x", 1, agent="a")
            self.sm.set_state("x", 2, agent="b")
            hist = self.sm.get_history("x")
            self.assertEqual(len(hist), 2)
            self.assertEqual(hist[0].value, 1)
            self.assertEqual(hist[0].agent, "a")
            self.assertEqual(hist[1].value, 2)
            self.assertEqual(hist[1].agent, "b")

        def test_snapshot_restore(self) -> None:
            self.sm.set_state("k1", "v1", agent="test")
            snap = self.sm.snapshot()
            self.sm.set_state("k1", "v2", agent="test")
            self.assertEqual(self.sm.get_state("k1"), "v2")
            self.sm.restore(snap)
            self.assertEqual(self.sm.get_state("k1"), "v1")

        def test_subscribe(self) -> None:
            calls = []

            def cb(k: str, v: Any) -> None:
                calls.append((k, v))

            self.sm.subscribe("s", cb)
            self.sm.set_state("s", 10, agent="test")
            self.sm.set_state("s", 20, agent="test")
            self.assertEqual(calls, [("s", 10), ("s", 20)])

        def test_deep_copy_snapshot(self) -> None:
            nested = {"a": [1, 2]}
            self.sm.set_state("nested", nested, agent="test")
            snap = self.sm.snapshot()
            snap["nested"]["a"].append(3)
            self.assertEqual(self.sm.get_state("nested"), {"a": [1, 2]})

        def test_clear(self) -> None:
            self.sm.set_state("k", "v", agent="test")
            self.sm.subscribe("k", lambda k, v: None)
            self.sm.clear()
            self.assertIsNone(self.sm.get_state("k"))
            self.assertEqual(self.sm.get_history("k"), [])

    unittest.main()
