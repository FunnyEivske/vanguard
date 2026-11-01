"""Tests for GeminiProvider integration in V.A.N.G.U.A.R.D."""

import pytest

from vanguard.system1.providers.factory import get_llm_provider
from vanguard.system1.providers.gemini import GeminiProvider
from vanguard.system1.providers.mock import MockLLMProvider


@pytest.mark.asyncio
async def test_gemini_provider_fallback_to_mock() -> None:
    """Ensure GeminiProvider falls back cleanly to mock when no API key is provided."""
    gemini = GeminiProvider(
        api_key=None,
        fallback_provider=MockLLMProvider(),
    )
    resp = await gemini.generate(prompt="Check security", persona_id="jarvis")
    assert resp is not None
    assert len(resp) > 0


def test_factory_instantiates_gemini() -> None:
    """Ensure factory resolves 'gemini' and 'flash' to GeminiProvider."""
    provider1 = get_llm_provider("gemini")
    assert isinstance(provider1, GeminiProvider)

    provider2 = get_llm_provider("flash")
    assert isinstance(provider2, GeminiProvider)

