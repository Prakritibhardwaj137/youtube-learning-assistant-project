"""
YouTube transcript extraction service.
Handles fetching and processing transcripts from YouTube videos.
"""

from typing import Tuple
import re
from youtube_transcript_api import YouTubeTranscriptApi
from utils.logger import logger
from utils.validators import extract_youtube_id


def fetch_transcript(url: str) -> Tuple[str | None, str | None]:
    """
    Fetch transcript from a YouTube video.

    Args:
        url: YouTube URL or video ID

    Returns:
        Tuple of (transcript_text, error_message). One will be None.
    """
    try:
        video_id, error = extract_youtube_id(url)
        if not video_id:
            return None, error

        logger.info(f"Fetching transcript for video: {video_id}")

        # Create API instance
        api = YouTubeTranscriptApi()
        transcript_dict = None

        try:
            # Try to get English transcript
            transcript_dict = api.fetch(video_id, languages=['en'])
            logger.info("Got English transcript")

        except Exception as e:
            logger.warning(f"English transcript not available: {str(e)[:60]}")

            # Try to list all available transcripts
            try:
                transcript_list = api.list(video_id)

                # Try to get the first available transcript and translate/use it
                first_transcript = None
                for transcript in transcript_list:
                    first_transcript = transcript
                    break

                if first_transcript:
                    lang_code = first_transcript.language_code
                    logger.info(f"Found {lang_code} transcript")

                    try:
                        # Try to translate to English
                        logger.info(f"Translating {lang_code} to English...")
                        transcript_dict = first_transcript.translate('en')
                        logger.info("Translation successful")
                    except Exception as trans_error:
                        # Fallback: use the transcript as-is
                        logger.warning(f"Could not translate ({trans_error}), using {lang_code} as-is")
                        transcript_dict = api.fetch(video_id, languages=[lang_code])

                else:
                    return None, "No transcript available. This video might not have captions enabled."

            except Exception as e2:
                logger.error(f"Could not fetch any transcript: {e2}")
                return None, "Could not access transcript. Video might be private or not have captions."

        if not transcript_dict:
            return None, "Transcript is empty."

        # Convert transcript to text
        try:
            # Always use to_raw_data() if available
            if hasattr(transcript_dict, 'to_raw_data'):
                raw_data = transcript_dict.to_raw_data()
                full_transcript = ' '.join([item.get('text', '') if isinstance(item, dict) else item.text for item in raw_data])
            elif isinstance(transcript_dict, list):
                # If it's already a list (shouldn't happen, but just in case)
                full_transcript = ' '.join([item.get('text', '') if isinstance(item, dict) else str(item) for item in transcript_dict])
            else:
                # Last resort: try to get snippets attribute
                if hasattr(transcript_dict, 'snippets'):
                    full_transcript = ' '.join([snippet.text for snippet in transcript_dict.snippets])
                else:
                    return None, "Could not parse transcript format."
        except Exception as e:
            logger.error(f"Error converting transcript: {e}", exc_info=True)
            return None, f"Error processing transcript: {str(e)[:60]}"

        full_transcript = full_transcript.strip()

        if not full_transcript or len(full_transcript) < 10:
            return None, "Transcript is empty. Try a different video."

        logger.info(f"Successfully fetched transcript. Length: {len(full_transcript)} chars")
        return full_transcript, None

    except Exception as e:
        logger.error(f"Unexpected error fetching transcript: {e}", exc_info=True)
        return None, f"Error: {str(e)[:80]}"


def clean_transcript(text: str) -> str:
    """
    Clean and normalize transcript text.

    Args:
        text: Raw transcript text

    Returns:
        Cleaned transcript text
    """
    text = re.sub(r'\n{2,}', '\n', text)
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def get_transcript_stats(text: str) -> dict:
    """
    Calculate statistics about the transcript.

    Args:
        text: Transcript text

    Returns:
        Dictionary with transcript statistics
    """
    words = text.split()
    sentences = text.split('.')

    return {
        "character_count": len(text),
        "word_count": len(words),
        "sentence_count": len([s for s in sentences if s.strip()]),
        "avg_word_length": sum(len(w) for w in words) / len(words) if words else 0,
    }
