"""
Dashboard Page - YouTube URL Input and Transcript Fetching
"""

import streamlit as st
import json
from pathlib import Path
from services.transcript import fetch_transcript, get_transcript_stats, clean_transcript
from rag_pipeline import get_rag_pipeline
from utils.validators import extract_youtube_id
from utils.logger import logger
import config

st.set_page_config(page_title="Dashboard - YouLearn AI", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .dashboard-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .video-card {
        background-color: #f0f2f6;
        color: #000;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="dashboard-header">
    <h1>📊 Dashboard</h1>
    <p>Start by pasting a YouTube URL to fetch the transcript and build the knowledge base</p>
</div>
""", unsafe_allow_html=True)

st.markdown("### Step 1: Enter YouTube URL")

col1, col2 = st.columns([4, 1])
with col1:
    youtube_url = st.text_input(
        "YouTube URL",
        placeholder="https://www.youtube.com/watch?v=...",
        label_visibility="collapsed"
    )

with col2:
    fetch_button = st.button("🔄 Fetch Transcript", use_container_width=True)

if fetch_button and youtube_url:
    with st.spinner("Extracting transcript..."):
        transcript_text, error = fetch_transcript(youtube_url)

        if error:
            st.markdown(f"""
            <div class="error-box">
                <strong>⚠️ Error:</strong> {error}
            </div>
            """, unsafe_allow_html=True)
            logger.error(f"Transcript fetch error: {error}")
        else:
            try:
                video_id, _ = extract_youtube_id(youtube_url)
                st.session_state.transcript = transcript_text
                st.session_state.video_id = video_id
                st.session_state.transcript_clean = clean_transcript(transcript_text)

                st.markdown("""
                <div class="success-box">
                    <strong>✅ Success!</strong> Transcript fetched successfully. Building RAG index...
                </div>
                """, unsafe_allow_html=True)

                with st.spinner("Building RAG index..."):
                    rag = get_rag_pipeline()
                    success = rag.build_index(st.session_state.transcript_clean)

                    if success:
                        rag.save_index(video_id)
                        st.session_state.rag_ready = True
                        st.markdown("""
                        <div class="success-box">
                            <strong>✅ RAG Pipeline Ready!</strong> You can now chat, generate summaries, quizzes, and more.
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.error("Failed to build RAG index")

                st.rerun()

            except Exception as e:
                logger.error(f"Error processing transcript: {e}")
                st.error(f"Error processing transcript: {str(e)}")

st.markdown("---")
st.markdown("### Video Information")

if "transcript" in st.session_state and st.session_state.transcript:
    col1, col2, col3, col4 = st.columns(4)

    stats = get_transcript_stats(st.session_state.transcript_clean)

    with col1:
        st.metric("📝 Characters", f"{stats['character_count']:,}")
    with col2:
        st.metric("📚 Words", f"{stats['word_count']:,}")
    with col3:
        st.metric("📄 Sentences", f"{stats['sentence_count']:,}")
    with col4:
        st.metric("⏱️ Avg Word Length", f"{stats['avg_word_length']:.1f} chars")

    st.markdown("---")
    st.markdown("### Transcript Preview")

    preview_length = st.slider("Preview length (characters)", min_value=100, max_value=1000, value=500)
    preview_text = st.session_state.transcript_clean[:preview_length]

    st.text_area(
        "Transcript content (read-only)",
        value=preview_text,
        height=200,
        disabled=True,
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### Quick Actions")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("💾 Save Transcript", use_container_width=True):
            filepath = config.DATA_DIR / f"{st.session_state.video_id}_transcript.txt"
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(st.session_state.transcript_clean)
            st.success(f"Transcript saved to {filepath}")
            logger.info(f"Transcript saved: {filepath}")

    with col2:
        if st.button("🔄 Reload RAG Index", use_container_width=True):
            rag = get_rag_pipeline()
            success = rag.build_index(st.session_state.transcript_clean)
            if success:
                st.success("RAG index rebuilt successfully")
                st.session_state.rag_ready = True
            else:
                st.error("Failed to rebuild RAG index")

    with col3:
        if st.button("🗑️ Clear Session", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.success("Session cleared")
            st.rerun()

else:
    st.info("👆 Enter a YouTube URL above to get started")
