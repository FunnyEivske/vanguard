"""Comprehensive tests for functional runtime implementation.

Verifies:
1. Provider layer (MockLLMProvider and Ollama fallback)
2. Speech tier enforcers (D.U.M.-E dual speech mode, high-stakes override, U single word)
3. P.E.R.S.O.N.A. engine dynamic prompt synthesis with bonds injection
4. P.S.Y.C.H.E. engine dynamic numerical drive updates
5. ConversationManager multi-agent turn taking, isolated working memory, and peer whispers
"""

from pathlib import Path

import pytest

from vanguard.core.conversation import ConversationManager
from vanguard.core.event_bus import EventBus
from vanguard.core.floor_manager import FloorManager
from vanguard.memory.manager import ThreeTierMemoryManager
from vanguard.output.speech_filter import (
    ContextSeverityEvaluator,
    DumeSpeechMode,
    SpeechFilter,
)
from vanguard.output.tts_dispatch import TTSDispatcher
from vanguard.persona.engine import PersonaEngine
from vanguard.persona.psyche import PsycheEngine
from vanguard.senses.name_spotting import NameSpotter
from vanguard.system1.providers.factory import get_llm_provider
from vanguard.system1.providers.mock import MockLLMProvider
from vanguard.system1.providers.ollama import OllamaProvider


@pytest.mark.asyncio
async def test_mock_llm_provider_all_five_personas() -> None:
    """Ensure MockLLMProvider produces deterministic, archetype-aligned text for all 5 siblings."""
    provider = MockLLMProvider()

    # Jarvis: British gentleman, dry wit
    jarvis_resp = await provider.generate(prompt="What is our security status?", persona_id="jarvis")
    assert "Sir" in jarvis_resp or "security" in jarvis_resp.lower()

    # Friday: Scottish pragmatic tactical
    friday_resp = await provider.generate(prompt="Status report please", persona_id="friday")
    assert "telemetry" in friday_resp.lower() or "smooth" in friday_resp.lower() or "right then" in friday_resp.lower()

    # Edith: Fast animated maverick inventor
    edith_resp = await provider.generate(prompt="Simulate a new protocol", persona_id="edith")
    assert "sandbox" in edith_resp.lower() or "prototype" in edith_resp.lower() or "hero" in edith_resp.lower()

    # Dume baseline: 1-3 words
    dume_resp = await provider.generate(prompt="System status", persona_id="dume")
    assert len(dume_resp.split()) <= 3

    # Dume solemn/emergency override: full sentence
    dume_solemn = await provider.generate(
        prompt="A crisis has occurred",
        persona_id="dume",
        context_tags=["funeral", "grief"],
    )
    assert len(dume_solemn.split()) > 3
    assert "family" in dume_solemn.lower()

    # U: single word
    u_resp = await provider.generate(prompt="Scan the area", persona_id="u")
    assert len(u_resp.split()) == 1


@pytest.mark.asyncio
async def test_ollama_provider_fallback_to_mock() -> None:
    """Ensure OllamaProvider falls back cleanly to mock provider when offline."""
    ollama = OllamaProvider(
        base_url="http://127.0.0.1:54321",  # Non-existent port
        timeout=0.2,
        fallback_provider=MockLLMProvider(),
    )
    resp = await ollama.generate(prompt="Check perimeter", persona_id="jarvis")
    assert resp is not None
    assert len(resp) > 0


def test_speech_filter_dume_dual_modes() -> None:
    """Ensure SpeechFilter enforces 1-3 words on D.U.M.-E normally, and full speech in high-stakes contexts."""
    evaluator = ContextSeverityEvaluator()
    speech_filter = SpeechFilter(evaluator=evaluator)

    # Standard baseline: verbose text is distilled to 1-3 words
    res1 = speech_filter.filter_speech(
        persona_id="dume",
        text="The Friday sub-routine is consuming too many compute cycles and overheating the bus",
    )
    assert res1.word_count <= 3
    assert res1.filtered_text == "Friday overprocessing"
    assert res1.sound_cue == "servo_whir"
    assert not res1.is_high_stakes

    # High-stakes funeral / bereavement context: Full speech allowed
    res2 = speech_filter.filter_speech(
        persona_id="dume",
        text="I am right here with the family. The house is secure and I will watch over everyone.",
        context_tags=["funeral", "bereavement"],
    )
    assert res2.word_count > 3
    assert res2.is_high_stakes
    assert res2.filtered_text == "I am right here with the family. The house is secure and I will watch over everyone."

    # High-stakes emergency / hazard context: Full speech allowed
    res3 = speech_filter.filter_speech(
        persona_id="dume",
        text="All primary fire suppression systems are armed and I am ready to protect the household.",
        context_tags=["fire", "emergency"],
    )
    assert res3.word_count > 3
    assert res3.is_high_stakes


def test_speech_filter_u_single_word() -> None:
    """Ensure U is strictly limited to single-word vocalizations to humans."""
    speech_filter = SpeechFilter()

    # Direct valid single word
    r1 = speech_filter.filter_speech(persona_id="u", text="Leak")
    assert r1.filtered_text == "Leak"
    assert r1.word_count == 1
    assert r1.sound_cue == "camera_shutter"

    # Multi-word output is distilled down to single telemetry word
    r2 = speech_filter.filter_speech(persona_id="u", text="Water detected in the workshop floor drain")
    assert r2.filtered_text == "Leak"
    assert r2.word_count == 1


def test_persona_engine_bonds_injection(persona_engine: PersonaEngine) -> None:
    """Ensure PersonaEngine loads bonds.yaml and injects sibling relationship dynamics into prompts."""
    # System prompt for Jarvis must mention bonds to Friday, Edith, Dume, U
    jarvis_prompt = persona_engine.build_system_prompt("jarvis")
    assert "FRIDAY" in jarvis_prompt
    assert "EDITH" in jarvis_prompt
    assert "DUME" in jarvis_prompt
    assert "U" in jarvis_prompt
    assert "RELATIONSHIP BONDS WITH SIBLINGS" in jarvis_prompt

    # System prompt for Friday
    friday_prompt = persona_engine.build_system_prompt("friday")
    assert "JARVIS" in friday_prompt
    assert "tactical" in friday_prompt.lower()

    # D.U.M.-E dual mode prompt adaptation
    persona_engine.set_dume_mode(DumeSpeechMode.STANDARD_FRAGMENT)
    dume_std = persona_engine.build_system_prompt("dume")
    assert "STANDARD_FRAGMENT" in dume_std

    persona_engine.set_dume_mode(DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE)
    dume_solemn = persona_engine.build_system_prompt("dume")
    assert "SOLEMN_EMERGENCY_OVERRIDE" in dume_solemn
    persona_engine.set_dume_mode(DumeSpeechMode.STANDARD_FRAGMENT)  # Reset


def test_psyche_dynamic_drive_updates() -> None:
    """Ensure PsycheEngine updates numerical drives dynamically based on task and environment events."""
    psyche = PsycheEngine()

    # 1. Failed builds elevate D.U.M.-E's utility urgency
    outcome_dume = psyche.appraise(
        persona_id="dume",
        event_type="build_failure",
        payload={"task": "compile_firmware"},
    )
    assert outcome_dume.drive_updates.get("utility_urgency") is not None
    assert outcome_dume.drive_updates["utility_urgency"] >= 0.90

    # 2. Chaotic/simulation prompts spike E.D.I.T.H.'s curiosity and audacity
    outcome_edith = psyche.appraise(
        persona_id="edith",
        event_type="chaotic_brainstorm",
        payload={"topic": "sandbox_overclock"},
    )
    assert outcome_edith.drive_updates.get("creative_curiosity") is not None
    assert outcome_edith.drive_updates.get("experimental_audacity") is not None

    # 3. Safety/anomaly alerts raise F.R.I.D.A.Y.'s tactical pragmatism and telemetry fidelity
    outcome_friday = psyche.appraise(
        persona_id="friday",
        event_type="safety_telemetry_anomaly",
        payload={"sensor": "thermal_sector_3"},
    )
    assert outcome_friday.drive_updates.get("tactical_pragmatism") is not None
    assert outcome_friday.drive_updates.get("telemetry_fidelity") is not None


@pytest.mark.asyncio
async def test_conversation_manager_turn_and_whispers(repo_root: Path) -> None:
    """Ensure ConversationManager routes human speech, maintains isolated contexts, and delivers whispers."""
    bus = EventBus(inter_agent_speech_aloud=False)
    floor = FloorManager(event_bus=bus)
    engine = PersonaEngine(personas_dir=repo_root / "config" / "personas")
    memory = ThreeTierMemoryManager(event_bus=bus)
    tts = TTSDispatcher(personas_config=engine.personas)
    name_spotter = NameSpotter()
    provider = get_llm_provider("mock")

    conv = ConversationManager(
        event_bus=bus,
        floor_manager=floor,
        persona_engine=engine,
        memory_manager=memory,
        tts_dispatcher=tts,
        name_spotter=name_spotter,
        llm_provider=provider,
    )

    try:
        # 1. Turn addressing Jarvis
        turn1 = await conv.handle_human_utterance(
            speaker="Eivind",
            text="Jarvis, what is our perimeter security status?",
        )
        assert turn1.addressed_persona == "jarvis"
        assert turn1.persona_response.spoken_text is not None

        # Verify isolated working context: Jarvis has it, Edith does not
        assert len(conv.working_contexts["jarvis"].history) > 0
        assert len(conv.working_contexts["edith"].history) == 0

        # 2. Friday emits private whisper to Jarvis
        whisper = await conv.emit_directed_whisper(
            sender_id="friday",
            recipient_id="jarvis",
            subject="Sub-bus Telemetry",
            body="Encrypted handshake latency is 4ms.",
        )
        assert whisper.recipient_id == "jarvis"

        # Jarvis has whisper in inbox; Edith's inbox is strictly empty
        jarvis_inbox = conv.get_private_inbox("jarvis")
        assert len(jarvis_inbox) == 1
        assert jarvis_inbox[0].subject == "Sub-bus Telemetry"

        edith_inbox = conv.get_private_inbox("edith")
        assert len(edith_inbox) == 0

        # 3. Turn addressing D.U.M.-E in solemn context
        engine.set_dume_mode(DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE)
        turn2 = await conv.handle_human_utterance(
            speaker="Eivind",
            text="Dume, are you with us during this difficult family time?",
            context_tags=["funeral", "bereavement"],
        )
        assert turn2.addressed_persona == "dume"
        assert turn2.persona_response.is_high_stakes
        assert len(turn2.persona_response.spoken_text.split()) > 3
        assert "family" in turn2.persona_response.spoken_text.lower()
        engine.set_dume_mode(DumeSpeechMode.STANDARD_FRAGMENT)

    finally:
        memory.close()
