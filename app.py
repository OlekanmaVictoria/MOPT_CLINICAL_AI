"""
MoPT Clinical Training AI — POC
A virtual clinical tutor with adaptive learning and AI-powered feedback.
Built by: Chinonso Victoria Olekanma
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import os
from dotenv import load_dotenv

from utils.scenarios import get_random_scenario, get_all_subjects
from utils.scoring import (
    calculate_skills_index,
    get_performance_band,
    determine_next_difficulty,
    evaluate_answer,
    get_hint,
    get_weak_topics,
    get_strong_topics
)
from utils.feedback import generate_feedback, generate_session_summary
from utils.voice import transcribe_audio, match_answer_from_speech, text_to_speech, autoplay_audio, get_voice_options
from utils.tutor import chat_with_tutor, get_opening_message
from utils.streaming_tutor import stream_tutor_response, is_ready_to_move_on, is_not_ready, build_ready_check_audio
try:
    from audio_recorder_streamlit import audio_recorder
    AUDIO_RECORDER_AVAILABLE = True
except ImportError:
    AUDIO_RECORDER_AVAILABLE = False

load_dotenv()

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="MoPT Clinical AI POC",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #0f1117; }
    
    /* Header */
    .main-header {
        background: linear-gradient(135deg, #1a1f2e 0%, #0d3b5e 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        border: 1px solid #1e3a5f;
    }
    .main-header h1 {
        color: #ffffff;
        font-size: 2rem;
        margin: 0;
        font-weight: 700;
    }
    .main-header p {
        color: #7fb3d3;
        margin: 0.5rem 0 0 0;
        font-size: 1rem;
    }

    /* Metric cards */
    .metric-card {
        background: #1a1f2e;
        border: 1px solid #1e3a5f;
        border-radius: 10px;
        padding: 1.2rem;
        text-align: center;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #4fc3f7;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #7fb3d3;
        margin-top: 0.2rem;
    }

    /* Scenario card */
    .scenario-card {
        background: #1a1f2e;
        border: 1px solid #1e3a5f;
        border-radius: 12px;
        padding: 1.8rem;
        margin-bottom: 1.5rem;
    }
    .scenario-subject {
        display: inline-block;
        background: #0d3b5e;
        color: #4fc3f7;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    .scenario-question {
        color: #ffffff;
        font-size: 1.1rem;
        line-height: 1.6;
        font-weight: 500;
    }

    /* Feedback box */
    .feedback-correct {
        background: #0d2b1a;
        border: 1px solid #00C851;
        border-radius: 10px;
        padding: 1.2rem;
        margin-top: 1rem;
    }
    .feedback-incorrect {
        background: #2b0d0d;
        border: 1px solid #ff4444;
        border-radius: 10px;
        padding: 1.2rem;
        margin-top: 1rem;
    }
    .feedback-text {
        color: #e0e0e0;
        font-size: 0.95rem;
        line-height: 1.7;
    }

    /* Skills Index gauge label */
    .skills-label {
        text-align: center;
        color: #7fb3d3;
        font-size: 0.9rem;
        margin-top: -1rem;
    }

    /* Difficulty badge */
    .diff-easy { color: #00C851; font-weight: 600; }
    .diff-medium { color: #ffbb33; font-weight: 600; }
    .diff-hard { color: #ff4444; font-weight: 600; }

    /* Hide Streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
</style>
""", unsafe_allow_html=True)


# ─── Session State Initialisation ─────────────────────────────────────────────
def init_session():
    defaults = {
        "session_results": [],
        "current_scenario": None,
        "current_difficulty": 1,
        "answer_submitted": False,
        "show_hint": False,
        "feedback_text": "",
        "session_started": False,
        "trainee_name": "",
        "show_summary": False,
        "skills_history": [],
        "question_count": 0,
        "show_tutor": False,
        "tutor_messages": [],
        "tutor_opened": False,
        "ready_check_shown": False,
        "conversation_ended": False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


init_session()


# ─── Helper Functions ──────────────────────────────────────────────────────────
def load_next_scenario():
    """Load the next scenario based on adaptive difficulty."""
    answered_ids = [r["question_id"] for r in st.session_state.session_results]
    difficulty = st.session_state.current_difficulty
    scenario = get_random_scenario(difficulty=difficulty, exclude_ids=answered_ids)
    st.session_state.current_scenario = scenario
    st.session_state.answer_submitted = False
    st.session_state.show_hint = False
    st.session_state.feedback_text = ""
    st.session_state.show_tutor = False
    st.session_state.tutor_messages = []
    st.session_state.tutor_opened = False
    st.session_state.ready_check_shown = False
    st.session_state.conversation_ended = False


def skills_index_gauge(value: float, band: dict):
    """Render a gauge chart for Skills Index."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        domain={"x": [0, 1], "y": [0, 1]},
        number={"suffix": "/100", "font": {"size": 28, "color": "#ffffff"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#7fb3d3"},
            "bar": {"color": band["color"]},
            "bgcolor": "#1a1f2e",
            "bordercolor": "#1e3a5f",
            "steps": [
                {"range": [0, 50], "color": "#2b1a1a"},
                {"range": [50, 65], "color": "#2b251a"},
                {"range": [65, 80], "color": "#1a2b20"},
                {"range": [80, 100], "color": "#1a2b1a"},
            ],
            "threshold": {
                "line": {"color": band["color"], "width": 3},
                "thickness": 0.8,
                "value": value
            }
        }
    ))
    fig.update_layout(
        paper_bgcolor="#0f1117",
        plot_bgcolor="#0f1117",
        height=200,
        margin=dict(l=20, r=20, t=30, b=0),
        font={"color": "#ffffff"}
    )
    return fig


def skills_history_chart(history: list):
    """Line chart of Skills Index over time."""
    if len(history) < 2:
        return None
    df = pd.DataFrame(history)
    fig = px.line(
        df, x="question", y="skills_index",
        markers=True,
        labels={"question": "Question Number", "skills_index": "Skills Index"},
        color_discrete_sequence=["#4fc3f7"]
    )
    fig.update_layout(
        paper_bgcolor="#1a1f2e",
        plot_bgcolor="#1a1f2e",
        font={"color": "#ffffff"},
        xaxis={"gridcolor": "#1e3a5f"},
        yaxis={"gridcolor": "#1e3a5f", "range": [0, 100]},
        height=220,
        margin=dict(l=10, r=10, t=20, b=10)
    )
    fig.update_traces(line_width=2.5, marker_size=8)
    return fig


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🏥 MoPT Clinical AI POC")
    st.markdown("*Adaptive Clinical Training Platform*")
    st.divider()

    # ── API key loaded from .env (not shown in UI) ──────
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        st.warning("⚠️ OPENAI_API_KEY not found in .env file")
    st.divider()

    # ── Voice Settings ──────────────────────────────────
    st.markdown("**🎙️ Voice Settings**")
    voice_enabled = st.toggle("Enable Voice Mode", value=False, help="Speak your answers and hear feedback read aloud")
    if voice_enabled:
        voice_options = get_voice_options()
        selected_voice = st.selectbox(
            "Supervisor Voice",
            options=list(voice_options.keys()),
            format_func=lambda x: voice_options[x],
            index=1
        )
        st.session_state["selected_voice"] = selected_voice
        st.session_state["voice_enabled"] = True
        st.info("🎙️ Voice mode ON — speak your answer or click")
    else:
        st.session_state["voice_enabled"] = False
    st.divider()

    if not st.session_state.session_started:
        st.markdown("**Enter Your Name to Begin**")
        name_input = st.text_input("Trainee Name", placeholder="e.g. Dr. Smith")
        if st.button("🚀 Start Training Session", use_container_width=True):
            if name_input.strip():
                st.session_state.trainee_name = name_input.strip()
                st.session_state.session_started = True
                load_next_scenario()
                st.rerun()
            else:
                st.warning("Please enter your name.")
    else:
        # Live session metrics
        results = st.session_state.session_results
        skills_index = calculate_skills_index(results)
        band = get_performance_band(skills_index)

        st.markdown(f"**👤 {st.session_state.trainee_name}**")
        st.markdown(f"*{band['emoji']} {band['label']}*")
        st.divider()

        # Gauge
        st.plotly_chart(skills_index_gauge(skills_index, band), use_container_width=True)
        st.markdown(f"<div class='skills-label'>Skills Index</div>", unsafe_allow_html=True)

        st.divider()

        # Quick stats
        total = len(results)
        correct = sum(1 for r in results if r["correct"])
        diff_labels = {1: "🟢 Easy", 2: "🟡 Medium", 3: "🔴 Hard"}

        st.markdown(f"**Questions Answered:** {total}")
        st.markdown(f"**Correct:** {correct}/{total}" if total > 0 else "**Correct:** 0/0")
        st.markdown(f"**Current Level:** {diff_labels.get(st.session_state.current_difficulty, '🟢 Easy')}")

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            if st.button("📊 Summary", use_container_width=True):
                st.session_state.show_summary = True
                st.rerun()
        with col2:
            if st.button("🔄 Reset", use_container_width=True):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()


# ─── Main Content ──────────────────────────────────────────────────────────────

# Header
st.markdown("""
<div class='main-header'>
    <h1>🏥 MoPT Clinical AI POC</h1>
    <p>AI-Powered Adaptive Clinical Simulation — Built for MoPT Limited</p>
</div>
""", unsafe_allow_html=True)

# ── Welcome Screen ─────────────────────────────────────────────────────────────
if not st.session_state.session_started:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class='metric-card'>
            <div class='metric-value'>🧠</div>
            <div class='metric-label'>Adaptive AI Engine</div>
            <p style='color:#7fb3d3; font-size:0.85rem; margin-top:0.5rem'>
            Scenarios adapt to your performance in real time
            </p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class='metric-card'>
            <div class='metric-value'>💬</div>
            <div class='metric-label'>GPT-4 Clinical Tutor</div>
            <p style='color:#7fb3d3; font-size:0.85rem; margin-top:0.5rem'>
            Personalised supervisor-style feedback after every answer
            </p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class='metric-card'>
            <div class='metric-value'>📈</div>
            <div class='metric-label'>Skills Index Tracking</div>
            <p style='color:#7fb3d3; font-size:0.85rem; margin-top:0.5rem'>
            Real-time performance analytics and progress monitoring
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.info("👈 Enter your name in the sidebar to begin your training session.")

# ── Session Summary Screen ─────────────────────────────────────────────────────
elif st.session_state.show_summary:
    results = st.session_state.session_results
    skills_index = calculate_skills_index(results)
    band = get_performance_band(skills_index)
    total = len(results)
    correct = sum(1 for r in results if r["correct"])
    weak = get_weak_topics(results)
    strong = get_strong_topics(results)

    st.markdown(f"## 📊 Session Summary — {st.session_state.trainee_name}")
    st.divider()

    # Top metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{skills_index}</div>
            <div class='metric-label'>Skills Index</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{total}</div>
            <div class='metric-label'>Scenarios Completed</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{correct}</div>
            <div class='metric-label'>Correct Answers</div></div>""", unsafe_allow_html=True)
    with col4:
        accuracy = round((correct / total * 100), 1) if total > 0 else 0
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{accuracy}%</div>
            <div class='metric-label'>Accuracy Rate</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Skills history chart
    if len(st.session_state.skills_history) >= 2:
        st.markdown("### 📈 Skills Index Progression")
        chart = skills_history_chart(st.session_state.skills_history)
        if chart:
            st.plotly_chart(chart, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("### ✅ Strong Areas")
        if strong:
            for t in strong[:5]:
                st.markdown(f"• **{t['topic'].title()}** — {t['accuracy']}% accuracy")
        else:
            st.markdown("*Complete more scenarios to identify strengths.*")

    with col_b:
        st.markdown("### 📚 Areas for Development")
        if weak:
            for t in weak[:5]:
                st.markdown(f"• **{t['topic'].title()}** — {t['accuracy']}% accuracy")
        else:
            st.markdown("*No weak areas identified — great work!*")

    # AI Summary
    st.markdown("### 💬 Supervisor Feedback")
    with st.spinner("Generating your session summary..."):
        summary = generate_session_summary(skills_index, total, correct, weak, strong)
    st.markdown(f"""<div class='feedback-correct'>
        <div class='feedback-text'>{summary}</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("▶️ Continue Training", use_container_width=True):
        st.session_state.show_summary = False
        load_next_scenario()
        st.rerun()


# ── Training Session Screen ─────────────────────────────────────────────────────
else:
    scenario = st.session_state.current_scenario

    if scenario is None:
        st.success("🎉 You have completed all available scenarios!")
        if st.button("📊 View Final Summary"):
            st.session_state.show_summary = True
            st.rerun()
    else:
        # Progress bar
        answered = len(st.session_state.session_results)
        total_available = 10
        progress = min(answered / total_available, 1.0)
        st.progress(progress, text=f"Progress: {answered}/{total_available} scenarios")

        # Difficulty indicator
        diff_map = {1: ("🟢 Easy", "diff-easy"), 2: ("🟡 Medium", "diff-medium"), 3: ("🔴 Hard", "diff-hard")}
        diff_label, diff_class = diff_map.get(scenario["difficulty"], ("🟢 Easy", "diff-easy"))

        # Scenario card
        st.markdown(f"""
        <div class='scenario-card'>
            <div class='scenario-subject'>📋 {scenario['subject']} &nbsp;|&nbsp; 
            <span class='{diff_class}'>{diff_label}</span></div>
            <div class='scenario-question'>{scenario['question']}</div>
        </div>
        """, unsafe_allow_html=True)

        # ── Answer Section (Click or Voice) ──────────────────
        if not st.session_state.answer_submitted:

            voice_mode = st.session_state.get("voice_enabled", False)

            # Voice input section
            if voice_mode and AUDIO_RECORDER_AVAILABLE:
                st.markdown("#### 🎙️ Speak your answer or click below")
                col_mic, col_info = st.columns([1, 3])
                with col_mic:
                    audio_bytes = audio_recorder(
                        text="",
                        recording_color="#ff4444",
                        neutral_color="#4fc3f7",
                        icon_name="microphone",
                        icon_size="2x",
                        pause_threshold=2.0,
                        key=f"audio_{len(st.session_state.session_results)}"
                    )
                with col_info:
                    st.markdown("""
                    <div style='padding:0.8rem; background:#1a1f2e; border-radius:8px; border:1px solid #1e3a5f;'>
                        <p style='color:#7fb3d3; margin:0; font-size:0.9rem;'>
                        🎤 Click the microphone and speak your answer.<br>
                        e.g. <em>"I would choose option B, moderate dehydration"</em>
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                # Process voice input
                if audio_bytes:
                    with st.spinner("🎧 Transcribing your answer..."):
                        transcribed = transcribe_audio(audio_bytes)

                    if transcribed:
                        st.info(f"🗣️ You said: '{transcribed}'")
                        with st.spinner("🧠 Matching to answer options..."):
                            matched = match_answer_from_speech(transcribed, scenario["options"])
                        if matched:
                            st.success(f"✅ Matched to: **{matched}**")
                            st.session_state["voice_selected"] = matched
                        else:
                            st.warning("Could not match your answer. Please try again or select below.")
                    else:
                        st.warning("No speech detected. Please try again.")

                st.markdown("---")
                st.markdown("*Or select manually:*")

            # Click input (always shown)
            selected = st.radio(
                "Select your answer:",
                scenario["options"],
                index=None if not st.session_state.get("voice_selected") else
                      scenario["options"].index(st.session_state.get("voice_selected"))
                      if st.session_state.get("voice_selected") in scenario["options"] else None,
                label_visibility="collapsed"
            )

            # Use voice selection if available
            final_selected = selected or st.session_state.get("voice_selected")

            col1, col2 = st.columns([3, 1])
            with col1:
                submit_btn = st.button("✅ Submit Answer", use_container_width=True,
                                       disabled=(final_selected is None))
            with col2:
                if st.button("💡 Show Hint", use_container_width=True):
                    st.session_state.show_hint = True

            if st.session_state.show_hint:
                st.info(get_hint(scenario))

            if submit_btn and final_selected:
                # Clear voice selection
                st.session_state["voice_selected"] = None

                # Evaluate answer
                result = evaluate_answer(scenario, final_selected)
                st.session_state.session_results.append(result)

                # Update skills index and history
                new_index = calculate_skills_index(st.session_state.session_results)
                st.session_state.skills_history.append({
                    "question": len(st.session_state.session_results),
                    "skills_index": new_index
                })

                # Generate GPT-4 feedback
                with st.spinner("🧠 Generating clinical feedback..."):
                    feedback = generate_feedback(
                        question=scenario["question"],
                        selected_answer=final_selected,
                        correct_answer=scenario["correct"],
                        explanation=scenario["explanation"],
                        is_correct=result["correct"],
                        skills_index=new_index,
                        subject=scenario["subject"]
                    )
                st.session_state.feedback_text = feedback
                st.session_state.answer_submitted = True

                # Generate TTS audio for feedback (if voice mode on)
                if st.session_state.get("voice_enabled", False):
                    with st.spinner("🔊 Preparing audio feedback..."):
                        voice = st.session_state.get("selected_voice", "echo")
                        audio = text_to_speech(feedback, voice=voice)
                        st.session_state["feedback_audio"] = audio
                else:
                    st.session_state["feedback_audio"] = b""

                # Update adaptive difficulty
                new_diff = determine_next_difficulty(
                    st.session_state.session_results,
                    st.session_state.current_difficulty
                )
                st.session_state.current_difficulty = new_diff
                st.rerun()

        else:
            # Show submitted state
            result = st.session_state.session_results[-1]
            correct_option = next(
                (opt for opt in scenario["options"] if opt.startswith(scenario["correct"])), ""
            )

            # Show options with correct/incorrect highlighting
            for opt in scenario["options"]:
                letter = opt.split(".")[0].strip()
                if letter == scenario["correct"]:
                    st.success(f"✅ {opt}")
                elif letter == result["selected"] and not result["correct"]:
                    st.error(f"❌ {opt}")
                else:
                    st.markdown(f"&nbsp;&nbsp;{opt}")

            # AI Feedback text
            feedback_class = "feedback-correct" if result["correct"] else "feedback-incorrect"
            icon = "✅" if result["correct"] else "❌"
            st.markdown(f"""
            <div class='{feedback_class}'>
                <strong style='color:#4fc3f7'>{icon} Clinical Supervisor Feedback:</strong><br><br>
                <div class='feedback-text'>{st.session_state.feedback_text}</div>
            </div>
            """, unsafe_allow_html=True)

            # ── Autoplay feedback audio ────────────────────────
            feedback_audio = st.session_state.get("feedback_audio", b"")
            if feedback_audio:
                audio_html = autoplay_audio(feedback_audio)
                if audio_html:
                    st.markdown(audio_html, unsafe_allow_html=True)
                    st.markdown("🔊 *Supervisor is explaining...*")

            st.markdown("<br>", unsafe_allow_html=True)

            # ── Conversational Tutor (always visible after answer) ──
            st.markdown("""
            <div style='background:#1a1f2e; border:1px solid #4fc3f7;
            border-radius:12px; padding:1rem; margin-top:1rem;'>
                <strong style='color:#4fc3f7'>💬 Clinical Tutor</strong>
                <span style='color:#7fb3d3; font-size:0.85rem;'>
                — Ask me anything about this scenario</span>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

            # Display full conversation history
            for msg in st.session_state.tutor_messages:
                if msg["role"] == "assistant":
                    with st.chat_message("assistant", avatar="🩺"):
                        st.markdown(msg["content"])
                        # Autoplay voice for new messages
                        if st.session_state.get("voice_enabled") and msg.get("speak") and not msg.get("played"):
                            voice = st.session_state.get("selected_voice", "echo")
                            audio = text_to_speech(msg["content"], voice=voice)
                            if audio:
                                st.markdown(autoplay_audio(audio), unsafe_allow_html=True)
                            msg["played"] = True
                else:
                    with st.chat_message("user", avatar="🧑‍⚕️"):
                        st.markdown(msg["content"])

            # ── Ready to move on? Yes/No ────────────────────────
            if st.session_state.get("ready_check_shown"):
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("**🤔 Ready for the next question?**")
                col_yes, col_no = st.columns(2)
                with col_yes:
                    if st.button("✅ Yes, Next Question", use_container_width=True):
                        st.session_state["feedback_audio"] = b""
                        load_next_scenario()
                        st.rerun()
                with col_no:
                    if st.button("❌ No, Ask More", use_container_width=True):
                        st.session_state["ready_check_shown"] = False
                        st.rerun()
            else:
                # ── Voice input for follow-up questions ────────────
                voice_mode = st.session_state.get("voice_enabled", False)
                if voice_mode and AUDIO_RECORDER_AVAILABLE:
                    col_mic, col_info = st.columns([1, 4])
                    with col_mic:
                        followup_audio = audio_recorder(
                            text="",
                            recording_color="#ff4444",
                            neutral_color="#4fc3f7",
                            icon_name="microphone",
                            icon_size="2x",
                            pause_threshold=2.0,
                            key=f"followup_{len(st.session_state.tutor_messages)}"
                        )
                    with col_info:
                        st.caption("🎙️ Speak to ask a follow-up question, or say 'next question' to move on")

                    if followup_audio:
                        with st.spinner("🎧 Listening..."):
                            spoken = transcribe_audio(followup_audio)

                        if spoken:
                            # Check if ready to move on
                            if is_ready_to_move_on(spoken):
                                st.session_state["ready_check_shown"] = True
                                # Play ready check audio
                                if voice_mode:
                                    ready_audio = build_ready_check_audio(
                                        st.session_state.get("selected_voice", "echo")
                                    )
                                    if ready_audio:
                                        st.markdown(autoplay_audio(ready_audio), unsafe_allow_html=True)
                                st.rerun()
                            else:
                                # Add question to conversation
                                st.session_state.tutor_messages.append(
                                    {"role": "user", "content": spoken}
                                )
                                # Stream the response
                                with st.chat_message("assistant", avatar="🩺"):
                                    response_text = st.write_stream(
                                        stream_tutor_response(
                                            st.session_state.tutor_messages,
                                            scenario, result,
                                            st.session_state.feedback_text
                                        )
                                    )
                                # Add to history and generate TTS
                                st.session_state.tutor_messages.append(
                                    {"role": "assistant", "content": response_text, "speak": True, "played": False}
                                )
                                st.rerun()

                # ── Text input (always available) ──────────────────
                user_question = st.chat_input("💬 Ask a follow-up question, or type 'next' to move on...")
                if user_question:
                    if is_ready_to_move_on(user_question):
                        st.session_state["ready_check_shown"] = True
                        st.rerun()
                    else:
                        st.session_state.tutor_messages.append(
                            {"role": "user", "content": user_question}
                        )
                        with st.chat_message("assistant", avatar="🩺"):
                            response_text = st.write_stream(
                                stream_tutor_response(
                                    st.session_state.tutor_messages,
                                    scenario, result,
                                    st.session_state.feedback_text
                                )
                            )
                        st.session_state.tutor_messages.append(
                            {"role": "assistant", "content": response_text, "speak": True, "played": False}
                        )
                        if voice_mode:
                            voice = st.session_state.get("selected_voice", "echo")
                            audio = text_to_speech(response_text, voice=voice)
                            if audio:
                                st.markdown(autoplay_audio(audio), unsafe_allow_html=True)
                        st.rerun()

            # ── Progress button ─────────────────────────────────
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("📊 View Progress", use_container_width=True):
                st.session_state.show_summary = True
                st.rerun()