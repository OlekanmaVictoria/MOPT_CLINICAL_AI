"""
Scoring & Adaptive Difficulty Engine
Calculates Skills Index and determines next scenario difficulty.
"""

from datetime import datetime


def calculate_skills_index(session_results: list) -> float:
    """
    Calculate Skills Index (0-100) from session results.
    Applies recency weighting — recent answers matter more.
    """
    if not session_results:
        return 0.0

    total_weight = 0
    weighted_score = 0

    for i, result in enumerate(session_results):
        weight = i + 1  # More recent = higher weight
        score = 100 if result["correct"] else 0
        weighted_score += score * weight
        total_weight += weight

    return round(weighted_score / total_weight, 1)


def get_performance_band(skills_index: float) -> dict:
    """Return performance band label and colour based on Skills Index."""
    if skills_index >= 80:
        return {"label": "Excellent", "color": "#00C851", "emoji": "🏆"}
    elif skills_index >= 65:
        return {"label": "Proficient", "color": "#33b5e5", "emoji": "✅"}
    elif skills_index >= 50:
        return {"label": "Developing", "color": "#ffbb33", "emoji": "📈"}
    else:
        return {"label": "Needs Practice", "color": "#ff4444", "emoji": "📚"}


def determine_next_difficulty(session_results: list, current_difficulty: int) -> int:
    """
    Adaptive engine — determines next scenario difficulty.
    Logic:
    - Last 3 correct → increase difficulty
    - Last 2 wrong → decrease difficulty
    - Otherwise → maintain current difficulty
    """
    if len(session_results) < 2:
        return current_difficulty

    recent = session_results[-3:]
    recent_correct = sum(1 for r in recent if r["correct"])
    recent_wrong = len(recent) - recent_correct

    if len(recent) >= 3 and recent_correct == 3:
        # Performing very well — increase difficulty
        return min(current_difficulty + 1, 3)
    elif recent_wrong >= 2:
        # Struggling — decrease difficulty
        return max(current_difficulty - 1, 1)
    else:
        return current_difficulty


def get_hint(scenario: dict) -> str:
    """Generate a hint for the trainee based on topic tags."""
    tags = scenario.get("topic_tags", [])
    tag_text = ", ".join(tags[:2]) if tags else "clinical reasoning"
    return f"💡 Hint: Think about {tag_text}. Focus on the most urgent clinical priority."


def evaluate_answer(scenario: dict, selected_option: str) -> dict:
    """
    Evaluate trainee answer and return result dictionary.
    """
    selected_letter = selected_option.split(".")[0].strip() if selected_option else ""
    is_correct = selected_letter == scenario["correct"]

    return {
        "question_id": scenario["id"],
        "subject": scenario["subject"],
        "difficulty": scenario["difficulty"],
        "correct": is_correct,
        "selected": selected_letter,
        "correct_answer": scenario["correct"],
        "explanation": scenario["explanation"],
        "timestamp": datetime.now().isoformat(),
        "topic_tags": scenario.get("topic_tags", [])
    }


def get_weak_topics(session_results: list) -> list:
    """Identify topics where the trainee has struggled."""
    topic_performance = {}

    for result in session_results:
        for tag in result.get("topic_tags", []):
            if tag not in topic_performance:
                topic_performance[tag] = {"correct": 0, "total": 0}
            topic_performance[tag]["total"] += 1
            if result["correct"]:
                topic_performance[tag]["correct"] += 1

    weak = []
    for topic, perf in topic_performance.items():
        if perf["total"] > 0:
            accuracy = perf["correct"] / perf["total"]
            if accuracy < 0.6:
                weak.append({"topic": topic, "accuracy": round(accuracy * 100, 1)})

    return sorted(weak, key=lambda x: x["accuracy"])


def get_strong_topics(session_results: list) -> list:
    """Identify topics where the trainee has performed well."""
    topic_performance = {}

    for result in session_results:
        for tag in result.get("topic_tags", []):
            if tag not in topic_performance:
                topic_performance[tag] = {"correct": 0, "total": 0}
            topic_performance[tag]["total"] += 1
            if result["correct"]:
                topic_performance[tag]["correct"] += 1

    strong = []
    for topic, perf in topic_performance.items():
        if perf["total"] > 0:
            accuracy = perf["correct"] / perf["total"]
            if accuracy >= 0.8:
                strong.append({"topic": topic, "accuracy": round(accuracy * 100, 1)})

    return sorted(strong, key=lambda x: x["accuracy"], reverse=True)