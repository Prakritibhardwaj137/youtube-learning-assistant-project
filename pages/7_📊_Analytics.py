"""
Analytics Page - Statistics and Visualizations
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from collections import Counter
import re
from services.transcript import get_transcript_stats
from utils.logger import logger

st.set_page_config(page_title="Analytics - YouLearn AI", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .analytics-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0;
        color: #000f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="analytics-header">
    <h1>📊 Analytics</h1>
    <p>Detailed statistics and visualizations of the video transcript</p>
</div>
""", unsafe_allow_html=True)

if "transcript" not in st.session_state or not st.session_state.transcript:
    st.warning("⚠️ Please fetch a transcript first on the Dashboard page")
    st.stop()

transcript = st.session_state.transcript_clean

st.markdown("### Transcript Statistics")

stats = get_transcript_stats(transcript)
chunks_count = len(transcript) // 1000

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📝 Total Characters", f"{stats['character_count']:,}")
with col2:
    st.metric("📚 Total Words", f"{stats['word_count']:,}")
with col3:
    st.metric("📄 Sentences", f"{stats['sentence_count']:,}")
with col4:
    st.metric("🧩 Chunks (~1000 chars)", f"{chunks_count}")

st.markdown("---")

st.markdown("### Text Analysis")

col1, col2 = st.columns(2)

with col1:
    words = transcript.split()
    word_freq = Counter(words)

    cleaned_words = [w.lower() for w in words if len(w) > 4 and w.isalpha()]
    word_freq_cleaned = Counter(cleaned_words)

    top_words = word_freq_cleaned.most_common(10)

    if top_words:
        words_list = [w[0] for w in top_words]
        counts_list = [w[1] for w in top_words]

        fig = go.Figure(data=[
            go.Bar(x=counts_list, y=words_list, orientation='h', marker_color='#667eea')
        ])
        fig.update_layout(
            title="Top 10 Most Common Words",
            xaxis_title="Frequency",
            yaxis_title="Words",
            height=400,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

with col2:
    sentences = [s.strip() for s in transcript.split('.') if s.strip()]
    sentence_lengths = [len(s.split()) for s in sentences]

    if sentence_lengths:
        avg_sentence_length = sum(sentence_lengths) / len(sentence_lengths)

        fig = go.Figure(data=[
            go.Histogram(x=sentence_lengths, nbinsx=20, marker_color='#764ba2')
        ])
        fig.update_layout(
            title=f"Sentence Length Distribution (Avg: {avg_sentence_length:.1f} words)",
            xaxis_title="Words per Sentence",
            yaxis_title="Frequency",
            height=400,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

st.markdown("### Content Breakdown")

col1, col2 = st.columns(2)

with col1:
    punctuation_counts = {
        '!': transcript.count('!'),
        '?': transcript.count('?'),
        '.': transcript.count('.'),
        ',': transcript.count(','),
    }

    fig = go.Figure(data=[
        go.Bar(x=list(punctuation_counts.keys()), y=list(punctuation_counts.values()), marker_color='#667eea')
    ])
    fig.update_layout(
        title="Punctuation Usage",
        xaxis_title="Punctuation",
        yaxis_title="Count",
        height=400,
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    segments = len(transcript) // 1000
    segment_data = {
        'Segments': [f'Part {i+1}' for i in range(min(segments, 10))],
        'Words': [len(transcript[i*1000:(i+1)*1000].split()) for i in range(min(segments, 10))]
    }

    fig = go.Figure(data=[
        go.Scatter(x=segment_data['Segments'], y=segment_data['Words'], mode='lines+markers', marker=dict(size=10, color='#764ba2'))
    ])
    fig.update_layout(
        title="Words per 1000-char Segment",
        xaxis_title="Segment",
        yaxis_title="Word Count",
        height=400,
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

st.markdown("### Learning Metrics")

col1, col2, col3 = st.columns(3)

with col1:
    reading_time = stats['word_count'] // 200
    st.metric("📖 Estimated Reading Time", f"{reading_time} minutes")

with col2:
    learning_time = stats['word_count'] // 100
    st.metric("🎓 Estimated Learning Time", f"{learning_time} minutes")

with col3:
    complexity = min(100, (stats['avg_word_length'] * 10))
    st.metric("📈 Text Complexity Score", f"{complexity:.0f}/100")

st.markdown("---")

st.markdown("### Data Export")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📊 Export Statistics as JSON", use_container_width=True):
        import json
        export_data = {
            "stats": stats,
            "chunks_count": chunks_count,
            "unique_words": len(word_freq_cleaned),
            "reading_time_minutes": reading_time,
        }
        st.download_button(
            label="📥 Download JSON",
            data=json.dumps(export_data, indent=2),
            file_name="analytics.json",
            mime="application/json"
        )

with col2:
    if st.button("📋 Export Transcript", use_container_width=True):
        st.download_button(
            label="📥 Download TXT",
            data=transcript,
            file_name="transcript.txt",
            mime="text/plain"
        )

with col3:
    if st.button("📄 Export as Markdown", use_container_width=True):
        markdown_content = f"# Transcript\n\n{transcript}"
        st.download_button(
            label="📥 Download MD",
            data=markdown_content,
            file_name="transcript.md",
            mime="text/markdown"
        )
