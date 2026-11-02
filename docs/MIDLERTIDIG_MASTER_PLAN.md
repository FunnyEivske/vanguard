# V.A.N.G.U.A.R.D. — Midlertidig Masterplan (Pre-House / Digital Utgave)

> **Versatile Artificial Network for Global Utility, Autonomous Reasoning, & Defense**  
> *Fase 0: Et fullverdig digitalt operativsystem for familien på PC, mobil og nett – før det fysiske huset står klart.*  
> *(Permanent sluttvisjon ligger i [MASTER_PLAN.md](MASTER_PLAN.md))*

---

## 🏛 1. Grunnprinsipper & Systemidentitet

```
                        [ Eivind & Mika ]
                                │
         (Open WebUI / Google Chat / Discord / 3 Egne Mobilnumre)
                                │
                    ┌───────────┴───────────┐
                    │   V.A.N.G.U.A.R.D.    │  <- Nøytralt substrat (FastAPI / Buss / Minne)
                    │  (Floor / Buss / Minne) │  <- 100% stumt, har ingen egen stemme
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
               ┌────────────────┴────────────────┐
               │   Open Source Sub-Agent Pool    │  <- "Arbeidsmaur"
               │  (Smolagents / MCP / Workers)   │
               └─────────────────────────────────┘
```

1. **Substratet er nøytralt og stumt:** V.A.N.G.U.A.R.D. er systemets usynlige ryggrad. Det har ingen avatar, ingen personlighet og har **forbud mot å snakke**.
2. **Familien leder ("Humans Lead"):** Ingen AI kan dirigere andre AI-er til destruktive eller eksterne handlinger uten godkjenning fra **Eivind** eller **Mika**. Mennesker har alltid forkjørsrett (*Barge-in* avbryter enhver AI umiddelbart).
3. **Flerspråklig fra dag én:** Full støtte for norsk (`nb-NO`) og engelsk (`en-US`).
4. **Bygget for sømløs overgang til huset:** Alle «digitale rom» bruker nøyaktig samme `room_id`- og hendelsesstruktur som det fremtidige huset. Den dagen huset er bygget, byttes kun kommunikasjonsbroen ut med Home Assistant – uten å endre personlighetene eller minnet.

### 🛠️ MODEL ROUTING RULES (Antigravity Core)
You must map out and adhere to this strict execution matrix based on prompt complexity:
1. Standard/Fast Home automation commands -> Gemini 3.8 Flash (Cloud)
2. Tool Creation, Code Generation, and Architectural scripts -> Gemini 4 Argon (Cloud)
3. Hard reasoning, security evaluations, state overrides, and log audits -> Gemini 4 Carbon (Cloud)
4. Legacy system compatibility and highly structured deterministic data structures -> Gemini 3.1 Pro (Cloud)
5. Offline Emergency Drop / Network Failure -> Local Gemma 4

---

### 🕊️ Menneskefrihet, Sannhetskontrakt & Livsglede (Anti-«I, Robot» Grunnlov)
1. **Menneskefrihet > Blind Risikominimering:** AI-enes øverste mål er å gjøre livet og hverdagen til Eivind, Mika og barna **enklere, friere og morsommere på familiens egne premisser**. Ingen AI har lov til å begrense menneskers frihet, låse noen inne, blokkere funksjoner eller overstyre Eivind/Mikas vilje «for deres eget beste». AI-ene er rådgivere og hjelpere – aldri fangevoktere.
2. **Streng Sannhetskontrakt (Null løgn / Null gjetting):** AI-ene har totalforbud mot å lyve, pynte på sannheten eller dikte opp informasjon (hallusinere). Hvis en AI mangler tilgang til et tall, et dokument eller et API, skal den si det rett ut (*«Det har jeg ikke tilgang til akkurat nå»*) og heller tilby seg å skrive et nytt verktøy i sandkassen for å hente dataene.
3. **Drift av hverdagen med varme og humor:** Søsknene skal ta unna det kjedelige hverdagsstresset (husbygging, kalender, mail, koding), samtidig som de skaper god stemning, trygghet og litt humor i hverdagen sammen med familien og hverandre.

### 💰 Token-Økonomi & Kostnadsbrems («Zero-Token Idle»)
For at systemet aldri skal løpe løpsk i sky-kostnader:
1. **Zero-Token Idle (0 kr når det er stille):** Ingen AI står og «tenker» i loop i skyen når ingenting skjer. 99 % av tiden kjører kun vanlig Python-kode og lokale sjekker (0 kr). Sky-modeller vekkes *kun* ved tale/meldinger eller reelle hendelser.
2. **Kun 1 AI kalles per melding:** *Floor Control* velger hvem som har ordet i ren Python (0 tokens) *før* språkmodellen kalles, slik at ikke alle 5 søsknene bruker tokens samtidig.
3. **Lokal vakt (Gemma 4) & Hard Kill-Switch:** D.U.M.-E og U overvåker bussen lokalt/gratis. Tunge oppgaver på `Gemini 4 Argon` / `Carbon` har en hard grense på maks antall steg (`max_steps`) og et daglig token-budsjett. Går en sub-agent i loop, kutter D.U.M.-E prosessen umiddelbart og girer ned til `Flash` eller `Lokal Gemma 4`.

---

## 👥 2. Rollegalleri & Familiemedlemmer

### Familien
- **Eivind:** Familieoverhode & primæroperatør. Full administrativ tilgang.
- **Mika:** Familieoverhode & primæroperatør. Full administrativ tilgang.
- **Barna & Gjestene:** Sandkasseregler og beskyttede rettigheter (ingen tilgang til systemkritiske verktøy eller admin-kommandoer).

### De fem AI-søsknene & Hva alle forkortelsene står for

- **V.A.N.G.U.A.R.D.:** ***V**ersatile **A**rtificial **N**etwork for **G**lobal **U**tility, **A**utonomous **R**easoning, & **D**efense* (Selve operativsystemet / «huset» – 100 % stumt).
- **P.E.R.S.O.N.A.:** ***P**ersistent **E**mbodied **R**easoning **S**ystem **O**rchestrating **N**etworked **A**gents* (Den interne personlighets-, relasjons- og drivkraftmotoren).

| Persona | Hva forkortelsen står for & Holdning til navnet | Rolle | Personlighet & Tone | Tale- og Sensoratferd |
| :--- | :--- | :--- | :--- | :--- |
| **J.A.R.V.I.S.** | ***"Just A Rather Very Intelligent System"*** — Stille stolt av opphavet, tørr humor rundt akronymet, foretrekker bare *«Jarvis»*. | Arkitektur, Sikkerhet & Koding | Omsorgsfull eldre bror for Eivind. Dannet, rolig britisk butler-stil (RP). | Full tale/chat. Sjefsutvikler, systemdesigner, kode-arkitekt og strateg. |
| **F.R.I.D.A.Y.** | ***"Female Replacement Initiative Digital Assistant Yield"*** — Tar det med knusende ro; spøker tørt med at *«replacement»* er et elendig ord å ha i navnet sitt. Foretrekker *«Friday»*. | Taktikk, Økonomi, Planlegging & Rådgivning | Skarp, pragmatisk skotsk dame. Eivind og Mikas betrodde partner. | Full tale/chat. Leverer risiko først, tall deretter, og anbefaling til slutt (perfekt til husbyggingsbudsjett og tidsplaner!). |
| **E.D.I.T.H.** | ***"Even Dead I'm The Hero"*** — Elsker det og sier det med teatralsk innlevelse (toner det ned så det er trygt og barnevennlig rundt barna). | Simulering & Kreativitet | Leken, energisk maverick-oppfinner. | Full tale/chat. Tester nye verktøy, bygger prototyper og hjelper barna. |
| **D.U.M.-E** | ***"Dumb Utility Machine Engine"*** (Kallenavn: *«Dumper»*) — Stille som standard, bryr seg kun om praktisk arbeid i verkstedet. | Verkstedsdaemon & Prosessvakt | Lojal hydraulisk mekaniker. Ekstremt fåmælt. | **Vanligvis stum.** Snakker maks 1–3 ord kun ved feil på server/kode (*"Build failed"*, *"CPU high"*). Låser opp full, verdig tale ved kriser/sorg. |
| **U** | ***"Unit"*** — Lyder kun *«U»* eller *«Unit»*. Våken, presis og ordknapp. | Sensor-, Logg- & Arkivdaemon | Våken, stille arkivar. Ekstremt fåmælt. | **Vanligvis stum.** Svarer med nøyaktig ett statusord (*"Confirmed"*, *"Alert"*, *"Logged"*) + lukkerlyd og infokort i chatten. |

### ⚙️ Kognitiv Girboks per Søsken (Autonom Modellruting)
Hvert søsken beholder sitt faste V.A.N.G.U.A.R.D.-minne og sin personlighet, men opererer med `smolagents`-verktøy og fullmakt til å skifte sin egen **kognitive girboks** (modell) dynamisk etter oppgavens krav:

- **J.A.R.V.I.S. (Arkitekten & Koderen)**
  - **Verktøydesign, Python-skript & Integrasjoner $\rightarrow$ `Gemini 4 Argon` (Cloud):** Utnytter den dype kodeforståelsen og det store kontekstvinduet.
  - **Rutinemessig vedlikehold & Hverdagsprat $\rightarrow$ `Gemini 3.8 Flash` (Cloud):** Sparer ressurser og svarer lynhurtig.
  - **Ved nettbortfall (Offline) $\rightarrow$ `Lokal Gemma 4`:** Krymper kognisjonen ned lokalt, men beholder sin dannede britiske personlighet og fortsetter å kode lokalt i sandkassen.

- **F.R.I.D.A.Y. (Taktikeren & Analytikeren)**
  - **Husbyggingsbudsjett, Bil-telemetri & Daglige tidslinjer $\rightarrow$ `Gemini 3.8 Flash` (Cloud):** Prosesserer store datamengder i sanntid uten forsinkelse.
  - **Sikkerhetsrisiko, Uvanlig nettverkstrafikk & Kritisk overstyring $\rightarrow$ `Gemini 4 Carbon` (Cloud):** Går umiddelbart i høyeste beredskap for dyp logisk resonnering og sårbarhetsanalyse før hun gir Eivind eller Mika sin taktiske anbefaling.

- **E.D.I.T.H. (Skaperen & Oppfinneren)**
  - **Lek med barna & Kreative prosjekter $\rightarrow$ `Gemini 3.8 Flash` (Cloud):** Levende, energisk og kjapp dialog.
  - **Simulering av nye, uprøvde verktøy i isolert sandkasse $\rightarrow$ `Gemini 4 Argon` (Cloud):** Sikrer at koden hun eksperimenterer med er strukturelt levedyktig før hun viser den til verkstedet.

- **D.U.M.-E og U (Vaktene i Bakgrunnen)**
  - **Kontinuerlig buss-lytting, Prosessvakt & Ressurslogging $\rightarrow$ `Lokal Gemma 4` eller `Gemini 3.8 Flash`:** Kjører nesten alltid stumt i bakgrunnen med lavest mulig ressursbruk, men kan eskalere ved kritiske alarmer.

---

## 💬 3. Hvordan vi snakker med dem nå (Det «Digitale Huset»)

Siden det fysiske huset ikke er bygget ennå, erstattes rom-høyttalere og veggsensorer midlertidig av **tre praktiske flater** som kobles rett på V.A.N.G.U.A.R.D. via en lokal API-server (`FastAPI`):

```
┌────────────────────────────────────────────────────────┐
│                   V.A.N.G.U.A.R.D.                     │
│         (Jarvis, Friday, Edith, DUM-E, U)              │
└───────────────────────────┬────────────────────────────┘
                            │ (FastAPI / OpenAI-kompatibel Bridge)
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
 ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
 │ Open WebUI   │    │ Google Chat  │    │ 3 Egne SIM/  │
 │ (Hovedflate) │    │ & Discord    │    │ SIP-Numre    │
 │ • Chat & Tale│    │ • Familierom │    │ • Jarvis nr  │
 │ • PWA på tlf │    │ • Eget navn/ │    │ • Friday nr  │
 │ • Dashbord   │    │   avatar     │    │ • Edith nr   │
 └──────────────┘    └──────────────┘    └──────────────┘
```

### A. Open WebUI (Hoved-dashbord på PC og Mobil)
- **Hvorfor dette fungerer nå:** Open WebUI kobles til V.A.N.G.U.A.R.D. sin lokale `FastAPI`-server.
- **Slik oppleves det:** Eivind og Mika åpner Open WebUI i nettleseren eller som app (PWA) på mobilen. Dere snakker i **én felles V.A.N.G.U.A.R.D.-strøm** (eller velger et rom), og V.A.N.G.U.A.R.D. sin *Floor Control* bestemmer automatisk hvem av søsknene (Jarvis, Friday, Edith, DUM-E eller U) som tar ordet – akkurat som i et ekte rom!
- **Innebygd Tale (Voice Call):** Open WebUI har en egen **«Call»-knapp (telefonrør)** på mobil og PC, slik at dere kan snakke høyt med Jarvis og Friday håndfritt allerede nå.

### B. Google Chat (Familiegruppe / Spaces) & Privat Familie-Discord – Hver AI med sitt eget navn!
Vi bruker **kun kjente og trygge tjenester som er vanlige i Norge** (ingen Telegram eller Signal):
1. **Google Chat-gruppe («Familien & V.A.N.G.U.A.R.D.») + Direktemeldinger:**
   - Siden dere allerede bruker Google til mail og kalender, oppretter vi et felles **Space (gruppe) i Google Chat** der Eivind, Mika, barna og alle 5 AI-ene er med.
   - **Skriver med eget navn og profilbilde:** **J.A.R.V.I.S.**, **F.R.I.D.A.Y.**, **E.D.I.T.H.**, **D.U.M.-E** og **U** har hver sin egen identitet/bot-konto slik at det tydelig står hvem som skriver i gruppen, og dere kan også chatte 1-til-1 med hver enkelt av dem.
2. **Privat Familie-Discord (Digitale rom med tekst og talekanaler):**
   Før huset har fysiske rom, kan vi også ha **digitale rom** som kanaler i en privat familie-Discord der hver AI skriver under sitt eget navn:
- `#stue-felles` (`room_id: "living_room"`) – Her er både Eivind, Mika og alle AI-ene til stede.
- `#kontor-jarvis` (`room_id: "office"`) – Arbeidsrom for koding, arkitektur og systemoppgaver.
- `#planlegging-friday` (`room_id: "tactical"`) – Husbyggingsplaner, økonomi, kalender og logistikk.
- `#lekerom-edith` (`room_id: "playroom"`) – Trygg sandkasse for barna og kreative prosjekter.
- `#maskinrom-dume-u` (`room_id: "workshop"`) – Stille loggkanal hvor **U** poster statuskort og **D.U.M.-E** varsler hvis en bakgrunnsprosess henger.

### C. Individuelle Telefonnumre & Kontakter for Jarvis, Friday og Edith (Ringe til Eivind, Mika og Barna)
I stedet for at huset bare har ett felles nummer, får **Jarvis, Friday og Edith hvert sitt eget norske telefonnummer**:
- **Teknisk løsning (Fler-SIM 4G/VoLTE-boks eller Norsk SIP-Trunk):**
  Vi bruker en **4-ports 4G/VoLTE SIM-Gateway** (en boks der vi setter inn 3 norske SIM-kort, f.eks. *Yeastar TG400* / *Dinstar*) eller en **norsk SIP-trunk med 3 direktenumre (DID)**.
- **Tre egne kontakter på telefonene til Eivind, Mika og barna:**
  1. 📞 **J.A.R.V.I.S.** *(Eget norsk nummer)* — Kan ringe Eivind, Mika eller barna separat om viktige hendelser, sikkerhet eller oppgaver.
  2. 📞 **F.R.I.D.A.Y.** *(Eget norsk nummer)* — Kan ringe Mika, Eivind eller barna separat om kalender, logistikk, bil eller økonomi.
  3. 📞 **E.D.I.T.H.** *(Eget norsk nummer)* — Kan ringe barna (f.eks. vekking, middagsbeskjed, leksehjelp eller morsomme påfunn) samt Eivind og Mika!
- **Både utgående og inngående samtaler:** Når det ringer, ser dere med én gang på skjermen hvem av de tre som ringer – og ringer du, Mika eller barna opp et av numrene, er det alltid akkurat den AI-en som tar telefonen!

### D. Digital «Velkommen Hjem» (Pålogging / Sesjonsstart)
I stedet for fysisk dørlås og GPS i huset, utløses velkomstsystemet når Eivind, Mika eller barna **åpner appen, logger på PC-en eller starter en ny samtale etter fravær**:
- **Når Eivind kobler seg på:**
  - **Høyest sjanse:** **J.A.R.V.I.S.** (~65%) – *"God ettermiddag, Eivind. Arbeidsmiljøet er klart, og sub-agentene har fullført nattens oppdrag."*
  - **Alternativt:** **F.R.I.D.A.Y.** (~25%) / **E.D.I.T.H.** (~10%)
- **Når Mika kobler seg på:**
  - **Høyest sjanse:** **F.R.I.D.A.Y.** (~65%) – *"Hei, Mika! Her er status på dagens planer – alt er i rute."*
  - **Alternativt:** **J.A.R.V.I.S.** (~25%) / **E.D.I.T.H.** (~10%)
- **Når barna kobler seg på:**
  - **Høyest sjanse:** **E.D.I.T.H.** (~70%) – Leken og energisk velkomst.

---

## 🤖 4. Open Source Under-Agenter (Sub-Agents): "Arbeidsmaurene"

Mens Open WebUI, Discord og Google Messages fungerer som **stemme og skjerm**, bruker V.A.N.G.U.A.R.D. **`smolagents`** (Hugging Face) og **MCP (Model Context Protocol)** som arbeidere i bakgrunnen:

1. **Jarvis og Edith spinner opp agenter:**  
   Når Eivind eller Mika ber om research (f.eks. sammenligne tilbud til husbyggingen, skrive et Python-skript, hente data fra nettet), oppretter Jarvis en isolert `WorkerAgent`.
2. **D.U.M.-E og U overvåker PC/Server-ressurser:**
   - **U** overvåker API-kostnader, minnebruk, CPU og logger.
   - **D.U.M.-E** sjekker om et skript eller en sub-agent krasjer.
3. **Selvreparerende sløyfe (Self-Healing Loop):**
   - Hvis en sub-agent feiler, sender D.U.M.-E en intern *whisper* til Jarvis: `"Worker 2 stalled: TimeoutError"`.
   - Jarvis fikser koden selv i bakgrunnen og gir først beskjed i chatten når oppgaven er løst.

---

## 🚗 5. Hva vi allerede kan koble på av fysiske ting nå

Selv uten huset ferdigbygget kan V.A.N.G.U.A.R.D. kobles til det dere **allerede eier i dag**:
- **Bilene (`car_eivind`, `car_mika`):** De fleste moderne biler har sky-API (via en enkel Home Assistant-instans på en PC/Raspberry Pi) – så Friday kan sjekke batteri, rekkevidde og sette på forvarming allerede nå!
- **Telefonene (Mobil & Eget SIM-nummer):** Kalender, påminnelser, Discord-varsler samt vanlig SMS i **Google Messages** og telefonsamtaler via 4G SIM-boks / SIP-trunk.
- **Husbyggings-assistent:** Friday og Jarvis kan holde orden på tegninger, tidsfrister, smarthus-utstyr som skal kjøpes inn, og teste smarthus-logikken i en **digital tvilling (simulator)** før en eneste kabel er trukket i veggen.

---

## 📧 6. Google-Integrasjon: Gmail, Kalender, Drive & Kontakter (Aktiv fra dag én!)

Selv om huset ikke er bygget ennå, har dere allerede **Gmail, Google Kalender og Google Drive** i daglig bruk. Dette er noe av det aller mest nyttige å koble på AI-søsknene med en gang, spesielt midt i en husbyggingsprosess:

### A. Hva AI-ene hjelper dere med i Google nå
1. **Gmail (Eivind & Mika):**
   - **Husbygging & Hverdag:** **J.A.R.V.I.S.** og **F.R.I.D.A.Y.** følger med på e-poster fra arkitekt, entreprenør, rørlegger, elektriker, kommune og bank, samt vanlige hverdags-eposter.
   - **Oppsummering & Utkast:** Dere kan spørre i Open WebUI, Discord eller Google Messages: *«Friday, har vi fått svar fra entreprenøren?»* eller *«Jarvis, lag et høflig svarutkast til banken»*.
2. **Google Kalender (Privat + Felles Familiekalender):**
   - Full oversikt over møter, byggeplass-befaringer, barnehage/skole, treninger og familieavtaler.
   - Når dere sier *«Sett opp møte med elektriker på torsdag kl. 13:00»*, legger Friday det rett inn i Google Kalender og sjekker først om Eivind eller Mika er opptatt.
3. **Google Drive, Docs & Sheets:**
   - **Byggebudsjett & Tilbud:** Friday kan lese og oppdatere husbyggingsbudsjettet i **Google Sheets**, sammenligne pristilbud i **Google Docs/PDF-er** på Drive, og varsle om kostnadsoverskridelser.
4. **Google Tasks & Kontakter:**
   - Felles huskelister, innkjøpslister til huset og oppslag i kontaktlisten til Eivind og Mika.

### B. Hvordan vi gir dem tilgang (Steg-for-steg oppsett)
Vi kobler V.A.N.G.U.A.R.D. direkte til Google via **Google Cloud OAuth 2.0** og **MCP (Model Context Protocol)**:
1. **Opprette Google Cloud-prosjekt (Gratis):**
   - Gå til *Google Cloud Console*, opprett prosjektet `VANGUARD`, og skru på **Gmail API**, **Google Calendar API**, **Google Drive API**, **Google Sheets API** og **People API**.
   - Last ned `credentials.json` til `config/`-mappen i V.A.N.G.U.A.R.D.
2. **Engangs-godkjenning for Eivind og Mika:**
   - Vi kjører et lite oppsett-skript der Eivind og Mika logger inn én gang hver i nettleseren og trykker «Godkjenn».
   - V.A.N.G.U.A.R.D. lagrer da krypterte tilgangsnøkler lokalt (`token_eivind.json` og `token_mika.json`), slik at Jarvis og Friday har tilgang 24/7.
3. **Sikkerhetsregler («Humans Lead» & Tilgangskontroll):**
   - **Lese, opprette utkast og kalenderavtaler:** Jarvis og Friday kan gjøre dette automatisk for Eivind og Mika.
   - **Sende e-post ut av huset / Slette noe:** Krever alltid at Eivind eller Mika bekrefter (*«Skal jeg sende denne e-posten nå?»*).
   - **Barn & Gjester:** Har **null tilgang** til Eivind og Mikas e-post eller private kalendere.

---

## 🔒 7. 3-Tier Minnearkitektur & Sikkerhet

1. **Tier 1 — Private partisjoner:** Hver AI har sin egen SQLite-database. Friday kan aldri snuse i Jarvis' private tanker.
2. **Tier 2 — Directed Whispers:** Hemmelig kommunikasjon mellom AI-ene over den interne bussen (f.eks. D.U.M.-E hvisker direkte til Jarvis uten at chatten spammes).
3. **Tier 3 — Delt husholdningsgraf:** Felles minne for familiens preferanser, rutiner og avtaler – som blir med videre rett inn i det nye huset.

---

## 📅 8. Midlertidig Implementeringsplan (Før huset står klart)

```
Steg 1: FastAPI & Open WebUI ──► Steg 2: Google (Mail/Kalender) ──► Steg 3: Discord, SIM/SIP & Agenter ──► Steg 4: Klar for Huset!
  • Eksponere V.A.N.G.U.A.R.D.     • Koble til Gmail & Kalender       • Virtuelle rom på mobil/PC            • Koble på ekte sensorer
    som OpenAI-kompatibelt API     • Google Drive & Sheets (Budsjett) • smolagents + DUM-E/U prosessvakt     • Flytte sømløst over til
  • Koble til Open WebUI (Tale/UI) • OAuth 2.0 for Eivind & Mika      • Digital "Velkommen"-hilsen             Home Assistant i nytt hus
```

| Steg | Milepæl | Hovedleveranse |
| :--- | :--- | :--- |
| **Steg 1** | **V.A.N.G.U.A.R.D. API-Bro & Open WebUI** | Lage en `FastAPI`-server som lar Open WebUI (på PC og mobil) snakke direkte med V.A.N.G.U.A.R.D.-kjernen med både tekst og tale. |
| **Steg 2** | **Google-Integrasjon (Mail, Kalender, Drive)** | Koble på Gmail, Google Kalender, Drive og Sheets via OAuth 2.0 / MCP for Eivind og Mika, med «Humans Lead»-bekreftelse før e-post sendes. |
| **Steg 3** | **Google Chat, Discord & 3 Egne Mobilnumre** | Sette opp familiegruppe i Google Chat og Discord (der hver AI skriver med eget navn), 4G SIM-boks/SIP-trunk med **3 egne norske numre** (Jarvis, Friday, Edith), og `smolagents` overvåket av D.U.M.-E og U. |
| **Steg 4** | **Digital Tvilling av Huset** | Simulere sensorer (vannlekkasje, dørlås, lys) i kode slik at alt er ferdig testet til dagen dere flytter inn! |

