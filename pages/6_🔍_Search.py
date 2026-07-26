"""
Search Page - Transcript Search Interface
"""

import streamlit as st
from services.search import get_transcript_searcher
from utils.validators import validate_query
from utils.logger import logger

st.set_page_config(page_title="Search - YouLearn AI", page_icon="🔍", layout="wide")

st.markdown("""
<style>
    .search-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .result-box {
        background-color: #f0;
        color: #000f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    .highlight {
        background-color: #ff;
        color: #000f3cd;
        padding: 0.1rem 0.3rem;
        border-radius: 3px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="search-header">
    <h1>🔍 Transcript Search</h1>
    <p>Find specific information in the video transcript</p>
</div>
""", unsafe_allow_html=True)

if "transcript" not in st.session_state or not st.session_state.transcript:
    st.warning("⚠️ Please fetch a transcript first on the Dashboard page")
    st.stop()

st.markdown("### Search Configuration")

col1, col2 = st.columns([0.7, 0.3])

with col1:
    search_type = st.radio(
        "Search Type",
        options=["Keyword Search", "Phrase Search", "Context Search"],
        horizontal=True,
        label_visibility="collapsed"
    )

with col2:
    context_lines = st.slider("Context Lines", 0, 5, 2, label_visibility="collapsed") if "Context" in search_type else 0

st.markdown("---")

col1, col2 = st.columns([0.85, 0.15])

with col1:
    search_query = st.text_input(
        "Search query",
        placeholder="Enter keyword or phrase...",
        label_visibility="collapsed"
    )

with col2:
    search_button = st.button("Search 🔎", use_container_width=True)

if search_button and search_query:
    is_valid, error_msg = validate_query(search_query, min_length=2)

    if not is_valid:
        st.error(error_msg)
    else:
        with st.spinner("⏳ Searching transcript..."):
            try:
                searcher = get_transcript_searcher()

                if "Keyword" in search_type:
                    results = searcher.search_keyword(
                        st.session_state.transcript_clean,
                        search_query
                    )
                elif "Phrase" in search_type:
                    results = searcher.search_phrase(
                        st.session_state.transcript_clean,
                        search_query
                    )
                else:
                    results = searcher.get_context_around_keyword(
                        st.session_state.transcript_clean,
                        search_query,
                        context_lines
                    )

                st.markdown("---")
                st.markdown(f"### Search Results ({len(results)} found)")

                if results:
                    for i, result in enumerate(results, 1):
                        with st.expander(f"Result {i}"):
                            if "context" in result:
                                st.markdown("**Context:**")
                                st.text(result["context"])
                            else:
                                st.markdown("**Matched Text:**")
                                st.text(result.get("text", ""))

                            if "line_number" in result:
                                st.caption(f"Line: {result['line_number']}")

                    logger.info(f"Found {len(results)} results for query: {search_query}")
                else:
                    st.info("No results found")

            except Exception as e:
                logger.error(f"Error searching: {e}")
                st.error(f"Error: {str(e)}")

st.markdown("---")
st.markdown("### Search Tips")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    **Keyword Search**
    - Finds lines containing the keyword
    - Case-insensitive
    - Shows all occurrences
    """)

with col2:
    st.markdown("""
    **Phrase Search**
    - Finds complete sentence matches
    - More specific results
    - Good for exact quotes
    """)

st.markdown("---")

if "transcript" in st.session_state:
    stats = {
        "words": len(st.session_state.transcript_clean.split()),
        "chars": len(st.session_state.transcript_clean),
        "lines": len(st.session_state.transcript_clean.split('\n'))
    }

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("📝 Total Words", f"{stats['words']:,}")
    with col2:
        st.metric("📄 Characters", f"{stats['chars']:,}")
    with col3:
        st.metric("📋 Lines", f"{stats['lines']:,}")
