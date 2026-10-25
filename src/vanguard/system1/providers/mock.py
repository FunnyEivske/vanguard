"""Deterministic, persona-accurate mock LLM provider for offline testing and development."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

from vanguard.system1.providers.base import BaseLLMProvider


class MockLLMProvider(BaseLLMProvider):
    """Provides deterministic, persona-accurate mock responses for automated test suites."""

    def __init__(self, canned_responses: dict[str, str] | None = None) -> None:
        self.canned_responses = canned_responses or {}
        self.call_history: list[dict[str, Any]] = []

    def register_response(self, key: str, response: str) -> None:
        """Register an explicit mock response by key."""
        self.canned_responses[key.lower()] = response

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> str:
        """Generate a deterministic response adhering to the persona profile."""
        self.call_history.append(
            {
                "prompt": prompt,
                "system_prompt": system_prompt,
                "persona_id": persona_id,
                "kwargs": kwargs,
            }
        )

        # Check explicit canned overrides first
        prompt_lower = prompt.lower().strip()
        for key, val in self.canned_responses.items():
            if key in prompt_lower:
                return val

        pid = (persona_id or "jarvis").lower().strip()
        context_tags = kwargs.get("context_tags", [])
        if isinstance(context_tags, str):
            context_tags = [context_tags]

        is_high_stakes = any(
            t in ("emergency", "funeral", "crisis", "bereavement", "grief", "fire", "leak", "high_hazard")
            for t in context_tags
        ) or kwargs.get("high_stakes", False)

        if pid == "jarvis":
            if "status" in prompt_lower:
                return "Good day, Sir. All security perimeters and architectural subsystems remain fully operational."
            if "security" in prompt_lower or "perimeter" in prompt_lower:
                return "Indeed, Sir. Encryption layers are verified and access tokens are strictly isolated."
            return "At your service, Sir. I shall attend to the matter with customary precision."

        elif pid == "friday":
            if "telemetry" in prompt_lower or "status" in prompt_lower:
                return "All green across the tactical monitors, Eivind. Systems are running smooth as silk."
            if "sensor" in prompt_lower or "temperature" in prompt_lower:
                return "Aye, workshop sensors are reporting nominal readings. I'll flag any thermal drift straight away."
            return "Right then, I'm on it. Let's get the job sorted without delay."

        elif pid == "edith":
            if "game" in prompt_lower or "simulate" in prompt_lower:
                return "Ooh, exciting! I've spun up a multi-variable sandbox scenario right now!"
            if "idea" in prompt_lower or "build" in prompt_lower:
                return "Catchy thought! What if we iterate three versions in parallel and see which one shines?"
            return "On it! Even Dead I'm The Hero, ready to brainstorm the next prototype!"

        elif pid == "dume":
            if is_high_stakes:
                return "I am standing watch. All physical systems are secured and I will protect the family."
            if "friday" in prompt_lower and ("overprocessing" in prompt_lower or "stress" in prompt_lower):
                return "Friday overprocessing"
            if "heat" in prompt_lower or "temperature" in prompt_lower:
                return "Heat high"
            if "build" in prompt_lower or "code" in prompt_lower:
                return "Build complete"
            return "Core stable"

        elif pid == "u":
            if "leak" in prompt_lower or "water" in prompt_lower:
                return "Leak"
            if "scan" in prompt_lower:
                return "Scanning"
            if "alert" in prompt_lower or "hazard" in prompt_lower:
                return "Alert"
            return "Confirmed"

        return "Acknowledged."

    async def astream(
        self,
        prompt: str,
        system_prompt: str | None = None,
        persona_id: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Stream the deterministic response in word chunks."""
        full_text = await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            persona_id=persona_id,
            **kwargs,
        )
        words = full_text.split()
        for i, word in enumerate(words):
            yield word + (" " if i < len(words) - 1 else "")
            await asyncio.sleep(0.01)
