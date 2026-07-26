"""
Summary generation service for YouLearn AI.
Generates various types of summaries from transcript content.
"""

from typing import Optional
from services.gemini import get_gemini_service
from utils.logger import logger
from utils.cache import get_content_cache
import config


class SummaryGenerator:
    """Generate summaries of different types from transcripts."""

    def __init__(self):
        """Initialize summary generator."""
        self.gemini = get_gemini_service()
        self.summary_types = config.SUMMARY_TYPES
        self.cache = get_content_cache()

    def generate_summary(
        self,
        transcript: str,
        summary_type: str = "detailed",
        temperature: float = 0.7,
        video_id: str = "default",
    ) -> Optional[str]:
        """
        Generate a summary of specified type.

        Args:
            transcript: Full transcript text
            summary_type: Type of summary
            temperature: LLM temperature
            video_id: Video ID for caching

        Returns:
            Generated summary or None
        """
        if summary_type not in self.summary_types:
            logger.warning(f"Unknown summary type: {summary_type}")
            return None

        # Check cache first
        cached = self.cache.get(video_id, "summary", summary_type)
        if cached:
            logger.info(f"Using cached {summary_type} summary")
            return cached

        prompt = f"""Based on the following transcript, {self.summary_types.get(summary_type, "provide a summary")}.

TRANSCRIPT:
{transcript}

Please provide the {summary_type} summary now:"""

        response = self.gemini.generate_response(
            prompt=prompt,
            system_prompt=config.SUMMARY_SYSTEM_PROMPT,
            temperature=temperature,
            max_tokens=2000,
        )

        if response:
            self.cache.set(video_id, "summary", response, summary_type)
            logger.info(f"Generated {summary_type} summary")
        return response

    def generate_all_summaries(
        self,
        transcript: str,
    ) -> dict[str, Optional[str]]:
        """
        Generate all summary types at once.

        Args:
            transcript: Full transcript text

        Returns:
            Dictionary mapping summary type to generated summary
        """
        summaries = {}
        for summary_type in self.summary_types.keys():
            summaries[summary_type] = self.generate_summary(transcript, summary_type)
        return summaries


def get_summary_generator() -> SummaryGenerator:
    """Get or create summary generator instance."""
    if not hasattr(get_summary_generator, "_instance"):
        get_summary_generator._instance = SummaryGenerator()
    return get_summary_generator._instance
