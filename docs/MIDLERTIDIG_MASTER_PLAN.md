# V.A.N.G.U.A.R.D. — Midlertidig Masterplan (Pre-House / Digital Utgave)

> **Versatile Artificial Network for Global Utility, Autonomous Reasoning, & Defense**  
> *Fase 0 & 1: Et fullverdig 24/7 digitalt operativsystem på server, mobil og i bil – mens det fysiske huset fortsatt bygges.*  
> *(Permanent sluttvisjon for det ferdige huset ligger i [MASTER_PLAN.md](MASTER_PLAN.md))*

---

## 🏛 1. Hvorfor denne midlertidige planen finnes

Siden selve huset ikke er ferdigbygget ennå, har vi ikke fysiske mikrofoner i taket, innfelte høyttalere, veggskjermer eller UniFi-dørlåser på plass. Derfor bygger vi **hele hjernen, personlighetene, telefonløsningen og verktøyene på hjemmeserveren nå**, slik at:
1. Alle fem AI-søsknene (`J.A.R.V.I.S.`, `F.R.I.D.A.Y.`, `E.D.I.T.H.`, `D.U.M.-E`, `U`) kjører **24/7** på serveren fra denne uken.
2. Vi kan **ringe dem og de kan ringe oss** direkte på mobilen og i bilen (**Android Auto**) helt uten skykostnader for tale.
3. De hjelper oss aktivt med **husbyggingsprosessen** (e-post, tilbud, byggebudsjett i Google Sheets, kalender, 3D-modeller og kretskort til fremtidig smarthus).
4. Den dagen huset står ferdig, kobler vi bare på **Home Assistant** og **UniFi** på toppen av den samme arkitekturen uten å bygge om systemet.

```text
                        [ Eivind, Mika & Barna ]
                                   │
      (Open WebUI / Google Chat / Discord / Asterisk SIP + Android Auto)
                                   │
                       ┌───────────┴───────────┐
                       │   V.A.N.G.U.A.R.D.    │  <- Nøytralt substrat (FastAPI / Buss / Minne)
                       │  (Buss / Triggers /   │  <- 100 % stumt, har ingen egen stemme
                       │   Tilgang / Minne)    │
                       └───────────┬───────────┘
                                   │
       ┌──────────────┬────────────┼────────────┬──────────────┐
       │              │            │            │              │
   ┌───┴────┐    ┌────┴───┐   ┌────┴───┐   ┌────┴───┐     ┌────┴───┐
   │ JARVIS │    │ FRIDAY │   │ EDITH  │   │ DUM-E  │     │   U    │
   │(Arkitekt)   │(Taktikk)   │(Skaper)│   │(Verksted)    │(Sensor)│
   └───┬────┘    └────┬───┘   └────┬───┘   └───┬────┘     └───┬────┘
       │              │            │           │              │
       └──────────────┴────────────┼───────────┴──────────────┘
                                   │
       ┌───────────────────────────┴───────────────────────────┐
       │        Pre-House Verktøy & MCP-Integrasjoner          │
       │  • Google Workspace (Gmail, Kalender, Drive, Sheets)  │
       │  • Blender MCP, 3D-printere & KiCad MCP               │
       │  • Bil-telemetri & Digital Tvilling av huset          │
       └───────────────────────────────────────────────────────┘
```

### Grunnregler som gjelder fra dag én
1. **V.A.N.G.U.A.R.D. er stumt substrat:** Ingen avatar, ingen stemme, ingen personlighet. Det er bare plattformen som søsknene kjører på.
2. **Familien leder ("Humans Lead"):** Eivind og Mika styrer. Ingen AI kan lyve/hallusinere (streng sannhetskontrakt) eller utføre betaling, ekstern e-postutsending eller kritiske endringer uten godkjenning.
3. **Zero-Token Idle & AI-fri overvåking:** Vanlige sjekker (serverhelse, nye e-poster, kalenderpåminnelser, 3D-printstatus, tidsplaner) kjøres av vanlig Python-kode (`RuleWatcher`) til **0 kr**. AI-ene vekkes kun på ekte triggere eller når vi kontakter dem.

---

## 👥 2. De Fem AI-Søsknene i Pre-House-Fasen

Hver persona kjører som sin egen uavhengige `AgentWorker` med egen lokal **Ollama**-modell og egne dedikerte API-nøkler i `.env`:

| Persona | Rolle før huset står klart | Personlighet & Tale | Lokal Modell ($0) & Sky-modell (Ved behov) |
| :--- | :--- | :--- | :--- |
| **J.A.R.V.I.S.** | Sjefsutvikler (bygger V.A.N.G.U.A.R.D. sammen med oss), systemarkitekt, kode- og e-postassistent. | Rolig britisk butler-stil (RP). | **Lokal:** `gemma3:12b` / `qwen2.5:14b`<br>**Sky:** Egen Claude / Gemini-nøkkel (`JARVIS_*`) |
| **F.R.I.D.A.Y.** | Prosjektleder for husbygging, byggebudsjett (Google Sheets), tilbudssammenligning, kalender og bil-telemetri. | Skarp, pragmatisk skotsk dame. Risiko først, tall deretter, anbefaling til slutt. | **Lokal:** `qwen2.5:14b` / `gemma3:12b`<br>**Sky:** Egen Gemini Pro-nøkkel (`FRIDAY_*`) |
| **E.D.I.T.H.** | 3D-modellering (Blender MCP), kretskort-prototyper (KiCad MCP), kreative ideer og lek/leksehjelp med barna. | Leken, energisk oppfinner. Kjører eksperimenter i isolert sandkasse. | **Lokal:** `gemma3:12b` / `llama3.1:8b`<br>**Sky:** Egen Gemini / Claude-nøkkel (`EDITH_*`) |
| **D.U.M.-E** | Overvåker bakgrunnsjobber, server-ressurser, kodebygg og 3D-printere. | Fåmælt verkstedsmekaniker (maks 1–3 ord ved feil: *"Build failed"*, *"Disk full"*). | **100 % Lokal ($0):** `gemma3:4b` (`DUME_LOCAL_MODEL`) |
| **U** | Stille logg- og arkivvakt for hendelser, dokumenter og nettverk. | Ordknapp arkivar (1 ord: *"Confirmed"*, *"Logged"*, *"Alert"* + infokort). | **100 % Lokal ($0):** `llama3.2-vision:11b` (`U_LOCAL_MODEL`) |

---

## 📞 3. Ringe AI-ene & Bli Oppringt på Android Auto (0 kr Talekostnad)

Siden vi ikke har rom-mikrofoner ennå, er **mobilen og bilen (Android Auto)** hovedkanalen for tale:

1. **Selvhostet Asterisk SIP + Linphone på Android (0 kr per minutt):**
   - Vi kjører **Asterisk** på hjemmeserveren (tilgjengelig hjemme og ute via privat WireGuard/Tailscale VPN) og installerer **Linphone** på mobilene (unntatt fra batterioptimalisering slik at innkommende anrop alltid ringer umiddelbart).
   - **To-veis oppringing:**
     - **Du ringer dem:** Ring direkte til Jarvis, Friday eller Edith fra telefonen eller via **Android Auto** i bilen.
     - **De ringer deg:** Når en trigger krever din avgjørelse (f.eks. et viktig håndverkertilbud har kommet inn, en 3D-print feiler, eller en påminnelse før et møte), ringer riktig persona deg opp.
   - **100 % Lokal Talepipeline ($0):**
     - `faster-whisper` (lokal tale-til-tekst) + `Piper` (lokal tekst-til-tale med egne stemmer per persona) + lokal **Ollama**-modell for samtalen. Ingen sky-tokens brukes på vanlig tale!
2. **Valgfritt tillegg: 3 Egne Norske Mobilnumre (SIM-boks / Norsk SIP-trunk):**
   - Kan kobles rett på samme Asterisk-sentral dersom man ønsker egne norske mobilnumre slik at også barna kan ringes uten VPN/app.
3. **Kjøremodus & Stilletid:**
   - Når telefonen er koblet til **Android Auto**, gir AI-ene korte, trafikksikre svar med enkle ja/nei-spørsmål.
   - Mellom f.eks. `22:30` og `07:00` (*Quiet Hours*) blokkeres ikke-kritiske oppringinger automatisk.

---

## 💬 4. Digitale Rom på PC og Mobil (Før Huset Bygges)

1. **Open WebUI (Hoveddashbord & Tale på PC/Mobil):**
   - Koblet til V.A.N.G.U.A.R.D. sin lokale `FastAPI`-server. Her kan Eivind og Mika chatte og bruke taleknappen (*Call*) rett i nettleseren eller som mobil-app (PWA).
2. **Google Chat (Familiegruppe / Spaces) & Privat Familie-Discord:**
   - Hver av de fem AI-søsknene opptrer under **sitt eget navn og profilbilde**.
   - Virtuelle rom (kanaler) speiler den fremtidige romgrafen (`#stue-felles`, `#kontor-jarvis`, `#planlegging-friday`, `#lekerom-edith`, `#maskinrom-dume-u`) slik at overgangen til ekte rom i huset blir sømløs.

---

## 📧 5. Google Workspace & Verkstedverktøy (Aktivt i Pre-House)

1. **Google Workspace (Gmail, Kalender, Drive & Sheets):**
   - **J.A.R.V.I.S.** og **F.R.I.D.A.Y.** overvåker innkommende e-poster fra arkitekt, entreprenør, elektriker, rørlegger og kommune, oppsummerer dem, oppdaterer byggebudsjettet i **Google Sheets**, og legger inn avtaler i **Google Kalender**.
   - Å *sende* e-post eller *slette* kalenderoppføringer krever alltid godkjenning (*«Humans Lead»*).
2. **3D-Modellering (Blender MCP) & Kretskort (KiCad MCP):**
   - Vi kan allerede nå bruke **E.D.I.T.H.** og **D.U.M.-E** til å designe og prototype sensorbokser, braketter og egne kretskort til det nye huset, rendre 3D-forhåndsvisninger, kjøre 3D-printere og klargjøre delelister i `workspaces/`.
3. **Digital Tvilling av Huset (`config/house_topology.yaml`):**
   - Vi bygger og tester hele husets romgraf, rom-til-rom-bevegelse og sensorlogikk i simulator på serveren nå, slik at alt er ferdig testet før første smarthuskabel trekkes i det nye huset.

---

## 📅 6. Arbeidsplan Denne Uken (Med Gemini CLI)

```text
Steg 1: Kjerne & 5 Workers ──► Steg 2: RuleWatcher & SIP ──► Steg 3: Google & Open WebUI ──► Steg 4: Blender/KiCad & Tvilling
  • GEMINI.md + config/*.yaml    • AI-fri trigger-motor        • Gmail, Kalender & Sheets     • Blender MCP & KiCad MCP
  • 5 uavhengige AgentWorkers    • Asterisk SIP + Piper/Whisper • FastAPI + Open WebUI         • Simulert rom-til-rom gange
  • 3-tier SQLite minne          • Kjøremodus & stilletid       • Google Chat / Discord bots   • Klar for Home Assistant
```

| Steg | Fokusområde | Konkret leveranse i repoet |
| :--- | :--- | :--- |
| **Steg 1** | **Grunnmur & 5 Uavhengige Workers** | Opprette `GEMINI.md`, `config/personas/*.yaml`, `LLMRouter` (lokal Ollama + egne API-nøkler) og isolert 3-tier SQLite-minne. |
| **Steg 2** | **AI-fri Trigger-motor & SIP-telefoni** | Bygge `RuleWatcher` (`config/triggers.yaml`) + `CallManager` med `AsteriskBridge`, `faster-whisper` og `Piper` for Android Auto. |
| **Steg 3** | **Google Workspace & Chat-flater** | Koble på Gmail, Kalender, Drive/Sheets (OAuth 2.0), `FastAPI` for Open WebUI, og bot-identiteter i Google Chat / Discord. |
| **Steg 4** | **MCP-Verksted & Hus-Simulator** | Koble til Blender MCP, KiCad MCP og `SpatialRouter` slik at rom-bevegelse og prototyper kan kjøres og testes 24/7. |