"""
Flashcards Page - Generate and Review Flashcards
"""

import streamlit as st
import random
from services.flashcard_generator import get_flashcard_generator
from utils.export import create_flashcard_pdf
from utils.logger import logger

st.set_page_config(page_title="Flashcards - YouLearn AI", page_icon="🎴", layout="wide")

st.markdown("""
<style>
    .flashcard-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .flashcard {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        min-height: 300px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        cursor: pointer;
        font-size: 1.2rem;
        margin: 2rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .card-counter {
        background-color: #f0f2f6;
        color: #000;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="flashcard-header">
    <h1>🎴 Flashcards</h1>
    <p>Study efficiently with AI-generated flashcards</p>
</div>
""", unsafe_allow_html=True)

if "transcript" not in st.session_state or not st.session_state.transcript:
    st.warning("⚠️ Please fetch a transcript first on the Dashboard page")
    st.stop()

st.markdown("### Flashcard Configuration")

col1, col2, col3 = st.columns(3)

with col1:
    num_cards = st.slider("Number of Cards", 5, 50, 10, label_visibility="collapsed")

with col2:
    if st.button("Shuffle", use_container_width=True):
        if "flashcards" in st.session_state and st.session_state.flashcards:
            random.shuffle(st.session_state.flashcards)
            st.session_state.current_card = 0
            st.rerun()

with col3:
    generate_button = st.button("✨ Generate Cards", use_container_width=True)

if generate_button:
    with st.spinner("⏳ Generating flashcards (or loading from cache)..."):
        try:
            fc_gen = get_flashcard_generator()
            video_id = st.session_state.get("video_id", "default")
            flashcards = fc_gen.generate_flashcards(
                st.session_state.transcript_clean,
                num_cards,
                video_id
            )

            if flashcards:
                st.session_state.flashcards = flashcards
                st.session_state.current_card = 0
                st.session_state.card_revealed = {}
                st.success(f"✅ Generated {len(flashcards)} flashcards!")
                st.rerun()
            else:
                st.error("Failed to generate flashcards")

        except Exception as e:
            logger.error(f"Error generating flashcards: {e}")
            st.error(f"Error: {str(e)}")

st.markdown("---")

if "flashcards" in st.session_state and st.session_state.flashcards:
    flashcards = st.session_state.flashcards
    current_idx = st.session_state.current_card
    card = flashcards[current_idx]

    st.markdown(f"""
    <div class="card-counter">
        <h3>Card {current_idx + 1} / {len(flashcards)}</h3>
    </div>
    """, unsafe_allow_html=True)

    is_revealed = st.session_state.card_revealed.get(current_idx, False)

    if is_revealed:
        st.markdown(f"""
        <div class="flashcard">
            <h2>Answer</h2>
            <p>{card.get('answer', '')}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="flashcard">
            <h2>Question</h2>
            <p>{card.get('question', '')}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        if st.button("⬅️ Previous", use_container_width=True):
            if current_idx > 0:
                st.session_state.current_card -= 1
                st.rerun()

    with col2:
        if st.button("Reveal 👀", use_container_width=True, key="reveal"):
            st.session_state.card_revealed[current_idx] = True
            st.rerun()

    with col3:
        if st.button("Hide 🙈", use_container_width=True):
            st.session_state.card_revealed[current_idx] = False
            st.rerun()

    with col4:
        if st.button("Next ➡️", use_container_width=True):
            if current_idx < len(flashcards) - 1:
                st.session_state.current_card += 1
                st.rerun()

    with col5:
        if st.button("Shuffle 🔀", use_container_width=True):
            random.shuffle(flashcards)
            st.session_state.flashcards = flashcards
            st.session_state.current_card = 0
            st.rerun()

    st.markdown("---")
    st.markdown("### Export Options")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📄 Export to PDF", use_container_width=True):
            pdf_path = create_flashcard_pdf("Flashcards", flashcards)
            if pdf_path:
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="📥 Download PDF",
                        data=f.read(),
                        file_name="flashcards.pdf",
                        mime="application/pdf"
                    )

    with col2:
        if st.button("📋 Export as JSON", use_container_width=True):
            import json
            json_data = json.dumps(flashcards, indent=2)
            st.download_button(
                label="📥 Download JSON",
                data=json_data,
                file_name="flashcards.json",
                mime="application/json"
            )

    with col3:
        if st.button("🔄 Generate New Cards", use_container_width=True):
            st.session_state.flashcards = None
            st.rerun()

else:
    st.info("👆 Click 'Generate Cards' to create flashcards")
