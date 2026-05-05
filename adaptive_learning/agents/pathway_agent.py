"""Pathway Agent — plans personalized learning paths."""
from adaptive_learning.core.agent_base import BaseAgent
from adaptive_learning.core.state_manager import StateManager
from adaptive_learning.utils.templates import generate_id, timestamp_now


class PathwayAgent(BaseAgent):
    """Generates and updates personalized learning paths."""

    name = "pathway"

    def __init__(self, state_manager: StateManager):
        super().__init__(state_manager)

    def run(self, context: dict) -> dict:
        profile = context.get("profile", self.observe("profile") or {})
        knowledge_graph = context.get("knowledge_graph")
        goal = context.get("goal", "complete_all")
        action = context.get("action", "plan")  # "plan" | "advance" | "replan"

        if knowledge_graph is None:
            knowledge_graph = self.observe("knowledge_graph")

        if action == "plan" or not self.observe("learning_path"):
            learning_path = self._plan_path(profile, knowledge_graph, goal)
        elif action == "advance":
            learning_path = self._advance_path()
        elif action == "replan":
            insert_topic = context.get("insert_topic", "review")
            learning_path = self._replan_with_review(insert_topic)
        else:
            learning_path = self.observe("learning_path") or {}

        self.state_manager.set_state("learning_path", learning_path, agent=self.name)
        return {"learning_path": learning_path}

    def _plan_path(self, profile: dict, knowledge_graph, goal: str) -> dict:
        ability_vector = profile.get("ability_vector", {})
        nodes = knowledge_graph.list_nodes()

        # Filter out already mastered nodes
        weak = profile.get("weak_points", [])
        strengths = profile.get("strengths", [])

        # Build path: prerequisites first, then by difficulty
        path_nodes = []
        visited = set()

        # Start with weak points and their prerequisites
        for node in weak:
            if node not in visited:
                prereqs = knowledge_graph.get_all_prerequisites(node)
                for p in sorted(prereqs):
                    if p not in visited:
                        path_nodes.append(p)
                        visited.add(p)
                if node not in visited:
                    path_nodes.append(node)
                    visited.add(node)

        # Then remaining unvisited nodes sorted by difficulty
        remaining = [n for n in nodes if n not in visited]
        # Sort by base difficulty
        remaining.sort(key=lambda n: knowledge_graph.get_node(n).get("base_difficulty", 0.5))
        for node in remaining:
            prereqs = knowledge_graph.get_all_prerequisites(node)
            for p in sorted(prereqs):
                if p not in visited:
                    path_nodes.append(p)
                    visited.add(p)
            if node not in visited:
                path_nodes.append(node)
                visited.add(node)

        # Build path entries with metadata
        path = []
        milestones = []
        for idx, node_id in enumerate(path_nodes):
            diff = knowledge_graph.estimate_difficulty(node_id, ability_vector)
            path.append({
                "node_id": node_id,
                "estimated_time": int(180 + diff * 300),
                "difficulty": round(diff, 3),
            })
            if idx % 3 == 2:  # Milestone every 3 nodes
                milestones.append({
                    "node_id": node_id,
                    "mastery_threshold": 0.75,
                    "check_type": "quiz_pass",
                })

        return {
            "student_id": profile.get("student_id", generate_id("student")),
            "goal": goal,
            "path": path,
            "milestones": milestones,
            "current_position": 0,
            "adaptive_flags": {
                "skip_allowed": False,
                "review_triggered": False,
            },
            "update_timestamp": timestamp_now(),
        }

    def _advance_path(self) -> dict:
        learning_path = self.observe("learning_path") or {}
        current = learning_path.get("current_position", 0)
        path_len = len(learning_path.get("path", []))
        if current < path_len - 1:
            learning_path["current_position"] = current + 1
        learning_path["update_timestamp"] = timestamp_now()
        return learning_path

    def _replan_with_review(self, review_topic: str) -> dict:
        learning_path = self.observe("learning_path") or {}
        path = learning_path.get("path", [])
        current = learning_path.get("current_position", 0)

        # Insert review node before current position
        review_entry = {
            "node_id": f"review_{review_topic}",
            "estimated_time": 120,
            "difficulty": 0.3,
        }
        path.insert(current, review_entry)
        learning_path["path"] = path
        learning_path["adaptive_flags"]["review_triggered"] = True
        learning_path["update_timestamp"] = timestamp_now()
        return learning_path
