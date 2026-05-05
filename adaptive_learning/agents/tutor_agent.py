"""Tutor Agent — provides real-time tutoring, evaluation and feedback."""
from adaptive_learning.core.agent_base import BaseAgent
from adaptive_learning.core.state_manager import StateManager
from adaptive_learning.utils.templates import (
    render_template,
    FAQ_TEMPLATES,
    EXPLANATION_TEMPLATES,
    HINT_TEMPLATES,
    generate_id,
    timestamp_now,
)
import random


class TutorAgent(BaseAgent):
    """Evaluates answers, provides hints, and answers student questions."""

    name = "tutor"

    def __init__(self, state_manager: StateManager):
        super().__init__(state_manager)

    def run(self, context: dict) -> dict:
        mode = context.get("mode", "evaluate")  # "evaluate" | "answer"

        if mode == "evaluate":
            return self._evaluate_answer(context)
        else:
            return self._answer_question(context)

    def _evaluate_answer(self, context: dict) -> dict:
        question = context.get("question", {})
        student_answer = context.get("student_answer", "")
        current_state = context.get("current_state", {})
        history = context.get("history", [])

        correct_answer = str(question.get("answer", "")).strip().lower()
        given_answer = str(student_answer).strip().lower()

        # Check correctness (exact match or numeric tolerance)
        is_correct = self._check_correctness(correct_answer, given_answer, question.get("type", ""))

        # Build response
        topic = question.get("topic", "")
        explanation = question.get("explanation", "")
        hints = question.get("hints", [])

        if is_correct:
            response = "Correct! " + (explanation or f"Good job on {topic}!")
            confidence = 0.9
        else:
            response = f"Not quite. The correct answer is: {question.get('answer', '')}. "
            response += explanation or f"Review the concepts for {topic}."
            confidence = 0.3

        result = {
            "response": response,
            "is_correct": is_correct,
            "hints": hints,
            "related_topics": [topic] if topic else [],
            "confidence": confidence,
            "question_id": question.get("id", ""),
            "student_answer": student_answer,
            "correct_answer": question.get("answer", ""),
            "timestamp": timestamp_now(),
        }

        # Update session history
        session_history = current_state.get("session_history", [])
        session_history.append(result)
        self.state_manager.set_state("session_history", session_history, agent=self.name)
        self.state_manager.set_state("last_evaluation", result, agent=self.name)

        return result

    def _answer_question(self, context: dict) -> dict:
        student_question = context.get("student_question", "")
        current_topic = context.get("current_topic", "")

        # Simple keyword matching for FAQ
        best_match = None
        best_score = 0
        for faq in FAQ_TEMPLATES:
            score = sum(1 for kw in faq.get("keywords", []) if kw.lower() in student_question.lower())
            if score > best_score:
                best_score = score
                best_match = faq

        if best_match and best_score > 0:
            response = render_template(
                best_match.get("response", ""),
                {"topic": current_topic, "question": student_question},
            )
        else:
            response = f"That's a great question about {current_topic}. Let me think... The key is to break the problem into smaller steps and apply the relevant principles."

        result = {
            "response": response,
            "is_correct": None,  # Not an evaluation
            "hints": [],
            "related_topics": [current_topic] if current_topic else [],
            "confidence": 0.7,
            "timestamp": timestamp_now(),
        }
        self.state_manager.set_state("last_tutor_response", result, agent=self.name)
        return result

    def _check_correctness(self, correct: str, given: str, qtype: str) -> bool:
        if not correct or not given:
            return False
        if given == correct:
            return True
        # Numeric tolerance for math/physics
        try:
            c_val = float(correct)
            g_val = float(given)
            return abs(c_val - g_val) < 0.01 * max(abs(c_val), 1)
        except ValueError:
            pass
        # Choice question by letter
        if qtype == "choice":
            # Extract the letter from answer like "A) ..." or just "A"
            c_letter = correct[0].upper() if correct else ""
            g_letter = given[0].upper() if given else ""
            return c_letter == g_letter and c_letter in "ABCDEF"
        return False
