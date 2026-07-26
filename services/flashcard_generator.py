"""
Flashcard generation service for YouLearn AI.
Generates Q&A flashcards from transcript content.
"""

from typing import Optional
import json
from services.gemini import get_gemini_service
from utils.logger import logger
from utils.cache import get_content_cache
import config


class FlashcardGenerator:
    """Generate flashcards from transcripts."""

    def __init__(self):
        """Initialize flashcard generator."""
        self.gemini = get_gemini_service()
        self.cache = get_content_cache()

    def generate_flashcards(
        self,
        transcript: str,
        num_cards: int = 10,
        video_id: str = "default",
    ) -> Optional[list[dict]]:
        """
        Generate flashcards from transcript.

        Args:
            transcript: Full transcript text
            num_cards: Number of flashcards to generate
            video_id: Video ID for caching

        Returns:
            List of flashcard dictionaries or None
        """
        cache_key = f"flashcards_{num_cards}"
        cached = self.cache.get(video_id, "flashcard", cache_key)
        if cached:
            logger.info(f"Using cached flashcards")
            return cached

        prompt = f"""Based on the following transcript, generate {num_cards} flashcards for studying.
Each flashcard should be a question-answer pair that tests understanding of the content.

TRANSCRIPT:
{transcript}

Generate the flashcards as a JSON array with this format:
[
  {{
    "question": "The question on the front",
    "answer": "The answer on the back"
  }}
]

Ensure questions are clear and answerable from the transcript.
Provide ONLY the JSON array, no other text."""

        response = self.gemini.generate_response(
            prompt=prompt,
            system_prompt=config.FLASHCARD_SYSTEM_PROMPT,
            temperature=0.6,
            max_tokens=2000,
        )

        if response:
            try:
                flashcards = json.loads(response)
                self.cache.set(video_id, "flashcard", flashcards, cache_key)
                logger.info(f"Generated {len(flashcards)} flashcards")
                return flashcards
            except json.JSONDecodeError:
                logger.error("Failed to parse flashcards JSON response")
                return None
        return None

    def generate_topic_flashcards(
        self,
        transcript: str,
        topic: str,
        num_cards: int = 10,
    ) -> Optional[list[dict]]:
        """
        Generate flashcards focused on a specific topic.

        Args:
            transcript: Full transcript text
            topic: Topic to focus on
            num_cards: Number of flashcards to generate

        Returns:
            List of flashcard dictionaries or None
        """
        prompt = f"""Based on the following transcript, generate {num_cards} flashcards specifically about "{topic}".

TRANSCRIPT:
{transcript}

Focus only on content related to {topic}.

Generate the flashcards as a JSON array with this format:
[
  {{
    "question": "The question on the front",
    "answer": "The answer on the back"
  }}
]

Provide ONLY the JSON array, no other text."""

        response = self.gemini.generate_response(
            prompt=prompt,
            system_prompt=config.FLASHCARD_SYSTEM_PROMPT,
            temperature=0.6,
            max_tokens=2000,
        )

        if response:
            try:
                flashcards = json.loads(response)
                logger.info(f"Generated {len(flashcards)} flashcards for topic: {topic}")
                return flashcards
            except json.JSONDecodeError:
                logger.error("Failed to parse topic flashcards JSON response")
                return None
        return None


def get_flashcard_generator() -> FlashcardGenerator:
    """Get or create flashcard generator instance."""
    if not hasattr(get_flashcard_generator, "_instance"):
        get_flashcard_generator._instance = FlashcardGenerator()
    return get_flashcard_generator._instance
