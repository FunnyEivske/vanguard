"""Multi-Party Conversation Manager and Turn Arbitration for V.A.N.G.U.A.R.D.

Governs multi-agent turn taking, isolated working memory contexts, directed whispers,
and speech tier enforcement for J.A.R.V.I.S., F.R.I.D.A.Y., E.D.I.T.H., D.U.M.-E, and U.
"""

from __future__ import annotations
import inspect

from dataclasses import dataclass, field
from typing import Any, TYPE_CHECKING

from vanguard.core.event_bus import EventBus
from vanguard.core.events import DirectedMessageEvent, Event, EventCategory, SpeechRequest
from vanguard.core.floor_manager import FloorManager
if TYPE_CHECKING:
    from vanguard.memory.manager import ThreeTierMemoryManager
from vanguard.output.tts_dispatch import DispatchedUtterance, TTSDispatcher
from vanguard.persona.engine import PersonaEngine, PersonaResponse
from vanguard.senses.name_spotting import NameSpotter
from vanguard.system1.providers.base import BaseLLMProvider


@dataclass
class PersonaWorkingContext:
    """Isolated working context and episodic buffer for a single sibling."""

    persona_id: str
    history: list[dict[str, str]] = field(default_factory=list)
    private_whisper_inbox: list[DirectedMessageEvent] = field(default_factory=list)

    def add_interaction(self, speaker: str, utterance: str) -> None:
        """Add interaction to private context history."""
        self.history.append({"speaker": speaker, "utterance": utterance})
        # Keep manageable window
        if len(self.history) > 30:
            self.history.pop(0)


@dataclass
class ConversationTurnResult:
    """Detailed summary of a completed conversation turn."""

    human_speaker: str
    addressed_persona: str
    user_utterance: str
    persona_response: PersonaResponse
    dispatched_utterance: DispatchedUtterance
    daemon_actions: list[PersonaResponse] = field(default_factory=list)
    whispers_emitted: list[DirectedMessageEvent] = field(default_factory=list)


class ConversationManager:
    """Coordinates multi-party dialogues, isolated sibling memories, and floor arbitration."""

    def __init__(
        self,
        event_bus: EventBus,
        floor_manager: FloorManager,
        persona_engine: PersonaEngine,
        memory_manager: ThreeTierMemoryManager,
        tts_dispatcher: TTSDispatcher,
        name_spotter: NameSpotter | None = None,
        llm_provider: BaseLLMProvider | None = None,
    ) -> None:
        self.event_bus = event_bus
        self.floor_manager = floor_manager
        self.persona_engine = persona_engine
        self.memory_manager = memory_manager
        self.tts_dispatcher = tts_dispatcher
        self.name_spotter = name_spotter or NameSpotter()
        self.llm_provider = llm_provider or persona_engine.llm_provider

        # Isolated working contexts for all five personas
        self.working_contexts: dict[str, PersonaWorkingContext] = {
            pid: PersonaWorkingContext(persona_id=pid)
            for pid in ("jarvis", "friday", "edith", "dume", "u")
        }

        # Subscribe each persona to the bus with subscriber_id so whispers are routed strictly to target
        for pid in ("jarvis", "friday", "edith", "dume", "u"):
            self.event_bus.subscribe(
                category=EventCategory.WHISPER,
                handler=lambda e, target=pid: self._deliver_whisper(target, e),
                subscriber_id=pid,
            )

    def _deliver_whisper(self, persona_id: str, event: Event) -> None:
        """Deliver directed whisper strictly to target's private inbox."""
        if event.target == persona_id and persona_id in self.working_contexts:
            directed = DirectedMessageEvent(
                sender_id=event.source,
                recipient_id=event.target,
                subject=event.payload.get("subject", ""),
                body=event.payload.get("body", ""),
                data=event.payload.get("data", {}),
                event_id=event.event_id,
                timestamp=event.timestamp,
            )
            inbox = self.working_contexts[persona_id].private_whisper_inbox
            if not any(w.event_id == directed.event_id for w in inbox):
                inbox.append(directed)

    async def emit_directed_whisper(
        self,
        sender_id: str,
        recipient_id: str,
        subject: str,
        body: str,
        data: dict[str, Any] | None = None,
    ) -> DirectedMessageEvent:
        """Send a private point-to-point whisper between siblings without leaking context to others."""
        directed = DirectedMessageEvent(
            sender_id=sender_id,
            recipient_id=recipient_id,
            subject=subject,
            body=body,
            data=data or {},
        )

        # Send via memory manager whisper pipeline, which publishes directly to the event bus
        await self.memory_manager.whisper_pipeline.send_whisper(
            sender_id=sender_id,
            recipient_id=recipient_id,
            subject=subject,
            body=body,
            metadata=data or {},
        )
        return directed

    def get_private_inbox(self, persona_id: str) -> list[DirectedMessageEvent]:
        """Retrieve private whisper inbox for a persona."""
        return self.working_contexts[persona_id].private_whisper_inbox

    async def handle_human_utterance(
        self,
        speaker: str,
        text: str,
        room_id: str = "living_room",
        context_tags: list[str] | None = None,
    ) -> ConversationTurnResult:
        """Process a human conversational utterance with floor arbitration and isolated context."""
        context_tags = context_tags or []

        # 1. Human barge-in floor arbitration
        human_req = SpeechRequest(
            speaker_id=speaker,
            room_id=room_id,
            text=text,
            priority=10,
        )
        await self.floor_manager.request_floor(human_req)

        # 2. Spot addressed persona
        spot_result = self.name_spotter.spot(text)
        if spot_result.spotted and spot_result.target_id:
            target_pid = spot_result.target_id
        else:
            # Contextual default: Eivind defaults to Friday as primary confidante, others to Jarvis
            target_pid = "friday" if speaker.lower() == "eivind" else "jarvis"

        # 3. Store in private partition for the addressed persona
        private_partition = self.memory_manager.get_or_create_private_partition(target_pid)
        private_partition.store_thought(
            requester_id=target_pid,
            topic="conversation_turn",
            content=f"Human ({speaker}) said: '{text}'",
        )

        # Update isolated episodic working context
        self.working_contexts[target_pid].add_interaction(speaker, text)

        # 4. Request floor for responding persona
        ai_req = SpeechRequest(
            speaker_id=target_pid,
            room_id=room_id,
            text="",
            priority=1,
        )
        floor_granted = await self.floor_manager.request_floor(ai_req)
        if not floor_granted:
            # Release human floor if AI was denied
            await self.floor_manager.release_floor(speaker, room_id)

        # 5. Check high-stakes state
        is_high_stakes = self.persona_engine.severity_evaluator.evaluate(
            context_tags=context_tags
        ) or (self.persona_engine.get_dume_mode().value == "SOLEMN_EMERGENCY_OVERRIDE")

        # 6. Generate persona response
        # Special case: check if user asks about persona's name meaning
        lower_text = text.lower()
        if "what does your name mean" in lower_text or "name meaning" in lower_text or "hva betyr navnet" in lower_text:
            persona_resp = self.persona_engine.answer_name_inquiry(target_pid)
        else:
            resp_val = self.persona_engine.generate_response(
                persona_id=target_pid,
                user_text=text,
                prompt=text,
                context_tags=context_tags,
                llm_provider=self.llm_provider,
            )
            if inspect.isawaitable(resp_val):
                persona_resp = await resp_val
            else:
                persona_resp = resp_val

        # 7. Check for daemon background reactions
        daemon_actions: list[PersonaResponse] = []
        whispers_emitted: list[DirectedMessageEvent] = []

        # If water/leak detected in text or context
        if "leak" in lower_text or "water" in lower_text or "water_detected" in context_tags:
            u_alert = self.persona_engine.generate_u_sensor_warning("water_detected")
            daemon_actions.append(u_alert)
            w = await self.emit_directed_whisper(
                sender_id="u",
                recipient_id="dume",
                subject="Moisture Anomaly",
                body="Leak detected in sector.",
            )
            whispers_emitted.append(w)

        # If thermal or cognitive stress spike detected
        if "stress" in context_tags or "overprocessing" in lower_text:
            dume_int = self.persona_engine.generate_dume_intervention(target_pid, "overprocessing")
            daemon_actions.append(dume_int)
            w = await self.emit_directed_whisper(
                sender_id="dume",
                recipient_id="jarvis",
                subject="Cognitive Load Spike",
                body=f"Sibling {target_pid} showing elevated load.",
            )
            whispers_emitted.append(w)

        # 8. Dispatch TTS speech
        dispatched = self.tts_dispatcher.dispatch(
            persona_id=target_pid,
            text=persona_resp.spoken_text,
            room_id=room_id,
            sound_cue=persona_resp.sound_cue,
            ui_card_content=persona_resp.ui_card,
            is_high_stakes=is_high_stakes,
            context_tags=context_tags,
        )

        # Record AI utterance in private working context
        if persona_resp.spoken_text:
            self.working_contexts[target_pid].add_interaction(target_pid, persona_resp.spoken_text)

        # 9. Release floor
        await self.floor_manager.release_floor(target_pid, room_id)
        await self.floor_manager.release_floor(speaker, room_id)

        return ConversationTurnResult(
            human_speaker=speaker,
            addressed_persona=target_pid,
            user_utterance=text,
            persona_response=persona_resp,
            dispatched_utterance=dispatched,
            daemon_actions=daemon_actions,
            whispers_emitted=whispers_emitted,
        )
