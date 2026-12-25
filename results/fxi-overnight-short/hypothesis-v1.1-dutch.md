# Hypothese: RSI(2) boven 90, China-ETF short van slot tot opening (test AD)

Datum: 24 december 2026 · Bron: een carrouselpost van een onderzoekskanaal op Instagram (22 dec 2026), dezelfde regel ook op hun Facebook-pagina · Status: **versie 1.1, 24 december 2026 (na de ruiscontrole, vóór de echte data; v1.0 bewaard als `hypothese-fxi-overnight-short-v1.0.md`, SHA-256 86e5c359...). Wijziging 1.1 (keuze Nullius 24 dec): Null B wordt K6 B (nachten met RSI(2) boven 50) in plaats van K6 A (zelfde kalendermaand), en de ruiscontrole gebruikt 200 nepmarkten in plaats van 24; zie paragraaf 7. Verder: RSI bij een venster zonder enige beweging is 50 (5.2). Versie 1.0: goedgekeurd door Nullius op 24 dec 2026, alle voorstellen (K1 A, K2 A, K3 A, K4 A, K5 A, K6 A, K7 A). Inhoud van de koersdata niet geopend voor deze test.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim [geverifieerd, caption en dia 3 en 4 van de post, bekeken 24 dec 2026]

- Regel (caption): "Short when RSI(2) exceeds 90 and cover at the next open." Dia 3: "RSI(2) above 90", "Short at the close", "Cover at the next open".
- Markt: FXI (iShares China Large-Cap ETF), dagdata.
- Getallen (dia 4): "Trades: 765", "Profit factor: 1.2", eindvermogen 177.139. Dia 3: vermogenslijn van ongeveer 100.000 in 2005 naar 177.139 in 2026, met de tekst "Equity fell before it recovered".
- Niet genoemd: beginvermogen (de as begint rond 100.000 [aanname]), kosten, positiegrootte, RSI-methode, precieze begin- en einddatum, winrate.
- Rekensom [aanname, rekenkunde op de claim]: van 100.000 naar 177.139 in 765 trades met het hele vermogen per trade is gemiddeld ongeveer 0,075% per trade (ln 1,77139 / 765), vóór of na kosten onbekend.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | De regel verdient geld (vermogen stijgt, PF boven 1) | Gemiddeld netto rendement per trade in procent, 95%-interval (bootstrap per trade) |
| C2 | "Profit factor: 1.2" | Netto profit factor, 95%-interval (bootstrap per trade) |
| C3 | De regel kiest betere nachten dan toeval | Gemiddeld netto rendement per trade tegen Null A (en Null B aanvullend) |

Beschrijvend, niet beslissend: aantal trades tegen 765 (replicatiecontrole), winrate, eindvermogen tegen 177.139, diepste daling.

## 3. Zwakke plekken, vooraf benoemd

1. **Niet ongezien.** De claim beslaat ongeveer dezelfde jaren als onze data (2005 tot 2026). Een buitensteekproef bestaat niet; de test is een herhaling op dezelfde geschiedenis, met kosten en een controlegroep erbij.
2. **Dunne marge.** Gemiddeld ongeveer 0,075% per trade (rekensom in 1). Kosten van enkele basispunten per trade nemen daar al een groot deel van [aanname]. De kostengevoeligheid is daarom belangrijk.
3. **Dividend.** Wie short staat over een ex-dividenddatum betaalt het dividend. De koers opent op die dag lager door het dividend, wat een short in een niet-gecorrigeerde reeks onterecht winst geeft. FXI keert twee keer per jaar uit [aanname]. Zie 5.3.
4. **Precisie.** De nachtbeweging van een China-ETF is groot vergeleken met 0,075% [aanname]. Met ongeveer 765 trades kan het interval van het gemiddelde te breed zijn voor een oordeel over C1 (zie paragraaf 8).
5. **Familie.** Onze tests rsi2-pullback, qqq-rsi2-below-200 en cutler-rsi3-qqq zijn long op Amerikaanse indexen, met dagen houden [geverifieerd, README strategy-validation]. Dit is short, één nacht, op een ander land. Wel dezelfde indicatorfamilie.
6. **Leenkosten.** Short gaan kost leenrente. Voor een grote ETF is dat meestal laag, maar onbekend per jaar [aanname]. Valt binnen de kostengevoeligheid.
7. **RSI-methode** niet genoemd. Wilder (standaard in de meeste pakketten) en het eenvoudige gemiddelde (Cutler) geven bij lengte 2 duidelijk andere waarden (K1).

## 4. Keuzes (Nullius kiest; voorstel erbij)

| Keuze | A | B | C | Voorstel |
|---|---|---|---|---|
| **K1 RSI(2)** | Wilder (RMA, alfa 1/2), op slotkoersen | Cutler (eenvoudig gemiddelde van 2 dagen) | | **A** beslissend (meest gebruikte definitie [aanname]), **B** aanvullend |
| **K2 instap** | Short op het slot van de signaaldag, zoals de claim | Short op de opening van de dag erna, cover op het slot van die dag | | **A**: dat is de regel. Op het slot kan met een slotorder, anders dan bij een index [aanname]. B niet doen, dat is een andere regel |
| **K3 kosten per trade (heen en terug)** | 4 basispunten (spread en slippage in slot- en openingsveiling plus leenrente) | 2 basispunten | 8 basispunten | **A** beslissend; gevoeligheid 0, 2, 4, 8 en 12 bp |
| **K4 grens precisie gemiddelde (paragraaf 8)** | Interval hooguit 0,15 procentpunt breed (twee keer het getal van de claim) | Hooguit 0,10 procentpunt | | **A**. B is strenger en geeft waarschijnlijk "onvoldoende precisie" [aanname]. Hoe dan ook vooraf vast |
| **K5 grens precisie profit factor** | Interval hooguit 0,40 breed | Hooguit 0,30 breed | | **A** |
| **K6 Null B (aanvullend)** | Willekeurige nachten short uit **dezelfde kalendermaand** als elke echte trade | Willekeurige nachten waarop RSI(2) boven 50 sluit | Geen Null B | **A**: houdt het marktklimaat van die maand gelijk. B toetst of de drempel 90 iets toevoegt boven "de koers steeg" |
| **K7 periode beslissend** | Vanaf de eerste dag met 250 dagen opwarmen tot de laatste volledige dag van de data | Vanaf 2006 tot eind 2025 (alleen volle jaren) | | **A** (zelfde bereik als de claim) |

**Gekozen door Nullius (24 dec 2026): alle voorstellen. Herzien in v1.1 (24 dec, vóór de echte data): K6 wordt B.**

Aanvullend vooraf vastgelegd, nooit beslissend: K1 B, alle kostenniveaus uit K3, Null B, per jaar, eerste helft tegen tweede helft van P.

## 5. Mechanische vertaling (vast)

**5.1 Data.** FXI dagbars van Yahoo Finance (split-gecorrigeerde open, hoog, laag, slot, plus de lijst met dividenden en splitsingen) [aanname: Yahoo levert die velden]. Geen dividendgecorrigeerde prijzen voor de handel.

**5.2 Signaal.** RSI(2) (K1) op slotkoersen. Zijn in het venster alle veranderingen 0, dan is RSI 50 (v1.1; vooral van belang voor nepdata). Sluit RSI(2) op dag t boven 90 (strikt groter), dan short op het slot van dag t, cover op de opening van dag t+1 (de volgende handelsdag). Elke dag kan een signaal zijn; een positie duurt altijd één nacht, dus er is nooit overlap. Opwarmen: de eerste 250 handelsdagen geven geen signaal.

**5.3 Resultaat per trade.** Bruto rendement short = (slot t - open t+1) / slot t. Is dag t+1 een ex-dividenddatum, dan wordt het dividend per aandeel (split-gecorrigeerd) afgetrokken: bruto = (slot t - open t+1 - dividend) / slot t. Netto = bruto - kosten (K3). Eenheid: procent per trade.

**5.4 Vermogen (beschrijvend).** 100.000 begin, het hele vermogen per trade, samengesteld, om het eindvermogen naast 177.139 te leggen.

**5.5 Geen stop, geen doel.** De regel heeft geen stop of doel binnen de nacht; de enige uitstap is de opening.

## 6. De drie vaste regels

**Kosten.** In elke trade, ook in beide controlegroepen: K3 A beslissend, gevoeligheid 0, 2, 4, 8 en 12 bp.

**Volgorde.** Eén bar: slot naar opening. Er is geen pad binnen de nacht in dagdata; de opening is het enige meetpunt. Een gat in de opening telt volledig mee.

**Controlegroep (eerst bekijken).**
- **Null A (beslissend):** zoveel trades als de regel in P, op willekeurige handelsdagen uit P (zonder terugleggen), short op het slot, cover op de volgende opening, zelfde dividend- en kostenregel. 10.000 runs, seed 44.
- **Null B (aanvullend, v1.1: K6 B):** evenveel willekeurige nachten als de regel, zonder terugleggen, alleen uit de handelsdagen in P waarop RSI(2) boven 50 sloot. 10.000 runs, seed 45. Vraag: voegt de drempel 90 iets toe boven "de koers steeg"?
  - **Waarom gewijzigd** [geverifieerd, ruiscontrole 24 dec]: met K6 A (zelfde kalendermaand) lag de regel op nepkoersen zonder enig patroon gemiddeld op percentiel 93,7 (200 nepmarkten, 68% boven 95). Oorzaak: maanden met veel signalen zijn maanden waarin de koers steeg, en die stijging zit deels in de nachten van die maand. De toevalsnachten uit die maanden verliezen op een short dus vanzelf. De regel zelf beslist alleen met wat bij het slot bekend is; K6 B ook, en die gaf 51,7.
- C3 is gefalsifieerd als het gemiddelde netto rendement per trade niet boven percentiel 95 van Null A ligt.

## 7. Ruiscontrole vóór de echte data

Zelftest op handgemaakte reeksen: RSI(2) tegen een met de hand berekende reeks, signaal precies boven 90, dividend op de ex-dag, kosten, laatste dag zonder volgende opening (geen trade).

Nepmarkten (v1.1: 200 in plaats van 24): 200 reeksen van 5.400 handelsdagen, elke dag gesplitst in een nachtdeel en een dagdeel zonder enig patroon (onafhankelijke stappen), 0% drift, 30% van de variantie in de nacht [aanname], seed 7, 2.000 runs per controlegroep. Vereist: gemiddeld percentiel tegen Null A en Null B tussen 35 en 65, hooguit 8% boven 95 (dezelfde verhouding als 2 van 24).

**Waarom 200 (v1.1)** [geverifieerd, ruiscontrole 24 dec]: de eerste ruiscontrole met 24 sets gaf voor Null A gemiddeld 60,9 met 4 van 24 boven 95. Over 200 nepmarkten (diagnose, andere seed) was Null A zuiver: gemiddeld 52,6, 7% boven 95. Bij een zuiver script geeft de eis "hooguit 2 van 24" in ongeveer 12% van de gevallen toch een afkeuring [geverifieerd, binomiaal]. Met 200 sets is de controle scherper.

## 8. Minimale precisie (vast sinds 22 dec 2026)

- Minstens ongeveer 100 trades in P.
- Gemiddeld netto rendement per trade: 95%-interval hooguit **0,15 procentpunt** breed (K4 A).
- Profit factor: 95%-interval hooguit **0,40** breed (K5 A).
- Winrate is beschrijvend; als die wordt genoemd, interval hooguit 10 procentpunt.

Is een interval breder, dan is het oordeel over die claim "onvoldoende precisie": niet gefalsifieerd en niet bevestigd. De controlegroepvergelijking (C3) valt hier niet onder.

## 9. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd als |
|---|---|
| C1 | De bovengrens van het 95%-interval van het gemiddelde netto rendement per trade ligt onder 0 |
| C2 | De bovengrens van het 95%-interval van de netto profit factor ligt onder 1,2 |
| C3 | Het gemiddelde netto rendement per trade ligt niet boven percentiel 95 van Null A |

Na een nulresultaat: geen andere drempels (80, 95), geen andere markten, geen filters. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

## 10. Wat ik rapporteer, ongeacht de uitkomst

Aantal trades (tegen 765), winrate (95%), gemiddeld netto rendement (95%), profit factor (95%), eindvermogen (tegen 177.139), diepste daling, percentielen tegen Null A en Null B, kostentabel, jaartabel, K1 B, het aantal trades over een ex-dividenddatum en hun effect, eerste en tweede helft van P. Wat niet getoetst is: leenrente per jaar, slot- en openingsveiling tegen de Yahoo-prijzen.

## 11. Volgende stap

1. Keuzes gemaakt (24 dec 2026, alle voorstellen). SHA-256 van deze versie in het meetlog.
2. Script `fxi_overnight.py`; zelftest en ruiscontrole uit 7.
3. Data ophalen (Yahoo, FXI dag, met dividenden), datacontrole alleen op de koersen: eerste en laatste dag, ontbrekende dagen, open gelijk aan vorig slot, open buiten de dagrange, dividenden en splitsingen.
4. Run. Controlegroep eerst bekijken.
5. Code en data op GitHub vóór publicatie, zonder naam van maker of kanaal.
