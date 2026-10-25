"""Factory for creating LLM providers according to environment and settings."""

from __future__ import annotations

import os

from vanguard.system1.providers.base import BaseLLMProvider
from vanguard.system1.providers.mock import MockLLMProvider
from vanguard.system1.providers.ollama import OllamaProvider


def get_llm_provider(
    provider_type: str | None = None,
    fallback_to_mock: bool = True,
) -> BaseLLMProvider:
    """Instantiate the configured LLM provider.

    Checks:
    1. Explicit provider_type argument
    2. LLM_PROVIDER environment variable ('ollama', 'mock')
    Defaults to 'mock' for safe deterministic offline operation.
    """
    chosen = (provider_type or os.environ.get("LLM_PROVIDER", "mock")).lower().strip()

    if chosen == "ollama":
        fallback = MockLLMProvider() if fallback_to_mock else None
        return OllamaProvider(fallback_provider=fallback)

    return MockLLMProvider()
