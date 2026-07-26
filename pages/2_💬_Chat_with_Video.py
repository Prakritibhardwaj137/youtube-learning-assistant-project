"""
Chat with Video Page - RAG-based Q&A Interface
"""

import streamlit as st
import json
from datetime import datetime
from rag_pipeline import get_rag_pipeline
from utils.validators import validate_query
from utils.logger import logger
import config

st.set_page_config(page_title="Chat - YouLearn AI", page_icon="💬", layout="wide")

st.markdown("""
<style>
    .chat-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .user-message {
        background-color: #e7f3ff;
        color: #000;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #667eea;
    }
    .assistant-message {
        background-color: #f0f2f6;
        color: #000;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #28a745;
    }
    .source-box {
        background-color: #fff3cd;
        color: #000;
        border: 1px solid #ffc107;
        padding: 0.75rem;
        border-radius: 5px;
        font-size: 0.9rem;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="chat-header">
    <h1>💬 Chat with Video</h1>
    <p>Ask questions about the video content. Responses are based only on the transcript.</p>
</div>
""", unsafe_allow_html=True)

if "transcript" not in st.session_state or not st.session_state.transcript:
    st.warning("⚠️ Please fetch a transcript first on the Dashboard page")
    st.stop()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

rag = get_rag_pipeline()

st.markdown("### Conversation History")

chat_container = st.container()

for idx, message in enumerate(st.session_state.chat_history):
    if message["role"] == "user":
        st.markdown(f"""
        <div class="user-message">
            <strong>You:</strong> {message['content']}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="assistant-message">
            <strong>Assistant:</strong> {message['content']}
        </div>
        """, unsafe_allow_html=True)

        if "sources" in message and message["sources"]:
            with st.expander("📚 View Sources"):
                for i, source in enumerate(message["sources"], 1):
                    st.markdown(f"""
                    <div class="source-box">
                        <strong>Source {i}:</strong><br>
                        {source}
                    </div>
                    """, unsafe_allow_html=True)

st.markdown("---")

col1, col2 = st.columns([0.85, 0.15])

with col1:
    user_query = st.text_input(
        "Ask a question",
        placeholder="What is this video about?",
        label_visibility="collapsed",
        key="user_input"
    )

with col2:
    send_button = st.button("Send 📤", use_container_width=True)

if send_button and user_query:
    is_valid, error_msg = validate_query(user_query)

    if not is_valid:
        st.error(error_msg)
    else:
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_query,
            "timestamp": datetime.now().isoformat()
        })

        with st.spinner("⏳ Searching transcript and generating answer..."):
            try:
                if not st.session_state.get("rag_ready"):
                    rag.build_index(st.session_state.transcript_clean)
                    st.session_state.rag_ready = True

                answer, sources = rag.answer_question(
                    user_query,
                    top_k=config.RAG_TOP_K,
                    temperature=0.7
                )

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "timestamp": datetime.now().isoformat()
                })

                logger.info(f"Generated answer for query: {user_query}")
                st.rerun()

            except Exception as e:
                logger.error(f"Error generating answer: {e}")
                st.error(f"Error generating answer: {str(e)}")

st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📋 Copy Last Answer", use_container_width=True):
        if st.session_state.chat_history:
            for msg in reversed(st.session_state.chat_history):
                if msg["role"] == "assistant":
                    st.toast("Copied to clipboard!")
                    break

with col2:
    if st.button("💾 Export Chat", use_container_width=True):
        chat_json = json.dumps(st.session_state.chat_history, indent=2)
        st.download_button(
            label="Download JSON",
            data=chat_json,
            file_name="chat_history.json",
            mime="application/json"
        )

with col3:
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.success("Chat cleared")
        st.rerun()

st.markdown("---")

st.markdown("""
### Tips

- 💡 Ask specific questions about the content
- 🔍 If an answer isn't found, the AI will let you know
- 📊 Check the sources to see which parts of the video are being used
- 🎯 Ask follow-up questions for deeper understanding
""")
