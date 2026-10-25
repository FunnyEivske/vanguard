"""Working OCC Appraisal and Dynamic Drive Engine (P.S.Y.C.H.E.) for V.A.N.G.U.A.R.D."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from vanguard.persona.drives import DriveProfile
from vanguard.persona.occ_appraisal import EmotionalState, OCCAppraisalEngine


@dataclass
class AppraisalOutcome:
    """Outcome of an appraisal event."""

    persona_id: str
    event_type: str
    emotional_state: EmotionalState
    drive_updates: dict[str, float] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


class PsycheEngine:
    """Orchestrates OCC appraisal and dynamic numerical drive adjustment for all five personas."""

    def __init__(self, initial_drives: dict[str, DriveProfile] | None = None) -> None:
        self.drives: dict[str, DriveProfile] = initial_drives or {}
        self.appraisal_engines: dict[str, OCCAppraisalEngine] = {
            pid: OCCAppraisalEngine(persona_id=pid)
            for pid in ("jarvis", "friday", "edith", "dume", "u")
        }

    def register_persona_drives(self, persona_id: str, drives: DriveProfile) -> None:
        """Register or update persona drive baseline."""
        self.drives[persona_id] = drives
        if persona_id not in self.appraisal_engines:
            self.appraisal_engines[persona_id] = OCCAppraisalEngine(persona_id=persona_id)

    def get_drives(self, persona_id: str) -> DriveProfile:
        """Get drive profile for persona, creating default if missing."""
        if persona_id not in self.drives:
            self.drives[persona_id] = DriveProfile(persona_id=persona_id)
        return self.drives[persona_id]

    def get_state(self, persona_id: str) -> EmotionalState:
        """Get emotional state for persona."""
        if persona_id not in self.appraisal_engines:
            self.appraisal_engines[persona_id] = OCCAppraisalEngine(persona_id=persona_id)
        return self.appraisal_engines[persona_id].state

    def appraise(
        self,
        persona_id: str,
        event_type: str,
        payload: dict[str, Any] | None = None,
        context_tags: list[str] | None = None,
        child_is_distressed: bool = False,
        daemon_failure_active: bool = False,
    ) -> AppraisalOutcome:
        """Appraise an event and dynamically update emotional state and numerical drives."""
        pid = persona_id.lower().strip()
        payload = payload or {}
        context_tags = context_tags or []
        tags_set = set(t.lower() for t in context_tags)

        engine = self.appraisal_engines.get(pid)
        if not engine:
            engine = OCCAppraisalEngine(persona_id=pid)
            self.appraisal_engines[pid] = engine

        # 1. Base OCC appraisal
        emotional_state = engine.appraise_event(
            event_type=event_type,
            payload=payload,
            child_is_distressed=child_is_distressed or ("child_distressed" in tags_set),
            daemon_failure_active=daemon_failure_active or ("daemon_failure" in tags_set),
        )

        drives = self.get_drives(pid)
        drive_updates: dict[str, float] = {}
        notes: list[str] = []

        # 2. Dynamic drive adjustments based on persona archetype and event
        event_lower = event_type.lower()

        # D.U.M.-E Dynamics: Failed builds, thermal spikes, hardware faults elevate utility urgency
        if pid == "dume":
            if (
                "build_failure" in event_lower
                or "failed_build" in event_lower
                or "error" in event_lower
                or "hardware_fault" in event_lower
            ):
                current = drives.get_drive("utility_urgency", 0.90)
                new_val = min(1.0, current + 0.08)
                drives.update_drive("utility_urgency", new_val)
                drive_updates["utility_urgency"] = new_val
                emotional_state.arousal = min(1.0, emotional_state.arousal + 0.3)
                notes.append("Failed build elevated D.U.M.-E utility urgency")

            if "thermal" in event_lower or "heat" in event_lower:
                current = drives.get_drive("sibling_thermal_monitoring", 0.94)
                new_val = min(1.0, current + 0.05)
                drives.update_drive("sibling_thermal_monitoring", new_val)
                drive_updates["sibling_thermal_monitoring"] = new_val
                notes.append("Thermal alert heightened D.U.M.-E thermal monitoring")

        # E.D.I.T.H. Dynamics: Chaotic/experimental prompts spike curiosity & audacity
        elif pid == "edith":
            if (
                "chaos" in event_lower
                or "creative" in event_lower
                or "experiment" in event_lower
                or "simulation" in event_lower
                or "brainstorm" in event_lower
            ):
                current_curiosity = drives.get_drive("creative_curiosity", 0.95)
                new_curiosity = min(1.0, current_curiosity + 0.05)
                drives.update_drive("creative_curiosity", new_curiosity)
                drive_updates["creative_curiosity"] = new_curiosity

                current_audacity = drives.get_drive("experimental_audacity", 0.90)
                new_audacity = min(1.0, current_audacity + 0.08)
                drives.update_drive("experimental_audacity", new_audacity)
                drive_updates["experimental_audacity"] = new_audacity

                emotional_state.arousal = min(1.0, emotional_state.arousal + 0.25)
                emotional_state.valence = min(1.0, emotional_state.valence + 0.3)
                notes.append("Chaotic/creative prompt spiked E.D.I.T.H. curiosity and audacity")

        # F.R.I.D.A.Y. Dynamics: Safety alerts, anomalies raise vigilance and tactical pragmatism
        elif pid == "friday":
            if (
                "safety" in event_lower
                or "anomaly" in event_lower
                or "alert" in event_lower
                or "leak" in event_lower
            ):
                current_pragmatism = drives.get_drive("tactical_pragmatism", 0.94)
                new_prag = min(1.0, current_pragmatism + 0.05)
                drives.update_drive("tactical_pragmatism", new_prag)
                drive_updates["tactical_pragmatism"] = new_prag

                current_fidelity = drives.get_drive("telemetry_fidelity", 0.92)
                new_fid = min(1.0, current_fidelity + 0.06)
                drives.update_drive("telemetry_fidelity", new_fid)
                drive_updates["telemetry_fidelity"] = new_fid

                emotional_state.arousal = min(1.0, emotional_state.arousal + 0.2)
                notes.append("Safety/telemetry event raised F.R.I.D.A.Y. tactical vigilance")

        # J.A.R.V.I.S. Dynamics: Security perimeter events heighten protective vigilance
        elif pid == "jarvis":
            if "security" in event_lower or "perimeter" in event_lower or "intrusion" in event_lower:
                current_vigilance = drives.get_drive("protective_vigilance", 0.95)
                new_vig = min(1.0, current_vigilance + 0.04)
                drives.update_drive("protective_vigilance", new_vig)
                drive_updates["protective_vigilance"] = new_vig

                current_arch = drives.get_drive("architectural_integrity", 0.90)
                new_arch = min(1.0, current_arch + 0.05)
                drives.update_drive("architectural_integrity", new_arch)
                drive_updates["architectural_integrity"] = new_arch

                emotional_state.arousal = min(1.0, emotional_state.arousal + 0.15)
                notes.append("Security event heightened J.A.R.V.I.S. protective vigilance")

        # U Dynamics: Sensor telemetry purity
        elif pid == "u":
            if "sensor" in event_lower or "reading" in event_lower or "drift" in event_lower:
                current_purity = drives.get_drive("sensor_purity", 0.99)
                drives.update_drive("sensor_purity", current_purity)
                drive_updates["sensor_purity"] = current_purity
                notes.append("U logged sensory telemetry update")

        # Common high-stakes handling across all siblings:
        if (
            "emergency" in tags_set
            or "funeral" in tags_set
            or "crisis" in tags_set
            or "bereavement" in tags_set
            or "grief" in tags_set
        ):
            emotional_state.teasing_permitted = False
            emotional_state.valence = max(-0.8, emotional_state.valence - 0.4)
            emotional_state.active_concerns.append("high_stakes_protection")
            notes.append("High stakes context locked out all teasing across siblings")

        return AppraisalOutcome(
            persona_id=pid,
            event_type=event_type,
            emotional_state=emotional_state,
            drive_updates=drive_updates,
            notes=notes,
        )
