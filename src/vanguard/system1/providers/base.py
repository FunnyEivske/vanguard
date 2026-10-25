"""Abstract Base LLM Provider interface for V.A.N.G.U.A.R.D."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Any


class BaseLLMProvider(ABC):
    """Abstract interface for System 1 fast reasoning and generation providers."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> str:
        """Asynchronously generate a response text for a prompt."""

    @abstractmethod
    async def astream(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Asynchronously stream response tokens."""

    def generate_sync(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> str:
        """Synchronously generate a response text."""
        import asyncio

        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            # If in an active event loop, execute via task or thread pool
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor() as pool:
                return pool.submit(
                    asyncio.run,
                    self.generate(prompt, system_prompt=system_prompt, persona_id=persona_id, **kwargs),
                ).result()
        else:
            return asyncio.run(
                self.generate(prompt, system_prompt=system_prompt, persona_id=persona_id, **kwargs)
            )
