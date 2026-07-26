"""
Quiz Page - Generate and Take Quizzes
"""

import streamlit as st
from datetime import datetime
from services.quiz_generator import get_quiz_generator
from utils.export import create_quiz_pdf
from utils.logger import logger
import config

st.set_page_config(page_title="Quiz - YouLearn AI", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    .quiz-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .quiz-card {
        background-color: #f0f2f6;
        color: #000;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
    .option-box {
        background-color: white;
        padding: 0.75rem;
        border-radius: 5px;
        margin: 0.5rem 0;
        border: 1px solid #ddd;
        cursor: pointer;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="quiz-header">
    <h1>🧠 Quiz Generator</h1>
    <p>Test your knowledge with AI-generated quizzes</p>
</div>
""", unsafe_allow_html=True)

if "transcript" not in st.session_state or not st.session_state.transcript:
    st.warning("⚠️ Please fetch a transcript first on the Dashboard page")
    st.stop()

st.markdown("### Quiz Configuration")

col1, col2, col3 = st.columns(3)

with col1:
    quiz_type = st.selectbox(
        "Question Type",
        options=config.QUIZ_TYPES,
        label_visibility="collapsed"
    )

with col2:
    num_questions = st.slider("Number of Questions", 1, 20, 5, label_visibility="collapsed")

with col3:
    difficulty = st.selectbox(
        "Difficulty",
        options=config.DIFFICULTY_LEVELS,
        label_visibility="collapsed"
    )

st.markdown("---")

col1, col2 = st.columns([0.7, 0.3])

with col1:
    st.markdown(f"### Configuration: {quiz_type} • {num_questions} Questions • {difficulty} Level")

with col2:
    generate_button = st.button("🎯 Generate Quiz", use_container_width=True)

if generate_button:
    with st.spinner("⏳ Generating quiz (or loading from cache)..."):
        try:
            quiz_gen = get_quiz_generator()
            video_id = st.session_state.get("video_id", "default")

            if "MCQ" in quiz_type:
                questions = quiz_gen.generate_mcq(
                    st.session_state.transcript_clean,
                    num_questions,
                    difficulty,
                    video_id
                )
            elif "True/False" in quiz_type:
                questions = quiz_gen.generate_truefalse(
                    st.session_state.transcript_clean,
                    num_questions,
                    difficulty,
                    video_id
                )
            else:
                questions = quiz_gen.generate_fillblank(
                    st.session_state.transcript_clean,
                    num_questions,
                    difficulty,
                    video_id
                )

            if questions:
                st.session_state.current_quiz = questions
                st.session_state.quiz_type = quiz_type
                st.session_state.quiz_answers = {}
                st.success(f"✅ Generated {len(questions)} questions!")
                st.rerun()
            else:
                st.error("Failed to generate quiz")

        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
            st.error(f"Error: {str(e)}")

st.markdown("---")

if "current_quiz" in st.session_state and st.session_state.current_quiz:
    st.markdown(f"### Answer the Questions ({len(st.session_state.current_quiz)} total)")

    for i, question in enumerate(st.session_state.current_quiz, 1):
        st.markdown(f"#### Q{i}. {question.get('question', '')}")

        if "MCQ" in st.session_state.quiz_type:
            options = question.get("options", [])
            selected = st.radio(
                "Select an answer",
                options=options,
                key=f"q_{i}",
                label_visibility="collapsed"
            )
            st.session_state.quiz_answers[i] = selected

        elif "True/False" in st.session_state.quiz_type:
            selected = st.radio(
                "True or False",
                options=["True", "False"],
                key=f"q_{i}",
                label_visibility="collapsed"
            )
            st.session_state.quiz_answers[i] = selected == "True"

        else:
            answer = st.text_input(
                "Your answer",
                key=f"q_{i}",
                label_visibility="collapsed"
            )
            st.session_state.quiz_answers[i] = answer

        st.divider()

    st.markdown("---")
    st.markdown("### Quiz Actions")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Check Answers", use_container_width=True):
            st.info("Answer checking features coming soon!")

    with col2:
        if st.button("📄 Export to PDF", use_container_width=True):
            pdf_path = create_quiz_pdf("Video Quiz", st.session_state.current_quiz)
            if pdf_path:
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="📥 Download PDF",
                        data=f.read(),
                        file_name="quiz.pdf",
                        mime="application/pdf"
                    )

    with col3:
        if st.button("🔄 Generate New Quiz", use_container_width=True):
            st.session_state.current_quiz = None
            st.rerun()
