"""Resource Agent — generates adaptive learning questions and materials."""
from adaptive_learning.core.agent_base import BaseAgent
from adaptive_learning.core.state_manager import StateManager
from adaptive_learning.utils.templates import (
    render_template,
    QUESTION_TEMPLATES,
    EXPLANATION_TEMPLATES,
    HINT_TEMPLATES,
    generate_id,
    difficulty_to_level,
    timestamp_now,
)
import random


class ResourceAgent(BaseAgent):
    """Generates adaptive questions, explanations and hints."""

    name = "resource"

    def __init__(self, state_manager: StateManager):
        super().__init__(state_manager)

    def run(self, context: dict) -> dict:
        profile = context.get("profile", self.observe("profile") or {})
        target_topic = context.get("target_topic", self.observe("current_topic") or "")
        difficulty_level = context.get("difficulty_level", 0.5)

        if not target_topic:
            return {"questions": [], "explanations": "", "hints": []}

        questions = self._generate_questions(target_topic, difficulty_level, profile)
        explanation = self._generate_explanation(target_topic, difficulty_level)
        hints = self._generate_hints(target_topic, difficulty_level)

        result = {
            "questions": questions,
            "explanations": {target_topic: explanation},
            "hints": {target_topic: hints},
        }
        self.state_manager.set_state("current_content", result, agent=self.name)
        return result

    def _generate_questions(self, topic: str, difficulty: float, profile: dict) -> list[dict]:
        level = difficulty_to_level(difficulty)
        templates = QUESTION_TEMPLATES.get(topic, QUESTION_TEMPLATES.get("generic", []))
        if not templates:
            templates = QUESTION_TEMPLATES.get("generic", [])

        # Filter by difficulty level if available
        level_templates = [t for t in templates if t.get("level") == level]
        if not level_templates:
            level_templates = templates

        selected = random.sample(level_templates, min(1, len(level_templates)))
        questions = []
        for tmpl in selected:
            q = self._render_question(tmpl, topic, difficulty)
            questions.append(q)
        return questions

    def _render_question(self, tmpl: dict, topic: str, difficulty: float) -> dict:
        params = {
            "topic": topic,
            "difficulty": difficulty,
            "id": generate_id("q"),
        }
        content = render_template(tmpl.get("content", ""), params)
        answer = render_template(str(tmpl.get("answer", "")), params)

        question = {
            "id": params["id"],
            "type": tmpl.get("type", "choice"),
            "topic": topic,
            "difficulty": difficulty,
            "content": content,
            "options": tmpl.get("options", []),
            "answer": answer,
            "hints": tmpl.get("hints", []),
            "explanation": tmpl.get("explanation", ""),
            "adaptive_params": {
                "time_estimate": int(120 + difficulty * 300),
                "prerequisite_check": True,
            },
        }
        return question

    def _generate_explanation(self, topic: str, difficulty: float) -> str:
        templates = EXPLANATION_TEMPLATES.get(topic, EXPLANATION_TEMPLATES.get("generic", []))
        if templates:
            tmpl = random.choice(templates)
            return render_template(tmpl, {"topic": topic, "difficulty": difficulty})
        return f"Explanation for {topic} at difficulty {difficulty}."

    def _generate_hints(self, topic: str, difficulty: float) -> list[str]:
        templates = HINT_TEMPLATES.get(topic, HINT_TEMPLATES.get("generic", []))
        if templates:
            return [render_template(t, {"topic": topic}) for t in templates]
        return [f"Hint: Review the fundamentals of {topic}."]
