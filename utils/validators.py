"""
Input validation utilities for YouLearn AI.
"""

import re
from typing import Tuple
from urllib.parse import urlparse, parse_qs
from utils.logger import logger


def extract_youtube_id(url: str) -> Tuple[str | None, str | None]:
    """
    Extract YouTube video ID from various URL formats.

    Returns:
        Tuple of (video_id, error_message). One will be None.
    """
    url = url.strip()

    if not url:
        return None, "Please enter a YouTube URL."

    patterns = [
        r"(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]{11})",
        r"youtube\.com\/embed\/([a-zA-Z0-9_-]{11})",
        r"^([a-zA-Z0-9_-]{11})$",
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            video_id = match.group(1)
            logger.info(f"Extracted video ID: {video_id}")
            return video_id, None

    logger.warning(f"Invalid YouTube URL: {url}")
    return None, "Invalid YouTube URL. Please enter a valid YouTube link."


def validate_youtube_url(url: str) -> Tuple[bool, str]:
    """Validate if URL is a YouTube URL."""
    video_id, error = extract_youtube_id(url)
    return (video_id is not None, error or "Valid YouTube URL")


def validate_non_empty(text: str, field_name: str = "Input") -> Tuple[bool, str]:
    """Validate if text is not empty."""
    if not text or not text.strip():
        return False, f"{field_name} cannot be empty."
    return True, "Valid"


def validate_query(query: str, min_length: int = 3) -> Tuple[bool, str]:
    """Validate query for search or chat."""
    if not query or not query.strip():
        return False, "Query cannot be empty."
    if len(query.strip()) < min_length:
        return False, f"Query must be at least {min_length} characters."
    return True, "Valid"
