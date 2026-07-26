"""
OpenAI Service
Fallback provider after Gemini and Together AI.

Also exposes get_langchain_chat_model() for use in LangChain LCEL chains.
"""

from typing import Optional
from openai import OpenAI
from langchain_openai import ChatOpenAI
from utils.logger import logger
import config


def get_langchain_chat_model() -> ChatOpenAI:
    """
    Return a LangChain-wrapped OpenAI chat model for use in LCEL chains.
    Uses the same API key from config.
    """
    return ChatOpenAI(
        model="gpt-4.1-mini",
        api_key=config.OPENAI_API_KEY,
        temperature=config.DEFAULT_TEMPERATURE,
        max_tokens=config.MAX_OUTPUT_TOKENS,
    )


class OpenAIService:
    """Service for interacting with OpenAI."""

    def __init__(self):
        self.api_key = config.OPENAI_API_KEY

        if not self.api_key:
            logger.warning("OPENAI_API_KEY not configured")
            self.client = None
            return

        self.client = OpenAI(api_key=self.api_key)

        logger.info("Initialized OpenAI Service")

    def generate_response(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> Optional[str]:

        if self.client is None:
            return None

        try:

            messages = []

            if system_prompt:
                messages.append(
                    {
                        "role": "system",
                        "content": system_prompt,
                    }
                )

            messages.append(
                {
                    "role": "user",
                    "content": prompt,
                }
            )

            response = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            text = response.choices[0].message.content

            logger.info(
                f"Generated response via OpenAI ({len(text)} chars)"
            )

            return text

        except Exception as e:

            logger.error(f"OpenAI Error: {e}")

            return None


def get_openai_service():

    if not hasattr(get_openai_service, "_instance"):

        get_openai_service._instance = OpenAIService()

    return get_openai_service._instance
