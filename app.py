"""
YouLearn AI - Intelligent YouTube Learning Assistant
Main Streamlit application.
"""

import streamlit as st
from pathlib import Path
import config
from utils.logger import logger

st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout=config.LAYOUT,
    initial_sidebar_state="expanded",
)

logger.info("Starting YouLearn AI application")

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
    }
    .main-header p {
        margin: 0.5rem 0 0 0;
        font-size: 1rem;
        opacity: 0.9;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
    .sidebar-nav {
        font-weight: 600;
        color: #667eea;
        padding: 0.5rem 0;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

with st.container():
    st.markdown("""
    <div class="main-header">
        <h1>🎓 YouLearn AI</h1>
        <p>Intelligent YouTube Learning Assistant</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

with st.sidebar:
    st.header("📚 Navigation")
    st.markdown("### Pages")

    pages_info = {
        "📊 Dashboard": "1_📊_Dashboard",
        "💬 Chat with Video": "2_💬_Chat_with_Video",
        "📝 Summary": "3_📝_Summary",
        "🧠 Quiz": "4_🧠_Quiz",
        "🎴 Flashcards": "5_🎴_Flashcards",
        "🔍 Search": "6_🔍_Search",
        "📊 Analytics": "7_📊_Analytics",
    }

    st.markdown("""
    Navigate to different sections of the application:
    """)

    for label, _ in pages_info.items():
        st.markdown(f"- {label}")

    st.markdown("---")

    st.markdown("### Settings")
    if st.checkbox("Show Advanced Settings"):
        with st.expander("RAG Configuration"):
            col1, col2 = st.columns(2)
            with col1:
                st.number_input("Chunk Size", value=config.RAG_CHUNK_SIZE, min_value=100, max_value=2000)
            with col2:
                st.number_input("Chunk Overlap", value=config.RAG_CHUNK_OVERLAP, min_value=0, max_value=500)
            st.number_input("Top K Retrieval", value=config.RAG_TOP_K, min_value=1, max_value=20)

        with st.expander("LLM Configuration"):
            st.slider("Temperature", min_value=0.0, max_value=2.0, value=config.DEFAULT_TEMPERATURE, step=0.1)
            st.text_input("Model Name", value=config.GEMINI_MODEL_NAME, disabled=True)

    st.markdown("---")

    st.markdown("### About")
    st.markdown("""
    **YouLearn AI** helps you learn from YouTube videos efficiently.

    **Features:**
    - 🤖 Ask questions about the video
    - 📝 Generate summaries
    - 🧠 Create quizzes
    - 🎴 Build flashcards
    - 🔍 Search transcripts
    - 📊 View analytics

    **Version:** 1.0.0
    """)

st.markdown("---")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("💬 Status", "Ready")
with col2:
    st.metric("🔑 API", "Configured" if config.GEMINI_API_KEY else "Not Set")
with col3:
    st.metric("📁 Database", "Ready")

st.markdown("---")

st.markdown("""
### Getting Started

1. **Go to Dashboard** - Paste a YouTube URL and fetch the transcript
2. **Chat with Video** - Ask questions about the content
3. **Generate Content** - Create summaries, quizzes, and flashcards
4. **Search & Export** - Search the transcript and export your notes

Start learning with AI-powered insights!
""")

st.markdown("""
---
<center>
<p style="color: #666; font-size: 0.9rem;">
Made with ❤️ using Streamlit & Gemini AI
</p>
</center>
""", unsafe_allow_html=True)
