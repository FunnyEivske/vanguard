# V.A.N.G.U.A.R.D.

> **V**ersatile **A**rtificial **N**etwork for **G**lobal **U**tility, **A**utonomous **R**easoning, & **D**efense

> 📄 **Architectural Masterplans (Norwegian):**  
> • **[Full Masterplan (`docs/MASTER_PLAN.md`)](docs/MASTER_PLAN.md)** — Permanent target blueprint for the physical house (Home Assistant, UniFi, room-to-room traversal, robotics, MCP engineering tools, & mobile/car roaming).  
> • **[Midlertidig Masterplan (`docs/MIDLERTIDIG_MASTER_PLAN.md`)](docs/MIDLERTIDIG_MASTER_PLAN.md)** — Pre-house deployment plan while the physical house is still under construction (24/7 server workers, self-hosted SIP calls on Android Auto, Google Workspace, Open WebUI/Discord, & AI-free trigger monitors).  
> • **[AI Pair-Programming Rules (`GEMINI.md`)](GEMINI.md)** — Engineering invariants and guardrails for Gemini CLI.

**V.A.N.G.U.A.R.D.** is a self-hosted, spatially aware, event-driven **ambient AI operating substrate** designed for a human household, workshops, mobile phones, and vehicles.

Unlike conventional chatbots that wrap a single LLM in interchangeable prompts, V.A.N.G.U.A.R.D. is a **silent, neutral infrastructure layer** running **five independent AI household personas** (`J.A.R.V.I.S.`, `F.R.I.D.A.Y.`, `E.D.I.T.H.`, `D.U.M.-E`, and `U`). Each persona runs as an isolated worker process with its own dedicated local Ollama model, independent cloud API keys, private SQLite memory partition, tool permissions, and single physical or mobile location.

---

## 🏛 1. Core Architectural Invariants

1. **V.A.N.G.U.A.R.D. Is the Silent Substrate — NOT a Person**:
   - V.A.N.G.U.A.R.D. is the nervous system, event bus, spatial router, permission gate, and hardware bridge. It **cannot speak**, has **no avatar**, and possesses **no persona prompt**. To the household, it is simply *"the network"* or *"the house"*.
2. **P.E.R.S.O.N.A. True Multi-Agent Isolation**:
   - **P**ersistent **E**mbodied **R**easoning **S**ystem **O**rchestrating **N**etworked **A**gents.
   - Each persona runs as an independent async `AgentWorker` with its own `LLMRouter`, `PrivateMemoryStore`, task queue, and tool permissions—allowing `J.A.R.V.I.S.` to speak with Eivind on the second floor while `F.R.I.D.A.Y.` simultaneously talks with Mika in the kitchen or car.
3. **Single-Location Presence & Spatial Traversal**:
   - An AI persona cannot occupy two rooms at once. Personas move room-by-room through the house's weighted `SpatialGraph` (and across stairs) when summoned, or bind to mobile/vehicle sessions (`phone_eivind`, `car_eivind`) when away from home.
4. **Zero-Token Idle & AI-Free Monitoring (`RuleWatcher`)**:
   - Routine polling, sensor thresholds, and heartbeats run in plain Python / Home Assistant at **$0 token cost**. Personas stay asleep until woken by a human call, peer whisper, or verified threshold trigger (`PersonaWakeEvent`).
5. **Humans Lead & Anti-"I, Robot" Constitution**:
   - **Eivind** and **Mika** hold absolute authority. No AI can ever restrict human freedom, lock family members out, fabricate data (strict truth contract), or execute high-risk physical/financial actions without explicit confirmation.

---

## 👥 2. The Five Household Personas

| Persona | Acronym & Identity | Role & Domain | Vocal Profile & Constraints | Compute Routing |
| :--- | :--- | :--- | :--- | :--- |
| **J.A.R.V.I.S.** | *"Just A Rather Very Intelligent System"* — Dignified British estate butler (RP); prefers *"Jarvis"*. | Security, Architecture, Coding & Perimeter Lead | Calm, velvet cadence, dry wit. Sole exterior door/lock authority. Temporary crisis Lead Mode (user-overridable). | **Local**: `gemma3:12b` / `qwen2.5:14b`<br>**Cloud**: Anthropic Claude / Gemini Frontier (`JARVIS_*`) |
| **F.R.I.D.A.Y.** | *"Female Replacement Initiative Digital Assistant Yield"* — Sharp, pragmatic Scottish lady; prefers *"Friday"*. | Tactical Operations, Telemetry, Logistics & Finance | Crisp, melodic, no-nonsense. Leads with **risk first, numbers second, recommendation third**. | **Local**: `qwen2.5:14b` / `gemma3:12b`<br>**Cloud**: Google Gemini Pro (`FRIDAY_*`) |
| **E.D.I.T.H.** | *"Even Dead I'm The Hero"* — Eccentric, energetic inventor (Transatlantic). | Simulation, CAD/3D Lab, Creative & Family Recreation | Fast-talking, lively cadence. Sandboxed tools only; **zero** exterior door/lock authority. | **Local**: `gemma3:12b` / `llama3.1:8b`<br>**Cloud**: Google Gemini / Claude (`EDITH_*`) |
| **D.U.M.-E** | *"Dumb Utility Machine Engine"* (Nickname: *"Dumper"*) — Literal, loyal hydraulic mechanic. | Workshop, 3D Printers, Robotics & Process Daemon | **1–3 words max** to humans (*"Heat high"*, *"Print stalled"*). Full diagnostics over internal bus. | **Local-First ($0)**: `gemma3:4b` / `phi4` (`DUME_LOCAL_MODEL`) |
| **U** | *"Unit"* — Silent, watchful archivist & sensory observer. | UniFi Cameras, Biometric Indexing & Log Daemon | Strictly **single-word vocalizations** (*"Confirmed"*, *"Alert"*, *"Unit"*) + screen card & shutter cue. | **Local Vision ($0)**: `llama3.2-vision:11b` (`U_LOCAL_MODEL`) |

---

## 🔄 3. Two-Stage Deployment: Pre-House ➔ Permanent House

1. **Pre-House Stage ([`docs/MIDLERTIDIG_MASTER_PLAN.md`](docs/MIDLERTIDIG_MASTER_PLAN.md))**:
   - Runs 24/7 on the Linux home server before physical walls, room microphones, and ceiling speakers are installed.
   - Connects via **Open WebUI**, **Google Chat / Discord** (each persona posting under its own name/avatar), **Google Workspace** (Gmail, Calendar, Drive, Sheets for house-building tracking), **self-hosted Asterisk SIP + local `faster-whisper` & `Piper`** for real two-way phone calls on **Android Auto**, and **AI-free `RuleWatcher` triggers**.
2. **Permanent House Stage ([`docs/MASTER_PLAN.md`](docs/MASTER_PLAN.md))**:
   - Connects directly to **Home Assistant** and **Ubiquiti UniFi** (`Protect` cameras + `Access` locks).
   - Enables room-to-room spatial traversal, real-time voice + face biometric fusion (`IdentityFusionEngine`), 3D modeling/slicing/printing via **Blender MCP**, PCB design/DRC/ordering via **KiCad MCP**, indoor/outdoor robotics (vacuums, mowers, snow blowers, Tesla Bot/ROS2 bridge), and seamless car/phone roaming.

---

## 📁 4. Repository Structure

```text
vanguard/
├── README.md                          # Repository overview & quickstart (this file)
├── GEMINI.md                          # Engineering invariants & pair-programming rules for Gemini CLI
├── pyproject.toml                     # Python 3.11+ package metadata, CLI scripts, Ruff & Pytest config
├── .env.example                       # Sanitized template for per-persona API keys, HA, UniFi & Asterisk SIP
├── .gitignore                         # Excludes .env, SQLite DBs, model weights, & workspace build artifacts
├── docs/
│   ├── MASTER_PLAN.md                 # Complete target house & robotics architecture (Norwegian)
│   └── MIDLERTIDIG_MASTER_PLAN.md     # Pre-house server, Android Auto SIP & Google Workspace plan (Norwegian)
├── config/
│   ├── system_settings.yaml           # Runtime mode (pre_house/house), quiet hours, spend & loop caps
│   ├── house_topology.yaml            # Floors, rooms, stairs, mobile/car zones, traversal times & device IDs
│   ├── triggers.yaml                  # AI-free RuleWatcher thresholds & PersonaWakeEvent mappings
│   ├── mcp_servers.yaml               # MCP server definitions (blender-mcp, kicad-mcp, google-workspace)
│   ├── permissions.yaml               # 5-tier risk & biometric permission matrix per persona
│   ├── people/                        # Family profiles (Eivind, Mika, children, guests) & language prefs
│   └── personas/                      # Independent persona configs (jarvis, friday, edith, dum_e, u)
├── workspaces/                        # Sandboxed engineering workspaces (cad_blender, pcb_kicad, orders)
├── src/
│   └── vanguard/
│       ├── cli.py                     # CLI (`run`, `chat`, `call`, `enroll`, `people`, `move`, `approvals`)
│       ├── runtime.py                 # Main async orchestrator managing workers, buses, SIP & triggers
│       ├── core/                      # EventBus, RuleWatcher, SpatialRouter, FloorManager, PermissionRouter, ApprovalQueue, AuditLogger
│       ├── voice_sip/                 # CallManager, AsteriskBridge, local faster-whisper STT, local Piper TTS
│       ├── tools/                     # ToolRegistry, MCPClient, Blender3D, Print3D, KiCadPCB, Procurement, HomeAssistant, UniFi, Robotics, WebResearch
│       ├── senses/                    # VoiceIdentifier, FaceIdentifier, IdentityFusionEngine, BiometricStore
│       ├── persona/                   # Independent AgentWorker, LLMRouter (local + cloud), P.E.R.S.O.N.A. engine
│       ├── memory/                    # Tier-1 PrivateStore, Tier-2 WhisperBus, Tier-3 HouseholdGraph
│       └── output/                    # RoomAVRouter (routes speech/cards to room, phone, or car)
└── tests/                             # Pytest suite covering triggers, SIP guardrails, traversal & permissions
```

---

## 🚀 5. Quickstart (Linux Server, GitHub & Forgejo)

```bash
# 1. Clone & install
git clone <your-github-or-forgejo-url> vanguard
cd vanguard
python3 -m venv .venv && source .venv/bin/activate
pip install -e .[dev]
cp .env.example .env

# 2. Pull local Ollama models (zero-token runtime for voice calls & background daemons)
ollama pull gemma3:12b
ollama pull qwen2.5:14b
ollama pull gemma3:4b
ollama pull llama3.2-vision:11b

# 3. Enroll household members (voiceprint & face embeddings stored locally in data/biometrics.db)
vanguard enroll eivind --name "Eivind" --role family_head --record-mic --capture-cam
vanguard enroll mika --name "Mika" --role family_head --record-mic --capture-cam

# 4. Run 24/7 server core or full house runtime
vanguard run --mode pre_house
# vanguard run --mode house --speak-aloud

# 5. Lint & test before pushing to GitHub / Forgejo
ruff check .
pytest
```

### Dual-Remote Sync (GitHub + Self-Hosted Forgejo)
```bash
git remote set-url --add --push origin git@github.com:<user>/vanguard.git
git remote set-url --add --push origin git@<your-forgejo-host>:<user>/vanguard.git
```

---

## 🛡 Security & Privacy Notice
- **Zero Secrets in Git**: `.env`, API keys, OAuth tokens (`token_*.json`), Home Assistant/UniFi credentials, SIP passwords, `data/*.db`, and model weights are strictly gitignored.
- **Local Failover**: If internet drops, all five personas automatically fail over to local Ollama models, local `faster-whisper` STT, and local `Piper` TTS while retaining full local Home Assistant and UniFi control.