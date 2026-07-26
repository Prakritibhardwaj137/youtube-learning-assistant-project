"""
Together AI service - Free alternative to Gemini.
No quota limits, completely free tier available.
"""

from typing import Optional
import requests
from utils.logger import logger
import config


class TogetherAIService:
    """Service for interacting with Together AI API."""

    def __init__(self, api_key: str = None):
        """Initialize Together AI service."""
        self.api_key = api_key or config.TOGETHER_AI_KEY
        self.base_url = "https://api.together.xyz/v1"
        self.model = "meta-llama/Llama-3.3-70B-Instruct-Turbo-Free"

        if not self.api_key:
            logger.warning("TOGETHER_AI_KEY not set")
        else:
            logger.info("Initialized Together AI service")

    def generate_response(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> Optional[str]:
        """
        Generate response using Together AI.

        Args:
            prompt: User prompt
            system_prompt: System instruction
            temperature: Sampling temperature
            max_tokens: Maximum tokens

        Returns:
            Generated text or None
        """
        if not self.api_key:
            logger.error("Together AI API key not configured")
            return None

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt

            payload = {
                "model": self.model,
                "messages": [
                    {"role": "user", "content": full_prompt}
                ],
                "temperature": temperature,
                "max_tokens": max_tokens,
                "top_p": 0.7,
                "top_k": 50,
                "repetition_penalty": 1,
                "stop": ["<|assistant|>", "<|user|>"]
            }

            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=headers,
                timeout=60
            )

            if response.status_code == 200:
                result = response.json()
                if result.get("choices") and len(result["choices"]) > 0:
                    text = result["choices"][0]["message"]["content"]
                    logger.info(f"Generated response via Together AI ({len(text)} chars)")
                    return text
                else:
                    logger.warning("Empty response from Together AI")
                    return None
            else:
                logger.error(f"Together AI error {response.status_code}: {response.text}")
                return None

        except Exception as e:
            logger.error(f"Error with Together AI: {e}")
            return None


def get_together_ai_service() -> TogetherAIService:
    """Get or create Together AI service instance."""
    if not hasattr(get_together_ai_service, "_instance"):
        get_together_ai_service._instance = TogetherAIService()
    return get_together_ai_service._instance
