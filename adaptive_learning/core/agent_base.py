"""
Agent Base Module

Defines the foundational abstractions for all agents in the multi-agent
collaborative teaching system.

* :class:`Message` — lightweight immutable message structure for inter-agent
  communication.
* :class:`BaseAgent` — abstract base class enforcing the ``run``, ``observe``,
  and ``communicate`` contract.

Usage::

    class MyAgent(BaseAgent):
        name = "my_agent"

        def run(self, context: dict) -> dict:
            return {"result": "ok"}

    sm = StateManager()
    agent = MyAgent(sm)
    agent.communicate("other_agent", {"text": "hello"})
"""

from __future__ import annotations

import sys
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

# Make package importable when running this file directly
if __name__ == "__main__":
    _pkg_root = Path(__file__).resolve().parents[2]
    if str(_pkg_root) not in sys.path:
        sys.path.insert(0, str(_pkg_root))

from adaptive_learning.core.state_manager import StateManager


# ------------------------------------------------------------------
# Message
# ------------------------------------------------------------------
@dataclass(frozen=True)
class Message:
    """Immutable message exchanged between agents via the state manager.

    Attributes:
        sender: Identifier of the sending agent.
        receiver: Identifier of the target agent.
        content: Arbitrary serialisable payload.
        timestamp: Unix timestamp (float) when the message was created.
    """
    sender: str
    receiver: str
    content: dict
    timestamp: float

    def __repr__(self) -> str:
        return (
            f"Message(sender={self.sender!r}, receiver={self.receiver!r}, "
            f"content={self.content!r}, timestamp={self.timestamp:.3f})"
        )


# ------------------------------------------------------------------
# BaseAgent
# ------------------------------------------------------------------
class BaseAgent(ABC):
    """Abstract base class for all teaching-system agents.

    Every concrete agent must provide a class-level ``name`` attribute and
    implement :meth:`run`.  The base class provides utilities to observe
    global state and communicate asynchronously with peers.

    Attributes:
        name (str): Class-level identifier for the agent type.
        state_manager (StateManager): Shared state manager instance.
    """

    name: str = ""

    def __init__(self, state_manager: StateManager) -> None:
        """Initialise the agent with a shared :class:`StateManager`.

        Args:
            state_manager: The global state manager used for state storage
                and inter-agent messaging.

        Raises:
            ValueError: If the concrete subclass does not define ``name``.
        """
        if not self.name:
            raise ValueError(
                f"{self.__class__.__name__} must define a non-empty 'name' attribute."
            )
        self.state_manager: StateManager = state_manager

    # ------------------------------------------------------------------
    # Abstract interface
    # ------------------------------------------------------------------
    @abstractmethod
    def run(self, context: dict) -> dict:
        """Execute the agent's core logic.

        This method is the only *required* extension point for subclasses.
        It receives a context dictionary populated by the orchestrator and
        must return a result dictionary.  The orchestrator is responsible for
        persisting any outputs into the state manager.

        Args:
            context: A dictionary containing all inputs required by the agent.
                Typical keys include ``profile``, ``knowledge_graph``,
                ``current_topic``, etc.

        Returns:
            A dictionary of outputs.  The exact schema is agent-specific.
        """
        ...

    # ------------------------------------------------------------------
    # Observation
    # ------------------------------------------------------------------
    def observe(self, state_key: str) -> Any:
        """Read the current value of a global state key.

        This is a convenience wrapper around
        ``state_manager.get_state(state_key)``.

        Args:
            state_key: The key to look up in the global state store.

        Returns:
            The current value, or ``None`` if the key is absent.
        """
        return self.state_manager.get_state(state_key)

    # ------------------------------------------------------------------
    # Communication
    # ------------------------------------------------------------------
    def communicate(self, target: str, message: dict) -> None:
        """Send an asynchronous message to another agent.

        The message is enqueued in the shared ``messages`` queue (stored in
        the state manager under key ``"messages"``).  The recipient can later
        call :meth:`get_messages` to retrieve messages addressed to it.

        Args:
            target: The ``name`` of the destination agent.
            message: A serialisable dictionary representing the payload.
        """
        msg = Message(
            sender=self.name,
            receiver=target,
            content=message,
            timestamp=time.time(),
        )
        queue: List[Message] = self.state_manager.get_state("messages") or []
        queue.append(msg)
        self.state_manager.set_state("messages", queue, agent=self.name)

    def get_messages(self) -> List[Message]:
        """Retrieve all messages addressed to this agent.

        The returned list is ordered from oldest to newest.  The underlying
        queue is **not** modified; callers must explicitly clear or filter
        messages if desired.

        Returns:
            A list of :class:`Message` instances where ``receiver`` equals
            this agent's ``name``.
        """
        queue: Optional[List[Message]] = self.state_manager.get_state("messages")
        if queue is None:
            return []
        return [msg for msg in queue if msg.receiver == self.name]


# ------------------------------------------------------------------
# Self-contained unit tests
# ------------------------------------------------------------------
if __name__ == "__main__":
    import unittest

    class ConcreteAgent(BaseAgent):
        """Minimal concrete agent for testing."""

        name = "test_agent"

        def run(self, context: dict) -> dict:
            return {"echo": context}

    class TestBaseAgent(unittest.TestCase):
        def setUp(self) -> None:
            self.sm = StateManager()
            self.agent = ConcreteAgent(self.sm)

        def test_name_validation(self) -> None:
            class BadAgent(BaseAgent):
                name = ""

                def run(self, context: dict) -> dict:
                    return {}

            with self.assertRaises(ValueError):
                BadAgent(self.sm)

        def test_run_returns_dict(self) -> None:
            result = self.agent.run({"x": 1})
            self.assertIsInstance(result, dict)
            self.assertEqual(result["echo"], {"x": 1})

        def test_observe(self) -> None:
            self.sm.set_state("key", 42, agent="orchestrator")
            self.assertEqual(self.agent.observe("key"), 42)
            self.assertIsNone(self.agent.observe("missing"))

        def test_communicate_and_get_messages(self) -> None:
            class PeerA(BaseAgent):
                name = "peer_a"

                def run(self, context: dict) -> dict:
                    return {}

            class PeerB(BaseAgent):
                name = "peer_b"

                def run(self, context: dict) -> dict:
                    return {}

            a = PeerA(self.sm)
            b = PeerB(self.sm)

            a.communicate("peer_b", {"text": "hello from a"})
            b.communicate("peer_a", {"text": "hi from b"})

            msgs_for_a = a.get_messages()
            self.assertEqual(len(msgs_for_a), 1)
            self.assertEqual(msgs_for_a[0].sender, "peer_b")
            self.assertEqual(msgs_for_a[0].content, {"text": "hi from b"})

            msgs_for_b = b.get_messages()
            self.assertEqual(len(msgs_for_b), 1)
            self.assertEqual(msgs_for_b[0].sender, "peer_a")
            self.assertEqual(msgs_for_b[0].content, {"text": "hello from a"})

        def test_communicate_timestamp(self) -> None:
            before = time.time()
            self.agent.communicate("peer", {"data": 1})
            after = time.time()
            msgs = [
                m
                for m in (self.sm.get_state("messages") or [])
                if m.sender == "test_agent"
            ]
            self.assertEqual(len(msgs), 1)
            self.assertTrue(before <= msgs[0].timestamp <= after)

    unittest.main()
