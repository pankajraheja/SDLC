"""
Base LLM Provider

Abstract interface for calling language models. All agent stages should depend
on this interface rather than importing a specific SDK directly. This keeps
the agents provider-agnostic and makes it easy to swap or add backends.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Common interface for all LLM providers."""

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> str:
        """Send a prompt to the LLM and return the response text."""
