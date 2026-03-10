"""
Base Agent

Stage-specific agents should inherit from this class. It initialises the
LLM provider and exposes shared helpers so concrete agents stay focused
on prompt construction and output validation.
"""

from __future__ import annotations

import json

from backend.providers.base import LLMProvider
from backend.providers.factory import get_provider


class BaseAgent:
    """Common base for all SDLC pipeline agents."""

    def __init__(self, provider: LLMProvider | None = None) -> None:
        self._provider = provider or get_provider()

    @staticmethod
    def _parse_json(text: str) -> dict:
        """Parse an LLM response string as JSON.

        Strips markdown code fences if the model included them, then
        attempts a strict JSON parse. Raises ValueError with context
        on failure.
        """
        cleaned = text.strip()

        # Strip ```json ... ``` fences the model may add despite instructions
        if cleaned.startswith("```"):
            first_newline = cleaned.index("\n")
            cleaned = cleaned[first_newline + 1 :]
        if cleaned.endswith("```"):
            cleaned = cleaned[: -3]
        cleaned = cleaned.strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"LLM response is not valid JSON: {exc}\n"
                f"Raw response (first 500 chars): {text[:500]}"
            ) from exc
