"""
Summary Page - Generate Summaries of Different Types
"""

import streamlit as st
from datetime import datetime
from services.summary_generator import get_summary_generator
from utils.export import create_summary_pdf
from utils.logger import logger
import config

st.set_page_config(page_title="Summary - YouLearn AI", page_icon="📝", layout="wide")

st.markdown("""
<style>
    .summary-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .summary-box {
        background-color: #f0f2f6;
        color: #000;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="summary-header">
    <h1>📝 Summary Generator</h1>
    <p>Generate different types of summaries from the video transcript</p>
</div>
""", unsafe_allow_html=True)

if "transcript" not in st.session_state or not st.session_state.transcript:
    st.warning("⚠️ Please fetch a transcript first on the Dashboard page")
    st.stop()

st.markdown("### Select Summary Type")

col1, col2 = st.columns([2, 1])

with col1:
    summary_type = st.selectbox(
        "Summary Type",
        options=list(config.SUMMARY_TYPES.keys()),
        format_func=lambda x: x.replace("_", " ").title(),
        label_visibility="collapsed"
    )

with col2:
    temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1, label_visibility="collapsed")

st.markdown("---")

col1, col2 = st.columns([0.7, 0.3])

with col1:
    st.markdown("### Summary Description")
    st.info(f"📌 {config.SUMMARY_TYPES.get(summary_type, 'Generate a summary')}")

with col2:
    generate_button = st.button("✨ Generate Summary", use_container_width=True, key="generate_summary")

if generate_button:
    with st.spinner("⏳ Generating summary (or loading from cache)..."):
        try:
            summary_gen = get_summary_generator()
            video_id = st.session_state.get("video_id", "default")
            summary = summary_gen.generate_summary(
                st.session_state.transcript_clean,
                summary_type,
                temperature,
                video_id
            )

            if summary:
                st.session_state.last_summary = summary
                st.session_state.last_summary_type = summary_type

                st.markdown(f"""
                <div class="summary-box">
                    <h4>{summary_type.replace("_", " ").title()} Summary</h4>
                    {summary}
                </div>
                """, unsafe_allow_html=True)

                logger.info(f"Generated {summary_type} summary")

                st.markdown("---")
                st.markdown("### Export Options")

                col1, col2, col3 = st.columns(3)

                with col1:
                    if st.button("📄 Export to PDF", use_container_width=True):
                        pdf_path = create_summary_pdf(
                            "Video Summary",
                            summary_type.replace("_", " ").title(),
                            summary
                        )
                        if pdf_path:
                            with open(pdf_path, "rb") as f:
                                st.download_button(
                                    label="📥 Download PDF",
                                    data=f.read(),
                                    file_name=f"summary_{summary_type}.pdf",
                                    mime="application/pdf"
                                )
                            st.success("PDF created successfully!")

                with col2:
                    if st.button("📋 Copy to Clipboard", use_container_width=True):
                        st.toast("Copied! (paste to use)")

                with col3:
                    if st.button("💾 Save as Text", use_container_width=True):
                        filepath = config.DATA_DIR / f"summary_{summary_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(summary)
                        st.success(f"Saved to {filepath}")

            else:
                st.error("Failed to generate summary")

        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            st.error(f"Error: {str(e)}")

st.markdown("---")

st.markdown("### All Summary Types")

tabs = st.tabs(list(config.SUMMARY_TYPES.keys()))

for tab, summary_type in zip(tabs, config.SUMMARY_TYPES.keys()):
    with tab:
        st.markdown(f"**{summary_type.replace('_', ' ').title()}**")
        st.markdown(config.SUMMARY_TYPES[summary_type])

        if st.button(f"Generate {summary_type.replace('_', ' ').title()}", key=f"btn_{summary_type}"):
            with st.spinner("Generating..."):
                summary_gen = get_summary_generator()
                summary = summary_gen.generate_summary(
                    st.session_state.transcript_clean,
                    summary_type,
                    0.7
                )
                if summary:
                    st.success("✅ Generated!")
                    st.text_area(
                        "Summary",
                        value=summary,
                        height=300,
                        disabled=True,
                        label_visibility="collapsed"
                    )
