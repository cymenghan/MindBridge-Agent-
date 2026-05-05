"""Learning workflow orchestrator — manages agent execution and state transitions."""
from typing import Iterator
from adaptive_learning.core.state_manager import StateManager
from adaptive_learning.core.knowledge_graph import KnowledgeGraph
from adaptive_learning.agents.profile_agent import ProfileAgent
from adaptive_learning.agents.pathway_agent import PathwayAgent
from adaptive_learning.agents.resource_agent import ResourceAgent
from adaptive_learning.agents.tutor_agent import TutorAgent
from adaptive_learning.utils.templates import timestamp_now, generate_id


class LearningWorkflow:
    """Orchestrates the full learning cycle across multiple agents."""

    def __init__(self, state_manager: StateManager, knowledge_graph: KnowledgeGraph):
        self.state_manager = state_manager
        self.knowledge_graph = knowledge_graph

        # Register all agents
        self.profile_agent = ProfileAgent(state_manager)
        self.pathway_agent = PathwayAgent(state_manager)
        self.resource_agent = ResourceAgent(state_manager)
        self.tutor_agent = TutorAgent(state_manager)

        # Store reference in state
        self.state_manager.set_state("knowledge_graph", knowledge_graph, agent="orchestrator")

        # Internal tracking
        self._student_input_buffer: dict = {}
        self._consecutive_failures: dict[str, int] = {}
        self._initialized = False

    def initialize_student(self, student_id: str, behavior_logs: list[dict], goal: str = "complete_all") -> dict:
        """Initialize student profile and learning path."""
        # Step 1: ProfileAgent → build profile
        profile_result = self.profile_agent.run({
            "student_id": student_id,
            "behavior_logs": behavior_logs,
            "update_mode": "init",
        })

        profile = profile_result.get("profile", {})

        # Step 2: PathwayAgent → generate initial path
        path_result = self.pathway_agent.run({
            "profile": profile,
            "knowledge_graph": self.knowledge_graph,
            "goal": goal,
            "action": "plan",
        })

        # Set initial topic
        learning_path = path_result.get("learning_path", {})
        path_list = learning_path.get("path", [])
        if path_list:
            first_topic = path_list[0]["node_id"]
            self.state_manager.set_state("current_topic", first_topic, agent="orchestrator")

        self._initialized = True
        self._consecutive_failures = {}
        return self.get_current_status()

    def run_learning_cycle(self, student_input: dict) -> dict:
        """Execute one complete learning cycle.

        Args:
            student_input: {
                "action": "answer" | "ask" | "skip",
                "answer": str (for action=answer),
                "question": str (for action=ask),
            }
        """
        if not self._initialized:
            raise RuntimeError("Student not initialized. Call initialize_student() first.")

        status = self.get_current_status()
        current_topic = status.get("current_topic", "")
        profile = status.get("profile", {})
        learning_path = status.get("learning_path", {})
        current_position = learning_path.get("current_position", 0)
        path = learning_path.get("path", [])

        # Ensure we have a current topic
        if not current_topic and path:
            current_topic = path[current_position]["node_id"]
            self.state_manager.set_state("current_topic", current_topic, agent="orchestrator")

        # Step 1: ResourceAgent generates content for current topic
        difficulty = 0.5
        if current_position < len(path):
            difficulty = path[current_position].get("difficulty", 0.5)
        elif current_topic:
            difficulty = self.knowledge_graph.estimate_difficulty(
                current_topic, profile.get("ability_vector", {})
            )

        resource_result = self.resource_agent.run({
            "profile": profile,
            "target_topic": current_topic,
            "difficulty_level": difficulty,
        })

        questions = resource_result.get("questions", [])
        current_question = questions[0] if questions else None
        if current_question:
            self.state_manager.set_state("current_question", current_question, agent="orchestrator")

        # Step 2: Handle student input
        action = student_input.get("action", "answer")
        result = {
            "cycle_timestamp": timestamp_now(),
            "current_topic": current_topic,
            "current_question": current_question,
            "evaluation": None,
            "milestone_reached": False,
            "review_triggered": False,
            "advanced": False,
        }

        if action == "answer" and current_question:
            student_answer = student_input.get("answer", "")
            # Step 3: TutorAgent evaluates answer
            eval_result = self.tutor_agent.run({
                "mode": "evaluate",
                "question": current_question,
                "student_answer": student_answer,
                "current_state": status,
                "history": self.state_manager.get_state("session_history") or [],
            })
            result["evaluation"] = eval_result
            is_correct = eval_result.get("is_correct", False)

            # Step 4: ProfileAgent updates behavior record
            new_log = {
                "topic": current_topic,
                "correct": is_correct,
                "time_spent": student_input.get("time_spent", 120),
                "repeated": False,
                "timestamp": timestamp_now(),
            }
            all_logs = self.state_manager.get_state("behavior_logs") or []
            all_logs.append(new_log)
            self.state_manager.set_state("behavior_logs", all_logs, agent="orchestrator")

            # Re-run profile agent with updated logs
            self.profile_agent.run({
                "student_id": profile.get("student_id", "unknown"),
                "behavior_logs": all_logs,
                "update_mode": "update",
            })

            # Step 5: Check consecutive failures for replanning
            if not is_correct:
                self._consecutive_failures[current_topic] = self._consecutive_failures.get(current_topic, 0) + 1
            else:
                self._consecutive_failures[current_topic] = 0

            # Check milestone: if correct and mastery sufficient → advance
            if is_correct:
                profile_data = self.state_manager.get_state("profile") or {}
                ability = profile_data.get("ability_vector", {})
                mastery = ability.get(current_topic, 0.0)
                # Estimate current mastery from recent performance
                recent_logs = [l for l in all_logs if l.get("topic") == current_topic][-5:]
                if recent_logs:
                    mastery = sum(1 for l in recent_logs if l.get("correct")) / len(recent_logs)

                if mastery >= 0.75:
                    # Milestone reached
                    result["milestone_reached"] = True
                    # Advance
                    path_result = self.pathway_agent.run({
                        "action": "advance",
                    })
                    result["advanced"] = True
                    learning_path = path_result.get("learning_path", {})
                    new_pos = learning_path.get("current_position", 0)
                    if new_pos < len(path):
                        new_topic = path[new_pos]["node_id"]
                        self.state_manager.set_state("current_topic", new_topic, agent="orchestrator")
                        result["current_topic"] = new_topic

            # Check replan condition: 3 consecutive failures
            if self._consecutive_failures.get(current_topic, 0) >= 3:
                result["review_triggered"] = True
                self.pathway_agent.run({
                    "action": "replan",
                    "insert_topic": current_topic,
                })
                self._consecutive_failures[current_topic] = 0

        elif action == "ask":
            # Student asked a question
            tutor_result = self.tutor_agent.run({
                "mode": "answer",
                "student_question": student_input.get("question", ""),
                "current_topic": current_topic,
            })
            result["evaluation"] = tutor_result

        elif action == "skip":
            result["evaluation"] = {"response": "Topic skipped.", "is_correct": None}
            # Advance anyway
            self.pathway_agent.run({"action": "advance"})

        # Update cycle history
        cycles = self.state_manager.get_state("learning_cycles") or []
        cycles.append(result)
        self.state_manager.set_state("learning_cycles", cycles, agent="orchestrator")

        return result

    def get_current_status(self) -> dict:
        """Return the complete current learning state."""
        profile = self.state_manager.get_state("profile") or {}
        return {
            "student_id": profile.get("student_id", ""),
            "profile": profile,
            "current_topic": self.state_manager.get_state("current_topic"),
            "current_question": self.state_manager.get_state("current_question"),
            "learning_path": self.state_manager.get_state("learning_path"),
            "session_history": self.state_manager.get_state("session_history") or [],
            "behavior_logs": self.state_manager.get_state("behavior_logs") or [],
            "learning_cycles": self.state_manager.get_state("learning_cycles") or [],
            "knowledge_graph_nodes": self.knowledge_graph.list_nodes(),
            "current_content": self.state_manager.get_state("current_content"),
            "last_evaluation": self.state_manager.get_state("last_evaluation"),
        }

    def should_continue(self) -> bool:
        """Determine if learning should continue."""
        learning_path = self.state_manager.get_state("learning_path") or {}
        path = learning_path.get("path", [])
        current_pos = learning_path.get("current_position", 0)

        # Check if there are remaining topics
        if current_pos < len(path) - 1:
            return True

        # Check if current mastery is below threshold
        profile = self.state_manager.get_state("profile") or {}
        ability = profile.get("ability_vector", {})
        if path and current_pos < len(path):
            current_topic = path[current_pos].get("node_id", "")
            mastery = ability.get(current_topic, 0.0)
            if mastery < 0.9:
                return True

        # Also check overall: any topic below 0.9?
        for topic, score in ability.items():
            if score < 0.9:
                return True

        return False

    def __iter__(self) -> Iterator[dict]:
        """Iterator interface: each iteration runs one learning cycle.

        Usage:
            for cycle_result in workflow:
                # process cycle
                if not workflow.should_continue():
                    break
        """
        return self

    def __next__(self) -> dict:
        if not self.should_continue():
            raise StopIteration

        # Use buffered student input; caller should set it before iteration
        student_input = self._student_input_buffer
        if not student_input:
            # Default: try to answer with empty (will generate question but mark wrong)
            student_input = {"action": "answer", "answer": ""}

        result = self.run_learning_cycle(student_input)
        self._student_input_buffer = {}  # Clear buffer
        return result

    def set_next_input(self, student_input: dict) -> None:
        """Set the student input for the next iteration."""
        self._student_input_buffer = student_input
