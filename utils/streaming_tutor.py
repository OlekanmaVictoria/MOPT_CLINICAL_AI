"""
Streaming Conversational Tutor — Layer 3
Real-time streaming responses with interrupt detection.
Simple enough to deploy on Streamlit Cloud.
"""

import os
import time


def stream_tutor_response(
    messages: list,
    scenario: dict,
    result: dict,
    feedback: str
):
    """
    Stream GPT-4 response word by word for real-time effect.
    Yields text chunks as they arrive.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.startswith("sk-"):
        yield "I'm unable to respond right now — please check your API key."
        return

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        correct_option = next(
            (opt for opt in scenario["options"] if opt.startswith(scenario["correct"])), ""
        )
        selected_option = next(
            (opt for opt in scenario["options"] if opt.startswith(result.get("selected", ""))), ""
        )

        system_prompt = f"""You are an expert clinical supervisor having a real-time teaching 
conversation with a medical trainee. Be concise, warm, and clinically precise.

SCENARIO CONTEXT:
- Subject: {scenario['subject']}
- Question: {scenario['question']}
- Trainee's Answer: {selected_option}
- Correct Answer: {correct_option}
- Got it right: {"Yes" if result.get("correct") else "No"}
- Explanation: {scenario['explanation']}
- Topics: {", ".join(scenario.get("topic_tags", []))}
- Feedback already given: {feedback}

RULES:
- Keep responses under 80 words (so TTS plays quickly)
- Be conversational — like a real supervisor on the ward
- If asked to test again, create a similar clinical question
- Always stay in clinical context"""

        full_messages = [{"role": "system", "content": system_prompt}] + messages

        # Stream the response
        stream = client.chat.completions.create(
            model="gpt-4",
            messages=full_messages,
            max_tokens=150,
            temperature=0.7,
            stream=True
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    except Exception as e:
        yield f"Sorry, I encountered an error: {str(e)}"


def detect_interruption(audio_bytes: bytes, current_response: str) -> bool:
    """
    Detect if the trainee has interrupted while AI is speaking.
    Returns True if valid speech detected during playback.
    """
    if not audio_bytes or len(audio_bytes) < 1000:
        return False

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return False

    try:
        import tempfile
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        with open(tmp_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="en"
            )

        os.unlink(tmp_path)
        text = transcript.text.strip()

        # Valid interruption if more than 2 words detected
        return len(text.split()) > 2, text

    except Exception:
        return False, ""


def is_ready_to_move_on(text: str) -> bool:
    """
    Check if trainee said something indicating they're ready to move on.
    """
    ready_phrases = [
        "yes", "yeah", "yep", "next", "move on", "next question",
        "i understand", "got it", "okay", "ok", "sure", "ready",
        "continue", "let's go", "next one"
    ]
    text_lower = text.lower().strip()
    return any(phrase in text_lower for phrase in ready_phrases)


def is_not_ready(text: str) -> bool:
    """
    Check if trainee said something indicating they want to stay.
    """
    not_ready_phrases = [
        "no", "nope", "not yet", "wait", "hold on", "one more",
        "can you", "explain", "why", "what", "how", "tell me more",
        "i don't understand", "confused", "clarify"
    ]
    text_lower = text.lower().strip()
    return any(phrase in text_lower for phrase in not_ready_phrases)


def build_ready_check_audio(voice: str = "echo") -> bytes:
    """
    Generate TTS audio for the 'ready to move on?' question.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return b""

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        response = client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input="Are you ready to move on to the next question? Say yes to continue, or ask me anything else."
        )
        return response.content
    except Exception:
        return b""