# Hypothese: 30-minuten opening range breakout, Nasdaq 100, alleen long (test AC)

Datum: 22 december 2026 · Bron: interview op een tradingkanaal op YouTube, 20 dec 2026, waarin een gast de strategie met een AI-chatbot bouwt en test · Status: **versie 1.1, 22 december 2026 (na de ruiscontrole en de datacontrole, vóór de echte run; v1.0 bewaard als `hypothese-orb-30min-nq-v1.0.md`, SHA-256 cdc01818...). Wijzigingen 1.1, gekozen door Nullius op 22 dec: (1) Null B (K8 B) vervalt, omdat hij de ruiscontrole niet haalt; (2) de aanvullende periode 2017-2020 vervalt, omdat de uitstap van 16:30 New York pas vanaf 26 juli 2021 in de data staat; de herhaling van de in-sample loopt van 26 juli 2021 tot en met 2024. Geen beslissende keuze veranderd. Versie 1.0: K1 tot en met K10 optie A (22 dec). Inhoud van de koersdata niet geopend voor deze test.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim [geverifieerd, transcript (automatische ondertitels) en beschrijving, 22 dec 2026]

- Beschrijving: "How a strategy with a 58% win rate achieve a 28% simulated prop firm pass rate".
- Markt en data: NQ (Nasdaq 100-future), 5 minuten, data van een futures-datafeed, tijd in Chicago (5:14-7:08).
- Basisregel (6:02-10:30): opening range = de eerste 30 minuten, 9:30-10:00 New York. Sluit daarna een 5-minutenkaars boven het hoog van de range, dan long. Stop op het laag van de range, doel bij een reward-to-risk van 1, anders uit om 15:00 New York. Eén contract, één trade per dag.
- Ontwikkeling in de video, alleen op 2021 tot en met 2024 ("in sample"): eerst vasthouden 5 tot 100 kaarsen (28:52), dan stop en doel, dan een uitstaptijd. Uitstaptijd geoptimaliseerd van 11:00 tot 15:30 Chicago in stappen van 30 minuten: "the longer we hold like the better" (55:45). Reward-to-risk geoptimaliseerd van 0,25 tot 2: gekozen **0,75** voor prop firms (60:43).
- Eindinstelling (61:17): 1 contract, reward-to-risk 0,75, dagelijkse uitstap 15:30 Chicago = 16:30 New York, alleen long (de shortkant wordt aan het eind wel gebouwd, maar niet gerapporteerd).
- Cijfers, **zonder kosten** ("these numbers is not including commissions and slippage", 58:46):
  - In sample 2021-2024: gemiddelde trade $150, profit factor 1,23, 61,19% winnend (61:57).
  - Out of sample 1 jan 2025 tot dec 2026: gemiddelde trade $207, profit factor 1,22, **58,43% winnend** (64:22).
- Kosten volgens de gast: ongeveer $5 commissie plus $5 slippage per round trip op 1 NQ (58:59).
- Prop-simulatie: "can pass a prop firm challenge 28% of the times" (71:10), met een eigen simulator van de academie; firma, accountgrootte en regels niet genoemd.
- Omrekening [geverifieerd, rekenkunde]: NQ is $20 per punt, dus $207 = 10,35 punt en $150 = 7,5 punt per trade; $10 kosten = 0,5 punt.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | "58% win rate" (out of sample 58,43%) | Winrate met 95%-interval (Wilson), netto na kosten |
| C2 | Profit factor 1,22 | Profit factor netto, met 95%-interval (bootstrap per dag) |
| C3 | Gemiddelde trade $207 = 10,35 punt | Gemiddelde netto punten per trade met 95%-interval (bootstrap per dag) |
| C4 | De regel is beter dan toeval | Gemiddelde netto punten tegen de controlegroep (paragraaf 7) |
| - | "28% simulated prop firm pass rate" | **Niet toetsbaar**: simulator, firma en regels niet openbaar. Alleen beschrijvend, zie K9 |

## 3. Zwakke plekken, vooraf benoemd

1. **Parameters gekozen op het verleden.** Uitstaptijd en reward-to-risk zijn door de gast geoptimaliseerd op 2021-2024 [geverifieerd, 55:45 en 58:01]. 2021-2024 is dus geen toets, alleen een herhaling.
2. **De out-of-sample-periode is ook al gezien.** De cijfers van 2025-2026 staan in de video. Voor ons is geen enkele periode na 2020 ongezien; alleen 2017-2020 heeft de gast in de video niet laten zien [geverifieerd, transcript: data "from beginning of 21 to end of 24" plus 2025-2026].
3. **Bèta.** Alleen long op een index die in deze jaren sterk steeg. De gast zegt het zelf: "we're taking advantage of the positive beta of the market" (43:52). De uitstaptijd "hoe later hoe beter" wijst dezelfde kant op. Daarom moet de controlegroep ook long zijn (paragraaf 7).
4. **Andere markt.** Wij meten op een CFD op de Nasdaq 100 (USTEC, IC Markets), niet op de NQ-future. Prijs en uren lopen nagenoeg gelijk; de kosten en het slot van de future niet [aanname].
5. **Instapmoment niet uitgesproken.** "As the first five minutes bar closes above the range" (17:46). Of de code koopt op het slot of op de open van de volgende kaars, is niet getoond (K3).
6. **Signaalvenster niet genoemd.** Tot wanneer een uitbraak nog telt, staat niet in de video (K4).
7. **Kaarsen of minuten.** Het backtestplatform in de video rekent op 5-minutenkaarsen; wij lopen het pad minuut voor minuut. Stop en doel in dezelfde minuut tellen als stop. Dat kan de winrate iets drukken tegenover de video [aanname].
8. **Overlap met eerdere tests.** orb-5min (S&P 500, 5-minutenrange), orb-930-retest en noise-area-momentum (zelfde paper als bron) [geverifieerd, README strategy-validation]. Deze test verschilt in rangeduur (30 min), alleen long, doel 0,75R en uitstap 16:30.

## 4. Keuzes (Nullius kiest; mijn voorstel staat erbij)

| Keuze | A | B | C | Voorstel |
|---|---|---|---|---|
| **K1 range** | Hoog en laag van de minuten 9:30:00 tot en met 9:59 New York | | | **A** (enige lezing) |
| **K2 richting** | Alleen long (eindinstelling) | Long en short gespiegeld | | **A** beslissend; **B** aanvullend (de video bouwt hem, maar geeft geen cijfers) |
| **K3 instap** | Open van de eerste minuut na het slot van de 5-minutenkaars die boven het hoog sluit (5-minutenkaarsen op hele 5 minuten vanaf 10:00) | Slot van die kaars | | **A**: zo werkt een order "next bar at market" en het verschil met B is één minuut [aanname] |
| **K4 signaalvenster** | Signaalkaars sluit van 10:05 tot en met 16:25 New York | Signaalkaars sluit uiterlijk 12:00 New York | | **A**: de video noemt geen grens, alleen de uitstap om 16:30 |
| **K5 stop, doel, uitstap** | Stop = laag van de range; D = instap min stop; doel = instap + 0,75 D; anders uit op de open van de minuut van 16:30 New York | Doel 1,0 D, uitstap 16:00 New York (de basisregel van vóór de optimalisatie) | | **A** beslissend (eindinstelling); **B** aanvullend |
| **K6 kosten** | Spread uit de data op de instapminuut plus 1 punt slippage per kant (onze vaste methode op USTEC, test N, O, R) | Kostenniveau van de gast: 0,5 punt per trade | Zonder kosten | **A** beslissend; **B** en **C** aanvullend (C is vergelijkbaar met de cijfers in de video) |
| **K7 periodes** | Beslissend: 1 jan 2025 tot einde data (de out-of-sample van de claim, daar komt de 58% vandaan) | Beslissend: 2017-2020 (door de gast niet getoond) | Beide beslissend | **A**; aanvullend 2017-2020 en 2021-2024 (herhaling van de in-sample). **v1.1:** 2017-2020 vervalt (geen 16:30 in de data), herhaling vanaf 26 jul 2021 |
| **K8 controlegroep** | Null A: per echte trade een willekeurige handelsdag uit dezelfde kalendermaand (ook dagen zonder uitbraak), long op dezelfde kloktijd als de echte instap, dezelfde D, doel 0,75 D, uitstap 16:30, zelfde kosten | Null B: zelfde dag, willekeurige minuut tussen 10:05 en 16:25, verder als A | | **A** beslissend (meet bèta plus dagkeuze); **B** aanvullend (meet alleen het moment) |
| **K9 prop-claim (28%)** | Niet meten; benoemen als niet toetsbaar | Eigen simulatie met openbare regels van één firma | | **A**: elke keuze van firma en regels is van ons, niet van de claim |
| **K10 minimale precisie** | Een beslissende claim telt alleen als het 95%-interval smal genoeg is: winrate breedte hooguit 10 procentpunt, gemiddelde trade breedte hooguit 10 punt; anders "onvoldoende precisie", niet gefalsifieerd en niet bevestigd | Alleen de vaste drempel van ongeveer 100 trades | | **A**, en dezelfde regel in het hypothesesjabloon zetten |

**Gekozen door Nullius (22 dec 2026): K1 tot en met K10 optie A.** Aanvullend vooraf vastgelegd, niet beslissend: K2 B, K5 B, K6 B, K6 C, K7 periode 26 jul 2021 tot en met 2024 (v1.1; 2017-2020 vervalt). K8 B vervalt in v1.1. K10 geldt voor C1 (winrate) en C3 (gemiddelde trade); voor C2 (profit factor) is in deze versie geen breedtegrens gekozen, het interval wordt wel gerapporteerd.

## 5. Mechanische vertaling (vast)

**5.1 Tijd.** MT5-servertijd van IC Markets = New Yorkse tijd + 7 uur (vast sinds de audit openingsdetectie, 21 nov) [aanname: geldt ook voor USTEC]. Dagen zonder volledige minuten van 9:30 tot 16:30 New York (feestdagen, verkorte dagen) doen niet mee; aantal wordt gerapporteerd.

**5.2 Signaal.** Range uit K1. 5-minutenkaarsen (bid) op hele 5 minuten vanaf 10:00. Eerste kaars in het venster (K4) met slot boven het hoog van de range: signaal. Eén trade per dag. Geen signaal: geen trade.

**5.3 Instap, stop, doel.** Instap op de open van de volgende minuut, long op ask (bid plus spread). D = instap min laag van de range. Is D kleiner dan of gelijk aan 0: geen trade (kan niet bij een slot boven het hoog, wel als controle). Doel = instap + 0,75 D, stop = laag van de range, beide op bid. Pad minuut voor minuut: stop geraakt = uit op de stop (opent een minuut onder de stop: uit op die open); doel geraakt = uit op het doel; beide in één minuut = stop. 16:30 New York: uit op de open van die minuut. Stop wordt nooit verplaatst.

**5.4 Resultaat.** Per trade in punten netto (K6) en in R (punten / D). Winrate, profit factor, gemiddelde trade, ook omgerekend naar NQ-dollars ($20 per punt) om met de video te vergelijken.

## 6. De drie vaste regels

**Kosten.** K6 A in elke trade, ook in de controlegroep. Gevoeligheid: slippage 0, 1 en 2 punt, K6 B, K6 C.

**Volgorde.** Pad minuut voor minuut; stop en doel in één minuut telt als stop.

**Controlegroep (eerst bekijken).** K8 A (Null A), 10.000 runs, seed 41. C4 is gefalsifieerd als het echte gemiddelde netto punten per trade niet boven percentiel 95 van Null A ligt.

**Null B vervalt (v1.1)** [geverifieerd, `ruis_v1.0_nullb.txt`]. Op 24 nepmarkten zonder patroon lag de regel in elke set op percentiel 0 tot 0,2 tegen Null B; Null B had gemiddeld ongeveer +1 punt netto, terwijl alleen kosten -3 punt zouden geven. Oorzaak: Null B nam een willekeurige minuut op dezelfde dag als de echte trade. Een dag met een uitbraak omhoog is een dag waarop de koers na 10:00 steeg; een willekeurige instap op zo'n dag gebruikt dus kennis van later die dag. Een variant met een willekeurige dag uit dezelfde maand plus willekeurige minuut slaagde wel (gemiddeld percentiel 38,7), maar Nullius koos voor schrappen.

## 7. Ruiscontrole vóór de echte data (vast)

24 nepmarkten van 1.500 handelsdagen met minuutbars, zonder trend en zonder momentum, prijsniveau en minuutbeweging in de orde van de Nasdaq 100, vaste spread 1 punt, slippage 1 punt, seed 7, 2.000 runs per controlegroep. Vereist: gemiddeld percentiel tegen Null A tussen 35 en 65, hooguit 2 van 24 boven 95 (v1.1: alleen Null A). Uitkomst [geverifieerd, `ruis_v1.1.txt`]: gemiddeld percentiel 43,6, 0 van 24 boven 95: geslaagd. Zelftest op 8 handgemaakte dagen geslaagd [geverifieerd, `selftest_v1.1.txt`]. Eerst een zelftest op handgemaakte dagen (range, signaal op het slot, stop en doel in één minuut, uitstap 16:30, één per dag, dag zonder uitbraak). Haalt het script de ruiscontrole niet: eerst de oorzaak, dan een nieuwe versie van dit document.

## 8. Wanneer is het idee dood (vooraf)

- C1 gefalsifieerd: bovengrens van het 95%-interval van de winrate onder 58,43%.
- C2 gefalsifieerd: bovengrens van het interval van de profit factor onder 1,22.
- C3 gefalsifieerd: bovengrens van het interval van de gemiddelde trade onder 10,35 punt.
- C4 gefalsifieerd: zie paragraaf 6.
- Minder dan ongeveer 100 trades in de beslissende periode, of het interval van C1 breder dan 10 procentpunt of van C3 breder dan 10 punt (K10): "onvoldoende precisie" voor die claim.
- Na een nulresultaat: geen parametervarianten, geen reparatie.

## 9. Wat ik rapporteer, ongeacht de uitkomst

Aantal trades en dagen, winrate, profit factor, gemiddelde trade in punten, R en NQ-dollars, alle met interval; percentiel tegen Null A; per jaar; de aanvullende periodes en varianten uit paragraaf 4; aandeel trades dat op 16:30 sluit. De prop-claim als niet getoetst.

## 10. Volgende stap

1. Gedaan: keuzes K1 tot en met K10 (22 dec); versie 1.0.
2. Gedaan: script `orb30.py`, zelftest en ruiscontrole (v1.1).
3. Gedaan: datacontrole, alleen metadata (`datacontrole_orb30.txt`): geldige dagen 2025 246, 2026 223 (tot 27 nov); vóór 26 jul 2021 geen geldige dagen door de dagelijkse pauze 16:15-16:30 New York. Bestand: USTEC M1 `USTEC_M1_201208060000_202611272014.csv` (loopt tot 27 nov 2026 volgens de bestandsnaam [geverifieerd, bestandsnaam]; echte minuutdata vanaf 2017 [aanname, eerdere tests]).
4. Dan de run. Code en data op GitHub vóór publicatie.
