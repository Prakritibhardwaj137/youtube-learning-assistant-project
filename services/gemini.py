"""
Google Gemini API wrapper for YouLearn AI.
Handles all LLM operations using Gemini.
Falls back to Together AI and then OpenAI.

Also exposes get_langchain_chat_model() for use in LangChain LCEL chains.
"""

from typing import Optional
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI
from utils.logger import logger
import config


def get_langchain_chat_model() -> ChatGoogleGenerativeAI:
    """
    Return a LangChain-wrapped Gemini chat model for use in LCEL chains.
    Uses the same API key and model from config.
    """
    return ChatGoogleGenerativeAI(
        model=config.GEMINI_MODEL_NAME,
        google_api_key=config.GEMINI_API_KEY,
        temperature=config.DEFAULT_TEMPERATURE,
        max_output_tokens=config.MAX_OUTPUT_TOKENS,
    )


def get_fallback_service():
    """Get Together AI as fallback."""
    try:
        from services.together_ai import get_together_ai_service
        return get_together_ai_service()
    except Exception:
        return None


def get_openai_service():
    """Get OpenAI as second fallback."""
    try:
        from services.openai_service import get_openai_service
        return get_openai_service()
    except Exception:
        return None


class GeminiService:
    """Service for interacting with Google Gemini API."""

    def __init__(self):
        if not config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not set in environment variables")

        genai.configure(api_key=config.GEMINI_API_KEY)
        self.model_name = config.GEMINI_MODEL_NAME

        logger.info(f"Initialized Gemini with model: {self.model_name}")

    def generate_response(
        self,
        prompt: str,
        system_prompt: str = config.RAG_SYSTEM_PROMPT,
        temperature: float = config.DEFAULT_TEMPERATURE,
        max_tokens: int = config.MAX_OUTPUT_TOKENS,
    ) -> Optional[str]:

        try:

            model = genai.GenerativeModel(self.model_name)

            full_prompt = f"{system_prompt}\n\n{prompt}"

            response = model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                ),
            )

            if response.text:
                logger.info(
                    f"Generated response with {len(response.text)} characters"
                )
                return response.text

            logger.warning("Empty response from Gemini")
            return None

        except Exception as e:

            error_msg = str(e)

            if "429" in error_msg or "quota" in error_msg.lower():

                logger.warning(
                    "Gemini quota exceeded, trying Together AI fallback..."
                )

                together = get_fallback_service()

                if together:

                    response = together.generate_response(
                        prompt,
                        system_prompt,
                        temperature,
                        max_tokens,
                    )

                    if response:
                        logger.info("Response generated via Together AI")
                        return response

                logger.warning(
                    "Together AI failed, trying OpenAI..."
                )

                openai_service = get_openai_service()

                if openai_service:

                    response = openai_service.generate_response(
                        prompt,
                        system_prompt,
                        temperature,
                        max_tokens,
                    )

                    if response:
                        logger.info("Response generated via OpenAI")
                        return response

                logger.error("Gemini, Together AI and OpenAI all failed.")

                return (
                    "ERROR: All AI providers failed. "
                    "Please verify your API keys and model configuration."
                )

            logger.error(f"Gemini Error: {e}")

            return None

    def batch_generate(
        self,
        prompts: list[str],
        system_prompt: str = config.RAG_SYSTEM_PROMPT,
        temperature: float = config.DEFAULT_TEMPERATURE,
    ) -> list[Optional[str]]:

        results = []

        for prompt in prompts:

            response = self.generate_response(
                prompt,
                system_prompt,
                temperature,
            )

            results.append(response)

        return results

    def count_tokens(self, text: str) -> int:

        try:

            model = genai.GenerativeModel(self.model_name)

            response = model.count_tokens(text)

            return response.total_tokens

        except Exception as e:

            logger.error(f"Error counting tokens: {e}")

            return 0


def get_gemini_service() -> GeminiService:

    if not hasattr(get_gemini_service, "_instance"):
        get_gemini_service._instance = GeminiService()

    return get_gemini_service._instance
