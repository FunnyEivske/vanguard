"""Gemini LLM Provider for high-speed cloud reasoning in V.A.N.G.U.A.R.D."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator
from typing import Any

from vanguard.system1.providers.base import BaseLLMProvider
from vanguard.system1.providers.mock import MockLLMProvider


class GeminiProvider(BaseLLMProvider):
    """Cloud provider connecting to Google Gemini (e.g., Gemini Flash)."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        fallback_provider: BaseLLMProvider | None = None,
    ) -> None:
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        raw_model = model or os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
        # Handle '2.8' typo by mapping to 'gemini-flash-latest' (Gemini 3.8 Flash)
        if "2.8" in raw_model:
            raw_model = "gemini-flash-latest"
        self.model = raw_model
        self.fallback_provider = fallback_provider or MockLLMProvider()
        self._client: Any = None

    def _get_client(self) -> Any:
        """Lazily initialize the google-genai Client."""
        if self._client is None and self.api_key:
            try:
                from google import genai

                self._client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"\n[Gemini Client Error]: Kunne ikke initialisere klienten: {e}")
                self._client = None
        return self._client

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> str:
        """Generate response text using Gemini Flash or fallback."""
        client = self._get_client()
        if client is None:
            return await self.fallback_provider.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                persona_id=persona_id,
                **kwargs,
            )

        loop = asyncio.get_running_loop()

        # Candidates to try in case a specific model name fails
        models_to_try = [self.model]
        for candidate in ("gemini-flash-latest", "gemini-3.8-flash", "gemini-2.5-flash"):
            if candidate not in models_to_try:
                models_to_try.append(candidate)

        def _call_gemini() -> str:
            from google.genai import types

            last_err: Exception | None = None
            for m in models_to_try:
                try:
                    config = types.GenerateContentConfig(
                        system_instruction=system_prompt if system_prompt else None,
                        temperature=0.7,
                    )
                    response = client.models.generate_content(
                        model=m,
                        contents=prompt,
                        config=config,
                    )
                    text = (response.text or "").strip()
                    if text:
                        return text
                except Exception as e:
                    last_err = e
                    continue

            if last_err:
                print(f"\n[Gemini API Feil]: {last_err}")
            return ""

        try:
            result = await loop.run_in_executor(None, _call_gemini)
            if result:
                return result
        except Exception as e:
            print(f"\n[Gemini Loop Feil]: {e}")

        # Fallback to mock
        return await self.fallback_provider.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            persona_id=persona_id,
            **kwargs,
        )

    async def astream(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Stream chunks from Gemini or fallback."""
        full_text = await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            persona_id=persona_id,
            **kwargs,
        )
        for word in full_text.split(" "):
            yield word + " "
            await asyncio.sleep(0.01)
