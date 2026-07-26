"""
Transcript search service for YouLearn AI.
Provides keyword search functionality with timestamp matching.
"""

from typing import Optional
import re
from utils.logger import logger


class TranscriptSearcher:
    """Search functionality for transcripts."""

    @staticmethod
    def search_keyword(transcript: str, keyword: str) -> list[dict]:
        """
        Search for a keyword in transcript.

        Args:
            transcript: Full transcript text
            keyword: Keyword to search for

        Returns:
            List of matching sentences with context
        """
        if not keyword or not keyword.strip():
            return []

        lines = transcript.split('\n')
        results = []
        keyword_lower = keyword.lower()

        for line_num, line in enumerate(lines):
            if keyword_lower in line.lower():
                match = {
                    "line_number": line_num,
                    "text": line.strip(),
                    "positions": [
                        m.start() for m in re.finditer(re.escape(keyword), line, re.IGNORECASE)
                    ]
                }
                results.append(match)

        logger.info(f"Found {len(results)} matches for keyword: {keyword}")
        return results

    @staticmethod
    def search_phrase(transcript: str, phrase: str) -> list[dict]:
        """
        Search for an exact phrase in transcript.

        Args:
            transcript: Full transcript text
            phrase: Phrase to search for

        Returns:
            List of matching sentences
        """
        if not phrase or not phrase.strip():
            return []

        sentences = re.split(r'(?<=[.!?])\s+', transcript)
        results = []

        for idx, sentence in enumerate(sentences):
            if phrase.lower() in sentence.lower():
                results.append({
                    "index": idx,
                    "text": sentence.strip()
                })

        logger.info(f"Found {len(results)} matches for phrase: {phrase}")
        return results

    @staticmethod
    def get_context_around_keyword(
        transcript: str,
        keyword: str,
        context_lines: int = 2
    ) -> list[dict]:
        """
        Get context around keyword matches.

        Args:
            transcript: Full transcript text
            keyword: Keyword to search for
            context_lines: Number of lines before/after to include

        Returns:
            List of matches with context
        """
        lines = transcript.split('\n')
        results = []
        keyword_lower = keyword.lower()

        for line_num, line in enumerate(lines):
            if keyword_lower in line.lower():
                start = max(0, line_num - context_lines)
                end = min(len(lines), line_num + context_lines + 1)

                context = '\n'.join(lines[start:end])
                results.append({
                    "line_number": line_num,
                    "matched_text": line.strip(),
                    "context": context
                })

        return results


def get_transcript_searcher() -> TranscriptSearcher:
    """Get transcript searcher instance."""
    if not hasattr(get_transcript_searcher, "_instance"):
        get_transcript_searcher._instance = TranscriptSearcher()
    return get_transcript_searcher._instance
