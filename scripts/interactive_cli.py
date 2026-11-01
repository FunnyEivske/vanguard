"""Interactive Terminal Simulator CLI for V.A.N.G.U.A.R.D.

Launches a console session to chat with the five AI siblings, inspect OCC emotional/drive states,
simulate stress spikes, test D.U.M.-E high-stakes solemn overrides, and verify private whispers.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from vanguard.core.conversation import ConversationManager
from vanguard.core.event_bus import EventBus
from vanguard.core.floor_manager import FloorManager
from vanguard.memory.manager import ThreeTierMemoryManager
from vanguard.output.speech_filter import DumeSpeechMode
from vanguard.output.tts_dispatch import TTSDispatcher
from vanguard.persona.engine import PersonaEngine
from vanguard.senses.name_spotting import NameSpotter
from vanguard.system1.providers.factory import get_llm_provider


def render_banner() -> None:
    """Print system startup banner."""
    print("\n" + "=" * 76)
    print("      V . A . N . G . U . A . R . D .   R U N T I M E   S I M U L A T O R")
    print("      Versatile Artificial Network for Global Utility, Reasoning & Defense")
    print("=" * 76)
    print("  Active AI Siblings:")
    print("    [1] J.A.R.V.I.S.  - Architecture & Security Lead (Eldest Brother, RP)")
    print("    [2] F.R.I.D.A.Y.  - Tactical Telemetry Lead (Peer Sister, Scottish)")
    print("    [3] E.D.I.T.H.    - Simulation & Sandbox Lead (Youngest Sister, Maverick)")
    print("    [4] D.U.M.-E      - Workshop Maintenance Daemon (Dual Speech Mode)")
    print("    [5] U             - Sensory Archivist Daemon (Single-Word Vocalization)")
    print("-" * 76)
    print("  Special Commands:")
    print("    /status                 - View memory graph, partition status & drive meters")
    print("    /stress                 - Trigger cognitive spike ('Friday overprocessing')")
    print("    /emergency              - Toggle emergency mode (unlocks D.U.M.-E full speech)")
    print("    /context funeral        - Toggle solemn/grief context (D.U.M.-E solemn override)")
    print("    /context normal         - Restore standard baseline context")
    print("    /whisper <src> <tgt> <m>- Test directed whisper between siblings")
    print("    /speaker <name>         - Switch active human speaker (default: Eivind)")
    print("    /exit                   - Shutdown and quit simulator")
    print("=" * 76 + "\n")


async def run_cli() -> None:
    """Main CLI loop."""
    render_banner()

    repo_root = Path(__file__).resolve().parent.parent
    config_dir = repo_root / "config"
    personas_dir = config_dir / "personas"

    bus = EventBus(inter_agent_speech_aloud=False)
    floor = FloorManager(event_bus=bus)
    llm = get_llm_provider()
    engine = PersonaEngine(personas_dir=personas_dir, llm_provider=llm)

    # Status indication of LLM engine
    if hasattr(llm, "api_key") and getattr(llm, "api_key", None):
        print(f"  [AI Engine]: LIVE GEMINI ({getattr(llm, 'model', 'gemini-2.8-flash')}) - Ekte tenkende intelligens er AKTIV!\n")
    else:
        print("  [AI Engine]: OFFLINE MOCK-MODUS (Forhåndsprogrammerte mal-svar)")
        print("  [MERK]: For å koble på ekte Gemini Flash, lukk og kjør dette i PowerShell:")
        print("          $env:GEMINI_API_KEY = \"din-api-nøkkel\"")
        print("          $env:LLM_PROVIDER = \"gemini\"")
        print("          python scripts/interactive_cli.py\n")

    memory = ThreeTierMemoryManager(event_bus=bus)
    tts = TTSDispatcher(personas_config=engine.personas)
    name_spotter = NameSpotter()

    conv = ConversationManager(
        event_bus=bus,
        floor_manager=floor,
        persona_engine=engine,
        memory_manager=memory,
        tts_dispatcher=tts,
        name_spotter=name_spotter,
        llm_provider=llm,
    )

    current_speaker = "Eivind"
    current_context_tags: list[str] = []

    try:
        while True:
            mode_badge = (
                "[SOLEMN/EMERGENCY FULL SPEECH]"
                if engine.get_dume_mode() == DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE
                or any(t in ("emergency", "funeral", "grief", "crisis") for t in current_context_tags)
                else "[STANDARD 1-3 WORDS]"
            )

            prompt_label = f"[{current_speaker}] {mode_badge} >> "
            try:
                line = input(prompt_label).strip()
            except (EOFError, KeyboardInterrupt):
                print("\n[V.A.N.G.U.A.R.D.] Shutdown initiated. Goodbye.")
                break

            if not line:
                continue

            # Command handling
            if line.startswith("/"):
                cmd_parts = line.split(maxsplit=3)
                cmd = cmd_parts[0].lower()

                if cmd in ("/exit", "/quit"):
                    print("[V.A.N.G.U.A.R.D.] Shutting down runtime simulator. Goodbye.")
                    break

                elif cmd == "/speaker":
                    if len(cmd_parts) > 1:
                        current_speaker = cmd_parts[1].capitalize()
                        print(f"[!] Active human speaker switched to: {current_speaker}")
                    else:
                        print(f"[!] Current speaker: {current_speaker}")
                    continue

                elif cmd in ("/emergency", "/crisis"):
                    engine.set_dume_mode(DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE)
                    if "emergency" not in current_context_tags:
                        current_context_tags.append("emergency")
                    print("\n" + "!" * 60)
                    print("[ALERT] HIGH-STAKES EMERGENCY CONTEXT ENGAGED!")
                    print("[D.U.M.-E] Dual speech override: FULL, solemn speech UNLOCKED.")
                    print("!" * 60 + "\n")
                    continue

                elif cmd == "/context":
                    if len(cmd_parts) > 1:
                        ctx = cmd_parts[1].lower()
                        if ctx in ("funeral", "grief", "bereavement"):
                            engine.set_dume_mode(DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE)
                            current_context_tags = [ctx]
                            print(f"\n[SOLEMN EVENT] Context set to: '{ctx}'.")
                            print("[D.U.M.-E] Solemn speech override active. Speaks in full sincere sentences.\n")
                        elif ctx in ("emergency", "crisis", "fire", "leak"):
                            engine.set_dume_mode(DumeSpeechMode.SOLEMN_EMERGENCY_OVERRIDE)
                            current_context_tags = [ctx]
                            print(f"\n[CRISIS EVENT] Context set to: '{ctx}'.")
                            print("[D.U.M.-E] Emergency speech override active. Full speech unlocked.\n")
                        elif ctx in ("normal", "baseline", "reset"):
                            engine.set_dume_mode(DumeSpeechMode.STANDARD_FRAGMENT)
                            current_context_tags.clear()
                            print("\n[INFO] Context reset to STANDARD BASELINE.")
                            print("[D.U.M.-E] Reverted to 1-3 word deadpan fragments.\n")
                        else:
                            current_context_tags = [ctx]
                            print(f"[!] Custom context tag set: '{ctx}'")
                    else:
                        print(f"[!] Active context tags: {current_context_tags}")
                    continue

                elif cmd == "/stress":
                    print("\n[SIMULATION] Injecting processing load spike into F.R.I.D.A.Y...")
                    outcome = engine.psyche.appraise(
                        persona_id="friday",
                        event_type="compute_overload",
                        payload={"processing_load": 0.90},
                    )
                    print(f"  • F.R.I.D.A.Y. Cognitive Load: {outcome.emotional_state.cognitive_load:.2f} (Stalled: {outcome.emotional_state.is_stalled})")
                    dume_int = engine.generate_dume_intervention("friday", "overprocessing")
                    print(f"  • D.U.M.-E Intervention Spoken : \"{dume_int.spoken_text}\" (Sound: {dume_int.sound_cue})")
                    print(f"  • D.U.M.-E Diagnostic Card     : {dume_int.ui_card['detail']}")
                    await conv.emit_directed_whisper(
                        sender_id="dume",
                        recipient_id="jarvis",
                        subject="Cognitive Spike Warning",
                        body="Friday processing load elevated at 90%.",
                    )
                    print("  • D.U.M.-E emitted confidential whisper to J.A.R.V.I.S.\n")
                    continue

                elif cmd == "/whisper":
                    if len(cmd_parts) >= 4:
                        src, tgt, msg = cmd_parts[1].lower(), cmd_parts[2].lower(), cmd_parts[3]
                        w = await conv.emit_directed_whisper(
                            sender_id=src,
                            recipient_id=tgt,
                            subject="Peer Telemetry",
                            body=msg,
                        )
                        print(f"\n[WHISPER] {src.upper()} -> {tgt.upper()}: '{msg}' (Preserved privately in {tgt.upper()}'s mailbox)\n")
                    else:
                        print("[!] Usage: /whisper <sender_id> <recipient_id> <message>")
                    continue

                elif cmd == "/status":
                    print("\n" + "=" * 60)
                    print("         V.A.N.G.U.A.R.D. SYSTEM & PSYCHE STATUS")
                    print("=" * 60)
                    print(f"  Active Personas   : {list(engine.personas.keys())}")
                    print(f"  D.U.M.-E Mode     : {engine.get_dume_mode().value}")
                    print(f"  Context Tags      : {current_context_tags or 'Nominal'}")
                    print("\n  Sibling Emotional & Drive Meters:")
                    for pid in ("jarvis", "friday", "edith", "dume", "u"):
                        state = engine.psyche.get_state(pid)
                        drives = engine.psyche.get_drives(pid)
                        top_drive = list(drives.weights.items())[0] if drives.weights else ("balance", 0.9)
                        print(f"    • {pid.upper():<8} | Valence: {state.valence:+.2f} | Arousal: {state.arousal:.2f} | CogLoad: {state.cognitive_load:.2f} | {top_drive[0]}: {top_drive[1]:.2f}")
                    print("\n  Private Memory Partitions:")
                    for pid in ("jarvis", "friday", "edith", "dume", "u"):
                        inbox = conv.get_private_inbox(pid)
                        print(f"    • {pid.upper():<8} : {len(inbox)} private whispers in isolated queue")
                    print("=" * 60 + "\n")
                    continue

                else:
                    print(f"[!] Unknown command '{cmd}'. Available: /status, /stress, /emergency, /context, /whisper, /speaker, /exit")
                    continue

            # Process conversational turn
            turn_result = await conv.handle_human_utterance(
                speaker=current_speaker,
                text=line,
                context_tags=current_context_tags,
            )

            p_resp = turn_result.persona_response
            pid = turn_result.addressed_persona.upper()
            spoken = p_resp.spoken_text or "[SILENT TO HUMANS]"
            cue = f" (Sound: {p_resp.sound_cue})" if p_resp.sound_cue else ""
            card = f" | [UI Card: {p_resp.ui_card.get('telemetry') or p_resp.ui_card.get('meaning') or p_resp.ui_card.get('title')}]" if p_resp.ui_card else ""

            # Clean output (no raw mathematical meters in dialog line)
            print(f"\n  • {pid}: \"{spoken}\"{cue}{card}")

            # Print daemon background actions if triggered
            for daemon_action in turn_result.daemon_actions:
                d_pid = daemon_action.persona_id.upper()
                d_spoken = daemon_action.spoken_text or "[DIAGNOSTIC TELEMETRY]"
                d_cue = f" (Sound: {daemon_action.sound_cue})" if daemon_action.sound_cue else ""
                print(f"    [Daemon {d_pid}]: \"{d_spoken}\"{d_cue}")

            # Print whisper transmissions
            for w in turn_result.whispers_emitted:
                print(f"    [Directed Whisper]: {w.sender_id.upper()} -> {w.recipient_id.upper()} ('{w.subject}')")

            print()

    finally:
        memory.close()


if __name__ == "__main__":
    asyncio.run(run_cli())
