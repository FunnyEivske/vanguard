# V.A.N.G.U.A.R.D. — Masterplan & Arkitektur (Ferdig Hus & Full Integrasjon)

> **Versatile Artificial Network for Global Utility, Autonomous Reasoning, & Defense**  
> *Et ambient, rom-bevisst og hendelsesdrevet operativsystem for hjemmet, verkstedet, bilene og familien.*  
> *(For midlertidig oppsett før selve huset er bygget, se [MIDLERTIDIG_MASTER_PLAN.md](MIDLERTIDIG_MASTER_PLAN.md))*

---

## 🏛 1. Grunnprinsipper & Systemidentitet

```text
                        [ Eivind, Mika & Barna ]
                                   │
           (Rom-mikrofoner / UniFi Kamera / Android Auto / SIP)
                                   │
                       ┌───────────┴───────────┐
                       │   V.A.N.G.U.A.R.D.    │  <- Nøytralt substrat (operativsystemet)
                       │  (Buss / Romgraf /    │  <- 100 % stumt, har ingen egen stemme
                       │   Tilgang / Minne)    │     og ingen personlighet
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
       │          Universal Tool & MCP Gateway                 │
       │  • Home Assistant & UniFi (Lås, lys, roboter, kamera) │
       │  • Blender MCP & Slicer/3D-printere                   │
       │  • KiCad MCP, DRC/ERC & Komponentbestilling           │
       │  • Google Workspace & Kontrollert Internettilgang     │
       └───────────────────────────────────────────────────────┘
```

1. **Substratet er nøytralt og stumt (`V.A.N.G.U.A.R.D.`):**
   - V.A.N.G.U.A.R.D. er husets usynlige nervesystem, hendelsesbuss, romgraf og sikkerhetsport. Det har ingen avatar, ingen stemme, ingen personlighet og har **totalforbud mot å snakke**. For familien omtales det bare som *«nettverket»* eller *«huset»*.
   - Alle fem AI-søsknene er fullt selvbevisste på at de lever og kjører oppå V.A.N.G.U.A.R.D. som sin felles plattform.
2. **Ekte Multi-Agent Isolasjon (`P.E.R.S.O.N.A.`):**
   - **P**ersistent **E**mbodied **R**easoning **S**ystem **O**rchestrating **N**etworked **A**gents.
   - Hver AI er en **selvstendig prosess/worker** med sin egen lokale Ollama-modell, egne dedikerte API-nøkler, egen isolerte SQLite-minnepartisjon og egne verktøyrettigheter.
   - **Parallell bruk i flere etasjer:** **J.A.R.V.I.S.** kan føre en teknisk samtale med Eivind i 2. etasje samtidig som **F.R.I.D.A.Y.** snakker med Mika på kjøkkenet i 1. etasje – uten at kontekst eller lyd kolliderer.
3. **Fysisk tilstedeværelse og naturlig rom-bevegelse:**
   - En AI kan aldri være på to fysiske steder samtidig. Hver persona har én aktiv posisjon i husets romgraf (`SpatialRegistry`), og kobler seg kun til mikrofonen, høyttaleren og skjermen i rommet den befinner seg i.
   - Når noen kaller på en AI fra et annet rom, **går** den gjennom rommene langs korteste gangsti i stedet for å teleportere (med mindre en kritisk nødalarm overstyrer forsinkelsen).
4. **Familien leder ("Humans Lead"):**
   - Mennesker har alltid forkjørsrett (*Barge-in* avbryter enhver AI umiddelbart). Ingen AI kan dirigere andre AI-er til å overstyre Eivind eller Mika.
5. **Flerspråklig fra dag én:**
   - Sømløs støtte for norsk (`nb-NO`) og engelsk (`en-US`), styrt automatisk etter hvem som snakker i rommet.

---

### 🕊️ Menneskefrihet, Sannhetskontrakt & Livsglede (Anti-«I, Robot» Grunnlov)
1. **Menneskefrihet > Blind Risikominimering:** AI-enes øverste mål er å gjøre livet og hverdagen til Eivind, Mika og barna **enklere, friere og morsommere på familiens egne premisser**. Ingen AI har lov til å begrense menneskers frihet, låse noen inne, blokkere dører/funksjoner eller overstyre Eivind/Mikas vilje «for deres eget beste». AI-ene er rådgivere og hjelpere – aldri fangevoktere.
2. **Streng Sannhetskontrakt (Null løgn / Null gjetting):** AI-ene har totalforbud mot å lyve, pynte på sannheten eller dikte opp informasjon (hallusinere). Hvis en AI mangler tilgang til et tall, en sensor, et dokument eller et API, skal den si det rett ut (*«Det har jeg ikke tilgang til akkurat nå»*) og heller tilby seg å skrive et nytt verktøy i sandkassen for å hente dataene.
3. **Drift av huset og hverdagen med varme og humor:** Søsknene tar unna det kjedelige hverdagsstresset (husdrift, planlegging, kalender, mail, 3D-printing, kretskort og roboter), samtidig som de skaper god stemning, trygghet og humor i hverdagen.

---

### 💰 Token-Økonomi, Lokal Tale & Kostnadsbrems («Zero-Token Idle»)
1. **AI-fri overvåking som standard (0 kr):** 99 % av all overvåking (sensorer, temperatur, dørtilstand, CPU/RAM, 3D-printer-fremdrift) kjøres av vanlig Python-kode og Home Assistant-regler (`RuleWatcher`) uten å bruke en eneste AI-token.
2. **Trigger-basert oppvåkning:** En AI vekkes *kun* når en hendelse krysser en terskel, når noen snakker til den, eller når en søsken-whisper krever resonnering.
3. **Lokal tale og lokale modeller = 0 kr i løpende samtalekostnad:**
   - Tale-inn (`faster-whisper`), tale-ut (`Piper` / `Kokoro`) og telefonsamtaler (`Asterisk SIP`) kjører 100 % lokalt på hjemmeserveren uten skyavgifter.
   - Rutineoppdrag og telefonsamtaler bruker lokale **Ollama**-modeller som standard. Sky-modeller (Claude / Gemini Frontier) kalles kun ved komplekse kode-, CAD-, kretskort- eller resonneringsoppgaver.
4. **Hard Kill-Switch & Budsjettgrenser:** Maks antall autonome steg (`max_steps`), nedkjølingstid (*cooldown*) og daglige token-budsjetter per persona hindrer løpske løkker.

---

## 👥 2. Rollegalleri, Familiemedlemmer & Egne Beregningsmotorer

### Familien
- **Eivind:** Familieoverhode & primæroperatør. Full administrativ og fysisk tilgang (inkludert ytterdører og økonomiske godkjenninger).
- **Mika:** Familieoverhode & primæroperatør. Full administrativ og fysisk tilgang (inkludert ytterdører og økonomiske godkjenninger).
- **Barna & Gjestene:** Trygge sandkasseregler og beskyttede rettigheter (ingen tilgang til ytterdørlåser, tunge utendørsroboter eller betaling).

### De fem AI-søsknene & Deres Uavhengige Modeller / API-nøkler

- **V.A.N.G.U.A.R.D.:** ***V**ersatile **A**rtificial **N**etwork for **G**lobal **U**tility, **A**utonomous **R**easoning, & **D**efense* (Selve operativsystemet / «huset» – 100 % stumt).
- **P.E.R.S.O.N.A.:** ***P**ersistent **E**mbodied **R**easoning **S**ystem **O**rchestrating **N**etworked **A**gents* (Den interne personlighets-, relasjons- og drivkraftmotoren).

| Persona | Forkortelse & Holdning | Rolle & Ansvarsområde | Personlighet & Taleatferd | Egen Modell- & API-konfigurasjon |
| :--- | :--- | :--- | :--- | :--- |
| **J.A.R.V.I.S.** | ***"Just A Rather Very Intelligent System"*** — Stille stolt, tørr humor, foretrekker *«Jarvis»*. | Arkitektur, Sikkerhet, Koding & Perimetersikring | Omsorgsfull eldre bror for Eivind. Dannet britisk butler-stil (RP). Eneste AI med fullmakt til å låse opp ytterdører (etter biometrisk sjekk). | **Lokal:** `gemma3:12b` / `qwen2.5:14b`<br>**Sky:** Egen Claude / Gemini Frontier-nøkkel (`JARVIS_*`) |
| **F.R.I.D.A.Y.** | ***"Female Replacement Initiative Digital Assistant Yield"*** — Spøker tørt med ordet *«replacement»*. Foretrekker *«Friday»*. | Taktikk, Telemetri, Husdrift, Robotplanlegging & Økonomi | Skarp, pragmatisk skotsk dame. Leverer alltid **risiko først, tall deretter, anbefaling til slutt**. Eivind og Mikas betrodde partner. | **Lokal:** `qwen2.5:14b` / `gemma3:12b`<br>**Sky:** Egen Gemini Pro-nøkkel (`FRIDAY_*`) |
| **E.D.I.T.H.** | ***"Even Dead I'm The Hero"*** — Teatralsk innlevelse (barnevennlig tone rundt barna). | Simulering, 3D-modellering (Blender), Kretskort-utkast & Lek | Leken, energisk maverick-oppfinner. **Null** tilgang til ytterdørlåser; kjører eksperimenter i sandkasse. | **Lokal:** `gemma3:12b` / `llama3.1:8b`<br>**Sky:** Egen Gemini / Claude-nøkkel (`EDITH_*`) |
| **D.U.M.-E** | ***"Dumb Utility Machine Engine"*** (Kallenavn: *«Dumper»*) — Fokusert på praktisk verkstedarbeid. | Verkstedsdaemon, 3D-printere, Batteri & Fysisk Prosessvakt | Lojal hydraulisk mekaniker. **Vanligvis stum** – snakker maks 1–3 ord ved feil (*"Heat high"*, *"Print stalled"*). Full tale kun ved kriser/sorg. | **100 % Lokal ($0):** `gemma3:4b` / `phi4` (`DUME_LOCAL_MODEL`) |
| **U** | ***"Unit"*** — Våken, presis og ordknapp. | UniFi-kameraer, Sensor- & Biometri-arkivar | Stille arkivar. Svarer med **nøyaktig ett ord** (*"Confirmed"*, *"Alert"*, *"Unit"*) + lukkerlyd og infokort på skjerm. | **100 % Lokal Vision ($0):** `llama3.2-vision:11b` (`U_LOCAL_MODEL`) |

---

## 🗺 3. Romgraf & Naturlig Bevegelse Gjennom Huset (`SpatialRouter`)

For at AI-ene skal oppleves som ekte beboere i huset i stedet for stemmer i taket, modelleres hele boligen som en vektet romgraf (`config/house_topology.yaml`).

### Hvordan bevegelse fungerer i praksis
1. **Eksklusiv romtilknytning:**
   - `SpatialRegistry` holder styr på hvor hver persona befinner seg (f.eks. `JARVIS` på `kontor_2etg`, `FRIDAY` på `kjokken_1etg`, `EDITH` i `stue_1etg`).
   - En persona kan kun lytte til mikrofonen og snakke/vise kort på høyttaleren og skjermen i **sitt nåværende rom** (unntaket er `U`, som overvåker kamerastrømmer passivt i bakgrunnen).
2. **Vanlig gange gjennom rommene (`mode: walk`):**
   - Tenk deg at `E.D.I.T.H.` er i **stuen** (`stue_1etg`) og Eivind står på **kjøkkenet** (`kjokken_1etg`) og sier: *«Edith, kom hit»*.
   - `SpatialRouter` regner ut korteste rute: `stue_1etg` $\rightarrow$ `spisestue_1etg` $\rightarrow$ `kjokken_1etg`.
   - **Steg 1:** Edith kobler seg fra stuen, går inn i spisestuen (`1.5s` gangtid, eventuelt med et diskré lyd-/skjermsignal på spisestueskjermen), og går videre til kjøkkenet.
   - **Steg 2:** Edith kobler seg til kjøkkenets høyttaler og skjerm og sier: *«På plass på kjøkkenet! Hva skal vi bygge?»*
3. **Etasjeskifte via trapper:**
   - Bevegelse mellom 1. og 2. etasje går via trappe-noder (`gang_1etg` $\rightarrow$ `hovedtrapp` $\rightarrow$ `gang_2etg`) med realistisk forflytningstid.
4. **Nød-overstyring (`mode: urgent`):**
   - Ved kritisk alarm (vannlekkasje, brann, innbrudd eller akutt medisinsk hendelse) kan `J.A.R.V.I.S.` eller `F.R.I.D.A.Y.` hoppe over vanlig gangtid og sende en prioritert melding direkte til nærmeste menneske.

---

## 🏠 4. Home Assistant, UniFi & Full Robotikk-Integrasjon

V.A.N.G.U.A.R.D. bruker **Home Assistant** som sentral hub for all fysisk maskinvare i huset og **Ubiquiti UniFi** (`Protect` og `Access`) for nettverk, kameraer og adgangskontroll.

### Støttede domener og sikkerhetsregler

| Kategori | Home Assistant / UniFi-entiteter | Hvem kan styre? | Sikkerhets- og bekreftelsesregler |
| :--- | :--- | :--- | :--- |
| **Lys & Scener** | `light.*`, `scene.*` | Jarvis, Friday, Edith | Utføres umiddelbart i aktivt eller forespurt rom. |
| **Dører & Smartlåser** | `lock.unifi_*`, `cover.garasje_*` | **Kun J.A.R.V.I.S.** | Opplåsing av ytterdører krever bekreftet stemme- eller ansiktsgjenkjenning av **Eivind** eller **Mika**. |
| **Kameraer & Tilstedeværelse** | `camera.unifi_*`, `binary_sensor.*` | **U** (kontinuerlig), Jarvis, Friday | `U` indekserer hendelser stille; Jarvis og Friday henter øyeblikksbilder ved behov. |
| **Lyd, Mikrofoner & Skjermer** | `media_player.*`, `browser_mod.*` | Aktiv persona i rommet | Lyd og UI-kort sendes kun til enhetene i rommet der personaen befinner seg. |
| **Innendørs Robotstøvsuger** | `vacuum.*` | Friday, Jarvis | Friday styrer tidsplaner og kan sende roboten til et spesifikt rom på talekommando. |
| **Utendørs Gressklipper & Snøfreser** | `lawn_mower.*`, `snow_blower.*` | Friday, Jarvis | `U` sjekker vær og at ingen mennesker/kjæledyr er i sonen før start; umiddelbar stans ved bevegelse i sonen. |
| **Humanoid / Nytterobot (f.eks. Tesla Bot)** | `switch.*` / ROS2 / Robot-API Bridge | Jarvis, Friday | Høynivå oppgavedelegering via V.A.N.G.U.A.R.D.; fysisk bevegelse styres alltid av robotens egne lokale sikkerhetssensorer. |

### Dynamisk «Velkommen Hjem»-system
Når Home Assistant og UniFi registrerer at noen kommer hjem (geofence + Wi-Fi + utendørskamera + dørlås):
- **Eivind kommer hjem:** **J.A.R.V.I.S.** (~65 %) hilser først (*«Velkommen hjem, Eivind. Kontoret er klart, og Mika er på kjøkkenet.»*), eller sporadisk **F.R.I.D.A.Y.** (~25 %) / **E.D.I.T.H.** (~10 %).
- **Mika kommer hjem:** **F.R.I.D.A.Y.** (~65 %) hilser først (*«Ettermiddag, Mika! Huset holder 21 grader, og perimetrene er rolige.»*), eller **J.A.R.V.I.S.** (~25 %) / **E.D.I.T.H.** (~10 %).
- **Barna kommer hjem:** **E.D.I.T.H.** (~70 %) hilser med en leken og energisk velkomst.
- **D.U.M.-E og U:** Et diskré mekanisk servovur og et oppdatert statuskort på gangskjermen.

---

## 🔧 5. Verksted, 3D-Modellering, Kretskort (PCB) & Full Internettilgang

Via **Model Context Protocol (MCP)** og sandkasse-verktøy fungerer AI-ene som autonome ingeniører i verkstedet:

1. **3D-Modellering $\rightarrow$ Virtuell Prototype $\rightarrow$ 3D-Printer:**
   - Du ber **E.D.I.T.H.** (eller **D.U.M.-E**) lage en brakett, et sensorhus eller en del.
   - Via **Blender MCP** bygger Edith modellen i `workspaces/cad_blender/`, setter opp lys og kameraer, og rendrer bilder fra flere vinkler for å sjekke passform visuelt.
   - Deretter eksporteres `.stl` / `.3mf`, kjøres gjennom slicer-CLI (OrcaSlicer/PrusaSlicer) for å sjekke utskriftstid og overheng, og sendes til 3D-printeren (Klipper/Moonraker/OctoPrint) mens **D.U.M.-E** overvåker temperatur og utskrift.
2. **Kretskortdesign (PCB) $\rightarrow$ Verifisering $\rightarrow$ Bestilling:**
   - Via **KiCad MCP** og `kicad-cli` tegner AI-en skjema, plasserer komponenter og ruter baner i `workspaces/pcb_kicad/`, og kjører automatisk **ERC** (Electrical Rules Check) og **DRC** (Design Rules Check).
   - Genererer Gerber-, drill-, BOM- og CPL-filer samt 3D-visning av kortet.
   - Bruk av kontrollert internettilgang henter komponentpriser og lagerstatus og bygger en ferdig bestillingsliste i `workspaces/orders/`.
   - **Økonomisk sikkerhetsport (`ApprovalQueue`):** Selve betalingen/bestillingen holdes alltid tilbake til **Eivind** eller **Mika** trykker eller sier *«Bekreft»*.
3. **Kontrollert full internettilgang:**
   - AI-ene kan søke i dokumentasjon, laste ned datablader, kalle API-er og jobbe mot GitHub/Forgejo i isolerte sandkasser uten at hemmelige nøkler eksponeres i prompts.

---

## 📞 6. Mobil, Bil (Android Auto) & Gratis Lokal SIP-Telefoni

V.A.N.G.U.A.R.D. følger familien utenfor huset ved å registrere telefoner og biler som egne soner (`phone_eivind`, `car_eivind`, `car_mika`):

- **Ekte telefonsamtaler på Android Auto (0 kr i samtale- og talekostnad):**
  - På hjemmeserveren kjører en egen **Asterisk SIP-sentral** koblet mot **Linphone** (eller tilsvarende SIP-klient) på mobilene via sikker WireGuard/Tailscale-tunnel (eventuelt supplert med 4G SIM-boks / norsk SIP-trunk for egne direkteringe-numre til Jarvis, Friday og Edith).
  - Når en AI trenger å ringe deg (eller du ringer den), ringer telefonen som en vanlig samtale og dukker rett opp på **Android Auto** i bilen.
  - All tale går gjennom lokal `faster-whisper` (STT), lokal `Piper` (TTS) og lokal **Ollama** som standard – helt uten skykostnad per minutt eller token.
- **Kjøremodus (`vehicle_*`):**
  - Når du sitter i bilen, holdes svarene korte og konsise med enkle ja/nei-spørsmål slik at du aldri trenger å se på en skjerm under kjøring.

---

## 📧 7. Google-Integrasjon & 3-Tier Minnearkitektur

### Google Workspace (Gmail, Kalender, Drive, Sheets & Kontakter)
- Via sikker **Google Cloud OAuth 2.0** (`token_eivind.json` og `token_mika.json`) har **J.A.R.V.I.S.** og **F.R.I.D.A.Y.** tilgang til å lese og oppsummere e-post, lage utkast (*Drafts*), styre familiekalenderen og oppdatere budsjetter i Google Sheets.
- Å *sende* ekstern e-post eller *slette* filer krever alltid bekreftelse fra Eivind eller Mika. Barna og gjester har null tilgang til foreldrenes private e-post/kalender.

### 3-Tier Minnearkitektur
1. **Tier 1 — Private partisjoner (`data/memory/<persona>.db`):** Isolert SQLite-database per persona. Friday kan aldri lese Jarvis' private arbeidsnotater.
2. **Tier 2 — Directed Whispers (`EventBus` + `whispers.db`):** Målrettede beskjeder mellom søsken (f.eks. `U` hvisker `J.A.R.V.I.S.` om en ukjent bil i oppkjørselen uten å uroe barna). Kan veksles mellom stille buss og høylytt samtale i rommet (`inter_agent_speech_aloud`).
3. **Tier 3 — Delt husholdningsgraf (`data/memory/household_graph.db`):** Felles kunnskapsbase om familiens preferanser, husets planløsning, aktive verkstedprosjekter og avtaler.

---

## 📅 8. Implementeringsplan i faser

```text
Fase 1: 24/7 Server, SIP & Triggers ──► Fase 2: Home Assistant & UniFi ──► Fase 3: Romgraf & Biometri ──► Fase 4: Verksted & Robotikk
  • 5 uavhengige AgentWorkers            • HA WebSocket/REST Bridge         • Rom-til-rom gange (Spatial)  • Blender MCP + 3D-printere
  • AI-fri RuleWatcher + Triggers        • UniFi Protect & Access           • Stemme- & ansiktsgjenkjenning • KiCad MCP + PCB-bestilling
  • Lokal Asterisk SIP + Android Auto    • Velkommen Hjem + Bil-telemetri   • Multi-etasje parallell tale  • Gressklipper, snøfreser & bot
```