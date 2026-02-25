"""
AI Feedback Generator
Uses GPT-4 to generate personalised clinical supervisor-style feedback.
"""

import os
from openai import OpenAI


def generate_feedback(
    question: str,
    selected_answer: str,
    correct_answer: str,
    explanation: str,
    is_correct: bool,
    skills_index: float,
    subject: str
) -> str:
    """
    Generate personalised AI feedback using GPT-4.
    Returns a clinical supervisor-style coaching response.
    """

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.startswith("sk-"):
        return _fallback_feedback(is_correct, explanation)

    try:
        client = OpenAI(api_key=api_key)

        performance_context = (
            "The trainee is performing well overall."
            if skills_index >= 65
            else "The trainee is currently finding some scenarios challenging."
        )

        outcome = "correctly answered" if is_correct else "incorrectly answered"

        prompt = f"""You are a senior clinical supervisor providing real-time feedback to a medical trainee 
during a simulation training session. Your tone is supportive, precise, and educational — like a 
consultant teaching a junior doctor on the ward.

The trainee has {outcome} the following question.

Subject Area: {subject}
Question: {question}
Trainee's Answer: {selected_answer}
Correct Answer: {correct_answer}
Clinical Explanation: {explanation}
Trainee's Current Skills Index: {skills_index}/100
{performance_context}

Please provide:
1. A brief acknowledgement of their answer (1-2 sentences)
2. The key clinical reasoning they should take away (2-3 sentences)
3. One practical tip they can apply in a real clinical setting (1-2 sentences)

Keep your response concise, warm, and clinically accurate. Do not use bullet points — write in natural paragraph form as a supervisor would speak."""

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are a senior clinical supervisor providing educational feedback during medical simulation training."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=300,
            temperature=0.7
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return _fallback_feedback(is_correct, explanation)


def _fallback_feedback(is_correct: bool, explanation: str) -> str:
    """Fallback feedback when API is unavailable."""
    if is_correct:
        return f"✅ Well done — that is correct. {explanation}"
    else:
        return f"Not quite right this time. {explanation} Review this concept and try a similar scenario to reinforce your understanding."


def generate_session_summary(
    skills_index: float,
    total_questions: int,
    correct_count: int,
    weak_topics: list,
    strong_topics: list
) -> str:
    """
    Generate an end-of-session summary using GPT-4.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.startswith("sk-"):
        return _fallback_summary(skills_index, total_questions, correct_count)

    try:
        client = OpenAI(api_key=api_key)

        weak_text = ", ".join([t["topic"] for t in weak_topics[:3]]) if weak_topics else "none identified"
        strong_text = ", ".join([t["topic"] for t in strong_topics[:3]]) if strong_topics else "none identified"

        prompt = f"""You are a clinical education supervisor writing an end-of-session performance summary for a medical trainee.

Session Data:
- Skills Index: {skills_index}/100
- Questions Answered: {total_questions}
- Correct Answers: {correct_count}
- Areas of Strength: {strong_text}
- Areas Needing Development: {weak_text}

Write a brief, encouraging, and constructive session summary in 3-4 sentences. 
Acknowledge their effort, highlight their strengths, identify key development areas, 
and recommend what to focus on next. Write as a supervisor would speak — warm, professional, and direct."""

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a clinical education supervisor."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.7
        )

        return response.choices[0].message.content.strip()

    except Exception:
        return _fallback_summary(skills_index, total_questions, correct_count)


def _fallback_summary(skills_index: float, total: int, correct: int) -> str:
    return (
        f"You completed {total} scenarios with {correct} correct answers, "
        f"achieving a Skills Index of {skills_index}/100. "
        "Review the areas marked for development and continue practising to build your clinical confidence."
    )