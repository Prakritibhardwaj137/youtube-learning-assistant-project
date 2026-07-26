"""
Quiz generation service for YouLearn AI.
Generates various types of quiz questions from transcript content.
"""

from typing import Optional
import json
from services.gemini import get_gemini_service
from utils.logger import logger
from utils.cache import get_content_cache
import config


class QuizGenerator:
    """Generate quiz questions of different types from transcripts."""

    def __init__(self):
        """Initialize quiz generator."""
        self.gemini = get_gemini_service()
        self.cache = get_content_cache()

    def generate_mcq(
        self,
        transcript: str,
        num_questions: int = 5,
        difficulty: str = "Medium",
        video_id: str = "default",
    ) -> Optional[list[dict]]:
        """
        Generate multiple choice questions.

        Args:
            transcript: Full transcript text
            num_questions: Number of questions to generate
            difficulty: Difficulty level (Easy, Medium, Hard)
            video_id: Video ID for caching

        Returns:
            List of MCQ dictionaries or None
        """
        cache_key = f"mcq_{num_questions}_{difficulty}"
        cached = self.cache.get(video_id, "quiz", cache_key)
        if cached:
            logger.info(f"Using cached MCQ questions")
            return cached

        prompt = f"""Based on the following transcript, generate {num_questions} multiple choice questions at {difficulty} level.

TRANSCRIPT:
{transcript}

Generate the questions as a JSON array with this format:
[
  {{
    "question": "The question text",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": "Option A",
    "difficulty": "{difficulty}"
  }}
]

Provide ONLY the JSON array, no other text."""

        response = self.gemini.generate_response(
            prompt=prompt,
            system_prompt=config.QUIZ_SYSTEM_PROMPT,
            temperature=0.7,
            max_tokens=2000,
        )

        if response:
            try:
                questions = json.loads(response)
                self.cache.set(video_id, "quiz", questions, cache_key)
                logger.info(f"Generated {len(questions)} MCQ questions")
                return questions
            except json.JSONDecodeError:
                logger.error("Failed to parse MCQ JSON response")
                return None
        return None

    def generate_truefalse(
        self,
        transcript: str,
        num_questions: int = 5,
        difficulty: str = "Medium",
        video_id: str = "default",
    ) -> Optional[list[dict]]:
        """
        Generate true/false questions.

        Args:
            transcript: Full transcript text
            num_questions: Number of questions to generate
            difficulty: Difficulty level
            video_id: Video ID for caching

        Returns:
            List of True/False question dictionaries or None
        """
        cache_key = f"truefalse_{num_questions}_{difficulty}"
        cached = self.cache.get(video_id, "quiz", cache_key)
        if cached:
            logger.info(f"Using cached True/False questions")
            return cached
        prompt = f"""Based on the following transcript, generate {num_questions} true/false questions at {difficulty} level.

TRANSCRIPT:
{transcript}

Generate the questions as a JSON array with this format:
[
  {{
    "question": "The statement text",
    "answer": true,
    "difficulty": "{difficulty}"
  }}
]

Provide ONLY the JSON array, no other text."""

        response = self.gemini.generate_response(
            prompt=prompt,
            system_prompt=config.QUIZ_SYSTEM_PROMPT,
            temperature=0.7,
            max_tokens=1500,
        )

        if response:
            try:
                questions = json.loads(response)
                self.cache.set(video_id, "quiz", questions, cache_key)
                logger.info(f"Generated {len(questions)} True/False questions")
                return questions
            except json.JSONDecodeError:
                logger.error("Failed to parse True/False JSON response")
                return None
        return None

    def generate_fillblank(
        self,
        transcript: str,
        num_questions: int = 5,
        difficulty: str = "Medium",
        video_id: str = "default",
    ) -> Optional[list[dict]]:
        """
        Generate fill-in-the-blanks questions.

        Args:
            transcript: Full transcript text
            num_questions: Number of questions to generate
            difficulty: Difficulty level
            video_id: Video ID for caching

        Returns:
            List of fill-in-the-blank question dictionaries or None
        """
        cache_key = f"fillblank_{num_questions}_{difficulty}"
        cached = self.cache.get(video_id, "quiz", cache_key)
        if cached:
            logger.info(f"Using cached Fill-blank questions")
            return cached
        prompt = f"""Based on the following transcript, generate {num_questions} fill-in-the-blanks questions at {difficulty} level.

TRANSCRIPT:
{transcript}

Generate the questions as a JSON array with this format:
[
  {{
    "question": "The sentence with [BLANK] where the answer goes",
    "answer": "the correct word or phrase",
    "difficulty": "{difficulty}"
  }}
]

Provide ONLY the JSON array, no other text."""

        response = self.gemini.generate_response(
            prompt=prompt,
            system_prompt=config.QUIZ_SYSTEM_PROMPT,
            temperature=0.7,
            max_tokens=1500,
        )

        if response:
            try:
                questions = json.loads(response)
                self.cache.set(video_id, "quiz", questions, cache_key)
                logger.info(f"Generated {len(questions)} Fill-blank questions")
                return questions
            except json.JSONDecodeError:
                logger.error("Failed to parse Fill-blank JSON response")
                return None
        return None


def get_quiz_generator() -> QuizGenerator:
    """Get or create quiz generator instance."""
    if not hasattr(get_quiz_generator, "_instance"):
        get_quiz_generator._instance = QuizGenerator()
    return get_quiz_generator._instance
