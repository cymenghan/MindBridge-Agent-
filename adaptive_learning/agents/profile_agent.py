"""Profile Agent — builds student learning profile."""
from adaptive_learning.core.agent_base import BaseAgent
from adaptive_learning.core.state_manager import StateManager
from adaptive_learning.utils.templates import render_template, generate_id, timestamp_now


class ProfileAgent(BaseAgent):
    """Analyzes behavior logs to build student profile."""

    name = "profile"

    def __init__(self, state_manager: StateManager):
        super().__init__(state_manager)

    def run(self, context: dict) -> dict:
        student_id = context.get("student_id", generate_id("student"))
        behavior_logs = context.get("behavior_logs", [])
        update_mode = context.get("update_mode", "init")  # "init" or "update"

        if not behavior_logs:
            # Default profile for new students
            profile = self._build_default_profile(student_id)
        else:
            profile = self._analyze_logs(student_id, behavior_logs)

        self.state_manager.set_state("profile", profile, agent=self.name)
        return {"profile": profile}

    def _build_default_profile(self, student_id: str) -> dict:
        return {
            "student_id": student_id,
            "ability_vector": {},
            "learning_style": "mixed",
            "weak_points": [],
            "strengths": [],
            "engagement_pattern": {
                "avg_time": 0,
                "repetition_rate": 0.0,
                "peak_hours": [],
            },
            "update_timestamp": timestamp_now(),
        }

    def _analyze_logs(self, student_id: str, logs: list) -> dict:
        ability_vector: dict[str, float] = {}
        topic_correct = {}
        topic_total = {}
        total_time = 0
        repetition_count = 0
        peak_hours: dict[int, int] = {}

        for log in logs:
            topic = log.get("topic", "general")
            correct = log.get("correct", False)
            time_spent = log.get("time_spent", 0)
            repeated = log.get("repeated", False)
            hour = log.get("timestamp", "00:00").split(":")[0]
            try:
                h = int(hour)
                peak_hours[h] = peak_hours.get(h, 0) + 1
            except ValueError:
                pass

            topic_total[topic] = topic_total.get(topic, 0) + 1
            topic_correct[topic] = topic_correct.get(topic, 0) + (1 if correct else 0)
            total_time += time_spent
            if repeated:
                repetition_count += 1

        for topic, total in topic_total.items():
            ability_vector[topic] = round(topic_correct.get(topic, 0) / total, 3)

        # Classify weak/strength topics
        weak_points = [t for t, s in ability_vector.items() if s < 0.6]
        strengths = [t for t, s in ability_vector.items() if s > 0.8]

        # Determine learning style heuristically
        avg_time = total_time / len(logs) if logs else 0
        repetition_rate = repetition_count / len(logs) if logs else 0.0
        if avg_time > 300 and repetition_rate < 0.2:
            learning_style = "visual"
        elif repetition_rate > 0.4:
            learning_style = "kinesthetic"
        elif avg_time < 120:
            learning_style = "auditory"
        else:
            learning_style = "mixed"

        # Peak hours
        top_hours = sorted(peak_hours.items(), key=lambda x: x[1], reverse=True)[:3]

        return {
            "student_id": student_id,
            "ability_vector": ability_vector,
            "learning_style": learning_style,
            "weak_points": weak_points,
            "strengths": strengths,
            "engagement_pattern": {
                "avg_time": avg_time,
                "repetition_rate": repetition_rate,
                "peak_hours": [h[0] for h in top_hours],
            },
            "update_timestamp": timestamp_now(),
        }
