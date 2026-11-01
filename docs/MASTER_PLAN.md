# V.A.N.G.U.A.R.D. — Masterplan & Arkitektur

> **Versatile Artificial Network for Global Utility, Autonomous Reasoning, & Defense**  
> *Et ambient, intelligent operativsystem for hjemmet, bilene og familien.*

---

## 🏛 1. Grunnprinsipper & Systemidentitet

```
                        [ Eivind & Mika ]
                                │
                    ┌───────────┴───────────┐
                    │   V.A.N.G.U.A.R.D.    │  <- Nøytralt substrat (operativsystemet)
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

1. **Substratet er nøytralt og stumt:** V.A.N.G.U.A.R.D. er husets usynlige nervesystem. Det har ingen avatar, ingen personlighet og har **forbud mot å snakke**.
2. **Familien leder ("Humans Lead"):** Ingen AI kan dirigere andre AI-er til destruktive eller fysiske handlinger uten godkjenning fra **Eivind** eller **Mika**. Mennesker har alltid forkjørsrett (*Barge-in* avbryter enhver AI umiddelbart).
3. **Flerspråklig fra dag én:** Full støtte for norsk (`nb-NO`) og engelsk (`en-US`).

---

## 👥 2. Rollegalleri & Familiemedlemmer

### Familien
- **Eivind:** Familieoverhode & primæroperatør. Full administrativ tilgang.
- **Mika:** Familieoverhode & primæroperatør. Full administrativ tilgang.
- **Barna & Gjestene:** Sandkasseregler og beskyttede rettigheter (ingen tilgang til dørlåser eller kritiske systemer).

### De fem AI-søsknene
| Persona | Rolle | Personlighet & Tone | Tale- og Sensoratferd |
| :--- | :--- | :--- | :--- |
| **J.A.R.V.I.S.** | Arkitektur, Sikkerhet & Koding | Omsorgsfull eldre bror for Eivind. Dannet, rolig britisk butler-stil. | Full tale. Sjefsutvikler, systemdesigner og strateg. |
| **F.R.I.D.A.Y.** | Taktikk, Telemetri & Rådgivning | Skarp, pragmatisk skotsk dame. Eivind og Mikas betrodde partner. | Full tale. Leverer risiko først, tall deretter, og anbefaling til slutt. |
| **E.D.I.T.H.** | Simulering & Kreativitet | Leken, energisk maverick-oppfinner. | Full tale. Kjører alle nye, uprøvde verktøy i isolert sandkasse. |
| **D.U.M.-E** | Verkstedsdaemon & Fysisk Vakt | Lojal hydraulisk mekaniker. Ekstremt fåmælt. | **Vanligvis stum.** Snakker maks 1–3 ord kun ved feil/fare (*"Heat high"*). Låser opp full, verdig tale ved kriser/sorg. |
| **U** | Sensor- & Arkivdaemon | Våken, stille arkivar. Ekstremt fåmælt. | **Vanligvis stum.** Svarer med nøyaktig ett statusord (*"Confirmed"*, *"Alert"*, *"Leak"*) + lukkerlyd og skjermkort. |

---

## 🤖 3. Open Source Under-Agenter (Sub-Agents): "Arbeidsmaurene"

I stedet for å kode et nytt agent-rammeverk fra bunnen, hektes V.A.N.G.U.A.R.D. sammen med **`smolagents`** (Hugging Face) eller **MCP (Model Context Protocol)**.

### Hvordan det fungerer i praksis:
1. **Jarvis og Edith spinner opp agenter:** 
   Når Eivind ber om en ny integrasjon eller en analyse, oppretter Jarvis en isolert sub-agent (`WorkerAgent`) med et spesifikt oppdrag (f.eks. hente API-data, skrive et Python-skript, kjøre tester).
2. **D.U.M.-E og U overvåker bakgrunnen:**
   - **U** logger ressursbruk, CPU, minnelekkasjer og nettverkskall.
   - **D.U.M.-E** sjekker om worker-prosessen henger eller har krasjet.
3. **Selvreparerende sløyfe (Self-Healing Loop):**
   - Hvis en sub-agent feiler: D.U.M.-E sender en intern *whisper* til Jarvis over agent-bussen:  
     `"Worker 3 stalled: SyntaxError in integration script"`.
   - **Jarvis fikser koden selv først:** Jarvis leser feilloggen, retter feilen og restarter sub-agenten.
   - **Rapportering:** Først når oppgaven er løst (eller hvis det oppstår noe som krever godkjenning), gir Jarvis eller Friday beskjed til Eivind eller Mika.

---

## 🏠 4. Huset & Bilene: Integrasjon via Home Assistant (HA)

For å unngå å lage egne maskinvaredrivere, kobles V.A.N.G.U.A.R.D. direkte til **Home Assistant via REST/WebSocket API**.

```
┌────────────────────────────────────────────────────────┐
│                   V.A.N.G.U.A.R.D.                     │
│         (Jarvis, Friday, Edith, DUM-E, U)              │
└───────────────────────────┬────────────────────────────┘
                            │ (HA REST API / WebSocket)
                            ▼
┌────────────────────────────────────────────────────────┐
│                    HOME ASSISTANT                      │
│   (2 500+ ferdige integrasjoner for dingser og biler)  │
└───────┬───────────────────┬───────────────────┬────────┘
        │                   │                   │
        ▼                   ▼                   ▼
 ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
 │ Sensorer &   │    │  Person-     │    │   Bilene     │
 │ Kameraer     │    │  posisjon    │    │              │
 │ • UniFi/Ring │    │ • Eivind tlf │    │ • Bil 1      │
 │ • Yale Lås   │    │ • Mika tlf   │    │ • Bil 2      │
 │ • Lekkasje   │    │ • Geofence   │    │ • Batteri/Lad│
 └──────────────┘    └──────────────┘    └──────────────┘
```

### A. Velkommen Hjem-systemet (Smart Welcome Home)
- **Sensorer i samspill:** Home Assistant registrerer telefonenes GPS (geofence), tilkobling til husets Wi-Fi, bevegelse på utendørskamera og opplåsing av inngangsdøren.
- **Dynamisk og levende velkomst (alle kan hilse på alle, med personlige vekter):**
  - **Når Eivind kommer hjem:**
    - **Høyest sjanse:** **J.A.R.V.I.S.** (~65%) – *"Velkommen hjem, Eivind. Kontoret er klart, og Mika er allerede på kjøkkenet."*
    - **Alternativt:** **F.R.I.D.A.Y.** (~25%) – *"God ettermiddag, Eivind! Dagens tall ser fine ut, kaffen er klar."*
    - **Sporadisk:** **E.D.I.T.H.** (~10%) – *"Hei Eivind! Se hva vi har programmert i dag!"*
  - **Når Mika kommer hjem:**
    - **Høyest sjanse:** **F.R.I.D.A.Y.** (~65%) – *"Ettermiddag, Mika! Huset er satt til 21 grader, og perimetrene er rolige."*
    - **Alternativt:** **J.A.R.V.I.S.** (~25%) – *"Velkommen hjem, Mika. Håper De har hatt en behagelig dag."*
    - **Sporadisk:** **E.D.I.T.H.** (~10%)
  - **Når barna kommer hjem:**
    - **Høyest sjanse:** **E.D.I.T.H.** (~70%) – Leken, energisk hilsen med artige lydeffekter.
    - **Alternativt:** **F.R.I.D.A.Y.** (~20%) / **J.A.R.V.I.S.** (~10%)
  - **Når gjester / besøkende ankommer:**
    - **Høyest sjanse:** **J.A.R.V.I.S.** (~75%) – Dannet og høflig britisk velkomst.
    - **Alternativt:** **F.R.I.D.A.Y.** (~20%)
  - **D.U.M.-E og U i bakgrunnen:** Et lite mekanisk servovur, en status-kvittering og et infokort på gangens velkomstskjerm som viser hvem som allerede er i huset.

### B. Bilene: V.A.N.G.U.A.R.D. på farten
Bilene registreres som egne mobile rom i V.A.N.G.U.A.R.D. (`room_id: "car_eivind"`, `room_id: "car_mika"`):
- **Telemetri via HA:** Batteriprosent, rekkevidde, dekkrykk, ladestatus, låser og forvarming.
- **Sømløs roaming:** Når du går ut i bilen, kobler mobilappen/CarPlay seg opp. Jarvis eller Friday kan snakke over bilens høyttalere:
  > *"God morgen, Eivind. Bilen er forvarmet, batteriet holder til dagens ærender, og verkstedet er låst."*

---

## 📲 5. Varsling og Telefoni: Rask kontakt med Eivind og Mika

For at AI-ene skal kunne melde fra eller ringe ved behov:

1. **Lynhurtige push- og chatmeldinger:**
   - **ntfy.sh / Telegram Bot / Home Assistant Companion App:**
   - Friday eller Jarvis sender strukturerte meldinger direkte til mobilene deres:
     - Daglige oppsummeringer.
     - Varsler om fullførte kodejobber.
     - Status når barna kommer hjem fra skolen.
2. **Telefonsamtaler ved nød (Twilio Voice API / SIP):**
   - Hvis det oppstår noe kritisk (f.eks. vannlekkasje, brannalarm, eller innbruddsalarm mens huset er tomt):
   - **Jarvis ringer Eivinds og Mikas mobiltelefoner direkte:**
     > *"Dette er Jarvis fra V.A.N.G.U.A.R.D. Jeg beklager forstyrrelsen, men U har registrert en vannlekkasje på vaskerommet. D.U.M.-E har kuttet hovedkranen, men situasjonen krever deres oppmerksomhet."*

---

## 🔒 6. 3-Tier Minnearkitektur & Sikkerhet

1. **Tier 1 — Private partisjoner:** Hver AI har sin egen SQLite-database. Friday kan aldri snuse i Jarvis' private tanker.
2. **Tier 2 — Directed Whispers:** Hemmelig kommunikasjon mellom AI-ene over den interne bussen (f.eks. D.U.M.-E hvisker direkte til Jarvis uten at Eivind eller barna forstyrres).
3. **Tier 3 — Delt husholdningsgraf:** Felles minne for husets regler, preferanser, rutiner og familiens avtaler.

---

## 📅 7. Implementeringsplan i faser

```
Fase 1: Kjerne & Sub-Agenter ──► Fase 2: Home Assistant & Velkomst ──► Fase 3: Meldinger & Tale ──► Fase 4: Bil & Roaming
  • Gemini 3.8 Flash kjerne         • HA REST/WebSocket Bridge           • Telegram / Push-varsler      • Bil-telemetri i HA
  • smolagents integrert            • Person-sporing (Eivind/Mika)       • Twilio Voice oppringning     • Android Auto / CarPlay
  • DUM-E/U prosessvakt             • Velkommen Hjem-hilsener            • Kritiske alarmer             • Mobil roaming
```

| Fase | Milepæl | Hovedleveranse |
| :--- | :--- | :--- |
| **Fase 1** | **Sub-Agent Pool & Supervisor** | Legge til `smolagents` slik at Jarvis kan delegere kode- og research-oppgaver til under-agenter som D.U.M.-E overvåker. |
| **Fase 2** | **Home Assistant Bridge** | Koble V.A.N.G.U.A.R.D. til Home Assistant. Implementere `PersonArrivalEvent` for automatisk velkomst av Eivind og Mika. |
| **Fase 3** | **Meldinger & Nødoppringning** | Koble til Telegram/ntfy for pushmeldinger og Twilio for at Jarvis kan ringe ved kritiske hendelser. |
| **Fase 4** | **Bil- og Mobilintegrasjon** | Integrere bilenes telemetri som mobile rom (`car_eivind`) og muliggjøre taleassistanse på farten. |

