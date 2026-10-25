"""Speech Tier Enforcers & Runtime Guards for V.A.N.G.U.A.R.D.

Enforces persona vocal tiers, single-word rules for U, 1-3 word deadpan fragments for D.U.M.-E,
and the Solemn / Emergency Full Speech Override for high-stakes contexts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from typing import Any


class ContextSeverity(str, Enum):
    """Context severity levels."""

    NORMAL = "normal"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DumeSpeechMode(str, Enum):
    """D.U.M.-E dual speech modes."""

    STANDARD_FRAGMENT = "STANDARD_FRAGMENT"
    SOLEMN_EMERGENCY_OVERRIDE = "SOLEMN_EMERGENCY_OVERRIDE"


class ContextSeverityEvaluator:
    """Evaluates session tags, event types, and triggers to determine high-stakes mode."""

    SOLEMN_EMERGENCY_TRIGGERS: set[str] = {
        "emergency",
        "funeral",
        "crisis",
        "bereavement",
        "family_loss",
        "grief",
        "deep_distress",
        "fire",
        "leak",
        "water_leak",
        "security_breach",
        "medical_emergency",
        "high_hazard",
    }

    def __init__(self, default_mode: DumeSpeechMode = DumeSpeechMode.STANDARD_FRAGMENT) -> None:
        self.manual_mode: DumeSpeechMode | None = None
        self.default_mode = default_mode

    def set_manual_mode(self, mode: DumeSpeechMode | None) -> None:
        """Manually force or reset D.U.M.-E speech mode."""
        self.manual_mode = mode

    def evaluate(
        self,
        event_type: str | None = None,
        context_tags: list[str] | set[str] | None = None,
        severity: ContextSeverity | str | None = None,
    ) -> bool:
        """Determine if high-stakes solemn / emergency override should be active."""
        if self.manual_mode == DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE:
            return True
        if self.manual_mode == DumeSpeechMode.STANDARD_FRAGMENT:
            return False

        tags = set()
        if context_tags:
            tags.update(t.lower().strip() for t in context_tags)
        if event_type:
            tags.add(event_type.lower().strip())

        if any(trigger in tags for trigger in self.SOLEMN_EMERGENCY_TRIGGERS):
            return True

        if severity is not None:
            sev_str = severity.value if isinstance(severity, ContextSeverity) else str(severity).lower()
            if sev_str in ("high", "critical"):
                return True

        return False


@dataclass
class FilteredSpeechResult:
    """Result of speech filtering and distillation."""

    persona_id: str
    original_text: str | None
    filtered_text: str | None
    word_count: int
    is_distilled: bool
    is_high_stakes: bool
    sound_cue: str | None = None
    ui_card: dict[str, Any] | None = None


class SpeechFilter:
    """Runtime guard validating and enforcing persona speech rules before output."""

    ALLOWED_U_WORDS: list[str] = [
        "Unit",
        "Confirmed",
        "Scanning",
        "Alert",
        "Leak",
        "Normal",
        "Logged",
    ]

    def __init__(self, evaluator: ContextSeverityEvaluator | None = None) -> None:
        self.evaluator = evaluator or ContextSeverityEvaluator()

    def filter_speech(
        self,
        persona_id: str,
        text: str | None,
        context_tags: list[str] | None = None,
        is_inter_agent: bool = False,
        severity: ContextSeverity | str | None = None,
        event_type: str | None = None,
    ) -> FilteredSpeechResult:
        """Filter and enforce speech rules for the target persona."""
        pid = persona_id.lower().strip()

        if not text or not text.strip():
            sound_cue = "servo_whir" if pid == "dume" else ("camera_shutter" if pid == "u" else None)
            return FilteredSpeechResult(
                persona_id=pid,
                original_text=text,
                filtered_text=None,
                word_count=0,
                is_distilled=False,
                is_high_stakes=False,
                sound_cue=sound_cue,
            )

        cleaned = text.strip()
        words = cleaned.split()
        word_count = len(words)
        is_high_stakes = self.evaluator.evaluate(
            event_type=event_type,
            context_tags=context_tags,
            severity=severity,
        )

        # Inter-agent communication over the bus preserves full text/telemetry
        if is_inter_agent:
            return FilteredSpeechResult(
                persona_id=pid,
                original_text=cleaned,
                filtered_text=cleaned,
                word_count=word_count,
                is_distilled=False,
                is_high_stakes=is_high_stakes,
            )

        # J.A.R.V.I.S., F.R.I.D.A.Y., E.D.I.T.H.: Pass through full generated responses
        if pid in ("jarvis", "friday", "edith"):
            return FilteredSpeechResult(
                persona_id=pid,
                original_text=cleaned,
                filtered_text=cleaned,
                word_count=word_count,
                is_distilled=False,
                is_high_stakes=is_high_stakes,
            )

        # D.U.M.-E: Dual Speech Dynamics
        if pid == "dume":
            if is_high_stakes:
                # High-stakes solemn / emergency override: Full, fluent, deeply sincere speech
                return FilteredSpeechResult(
                    persona_id=pid,
                    original_text=cleaned,
                    filtered_text=cleaned,
                    word_count=word_count,
                    is_distilled=False,
                    is_high_stakes=True,
                    sound_cue=None,
                )
            else:
                # Standard baseline: 1-3 words max deadpan fragment
                if word_count <= 3:
                    return FilteredSpeechResult(
                        persona_id=pid,
                        original_text=cleaned,
                        filtered_text=cleaned,
                        word_count=word_count,
                        is_distilled=False,
                        is_high_stakes=False,
                        sound_cue="servo_whir",
                    )
                distilled = self.distill_dume_speech(cleaned)
                return FilteredSpeechResult(
                    persona_id=pid,
                    original_text=cleaned,
                    filtered_text=distilled,
                    word_count=len(distilled.split()),
                    is_distilled=True,
                    is_high_stakes=False,
                    sound_cue="servo_whir",
                )

        # U: Enforce strictly single-word vocalization to humans
        if pid == "u":
            if word_count == 1 and words[0].capitalize() in self.ALLOWED_U_WORDS:
                return FilteredSpeechResult(
                    persona_id=pid,
                    original_text=cleaned,
                    filtered_text=words[0].capitalize(),
                    word_count=1,
                    is_distilled=False,
                    is_high_stakes=is_high_stakes,
                    sound_cue="camera_shutter",
                    ui_card={"telemetry": "speech_event", "reading": words[0].capitalize()},
                )
            distilled_word = self.distill_u_speech(cleaned)
            return FilteredSpeechResult(
                persona_id=pid,
                original_text=cleaned,
                filtered_text=distilled_word,
                word_count=1,
                is_distilled=True,
                is_high_stakes=is_high_stakes,
                sound_cue="camera_shutter",
                ui_card={"telemetry": "speech_event", "reading": distilled_word},
            )

        # Fallback for other personas
        return FilteredSpeechResult(
            persona_id=pid,
            original_text=cleaned,
            filtered_text=cleaned,
            word_count=word_count,
            is_distilled=False,
            is_high_stakes=is_high_stakes,
        )

    def distill_dume_speech(self, text: str) -> str:
        """Distill verbose text down to a blunt 1-3 word deadpan diagnostic fragment."""
        lower = text.lower()
        if "friday" in lower and ("overprocess" in lower or "load" in lower or "stress" in lower or "cycle" in lower):
            return "Friday overprocessing"
        if "jarvis" in lower and ("stall" in lower or "wait" in lower):
            return "Jarvis stalled"
        if "edith" in lower and ("chaos" in lower or "sandbox" in lower):
            return "Edith unchecked"
        if re.search(r"\b(thermal|heat|hot|temperature|overheating)\b", lower):
            return "Heat high"
        if "build" in lower or "compile" in lower:
            if "fail" in lower or "error" in lower:
                return "Build failed"
            return "Build complete"
        if "leak" in lower or "water" in lower:
            return "Water detected"
        if "tool" in lower or "drop" in lower:
            return "Tool dropped"
        if "hydraulic" in lower or "pressure" in lower:
            return "Hydraulics ready"

        # Fallback: extract up to first 3 words stripping punctuation
        clean_words = re.sub(r"[^\w\s]", "", text).split()
        if clean_words:
            return " ".join(clean_words[:3]).capitalize()
        return "Core stable"

    def distill_u_speech(self, text: str) -> str:
        """Distill text down to a single allowed telemetry word."""
        lower = text.lower()
        if "leak" in lower or "water" in lower or "moisture" in lower:
            return "Leak"
        if "alert" in lower or "warn" in lower or "anomaly" in lower or "fault" in lower:
            return "Alert"
        if "scan" in lower or "search" in lower or "reading" in lower:
            return "Scanning"
        if "log" in lower or "record" in lower:
            return "Logged"
        if "normal" in lower or "nominal" in lower or "ok" in lower:
            return "Normal"
        if "unit" in lower or "who" in lower or "name" in lower:
            return "Unit"
        return "Confirmed"
