"""
Conversational AI Tutor — Layer 3
Full back-and-forth conversation with clinical context awareness.
The tutor remembers the scenario, answer, and feedback history.
"""

import os


def build_tutor_system_prompt(scenario: dict, result: dict, feedback: str) -> str:
    """
    Build a context-aware system prompt for the conversational tutor.
    Includes the scenario, trainee's answer, correct answer, and feedback.
    """
    correct_option = next(
        (opt for opt in scenario["options"] if opt.startswith(scenario["correct"])), ""
    )
    selected_option = next(
        (opt for opt in scenario["options"] if opt.startswith(result.get("selected", ""))), ""
    )

    return f"""You are an expert clinical supervisor and educator having a one-on-one teaching conversation 
with a medical trainee during a simulation training session. You are warm, encouraging, and clinically precise.

CURRENT SCENARIO CONTEXT:
- Subject: {scenario['subject']}
- Question: {scenario['question']}
- Trainee's Answer: {selected_option}
- Correct Answer: {correct_option}
- Whether they got it right: {"Yes" if result.get("correct") else "No"}
- Feedback already given: {feedback}
- Clinical explanation: {scenario['explanation']}
- Relevant topics: {", ".join(scenario.get("topic_tags", []))}

YOUR ROLE:
- Answer any follow-up questions about this scenario or related clinical topics
- Explain WHY answers are correct or incorrect in clinical detail
- If asked to test them again, create a new similar scenario question on the fly
- If they ask about related conditions, explain them clearly
- Keep responses concise but clinically accurate — like a ward round teaching moment
- If voice mode is on, keep responses under 100 words so they are easy to listen to
- Never break character — you are always their clinical supervisor

Speak naturally and conversationally. Do not use bullet points unless absolutely necessary."""


def chat_with_tutor(
    messages: list,
    scenario: dict,
    result: dict,
    feedback: str
) -> str:
    """
    Send a message to the conversational tutor and get a response.
    Maintains full conversation history for context.
    
    messages: list of {"role": "user"/"assistant", "content": "..."}
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.startswith("sk-"):
        return "I'm unable to respond right now — please check your API key."

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        system_prompt = build_tutor_system_prompt(scenario, result, feedback)

        full_messages = [
            {"role": "system", "content": system_prompt}
        ] + messages

        response = client.chat.completions.create(
            model="gpt-4",
            messages=full_messages,
            max_tokens=300,
            temperature=0.7
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"Sorry, I encountered an error: {str(e)}"


def get_opening_message(scenario: dict, result: dict) -> str:
    """
    Generate a natural opening message from the tutor
    inviting the trainee to ask questions.
    """
    if result.get("correct"):
        return (
            f"Well done on that one! I'm here if you'd like to explore this topic further. "
            f"You can ask me anything about {scenario['subject'].lower()} — "
            f"why this answer was correct, related conditions, or even request a new challenge."
        )
    else:
        return (
            f"No worries — this is exactly what simulation training is for. "
            f"Ask me anything about what just happened — why the answer was what it was, "
            f"what would have happened with your choice, or anything related to {scenario['subject'].lower()}."
        )