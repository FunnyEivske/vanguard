# V.A.N.G.U.A.R.D. v3 — Arkitektur- & Byggeplan (Visuelt Kontrollsenter & Pi-integrasjon)

Dette dokumentet beskriver utvidelsen av V.A.N.G.U.A.R.D. til v3, med fokus på et komplett, visuelt Command Deck (:8088), autonom prosjektstyring via Gemini CLI, og dyp integrasjon med Home Assistant / Raspberry Pi.

---

## 1. Kartlegging & Topologi (`ei-co` + Raspberry Pi)

Systemet vedlikeholder en helhetlig, levende topologi over hele infrastrukturen:
- **`ei-co` (Server/Hovedvert):**
  - AI-kjerne (Ollama, Piper TTS, Faster-Whisper, V.A.N.G.U.A.R.D. Core, EventBus).
  - VoIP/Telefoni (Asterisk 20 SIP).
  - Docker-tjenester (Forgejo, Media, Dashboard, AI WebUI).
- **Raspberry Pi (Smarthus & Retrogaming):**
  - Home Assistant (Plejd, lys, klimasensorer, scener, automatiseringer).
  - RetroPie / EmulationStation.
  - Systemd- og Docker-tjenester, temperatur, disker og ressursbruk.
- **Topologilagring i Tier 3 SQLite (`data/memory/household.db`):**
  - Tabeller for `infrastructure_nodes`, `ha_entities`, `active_automations`, `system_health`.
  - Kontinuerlig oppdatert via `RuleWatcher` og direkte API/SSH-pooling.

---

## 2. Arkitektur- & Moduloversikt

### Modul A: Gemini CLI Worker (`src/vanguard/tools/gemini_cli_bridge.py`)
- **Autonom utviklerkraft:** Lar J.A.R.V.I.S., F.R.I.D.A.Y. og autoriserte personas spinne opp isolerte `gemini`-oppdrag i bakgrunnen for avansert koding, feilsøking, filendringer og automatiseringer.
- **Prosesskontroll:** Kjører som subprocess i eget PID-rom med støtte for `pause`, `resume`, `terminate` og sanntids logg-capture.
- **Live WebSocket Strømming:** Sender verktøykall, shell-kommandoer, diffs og statusmeldinger direkte inn i Command Deck over `/api/ai/live-feed` og `/api/workshop/stream`.
- **ApprovalQueue:** Kritiske operasjoner (filsletting, systemd-endringer, produksjons-pushes) holdes i ventekø inntil godkjenning via UI eller muntlig bekreftelse fra Eivind.

### Modul B: Home Assistant & Raspberry Pi Bro (`src/vanguard/tools/ha_bridge.py` & `pi_ssh.py`)
- **Sikker tilkobling:** Bruker variabler fra `/home/eivind/vanguard/.env` (`HA_URL`, `HA_TOKEN`, `PI_HOST`, `PI_PORT`, `PI_USER`, `PI_PASSWORD`). Ingen legitimasjon lekkes eller logges.
- **Home Assistant API:**
  - Hente tilstand for alle entiteter (lys, sensorer, brytere, scener).
  - Utføre handlinger (`turn_on`, `turn_off`, `toggle`, `activate_scene`).
  - Lese, validere og generere automasjons-YAML, samt kalle `homeassistant.reload_automations`.
- **Raspberry Pi SSH & Systemkontroll:**
  - Lese CPU-temperatur (`vcgencmd measure_temp`), disk, minne og oppetid.
  - Overvåke systemd-tjenester (Home Assistant, RetroPie, Plejd).
  - Synkronisere og hente logger ved behov.

### Modul C: Kostnads-, Token- & Budsjettregnskap (`src/vanguard/core/cost_tracker.py`)
- **Sanntids sporing:**
  - Hver LLM-forespørsel (lokal Ollama, Gemini Flash/Pro, Gemini CLI) registreres med `prompt_tokens`, `completion_tokens`, estimert kostnad i USD og NOK (med oppdatert USD/NOK-kurs).
  - Lokal Ollama logges med $0.00 / 0,- NOK.
- **Budsjetthåndhevelse:**
  - Henter `DAILY_BUDGET_NOK` og `MONTHLY_BUDGET_NOK` fra `.env`.
  - Ved 80% varsles Eivind i Command Deck / UI / Tale.
  - Ved 100% sperres eksterne sky-API-er automatisk, og forespørsler faller sømløst tilbake til lokal Ollama (`gemma4:e2b` / `dolphin-llama3:8b`) med mindre Eivind eksplisitt godkjenner overskridelse.

### Modul D: Visuelt Kontrollsenter i Command Deck (:8088)
- **Fane 1: Visuell Topologi & Smarthus-observatorium:**
  - Grafisk, illustrert arkitekturkart (SVG/Canvas) som viser forbindelsen mellom `ei-co` og Raspberry Pi.
  - Noder for Docker-containere, GPU, Asterisk VoIP, Home Assistant, Plejd-lys og sensorer.
  - Sanntids puls/glød på aktive noder og direkte hurtigbrytere for lys, scener og tjenester.
- **Fane 2: Kostnads- & Ressursregnskap:**
  - Visualisering av forbruk (dags- og månedsbudsjett), fordeling mellom lokal AI og sky-API-er, og historisk graf.
- **Fane 3: Integrasjoner & Konfigurasjon:**
  - Videreført og sømløst integrert med MCP-kort, API-nøkkelstatus og persona-justeringer.
- **Fane 4: Prosjektverksted & Gemini CLI Live-feed:**
  - Visuelt filtre over prosjektene, live fargekodet diff-visning, terminal- og loggstrøm.
  - "On the fly"-kontrollpanel med pause/stopp/fortsett for bakgrunnsagenter og Gemini CLI-oppdrag.
  - Brainstorm-modus for felles strategisesjon mellom J.A.R.V.I.S., F.R.I.D.A.Y. og E.D.I.T.H.

---

## 3. Sikkerhet og Git-retningslinjer
- Ingen passord, nøkler eller IP-er skrives i klartekst i kildekode eller logger.
- Alle henvendelser mot Pi og HA håndteres asynkront med timeouts og fallback dersom enhetene er utilgjengelige.
- Alle filer lagres lokalt og synkroniseres mot lokal Forgejo (Ei-Co Code).
