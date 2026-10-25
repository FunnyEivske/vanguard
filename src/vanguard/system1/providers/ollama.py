"""Ollama LLM Provider for local inference in V.A.N.G.U.A.R.D."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from collections.abc import AsyncIterator
from typing import Any

from vanguard.system1.providers.base import BaseLLMProvider
from vanguard.system1.providers.mock import MockLLMProvider


class OllamaProvider(BaseLLMProvider):
    """Local inference provider connecting to Ollama HTTP API."""

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float = 30.0,
        fallback_provider: BaseLLMProvider | None = None,
    ) -> None:
        self.base_url = (base_url or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.model = model or os.environ.get("OLLAMA_MODEL", "llama3")
        self.timeout = timeout
        self.fallback_provider = fallback_provider or MockLLMProvider()

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> str:
        """Call Ollama /api/generate or fallback to mock provider."""
        import asyncio

        loop = asyncio.get_running_loop()

        def _do_request() -> str:
            url = f"{self.base_url}/api/generate"
            payload = {
                "model": self.model,
                "prompt": prompt,
                "system": system_prompt or "",
                "stream": False,
            }
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    if resp.status == 200:
                        body = json.loads(resp.read().decode("utf-8"))
                        return body.get("response", "").strip()
            except (urllib.error.URLError, TimeoutError, OSError):
                # Fallback to mock provider on network/connection failure
                pass
            return ""

        result = await loop.run_in_executor(None, _do_request)
        if result:
            return result

        # Graceful fallback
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
        """Stream chunks from Ollama /api/generate or fallback."""
        import asyncio

        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt or "",
            "stream": True,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        loop = asyncio.get_running_loop()

        try:
            resp = await loop.run_in_executor(None, lambda: urllib.request.urlopen(req, timeout=self.timeout))
            try:
                while True:
                    line = await loop.run_in_executor(None, resp.readline)
                    if not line:
                        break
                    chunk_obj = json.loads(line.decode("utf-8"))
                    chunk_text = chunk_obj.get("response", "")
                    if chunk_text:
                        yield chunk_text
                    if chunk_obj.get("done", False):
                        break
                return
            finally:
                resp.close()
        except (urllib.error.URLError, TimeoutError, OSError):
            # Stream from fallback provider
            async for chunk in self.fallback_provider.astream(
                prompt=prompt,
                system_prompt=system_prompt,
                persona_id=persona_id,
                **kwargs,
            ):
                yield chunk
