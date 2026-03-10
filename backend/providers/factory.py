"""
Provider Factory

Returns the correct LLM provider instance based on configuration.
Easy to extend — add a new elif branch and import for each new backend.
"""

from __future__ import annotations

from backend.config import LLM_PROVIDER
from backend.providers.base import LLMProvider


def get_provider(provider_name: str | None = None) -> LLMProvider:
    """Instantiate and return the configured LLM provider."""
    name = (provider_name or LLM_PROVIDER).lower()

    if name == "openai":
        from backend.providers.openai_provider import OpenAIProvider

        return OpenAIProvider()

    # Future providers:
    # elif name == "anthropic": ...
    # elif name == "groq": ...
    # elif name == "ollama": ...

    raise ValueError(
        f"Unsupported LLM provider: '{name}'. "
        f"Supported providers: openai"
    )
