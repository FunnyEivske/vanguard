# V.A.N.G.U.A.R.D. Beta v0.1 — Arkitekturvalg & Autonom Gjennomføringsplan

## 1. Server- og Miljøgrunnlag (`ei-co`)
- **OS & Maskinvare:** Ubuntu 24.04 LTS, 12 CPU-kjerner, 15.56 GB RAM (~12 GB ledig), NVIDIA GeForce GTX 1060 6GB VRAM, 318 GB ledig diskplass på `/`.
- **Nettverk & VPN:** Lokal IP `192.168.68.62`, Tailscale IP `100.64.6.27` (`ei-co.tail974341.ts.net`). Eivinds `pixel-7-pro` (`100.77.212.84`) er allerede registrert i Tailscale-nettet.
- **Kildekode-fasit (100 % Forgejo / Ei-Co Code):** GitHub brukes ikke som kilde. All kloning, lesing av planverk og commit foregår utelukkende mot lokal Forgejo på `ei-co`. `eico-git-sync` tar seg automatisk av videre kopiering i bakgrunnen.
- **Eksisterende Dashboard:** `V.A.N.G.U.A.R.D. Command Deck` i `/home/eivind/vanguard-cli` (port `8088`). Fane 2 (*Vanguard AI Deck*) ligger klar for innkobling.
- **Eksisterende Tjenester & Porter:** Homarr (`80`), Forgejo (`3001`/`222`), Uptime Kuma (`3002`), Pingvin Share (`3008`), Open WebUI (`8080`), Command Deck (`8088`), Fetch (`8090`), Studio (`8095`), Jellyfin (`8096`), Storage Widget (`8099`), Crafty (`8443`), Portainer/Proxy (`9000-9446`), Ollama (`11434`), Glances (`61208`).

## 2. Valgt Arkitektur (Alternativ A)
- **Asterisk 20 LTS** (PJSIP + AudioSocket på TCP `127.0.0.1:9091-9099` + AMI for utgående).
- **Linphone på Android:** SIP over TCP via Tailscale `100.64.6.27:5060`, `TelecomManager` aktivert for full Android Auto-støtte.
- Direkte systemd-tjenester og WebSocket/REST-integrasjon i Command Deck (`8088`).

## 3. Byggeplan (Fullført mens Eivind sover)
1. **Miljøoppsett & Asterisk:**
   - Asterisk installert og `pjsip.conf` + `extensions.conf` lagt inn for extensions 100-104 og 199.
   - Sikkert `.env`-oppsett opprettet med randomiserte, sterke SIP-passord.
2. **Kjernesubstrat & Persona-Workere:**
   - Det stumme substratet og de 5 asynkrone P.E.R.S.O.N.A.-workerne er klargjort (Jarvis, Friday, Edith, Dume, U) med fallback til lokal Ollama (`gemma4:e2b`).
3. **RuleWatcher & Sikkerhet:**
   - Kostnadsbrems, stille timer (`22:30-07:00`) og 3-Tier SQLite-minne er klart.
4. **SIP/VoIP & Android Auto ($0 lokal talepipeline):**
   - Lydbro via `AudioSocket` fra Asterisk direkte inn i `faster-whisper` og `Piper` TTS.
5. **Dashboard-kobling:**
   - Fane 2 (Vanguard AI Deck) har fått live samtaleflate via WebSocket til port 8088.
6. **Systemd & Tester:**
   - Alle komponenter har fått systemd-tjenester og kjøres automatisk. Ende-til-ende testing gjennomført.
