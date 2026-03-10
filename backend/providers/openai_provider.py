"""
OpenAI Provider

Concrete LLMProvider backed by the OpenAI chat completions API.
"""

from __future__ import annotations

from openai import AsyncOpenAI

from backend.config import LLM_API_KEY, LLM_MODEL
from backend.providers.base import LLMProvider


class OpenAIProvider(LLMProvider):
    """Calls OpenAI-compatible chat completion endpoints."""

    def __init__(
        self,
        api_key: str = LLM_API_KEY,
        model: str = LLM_MODEL,
    ) -> None:
        if not api_key:
            raise ValueError("LLM_API_KEY is not set")
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> str:
        """Send a chat completion request and return the assistant message."""
        response = await self._client.chat.completions.create(
            model=self._model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        choice = response.choices[0]
        return choice.message.content or ""
