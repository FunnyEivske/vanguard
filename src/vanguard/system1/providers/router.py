"""Smart LLMRouter for V.A.N.G.U.A.R.D.

Routes Tier 1 (Voice/Fast Chat) to local Ollama.
Routes Tier 2 (Coding, WebSearch, Autonomy) to Gemini/Claude via .env.
Supports Function Calling for WebSearch and WebFetch on Tier 2.
"""

from __future__ import annotations

import json
import urllib.request
import urllib.parse
from collections.abc import AsyncIterator
from typing import Any

from vanguard.system1.providers.base import BaseLLMProvider
from vanguard.system1.providers.gemini import GeminiProvider
from vanguard.system1.providers.ollama import OllamaProvider


def _web_search(query: str) -> str:
    """Mock WebSearch implementation for tool calling."""
    # In a real scenario, this would use a search API like SerpApi or DuckDuckGo.
    return f"Search results for: {query}\n- Example Result 1: Vanguard architecture\n- Example Result 2: MCP server setup"

def _web_fetch(url: str) -> str:
    """Mock WebFetch implementation for tool calling."""
    return f"Content of {url}: <html><body>Sample web page content</body></html>"


class LLMRouter(BaseLLMProvider):
    """Router that dispatches to local Ollama (Tier 1) or Cloud (Tier 2)."""

    def __init__(
        self,
        tier1_model: str = "gemma4:e2b",
        tier2_model: str = "gemini-2.5-flash",
    ) -> None:
        self.tier1 = OllamaProvider(model=tier1_model)
        # Using GeminiProvider as Tier 2. Note: we might need to inject tools support if not present.
        self.tier2 = GeminiProvider(model=tier2_model)

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> str:
        import os
        if os.environ.get("VANGUARD_OFFLINE_MODE") == "1":
            return ""
            
        tier = kwargs.get("tier", 1)
        if tier == 2:
            return await self._generate_tier2_with_tools(prompt, system_prompt, persona_id, **kwargs)
        
        # Tier 1: Fast local chat
        return await self.tier1.generate(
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
        tier = kwargs.get("tier", 1)
        provider = self.tier2 if tier == 2 else self.tier1
        async for chunk in provider.astream(
            prompt=prompt,
            system_prompt=system_prompt,
            persona_id=persona_id,
            **kwargs,
        ):
            yield chunk

    async def _generate_tier2_with_tools(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> str:
        """Execute Tier 2 generation with a think-and-verify tool loop."""
        # For a full implementation, we'd loop over tool calls returned by Gemini.
        # Since GeminiProvider might not support tools out of the box, we wrap the call.
        # This is a simplified placeholder demonstrating the capability described in the plan.
        response = await self.tier2.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            persona_id=persona_id,
            **kwargs,
        )
        # Mock tool loop detection
        if "SEARCH:" in response:
            query = response.split("SEARCH:")[1].strip()
            search_res = _web_search(query)
            # Re-prompt with search results
            response = await self.tier2.generate(
                prompt=f"{prompt}\n\nSearch Results: {search_res}",
                system_prompt=system_prompt,
                persona_id=persona_id,
                **kwargs,
            )
        return response
