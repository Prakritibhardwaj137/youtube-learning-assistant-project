"""
Caching system to reduce API calls.
Stores generated content (summaries, quizzes, flashcards) on disk.
"""

import json
import hashlib
from pathlib import Path
from typing import Optional, Any
from utils.logger import logger
import config


class ContentCache:
    """Cache generated content to reduce API calls."""

    def __init__(self):
        """Initialize cache."""
        self.cache_dir = config.DATA_DIR / "cache"
        self.cache_dir.mkdir(exist_ok=True)

    def _get_cache_key(self, video_id: str, content_type: str, subtype: str = "") -> str:
        """Generate cache key from video_id and content type."""
        key = f"{video_id}_{content_type}_{subtype}"
        return hashlib.md5(key.encode()).hexdigest()

    def get(self, video_id: str, content_type: str, subtype: str = "") -> Optional[Any]:
        """
        Get cached content.

        Args:
            video_id: YouTube video ID
            content_type: Type of content (summary, quiz, flashcard)
            subtype: Specific type (e.g., 'detailed' for summary)

        Returns:
            Cached content or None
        """
        try:
            cache_key = self._get_cache_key(video_id, content_type, subtype)
            cache_file = self.cache_dir / f"{cache_key}.json"

            if cache_file.exists():
                with open(cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.info(f"Cache hit: {content_type}/{subtype}")
                return data.get('content')
        except Exception as e:
            logger.warning(f"Cache read error: {e}")
        return None

    def set(self, video_id: str, content_type: str, content: Any, subtype: str = "") -> bool:
        """
        Cache generated content.

        Args:
            video_id: YouTube video ID
            content_type: Type of content
            content: Content to cache
            subtype: Specific type

        Returns:
            True if successful
        """
        try:
            cache_key = self._get_cache_key(video_id, content_type, subtype)
            cache_file = self.cache_dir / f"{cache_key}.json"

            data = {'content': content}
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False)

            logger.info(f"Cached: {content_type}/{subtype}")
            return True
        except Exception as e:
            logger.error(f"Cache write error: {e}")
            return False

    def clear_video(self, video_id: str) -> bool:
        """Clear all cache for a video."""
        try:
            cache_key_prefix = hashlib.md5(f"{video_id}_".encode()).hexdigest()[:10]
            for cache_file in self.cache_dir.glob("*.json"):
                if cache_key_prefix in cache_file.name:
                    cache_file.unlink()
            logger.info(f"Cleared cache for video: {video_id}")
            return True
        except Exception as e:
            logger.error(f"Cache clear error: {e}")
            return False


def get_content_cache() -> ContentCache:
    """Get or create cache instance."""
    if not hasattr(get_content_cache, "_instance"):
        get_content_cache._instance = ContentCache()
    return get_content_cache._instance
