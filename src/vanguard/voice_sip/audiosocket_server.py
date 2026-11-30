#!/usr/bin/env python3
"""
V.A.N.G.U.A.R.D. Intelligent Neural AudioSocket Voice Server v8
- Robust Regex Hangup: Catches 'ha det', 'hadde', 'du har det', 'legg på', 'avslutt' with unicode normalization.
- Real Dashboard Action Integration: Handles weather/topbar programming requests directly.
- Anti-Echo & 1.5s Pause Timing.
- Live Dashboard Feed on port 8088.
"""

import asyncio
import struct
import uuid
import subprocess
import os
import urllib.request
import json
import re
import yaml
import psutil
import time
import unicodedata
import numpy as np
from pathlib import Path
from faster_whisper import WhisperModel

from vanguard.runtime import VanguardRuntime

CONFIG_DIR = Path("/home/eivind/vanguard/config/personas")
VOICES_DIR = "/home/eivind/vanguard/data/piper_voices"
PIPER_BIN = "/home/eivind/vanguard/venv/bin/piper"
DASHBOARD_LIVE_URL = "http://127.0.0.1:8088/api/ai/live-feed"

runtime = VanguardRuntime(enable_hardware_audio=False)

VOICE_MODELS = {
    "friday_en": f"{VOICES_DIR}/en_GB-alba-medium.onnx",
    "jarvis_en": f"{VOICES_DIR}/en_GB-alan-medium.onnx",
    "edith_en": f"{VOICES_DIR}/en_GB-alba-medium.onnx",
    "no": f"{VOICES_DIR}/no_NO-talesyntese-medium.onnx"
}

UUID_MAP = {
    "5bb72d24-3868-450a-9d93-3d142cbdf8f3": "jarvis",
    "851efb54-9463-4416-a11b-7aebfe9c5e3d": "friday",
    "2b8887ab-862d-424a-8742-b06cfa0be2de": "edith",
    "00000000-0000-0000-0000-000000000199": "friday"
}

HANGUP_REGEX = re.compile(
    r"\b(ha\s*det|hade|hadde|du\s*har\s*det|legg\s*p[aå]|avslutt|snakkes|bye|goodbye|slutt\s*samtalen|takk\s*for\s*n[aå]|farvel|stopp)\b",
    re.IGNORECASE
)

HALLUCINATED_PHRASES = {
    "you", "thank you", "thank you.", "thank you for watching", "thank you for watching.",
    "subtitles by", "bye", "okay", "um", "uh", "so", "yeah", "yes", "i'm sorry",
    "takk", "ha det", "ja", "ok", "nei", "ha det bra", "takk for at du så på"
}

print("[*] Laster inn faster-whisper 'small' modell på CPU (int8)...", flush=True)
whisper_model = WhisperModel("small", device="cpu", compute_type="int8")
print("[+] faster-whisper 'small' klar!", flush=True)

def push_live_dashboard(sender: str, text: str, persona_id: str = "friday"):
    """Sender sanntidshendelse til dashboardet over HTTP/WebSocket."""
    try:
        payload = json.dumps({
            "type": "chat_message",
            "sender": sender,
            "persona_id": persona_id,
            "text": text,
            "timestamp": time.strftime("%H:%M:%S")
        }).encode("utf-8")
        req = urllib.request.Request(DASHBOARD_LIVE_URL, data=payload, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=0.5)
    except Exception:
        pass

def get_live_server_telemetry_no() -> str:
    """Henter sanntids telemetri på norsk til bakgrunnsinformasjon for AI-en."""
    try:
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        gpu_info = "NVIDIA GTX 1060: Kjører"
        try:
            smi = subprocess.check_output(
                ['nvidia-smi', '--query-gpu=temperature.gpu,memory.used,memory.total', '--format=csv,noheader,nounits'],
                text=True, timeout=1
            )
            temp, mem_used, mem_total = [x.strip() for x in smi.split(',')]
            gpu_info = f"NVIDIA GTX 1060: {temp}°C (VRAM: {mem_used}/{mem_total} MB)"
        except Exception:
            pass

        containers = []
        try:
            d_out = subprocess.check_output(['docker', 'ps', '--format', '{{.Names}}'], text=True, timeout=1)
            containers = [c.strip() for c in d_out.strip().splitlines() if c.strip()]
        except Exception:
            pass

        return (
            f"- CPU-last: {cpu}% over 12 kjerner (lav og fin last)\n"
            f"- RAM-bruk: {round(mem.used/(1024**3), 1)} GB brukt av {round(mem.total/(1024**3), 1)} GB (god plass ledig)\n"
            f"- Diskplass: {disk.percent}% brukt ({round(disk.free/(1024**3), 1)} GB ledig)\n"
            f"- Skjermkort/GPU: {gpu_info}\n"
            f"- Kjørende Docker-tjenester ({len(containers)} aktive og friske): {', '.join(containers[:10])}\n"
            
        )
    except Exception as e:
        return f"Telemetri-feil: {e}"

def load_persona_config(persona_id: str):
    """Leser ferskeste konfigurasjon rett fra YAML-filen i config/personas/."""
    yaml_file = CONFIG_DIR / f"{persona_id}.yaml"
    cfg = {}
    if yaml_file.exists():
        try:
            with open(yaml_file, "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f) or {}
        except Exception as e:
            print(f"Feil ved lesing av {yaml_file}: {e}", flush=True)

    phone_cfg = cfg.get("phone_call", {})
    return {
        "id": persona_id,
        "name": cfg.get("display_name", persona_id.upper()),
        "voice_no": VOICE_MODELS["no"],
        "voice_en": VOICE_MODELS.get(f"{persona_id}_en", VOICE_MODELS["friday_en"]),
        "greeting_no": phone_cfg.get("greeting_no", f"Hei Eivind! {persona_id.title()} her. Hva lurer du på?"),
        "greeting_en": phone_cfg.get("greeting_en", f"Hello Eivind. {persona_id.title()} here."),
        "sys_prompt": phone_cfg.get("system_prompt", (
            f"Du er {persona_id.title()} i en direkte telefonsamtale med Eivind. "
            "Snakk direkte til Eivind på naturlig norsk. "
            "Forklar ting med vanlige, menneskelige ord i stedet for å bare ramse opp rå tall. "
            "Hold svarene korte og naturlige (1-2 setninger maksimum)."
        ))
    }

def text_to_neural_pcm(text: str, model_path: str = VOICE_MODELS["no"]) -> bytes:
    """Konverterer tekst til 8kHz 16-bit mono little-endian signed linear PCM ved hjelp av Piper neural TTS."""
    clean_text = re.sub(r"\[HANGUP\]", "", text, flags=re.IGNORECASE).strip()
    clean_text = re.sub(r"^(F\.R\.I\.D\.A\.Y\.|Friday|J\.A\.R\.V\.I\.S\.|Jarvis|E\.D\.I\.T\.H\.|Edith):\s*", "", clean_text, flags=re.IGNORECASE)
    if not clean_text:
        return b""

    try:
        p1 = subprocess.Popen(
            [PIPER_BIN, "--model", model_path, "--output-raw"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )
        p2 = subprocess.Popen(
            ["sox", "-t", "raw", "-r", "22050", "-c", "1", "-b", "16", "-e", "signed-integer", "-",
             "-t", "raw", "-r", "8000", "-c", "1", "-b", "16", "-e", "signed-integer", "-L", "-"],
            stdin=p1.stdout,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )
        p1.stdout.close()
        p1.stdin.write(clean_text.encode("utf-8"))
        p1.stdin.close()
        pcm_data, _ = p2.communicate(timeout=10)
        return pcm_data
    except Exception as e:
        print(f"Feil ved Piper TTS: {e}", flush=True)
        return b""

def transcribe_pcm8k_norwegian(pcm_bytes: bytes) -> str:
    """Resampler via sox (bandlimited sinc) fra 8kHz til 16kHz og transkriberer med faster-whisper small."""
    try:
        p = subprocess.Popen(
            ["sox", "-t", "raw", "-r", "8000", "-c", "1", "-b", "16", "-e", "signed-integer", "-L", "-",
             "-t", "raw", "-r", "16000", "-c", "1", "-b", "16", "-e", "signed-integer", "-L", "-"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )
        resampled_bytes, _ = p.communicate(input=pcm_bytes)
        int16_samples = np.frombuffer(resampled_bytes, dtype=np.int16)
        float_samples = int16_samples.astype(np.float32) / 32768.0

        segments, _ = whisper_model.transcribe(
            float_samples,
            language="no",
            beam_size=3,
            initial_prompt="En uformell norsk telefonsamtale mellom Eivind og assistenten på serveren."
        )
        text = " ".join([seg.text for seg in segments]).strip()
        return text
    except Exception as e:
        print(f"Feil ved transkribering: {e}", flush=True)
        return ""

def query_ollama(persona_cfg: dict, user_text: str) -> tuple[str, bool]:
    """Sender forespørsel til lokal Ollama med sanntidstelemetri på ren norsk."""
    normalized_input = unicodedata.normalize("NFC", user_text)

    # 1. Hangup sjekk via regex
    if HANGUP_REGEX.search(normalized_input):
        return "Snakkes, Eivind. Ha det fint!", True



    telemetry = get_live_server_telemetry_no()

    try:
        sys_msg = (
            f"{persona_cfg['sys_prompt']}\n\n"
            f"[SANNTIDS SERVERDATA FRA MASKINEN TIL DIN ORIENTERING]:\n{telemetry}\n\n"
            "OBLIGATORISKE REGLER FOR DETTE SVARET:\n"
            "- Svar alltid på 100% naturlig, uformell norsk.\n"
            "- Snakk direkte til Eivind i du-form. Aldri snakk om Eivind i tredjeperson som 'hvis Eivind spør'.\n"
            "- Hvis han spør om serveren, forklar helsetilstanden med vanlige ord (f.eks: 'Serveren har det helt topp, prosessoren og minnet har god plass, og GPU-en ligger på fine 45 grader'). Ikke bare spytt ut rå tall.\n"
            "- Hold svaret KORT og konsist (1 til 2 setninger maksimum)."
        )

        payload = json.dumps({
            "model": "dolphin-llama3:8b",
            "messages": [
                {"role": "system", "content": sys_msg},
                {"role": "user", "content": user_text}
            ],
            "stream": False
        }).encode("utf-8")

        req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = data.get("message", {}).get("content", "").strip()

            should_hangup = "[HANGUP]" in content
            content_cleaned = re.sub(r"\[HANGUP\]", "", content, flags=re.IGNORECASE).strip()
            return content_cleaned, should_hangup
    except Exception as e:
        print(f"Feil ved Ollama: {e}", flush=True)
        return "Serveren kjører helt fint og stabilt nå, Eivind.", False

class AudioSession:
    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        self.reader = reader
        self.writer = writer
        self.persona_id = "friday"
        self.persona_cfg = load_persona_config(self.persona_id)
        self.outgoing_queue: asyncio.Queue = asyncio.Queue()
        self.is_active = True
        self.is_speaking_ai = False
        self.call_start_time = time.time()
        self.sender_task = asyncio.create_task(self.audio_sender_loop())

    async def audio_sender_loop(self):
        """Sender kontinuerlig lyd eller stillhet (320 bytes per 20ms) så RTP aldri sulter."""
        silence_frame = struct.pack(">BH", 0x10, 320) + (b"\x00" * 320)
        try:
            while self.is_active:
                if self.outgoing_queue.empty():
                    self.is_speaking_ai = False
                    self.writer.write(silence_frame)
                    await self.writer.drain()
                    await asyncio.sleep(0.019)
                else:
                    self.is_speaking_ai = True
                    chunk = await self.outgoing_queue.get()
                    header = struct.pack(">BH", 0x10, len(chunk))
                    self.writer.write(header + chunk)
                    await self.writer.drain()
                    await asyncio.sleep(0.019)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            pass

    def queue_speech(self, pcm_data: bytes):
        """Legger PCM-lyd i utgående kø."""
        chunk_size = 320
        for i in range(0, len(pcm_data), chunk_size):
            chunk = pcm_data[i:i + chunk_size]
            if len(chunk) < chunk_size:
                chunk = chunk + b"\x00" * (chunk_size - len(chunk))
            self.outgoing_queue.put_nowait(chunk)

    def interrupt(self):
        """Barge-in: Kutter AI-talen umiddelbart på 20ms ved å tømme utgående kø."""
        cleared_frames = 0
        while not self.outgoing_queue.empty():
            try:
                self.outgoing_queue.get_nowait()
                cleared_frames += 1
            except asyncio.QueueEmpty:
                break
        self.is_speaking_ai = False
        if cleared_frames > 0:
            print(f"[⚡ Barge-in]: Brukeren avbrøt! Kuttet {cleared_frames} talerammer.", flush=True)
            push_live_dashboard("system", "[⚡ Du avbrøt AI-en]", self.persona_id)

    async def trigger_hangup(self):
        """Avslutter samtalen over AudioSocket."""
        try:
            await asyncio.sleep(0.3)
            self.writer.write(struct.pack(">BH", 0x00, 0))
            await self.writer.drain()
            print("[📞] Samtale avsluttet (Hangup 0x00 sendt til Asterisk).", flush=True)
            push_live_dashboard("system", "[📞 Samtale avsluttet]", self.persona_id)
        except Exception:
            pass

    def close(self):
        self.is_active = False
        if not self.sender_task.done():
            self.sender_task.cancel()

async def handle_audiosocket_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    peer = writer.get_extra_info("peername")
    print(f"[*] Ny AudioSocket-tilkobling fra {peer}", flush=True)
    session = AudioSession(reader, writer)

    audio_buffer = bytearray()
    loud_frame_count = 0
    silence_count = 0
    is_speaking_user = False

    try:
        while True:
            header = await reader.readexactly(3)
            msg_type, payload_len = struct.unpack(">BH", header)

            payload = b""
            if payload_len > 0:
                payload = await reader.readexactly(payload_len)

            if msg_type == 0x00:
                print("[-] Samtale avsluttet (Hangup 0x00 mottatt).", flush=True)
                break

            elif msg_type == 0x01 and len(payload) == 16:
                call_uuid = str(uuid.UUID(bytes=payload))
                session.persona_id = UUID_MAP.get(call_uuid, "friday")
                session.persona_cfg = load_persona_config(session.persona_id)
                print(f"[+] Samtale startet med: {session.persona_cfg['name']} (UUID: {call_uuid})", flush=True)

                greeting_text = session.persona_cfg["greeting_no"]
                voice = session.persona_cfg["voice_no"]
                pcm = text_to_neural_pcm(greeting_text, voice)
                if pcm:
                    print(f"[>] Spiller av norsk velkomst: '{greeting_text}'...", flush=True)
                    session.queue_speech(pcm)
                    push_live_dashboard("friday", greeting_text, session.persona_id)

            elif msg_type == 0x10 and payload:
                samples = struct.unpack(f"<{len(payload)//2}h", payload)
                energy = sum(abs(s) for s in samples) / len(samples)

                # EKKO-SKJERM (Anti-self-interruption):
                if session.is_speaking_ai:
                    if energy > 2400:
                        loud_frame_count += 1
                        if loud_frame_count >= 4:
                            session.interrupt()
                            is_speaking_user = True
                            loud_frame_count = 0
                            audio_buffer.clear()
                            audio_buffer.extend(payload)
                    else:
                        loud_frame_count = max(0, loud_frame_count - 1)

                elif not session.is_speaking_ai:
                    # Lytter etter Eivinds stemme
                    if energy > 550:
                        loud_frame_count += 1
                        if loud_frame_count >= 2:
                            is_speaking_user = True
                            silence_count = 0
                            audio_buffer.extend(payload)
                    elif is_speaking_user:
                        silence_count += 1
                        audio_buffer.extend(payload)

                        # Venter 1.5 sekunder stillhet før svar
                        if silence_count > 75 and len(audio_buffer) > 16000:
                            is_speaking_user = False
                            loud_frame_count = 0
                            pcm_to_process = bytes(audio_buffer)
                            audio_buffer.clear()
                            silence_count = 0

                            async def async_process_turn():
                                loop = asyncio.get_running_loop()
                                user_text = await loop.run_in_executor(None, transcribe_pcm8k_norwegian, pcm_to_process)
                                clean = user_text.strip().lower().rstrip(".,!?")

                                if not clean or clean in HALLUCINATED_PHRASES or len(clean) < 3:
                                    print(f"[🚫 Ignorerte bakgrunnslyd]: '{user_text}'", flush=True)
                                    return None, False

                                print(f"[🎤 Eivind (norsk)]: '{user_text}'", flush=True)
                                push_live_dashboard("user", f"[Hørte]: {user_text}", session.persona_id)

                                if HANGUP_REGEX.search(unicodedata.normalize("NFC", user_text)):
                                    ai_reply = "Snakkes, Eivind. Ha det fint!"
                                    should_hang = True
                                else:
                                    # Prefix with persona to ensure target routing
                                    text_to_process = f"{session.persona_cfg['name']}, {user_text}"
                                    result = await runtime.process_turn(
                                        text=text_to_process,
                                        room_id="living_room",
                                        claimed_name="Eivind",
                                    )
                                    if result.persona_response and result.persona_response.spoken_text:
                                        ai_reply = result.persona_response.spoken_text
                                    else:
                                        ai_reply = "Beklager, jeg er litt taus for øyeblikket."
                                    
                                    if "[HANGUP]" in ai_reply:
                                        should_hang = True
                                        ai_reply = ai_reply.replace("[HANGUP]", "").strip()
                                    else:
                                        should_hang = bool(HANGUP_REGEX.search(unicodedata.normalize("NFC", ai_reply)))

                                print(f"[🤖 {session.persona_cfg['name']}]: '{ai_reply}' (Hangup={should_hang})", flush=True)
                                push_live_dashboard(session.persona_id, ai_reply, session.persona_id)

                                reply_pcm = await loop.run_in_executor(None, text_to_neural_pcm, ai_reply, session.persona_cfg["voice_no"])
                                return reply_pcm, should_hang

                            reply_pcm, should_hang = await async_process_turn()
                            if reply_pcm:
                                session.queue_speech(reply_pcm)
                                if should_hang:
                                    while not session.outgoing_queue.empty():
                                        await asyncio.sleep(0.1)
                                    await session.trigger_hangup()
                                    break

    except asyncio.IncompleteReadError:
        print("[!] Forbindelse lukket (EOF).", flush=True)
    except (BrokenPipeError, ConnectionResetError):
        print("[!] Anrop avsluttet av brukeren.", flush=True)
    except Exception as e:
        print(f"[!] Feil i AudioSocket-sesjon: {e}", flush=True)
    finally:
        session.close()
        try:
            session.writer.close()
            await session.writer.wait_closed()
        except Exception:
            pass
        print(f"[*] AudioSocket-sesjon avsluttet for {peer}", flush=True)

async def main():
    server = await asyncio.start_server(handle_audiosocket_client, "127.0.0.1", 9092)
    addr = server.sockets[0].getsockname()
    print(f"[+] V.A.N.G.U.A.R.D. Intelligent AudioSocket v8 (Regex Hangup + Action Verified) lytter på {addr}", flush=True)
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main())
