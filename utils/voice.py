"""
Voice Interface Module — Layer 2
Speech-to-Text (Whisper) and Text-to-Speech (OpenAI TTS)
Allows trainees to speak answers and hear AI feedback read aloud.
"""

import os
import io
import base64
import tempfile


def transcribe_audio(audio_bytes: bytes) -> str:
    """
    Convert spoken audio to text using OpenAI Whisper API.
    Returns transcribed text string.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.startswith("sk-"):
        return ""

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        # Write audio bytes to a temp file for Whisper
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
        return transcript.text.strip()

    except Exception as e:
        return ""


def match_answer_from_speech(transcribed_text: str, options: list) -> str:
    """
    Use GPT-4 to match spoken answer to the correct option.
    Returns the matched option string or empty string if no match.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.startswith("sk-") or not transcribed_text:
        return ""

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        options_text = "\n".join(options)

        prompt = f"""A medical trainee spoke the following answer to a clinical question:
"{transcribed_text}"

The available answer options are:
{options_text}

Which option best matches what the trainee said? 
Reply with ONLY the exact option text, nothing else.
If no option matches, reply with NOMATCH."""

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You match spoken answers to multiple choice options. Reply only with the exact matching option text."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100,
            temperature=0
        )

        result = response.choices[0].message.content.strip()
        if result == "NOMATCH":
            return ""

        # Verify the result actually matches one of the options
        for opt in options:
            if result.strip() == opt.strip():
                return opt

        # Fuzzy match — check if the letter matches
        for opt in options:
            if result.startswith(opt[0]):
                return opt

        return ""

    except Exception:
        return ""


def text_to_speech(text: str, voice: str = "alloy") -> bytes:
    """
    Convert text to speech using OpenAI TTS API.
    Returns audio bytes (MP3).
    Available voices: alloy, echo, fable, onyx, nova, shimmer
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not api_key.startswith("sk-"):
        return b""

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        response = client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text
        )

        return response.content

    except Exception:
        return b""


def autoplay_audio(audio_bytes: bytes) -> str:
    """
    Convert audio bytes to a base64 HTML audio tag that autoplays.
    Returns HTML string to render in Streamlit.
    """
    if not audio_bytes:
        return ""

    audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
    audio_html = f"""
    <audio autoplay style="display:none;">
        <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
    </audio>
    """
    return audio_html


def get_voice_options() -> dict:
    """Return available TTS voices with descriptions."""
    return {
        "alloy": "Alloy — Neutral & clear",
        "echo": "Echo — Warm & professional",
        "fable": "Fable — Authoritative",
        "onyx": "Onyx — Deep & confident",
        "nova": "Nova — Friendly & bright",
        "shimmer": "Shimmer — Calm & reassuring"
    }