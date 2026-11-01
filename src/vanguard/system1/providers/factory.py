"""Factory for creating LLM providers according to environment and settings."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

from vanguard.system1.providers.base import BaseLLMProvider
from vanguard.system1.providers.gemini import GeminiProvider
from vanguard.system1.providers.mock import MockLLMProvider
from vanguard.system1.providers.ollama import OllamaProvider


def _load_system_settings_llm() -> dict[str, Any]:
    """Helper to read LLM settings from system_settings.yaml if present."""
    try:
        # Resolve config/system_settings.yaml relative to repo root
        root = Path(__file__).resolve().parent.parent.parent.parent.parent
        settings_file = root / "config" / "system_settings.yaml"
        if settings_file.exists():
            with open(settings_file, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
                return data.get("llm", {})
    except Exception:
        pass
    return {}


def get_llm_provider(
    provider_type: str | None = None,
    fallback_to_mock: bool = True,
    model: str | None = None,
) -> BaseLLMProvider:
    """Instantiate the configured LLM provider.

    Checks:
    1. Explicit provider_type argument ('gemini', 'ollama', 'mock')
    2. LLM_PROVIDER environment variable ('gemini', 'ollama', 'mock')
    3. config/system_settings.yaml llm.provider
    4. If GEMINI_API_KEY is present and no provider is specified, defaults to 'gemini'
    Defaults to 'mock' for safe deterministic offline operation.
    """
    settings_llm = _load_system_settings_llm()
    env_provider = os.environ.get("LLM_PROVIDER")
    settings_provider = settings_llm.get("provider")

    if not provider_type and not env_provider and os.environ.get("GEMINI_API_KEY"):
        chosen = "gemini"
    else:
        chosen = (provider_type or env_provider or settings_provider or "mock").lower().strip()

    fallback = MockLLMProvider() if fallback_to_mock else None

    if chosen in ("gemini", "flash", "gemini-flash"):
        gemini_model = (
            model
            or os.environ.get("GEMINI_MODEL")
            or settings_llm.get("gemini", {}).get("model")
            or "gemini-flash-latest"
        )
        return GeminiProvider(model=gemini_model, fallback_provider=fallback)

    if chosen == "ollama":
        return OllamaProvider(fallback_provider=fallback)

    return MockLLMProvider()
