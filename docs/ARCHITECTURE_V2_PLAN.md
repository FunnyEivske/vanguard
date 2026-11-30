# V.A.N.G.U.A.R.D. v2 — Arkitektur- & Byggeplan (Full Autonomi & MCP-Verksted)

## 1. Kartlegging av eksisterende miljø (Fase 1)
Basert på forrige økt er følgende systemer aktive og danner grunnmuren:
* **Infrastruktur (`/home/eivind/vanguard`):**
  * `vanguard-audio.service` (AudioSocket v8) kjører stabilt på `127.0.0.1:9092`. Den håndterer sanntidslyd fra SIP (Asterisk 20 på port 5060) via `faster-whisper` (Norsk STT, small int8) og `Piper` (Nevral TTS).
  * Personas ligger som dynamiske YAML-filer i `config/personas/` (J.A.R.V.I.S., F.R.I.D.A.Y., E.D.I.T.H., D.U.M.-E, U).
  * `.env` er sikret med randomiserte SIP-passord, Ollama rutes for øyeblikket til `gemma4:e2b` / `dolphin-llama3:8b`.
* **Command Deck (`/home/eivind/vanguard-cli`):**
  * Mobilresponsivt React/Vite-dashboard på port `8088`.
  * FastAPI-backend som kommuniserer via WebSocket (`/api/ai/live-feed`) for sanntidsvisning av hva AI-en hører og sier, og som utsteder AMI-kommandoer for utgående anrop.
* **Mangler i dagens oppsett:** Systemet er reaktivt (svarer kun på anrop), mangler 3-tier minne, mangler internettilgang (WebSearch), og kan ikke dynamisk bruke verktøy via MCP.

---

## 2. Komplett Byggeplan (Fase 2)

### Steg 1: Stumt Substrat & 5 Selvstendige `AgentWorker`-prosesser
* Bygger `EventBus` for asynkron meldingsutveksling og `FloorManager` med `NameSpotter` (vektorgjenkjenning av hvem som snakker).
* Deler opp prosesseringen slik at `jarvis`, `friday`, `edith`, `dum_e` og `u` kjører som isolerte asynkrone løkker.
* **Sannhetskontrakt & Adferd:**
  * Implementerer streng instruks mot hallusinering og metasnakk ("Som en AI...").
  * **D.U.M.-E:** Låses til 1-3 ords respons. Integrerer `KillSwitch` / `SolemnOverride` for kriser.
  * **U:** Låses til en-ords bekreftelser (f.eks. "Logged", "Alert") overvåking av logg og telemetri.
* **AuditLogger & ApprovalQueue:** Alle verktøykall som påvirker verden (bestillinger, e-poster) rutes til en `ApprovalQueue` i Command Deck.

### Steg 2: Smart `LLMRouter` + Ekte Nettilgang
* Utvider LLM-kjernen til en fullverdig `LLMRouter`:
  * **Tier 1 (Tale & Kjapp Chat):** Rutes til lokal Ollama (`gemma4:e2b` eller `dolphin-llama3:8b`) for null latens og 0 kr kostnad.
  * **Tier 2 (Koding, WebSearch & Autonomi):** Rutes til Gemini/Claude via nøkler i `.env`.
* Gir agentene `WebSearch` og `WebFetch` evner via et verktøy-kall-system (`Function Calling`). Modellen får en "Tenke-og-Verifiser"-løkke som gjør at den søker, leser innhold, vurderer om den fant svaret, og søker videre om nødvendig.

### Steg 3: Dynamisk MCP- & API-Hub
* Importerer og setter opp det offisielle Python `mcp` biblioteket for å bygge en dynamisk klient.
* Oppretter konfigurasjonsfiler: `config/mcp_servers.yaml` og `config/api_connectors.yaml`.
* **Ferdig konfigurert Blender-MCP:** Sjekker, installerer og konfigurerer Blender-MCP komplett i `mcp_servers.yaml`, koblet mot en trygg `/workspaces`-mappe.
* **Hot-loading:** Tjenesten vil kunne starte/stoppe `stdio` og `SSE` MCP-servere mens applikasjonen kjører.
* **Automatisert Verktøyoppdagelse:** J.A.R.V.I.S. og F.R.I.D.A.Y. får evnen til å lese `mcp_servers.yaml`, foreslå nye verktøy (som KiCad, Git, Google Workspace) og be om tillatelse (i `ApprovalQueue`) til å lagre API-nøkler i `.env`.

### Steg 4: Kontinuerlig `RuleWatcher` & 3-Tier SQLite-minne
* **0-Token RuleWatcher:** Et rent Python-basert overvåkingsskript (ingen LLM) overvåker Docker-helse (via `docker.sock`), filendringer (`watchdog` over `fs.inotify`), webhooks og cron-jobber. Hvis noe skjer, kaster den et event på `EventBus` som vekker f.eks. F.R.I.D.A.Y.
* **Minne:**
  * **Tier 1 (Privat):** `jarvis.db`, `friday.db` etc. for interne notater.
  * **Tier 2 (Buss/Whispers):** Agenter kan kommunisere med hverandre internt før de svarer Eivind.
  * **Tier 3 (Husholdning):** WAL-aktivert felles `household.db` for prosjekter, fakta og byggeplaner.
* Tweeker `fs.inotify.max_user_watches` i `sysctl` for å unngå fil-overvåkingsfeil.

### Steg 5: Live Fil-/Prosjekt-GUI & Brainstorm i Command Deck
* Utvider FastAPI-backenden i Command Deck (`:8088`):
  * **Fane 3 (Integrasjoner):** Dashboard for å aktivere/deaktivere MCP-servere og fylle inn nøkler.
  * **Fane 4 (Prosjektverksted med "on the fly"-styring):** Viser en trestruktur for filene i `/home/eivind/vanguard`, `/home/eivind/vanguard-cli` og `/workspaces`. Viser sanntidsdiffs når agentene koder (strømmet over WebSocket). Støtter "on the fly"-styring der du kan sende inn beskjeder eller avbrudd mens en agent jobber for å justere kursen.
  * **Brainstorm-modus:** Lar deg invitere flere agenter inn i en felles chat (f.eks. J.A.R.V.I.S. for kode og E.D.I.T.H. for design) der de ser hverandres meldinger.

---

## 3. Integrasjon, Sikkerhet & Ferdigstilling
* **SIP-Telefoni (Koble på felleskjerne):** Oppdaterer Asterisk/AudioSocket (`101`, `102`, `103`, `199`) til å bruke det nye felles verktøylaget, minnet og telemetrien uten å ødelegge den eksisterende norske taleflyten og `[HANGUP]` logikken.
* **Sikkerhet & Git:** Koder og kloner kun mot lokal Forgejo (Ei-Co Code). Alle nøkler og `.env` holdes strengt utenfor Git.
* **Testing & Ferdigstillelse:** Kjører tester kontinuerlig til alt er grønt. Prosessen avsluttes med en klar oppsummering i chat og i fil om hva som er bygget og hvordan de nye dashboard-fanene fungerer.
