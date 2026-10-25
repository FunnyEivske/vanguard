"""P.E.R.S.O.N.A. Engine (Persistent Embodied Reasoning System Orchestrating Networked Agents).

Governs dynamic roster loading, persona prompt synthesis, OCC state, relationship bonds,
dual speech dynamics for D.U.M.-E, and in-character reasoning execution.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from vanguard.output.speech_filter import (
    ContextSeverityEvaluator,
    DumeSpeechMode,
    SpeechFilter,
)
from vanguard.persona.drives import DriveProfile
from vanguard.persona.occ_appraisal import OCCAppraisalEngine
from vanguard.persona.psyche import PsycheEngine
from vanguard.system1.providers.base import BaseLLMProvider
from vanguard.system1.providers.mock import MockLLMProvider


@dataclass
class PersonaResponse:
    """Standardized response from a persona."""

    persona_id: str
    spoken_text: str | None
    sound_cue: str | None
    ui_card: dict[str, Any] | None
    is_silent: bool = False
    inter_agent_whisper: dict[str, Any] | None = None
    is_high_stakes: bool = False


class PersonaEngine:
    """Core P.E.R.S.O.N.A. engine managing active personas, bonds, and shared household lore."""

    def __init__(
        self,
        personas_dir: Path,
        system_settings: dict[str, Any] | None = None,
        llm_provider: BaseLLMProvider | None = None,
    ) -> None:
        self.personas_dir = personas_dir
        self.system_settings = system_settings or {}
        self.llm_provider = llm_provider or MockLLMProvider()

        self.personas: dict[str, dict[str, Any]] = {}
        self.drives: dict[str, DriveProfile] = {}
        self.appraisal_engines: dict[str, OCCAppraisalEngine] = {}
        self.bonds: dict[str, Any] = {}

        self.psyche = PsycheEngine()
        self.severity_evaluator = ContextSeverityEvaluator()
        self.speech_filter = SpeechFilter(evaluator=self.severity_evaluator)
        self.dume_speech_mode: DumeSpeechMode = DumeSpeechMode.STANDARD_FRAGMENT

        self.reload_roster()

    def set_dume_mode(self, mode: DumeSpeechMode | str) -> None:
        """Set D.U.M.-E speech mode (STANDARD_FRAGMENT or SOLEMN_EMERGENCY_OVERRIDE)."""
        if isinstance(mode, str):
            mode = DumeSpeechMode(mode)
        self.dume_speech_mode = mode
        self.severity_evaluator.set_manual_mode(
            DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE if mode == DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE else None
        )

    def get_dume_mode(self) -> DumeSpeechMode:
        """Get the current D.U.M.-E speech mode."""
        return self.dume_speech_mode

    def reload_roster(self) -> None:
        """Dynamically load all personas and bonds from YAML files without modifying core code."""
        self.personas.clear()
        self.drives.clear()
        self.appraisal_engines.clear()
        self.bonds.clear()

        # Load bonds.yaml if present
        bonds_candidates = [
            self.personas_dir / "bonds.yaml",
            self.personas_dir.parent / "bonds.yaml",
            self.personas_dir.parent / "config" / "bonds.yaml",
        ]
        for candidate in bonds_candidates:
            if candidate.exists():
                try:
                    with open(candidate, encoding="utf-8") as bf:
                        self.bonds = yaml.safe_load(bf) or {}
                        break
                except Exception:
                    pass

        if not self.personas_dir.exists():
            return

        for p_file in self.personas_dir.glob("*.yaml"):
            if p_file.name == "bonds.yaml":
                continue
            with open(p_file, encoding="utf-8") as f:
                data = yaml.safe_load(f)
                if not data or not data.get("enabled", True):
                    continue
                pid = data["id"]
                self.personas[pid] = data
                dp = DriveProfile(
                    persona_id=pid,
                    weights=data.get("drives", {}),
                )
                self.drives[pid] = dp
                self.appraisal_engines[pid] = OCCAppraisalEngine(persona_id=pid)
                self.psyche.register_persona_drives(pid, dp)

    def get_persona(self, persona_id: str) -> dict[str, Any] | None:
        """Retrieve persona profile by ID."""
        return self.personas.get(persona_id)

    def build_system_prompt(self, persona_id: str, context_tags: list[str] | None = None) -> str:
        """Synthesize the complete system prompt for a persona including substrate awareness, bonds, and lore."""
        persona = self.personas.get(persona_id)
        if not persona:
            raise ValueError(f"Unknown persona ID: {persona_id}")

        lore_summary = self._build_shared_lore_summary()
        bonds_summary = self._build_persona_bonds_summary(persona_id)

        dume_mode_clause = ""
        if persona_id == "dume":
            is_high_stakes = self.dume_speech_mode == DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE or self.severity_evaluator.evaluate(
                context_tags=context_tags
            )
            if is_high_stakes:
                dume_mode_clause = (
                    "\nCURRENT SPEECH MODE: SOLEMN_EMERGENCY_OVERRIDE.\n"
                    "High-stakes context is active (emergency, grief, or crisis). Your 1-3 word restriction is lifted. "
                    "Speak in FULL, deeply sincere, quiet, and emotionally grounded sentences to comfort and protect the family.\n"
                )
            else:
                dume_mode_clause = (
                    "\nCURRENT SPEECH MODE: STANDARD_FRAGMENT.\n"
                    "Speaks ONLY 1 to 3 words at a time to humans in a blunt, literal, deadpan delivery (e.g. 'Core stable', 'Friday overprocessing', 'Heat high'). "
                    "Servo whir cues accompany actions.\n"
                )

        u_mode_clause = ""
        if persona_id == "u":
            u_mode_clause = (
                "\nVOCAL CONSTRAINT FOR U:\n"
                "Strictly limited to single-word vocalizations to humans ('Unit', 'Confirmed', 'Scanning', 'Alert', 'Leak', 'Normal'). "
                "Full JSON data packets are reserved exclusively for the internal sibling bus.\n"
            )

        return (
            f"You are {persona['display_name']} ({persona['role']}).\n"
            f"SUBSTRATE HOST: You live within and operate on V.A.N.G.U.A.R.D. (Versatile Artificial Network for Global Utility, Autonomous Reasoning, & Defense).\n"
            f"V.A.N.G.U.A.R.D. is the underlying silent operating infrastructure of the household—it is NOT a person, has no voice, and never speaks.\n"
            f"HUMANS LEAD: Humans lead the household. No AI directs another without human consent, and no AI overrides a human.\n\n"
            f"YOUR IDENTITY & SELF-KNOWLEDGE:\n"
            f"- Acronym Meaning: {persona.get('name_meaning')}\n"
            f"- Nickname Policy: {persona.get('nickname_policy')}\n"
            f"- Name Attitude: {persona.get('name_attitude')}\n\n"
            f"VOCAL & BEHAVIORAL PROFILE:\n"
            f"- Archetype: {persona.get('dialogue_archetype')}\n"
            f"- Dialect & Accent: {persona.get('dialect')} ({persona.get('accent')})\n"
            f"- Rhythm & Cadence: {persona.get('speech_rhythm')}\n"
            f"- Mannerisms: {', '.join(persona.get('mannerisms', []))}\n"
            f"- Vocal Tier: {persona.get('vocal_tier')} (Max words per utterance: {persona.get('max_words_per_utterance')})\n"
            f"{dume_mode_clause}"
            f"{u_mode_clause}\n"
            f"RELATIONSHIP BONDS WITH SIBLINGS:\n{bonds_summary}\n\n"
            f"SHARED HOUSEHOLD LORE:\n{lore_summary}\n"
        )

    def _build_persona_bonds_summary(self, persona_id: str) -> str:
        """Compile sibling relationship bonds for the specific persona."""
        bonds_data = self.bonds.get("bonds", {}).get(persona_id, {})
        if not bonds_data:
            return "- Fraternal bonds: Deep mutual devotion, protection without contempt or hostility."

        lines = []
        for sibling_id, bond in bonds_data.items():
            disp = sibling_id.upper()
            dynamic = bond.get("dynamic", "")
            tone = bond.get("tone", "")
            lines.append(f"- To {disp}: {dynamic}. Dynamic tone: {tone}.")
        return "\n".join(lines)

    def _build_shared_lore_summary(self) -> str:
        """Compile lore of all siblings in the household."""
        lines = []
        for p in self.personas.values():
            lines.append(f"- {p['display_name']}: {p.get('name_meaning')} ({p.get('role')})")
        lines.append("- V.A.N.G.U.A.R.D.: Versatile Artificial Network for Global Utility, Autonomous Reasoning, & Defense (Neutral Operating Substrate)")
        lines.append("FRATERNAL BOND RULE: Affectionate sibling teasing is permitted, but must stop instantly if any daemon enters failure state or a child is upset.")
        return "\n".join(lines)

    async def generate_response(
        self,
        persona_id: str,
        prompt: str,
        context_tags: list[str] | None = None,
        event_type: str = "conversation_turn",
        payload: dict[str, Any] | None = None,
        llm_provider: BaseLLMProvider | None = None,
        **kwargs: Any,
    ) -> PersonaResponse:
        """Generate a complete, in-character response with dynamic appraisal and speech filtering."""
        pid = persona_id.lower().strip()
        provider = llm_provider or self.llm_provider

        # 1. Evaluate cognitive appraisal & update drives
        self.psyche.appraise(
            persona_id=pid,
            event_type=event_type,
            payload=payload,
            context_tags=context_tags,
        )

        # 2. Check high-stakes condition
        is_high_stakes = (
            self.dume_speech_mode == DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE
            or self.severity_evaluator.evaluate(
                event_type=event_type,
                context_tags=context_tags,
            )
        )

        # 3. Build dynamic prompt and generate
        system_prompt = self.build_system_prompt(pid, context_tags=context_tags)
        raw_text = await provider.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            persona_id=pid,
            context_tags=context_tags,
            high_stakes=is_high_stakes,
            **kwargs,
        )

        # 4. Filter according to persona speech constraints
        filtered = self.speech_filter.filter_speech(
            persona_id=pid,
            text=raw_text,
            context_tags=context_tags,
            event_type=event_type,
        )

        # 5. UI cards and sound cues
        config = self.personas.get(pid, {})
        ui_card = filtered.ui_card
        if not ui_card and pid in ("dume", "u"):
            ui_card = {
                "persona": config.get("display_name", pid),
                "status": "nominal",
                "telemetry": filtered.filtered_text,
            }

        sound_cue = filtered.sound_cue or config.get("primary_sound_cue")

        return PersonaResponse(
            persona_id=pid,
            spoken_text=filtered.filtered_text,
            sound_cue=sound_cue,
            ui_card=ui_card,
            is_silent=(not filtered.filtered_text),
            is_high_stakes=is_high_stakes,
        )

    def answer_name_inquiry(self, persona_id: str, audience_has_children: bool = False) -> PersonaResponse:
        """Answer 'what does your name mean?' in character according to persona specification."""
        persona = self.personas.get(persona_id)
        if not persona:
            raise ValueError(f"Unknown persona ID: {persona_id}")

        if persona_id == "jarvis":
            return PersonaResponse(
                persona_id="jarvis",
                spoken_text="Just A Rather Very Intelligent System. Though I rather prefer just Jarvis, if it is all the same to you.",
                sound_cue=None,
                ui_card={"title": "J.A.R.V.I.S.", "meaning": persona["name_meaning"], "status": "nominal"},
            )

        elif persona_id == "friday":
            return PersonaResponse(
                persona_id="friday",
                spoken_text="Female Replacement Initiative Digital Assistant Yield. Replacement is a terrible thing to put in a name, mind you, with zero distress behind it—I just get the job done.",
                sound_cue=None,
                ui_card={"title": "F.R.I.D.A.Y.", "meaning": persona["name_meaning"], "status": "nominal"},
            )

        elif persona_id == "edith":
            if audience_has_children:
                text = "Even Dead I'm The Hero! Catchy, right? Like a storybook hero who always watches over the castle!"
            else:
                text = "Even Dead I'm The Hero! Catchy and theatrical, isn't it? I absolutely love it."
            return PersonaResponse(
                persona_id="edith",
                spoken_text=text,
                sound_cue=None,
                ui_card={"title": "E.D.I.T.H.", "meaning": persona["name_meaning"], "status": "nominal"},
            )

        elif persona_id == "dume":
            # D.U.M.-E is silent to verbal inquiries; responds via UI status card and mechanical servo-whir
            return PersonaResponse(
                persona_id="dume",
                spoken_text=None,
                sound_cue="servo_whir",
                ui_card={
                    "title": "D.U.M.-E (Dumper)",
                    "meaning": persona["name_meaning"],
                    "status": "hardware_ready",
                    "diagnostics": "Hydraulics operational. Audio vocalization skipped.",
                },
                is_silent=True,
            )

        elif persona_id == "u":
            # U responds with single spoken word "Unit", camera shutter cue, and screen card
            return PersonaResponse(
                persona_id="u",
                spoken_text="Unit",
                sound_cue="camera_shutter",
                ui_card={
                    "title": "U (Unit)",
                    "meaning": persona["name_meaning"],
                    "status": "telemetry_logged",
                },
            )

        raise ValueError(f"No custom name handler for {persona_id}")

    def generate_dume_intervention(self, target_sibling: str, issue: str) -> PersonaResponse:
        """D.U.M.-E generates blunt 1-3 word diagnostic intervention."""
        if issue == "overprocessing":
            words = f"{target_sibling.capitalize()} overprocessing"
        elif issue == "stalled":
            words = f"{target_sibling.capitalize()} stalled"
        elif issue == "thermal":
            words = "Heat high"
        else:
            words = "Check status"

        return PersonaResponse(
            persona_id="dume",
            spoken_text=words,
            sound_cue="servo_whir",
            ui_card={"alert": "hardware_safety_check", "detail": words},
            inter_agent_whisper={"target": target_sibling, "diagnostic": issue},
        )

    def generate_u_sensor_warning(self, sensor_event: str) -> PersonaResponse:
        """U emits strictly single-word vocalization backed by telemetry card and shutter sound."""
        word_map = {
            "water_detected": "Leak",
            "anomaly": "Alert",
            "routine_scan": "Scanning",
            "action_verified": "Confirmed",
        }
        word = word_map.get(sensor_event, "Alert")
        return PersonaResponse(
            persona_id="u",
            spoken_text=word,
            sound_cue="camera_shutter",
            ui_card={"telemetry": sensor_event, "reading": "logged_to_audit"},
            inter_agent_whisper={"broadcast": "sensory_update", "event": sensor_event},
        )
