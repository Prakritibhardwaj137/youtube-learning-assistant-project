"""
Configuration module for YouLearn AI application.
Loads environment variables and defines application constants.
"""

import os
from typing import Final
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# API Configuration
GEMINI_API_KEY: Final[str] = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL_NAME: Final[str] = os.getenv("GEMINI_MODEL_NAME", "gemini-2.0-flash")
TOGETHER_AI_KEY: Final[str] = os.getenv("TOGETHER_AI_KEY", "")
OPENAI_API_KEY: Final[str] = os.getenv("OPENAI_API_KEY", "")

# RAG Configuration
RAG_CHUNK_SIZE: Final[int] = int(os.getenv("RAG_CHUNK_SIZE", "1000"))
RAG_CHUNK_OVERLAP: Final[int] = int(os.getenv("RAG_CHUNK_OVERLAP", "200"))
RAG_TOP_K: Final[int] = int(os.getenv("RAG_TOP_K", "5"))

# Embedding Model
EMBEDDING_MODEL: Final[str] = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# LLM Parameters
DEFAULT_TEMPERATURE: Final[float] = float(os.getenv("DEFAULT_TEMPERATURE", "0.7"))
MAX_OUTPUT_TOKENS: Final[int] = int(os.getenv("MAX_OUTPUT_TOKENS", "2048"))

# Paths
BASE_DIR: Final[Path] = Path(__file__).parent
DATA_DIR: Final[Path] = BASE_DIR / "data"
EXPORTS_DIR: Final[Path] = BASE_DIR / "exports"
HISTORY_DIR: Final[Path] = BASE_DIR / "history"
VECTOR_DB_DIR: Final[Path] = BASE_DIR / "vector_db"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
EXPORTS_DIR.mkdir(exist_ok=True)
HISTORY_DIR.mkdir(exist_ok=True)
VECTOR_DB_DIR.mkdir(exist_ok=True)

# UI Configuration
PAGE_TITLE: Final[str] = "YouLearn AI - Intelligent YouTube Learning Assistant"
PAGE_ICON: Final[str] = "🎓"
LAYOUT: Final[str] = "wide"

# Summary Types
SUMMARY_TYPES: Final[dict] = {
    "short": "Provide a concise 2-3 paragraph summary",
    "detailed": "Provide a comprehensive multi-paragraph summary with all key points",
    "bullet": "Provide summary as bullet points, max 10 points",
    "exam_notes": "Provide exam-style notes suitable for exam preparation",
    "interview_notes": "Provide interview-style notes highlighting important concepts",
    "revision_notes": "Provide revision notes with key concepts highlighted",
}

# Quiz Types
QUIZ_TYPES: Final[list] = ["MCQ (Multiple Choice)", "True/False", "Fill in the Blanks"]
DIFFICULTY_LEVELS: Final[list] = ["Easy", "Medium", "Hard"]

# System Prompts
RAG_SYSTEM_PROMPT: Final[str] = """You are an AI assistant helping users learn from YouTube videos.
Your role is to answer questions ONLY using the provided transcript context.
If information is not available in the transcript, explicitly state: "I couldn't find this information inside the uploaded video."
Never hallucinate or make up information.
Always cite the relevant parts of the transcript when answering.
Be helpful, clear, and educational in your responses."""

SUMMARY_SYSTEM_PROMPT: Final[str] = """You are an expert at summarizing educational video content.
Create summaries ONLY from the provided transcript.
Focus on key learning points, concepts, and important details.
Do not add information from outside the transcript.
Be clear, structured, and educational."""

QUIZ_SYSTEM_PROMPT: Final[str] = """You are an expert educational assessment designer.
Create quiz questions ONLY from the provided transcript.
Ensure questions are clear, fair, and test understanding.
Provide diverse question types and difficulty levels.
Format questions clearly with options for multiple choice questions."""

FLASHCARD_SYSTEM_PROMPT: Final[str] = """You are an expert at creating flashcard content for learning.
Generate question-answer pairs ONLY from the provided transcript.
Questions should be clear and answerable from the content.
Answers should be concise but comprehensive.
Focus on key concepts and important details."""

# Logging
LOG_LEVEL: Final[str] = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE: Final[Path] = BASE_DIR / "youlearn_ai.log"
