"""Sample data for demonstration: knowledge graph, behavior logs, and goals."""
from adaptive_learning.core.knowledge_graph import KnowledgeGraph


# ────────────────────────────────────────────────────────────────
# Knowledge Graph Definition (15+ nodes, Math + Physics)
# ────────────────────────────────────────────────────────────────

SAMPLE_KNOWLEDGE_GRAPH_NODES = {
    # Math nodes
    "arithmetic": {"name": "Arithmetic", "subject": "math", "base_difficulty": 0.1},
    "linear_equations": {"name": "Linear Equations", "subject": "math", "base_difficulty": 0.25},
    "quadratic_functions": {"name": "Quadratic Functions", "subject": "math", "base_difficulty": 0.4},
    "geometry_basics": {"name": "Geometry Basics", "subject": "math", "base_difficulty": 0.35},
    "trigonometry": {"name": "Trigonometry", "subject": "math", "base_difficulty": 0.5},
    "calculus_intro": {"name": "Introduction to Calculus", "subject": "math", "base_difficulty": 0.6},
    "derivatives": {"name": "Derivatives", "subject": "math", "base_difficulty": 0.7},
    "integrals": {"name": "Integrals", "subject": "math", "base_difficulty": 0.75},
    # Physics nodes
    "units": {"name": "SI Units & Measurement", "subject": "physics", "base_difficulty": 0.1},
    "kinematics": {"name": "Kinematics", "subject": "physics", "base_difficulty": 0.3},
    "newton_laws": {"name": "Newton's Laws", "subject": "physics", "base_difficulty": 0.35},
    "energy": {"name": "Energy", "subject": "physics", "base_difficulty": 0.4},
    "momentum": {"name": "Momentum", "subject": "physics", "base_difficulty": 0.45},
    "work_power": {"name": "Work and Power", "subject": "physics", "base_difficulty": 0.5},
    "electrostatics": {"name": "Electrostatics", "subject": "physics", "base_difficulty": 0.6},
    "electric_circuits": {"name": "Electric Circuits", "subject": "physics", "base_difficulty": 0.65},
    "magnetism": {"name": "Magnetism", "subject": "physics", "base_difficulty": 0.7},
}

SAMPLE_KNOWLEDGE_GRAPH_EDGES = [
    # Math dependencies
    ("arithmetic", "linear_equations", 1.0),
    ("linear_equations", "quadratic_functions", 1.0),
    ("linear_equations", "geometry_basics", 0.8),
    ("geometry_basics", "trigonometry", 1.0),
    ("linear_equations", "calculus_intro", 0.7),
    ("quadratic_functions", "calculus_intro", 0.7),
    ("calculus_intro", "derivatives", 1.0),
    ("derivatives", "integrals", 1.0),
    # Physics dependencies
    ("units", "kinematics", 1.0),
    ("kinematics", "newton_laws", 1.0),
    ("newton_laws", "energy", 0.9),
    ("newton_laws", "momentum", 0.9),
    ("kinematics", "work_power", 0.7),
    ("energy", "work_power", 1.0),
    ("newton_laws", "electrostatics", 0.5),
    ("electrostatics", "electric_circuits", 1.0),
    ("electric_circuits", "magnetism", 0.8),
]


def get_sample_graph() -> KnowledgeGraph:
    """Build and return the sample knowledge graph instance."""
    kg = KnowledgeGraph()
    for node_id, data in SAMPLE_KNOWLEDGE_GRAPH_NODES.items():
        kg.add_node(node_id, data)
    for from_id, to_id, weight in SAMPLE_KNOWLEDGE_GRAPH_EDGES:
        kg.add_edge(from_id, to_id, weight)
    return kg


# ────────────────────────────────────────────────────────────────
# Behavior Logs for 3 Sample Students
# ────────────────────────────────────────────────────────────────

SAMPLE_BEHAVIOR_LOGS = {
    "A": [  # Student A: Balanced, 0.7-0.8 accuracy
        {"topic": "linear_equations", "correct": True, "time_spent": 180, "repeated": False, "timestamp": "10:00"},
        {"topic": "linear_equations", "correct": True, "time_spent": 150, "repeated": False, "timestamp": "10:05"},
        {"topic": "linear_equations", "correct": False, "time_spent": 200, "repeated": True, "timestamp": "10:12"},
        {"topic": "geometry_basics", "correct": True, "time_spent": 160, "repeated": False, "timestamp": "10:20"},
        {"topic": "geometry_basics", "correct": False, "time_spent": 220, "repeated": False, "timestamp": "10:28"},
        {"topic": "kinematics", "correct": True, "time_spent": 170, "repeated": False, "timestamp": "10:35"},
        {"topic": "kinematics", "correct": True, "time_spent": 140, "repeated": False, "timestamp": "10:42"},
        {"topic": "kinematics", "correct": False, "time_spent": 190, "repeated": True, "timestamp": "10:50"},
        {"topic": "newton_laws", "correct": True, "time_spent": 180, "repeated": False, "timestamp": "11:00"},
        {"topic": "newton_laws", "correct": False, "time_spent": 210, "repeated": False, "timestamp": "11:08"},
        {"topic": "quadratic_functions", "correct": True, "time_spent": 175, "repeated": False, "timestamp": "11:15"},
        {"topic": "energy", "correct": True, "time_spent": 155, "repeated": False, "timestamp": "11:22"},
    ],
    "B": [  # Student B: Math-strong (0.9), Physics-weak (0.5)
        {"topic": "linear_equations", "correct": True, "time_spent": 120, "repeated": False, "timestamp": "09:00"},
        {"topic": "linear_equations", "correct": True, "time_spent": 100, "repeated": False, "timestamp": "09:05"},
        {"topic": "linear_equations", "correct": True, "time_spent": 110, "repeated": False, "timestamp": "09:10"},
        {"topic": "quadratic_functions", "correct": True, "time_spent": 130, "repeated": False, "timestamp": "09:18"},
        {"topic": "quadratic_functions", "correct": True, "time_spent": 140, "repeated": False, "timestamp": "09:25"},
        {"topic": "geometry_basics", "correct": True, "time_spent": 125, "repeated": False, "timestamp": "09:32"},
        {"topic": "geometry_basics", "correct": False, "time_spent": 180, "repeated": True, "timestamp": "09:40"},
        {"topic": "calculus_intro", "correct": True, "time_spent": 150, "repeated": False, "timestamp": "09:50"},
        {"topic": "kinematics", "correct": False, "time_spent": 250, "repeated": True, "timestamp": "10:05"},
        {"topic": "kinematics", "correct": True, "time_spent": 200, "repeated": False, "timestamp": "10:15"},
        {"topic": "newton_laws", "correct": False, "time_spent": 260, "repeated": True, "timestamp": "10:25"},
        {"topic": "newton_laws", "correct": False, "time_spent": 230, "repeated": True, "timestamp": "10:35"},
        {"topic": "energy", "correct": True, "time_spent": 210, "repeated": False, "timestamp": "10:45"},
        {"topic": "momentum", "correct": False, "time_spent": 240, "repeated": True, "timestamp": "10:55"},
    ],
    "C": [  # Student C: Novice, mostly 0.3-0.5 accuracy
        {"topic": "arithmetic", "correct": True, "time_spent": 200, "repeated": False, "timestamp": "14:00"},
        {"topic": "arithmetic", "correct": False, "time_spent": 300, "repeated": True, "timestamp": "14:08"},
        {"topic": "linear_equations", "correct": False, "time_spent": 350, "repeated": True, "timestamp": "14:18"},
        {"topic": "linear_equations", "correct": True, "time_spent": 280, "repeated": True, "timestamp": "14:30"},
        {"topic": "linear_equations", "correct": False, "time_spent": 320, "repeated": True, "timestamp": "14:40"},
        {"topic": "geometry_basics", "correct": False, "time_spent": 340, "repeated": True, "timestamp": "14:50"},
        {"topic": "geometry_basics", "correct": True, "time_spent": 300, "repeated": True, "timestamp": "15:00"},
        {"topic": "units", "correct": True, "time_spent": 180, "repeated": False, "timestamp": "15:10"},
        {"topic": "kinematics", "correct": False, "time_spent": 400, "repeated": True, "timestamp": "15:22"},
        {"topic": "kinematics", "correct": False, "time_spent": 380, "repeated": True, "timestamp": "15:35"},
        {"topic": "newton_laws", "correct": False, "time_spent": 360, "repeated": True, "timestamp": "15:48"},
        {"topic": "newton_laws", "correct": True, "time_spent": 340, "repeated": True, "timestamp": "16:00"},
    ],
}


# ────────────────────────────────────────────────────────────────
# Sample Goals
# ────────────────────────────────────────────────────────────────

SAMPLE_GOALS = [
    "complete_all",
    "master_math",
    "master_physics",
    "prepare_exam",
    "remedial_learning",
]


def get_sample_behavior_logs(student_type: str) -> list[dict]:
    """Get behavior logs for a given student type (A, B, or C)."""
    return SAMPLE_BEHAVIOR_LOGS.get(student_type, [])
