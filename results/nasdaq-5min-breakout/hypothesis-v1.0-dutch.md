# Hypothese: Nasdaq 5-minuten-uitbraak met ruisband (test Y)

Datum: 9 december 2026 · Bron: een video van een tradingkanaal (6 dec 2026) over de strategie van een kijker, de regelsamenvatting van de kijker zelf (in beeld in die video, 0:47 tot 0:54) en een openbare scriptnabouw door een derde (`claim-bron.md`, privé) · Status: **versie 1.0, 9 december 2026. Goedgekeurd door Nullius op 9 dec: K1 A, K2 A, K3 A, K4 A, K5 B, K6 C, K7 A, K8 A, K9 B. Gebaseerd op concept 0.91 (regels volgens de samenvatting van de kijker). Geen koersdata geopend voor deze test.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim

**Testkanaal** [geverifieerd, videobeschrijving en transcript, 9 dec 2026]: CME Nasdaq-futures, 1-minuutbars, januari 2020 tot 27 november 2026, één tick slippage per vulling plus commissie, R = het beginrisico: "1,020 trades, +197R, profit factor 1.40, every year positive". 2020-2025: +156R. Willekeurige richting, 100 runs: mediaan +60R, beste +131R. Het kanaal zegt zelf dat niemand de jaren vóór 2020 getest heeft en noemt dat "the real out of sample test".

**Kijker** [geverifieerd, eigen samenvatting in beeld, frames 02 tot en met 08]: Python-simulatie op bid/ask-minuutkoersen van een CFD-broker, M5-signalen, historische spread, 0,25 punt slippage per vulling, geen commissie, 1 R = 200 dollar beginrisico.
- 2020-2023 (selectie): 642 trades, +108,80R, PF 1,345. 2024-2025 (validatie): 298 trades, +45,48R, PF 1,298. Samen 940 trades, +154,28R, PF 1,329, grootste daling 16,30R.
- 2026 tot 25 nov ("OOS"): 131 trades, +32,96R, PF 1,567.
- Alle zes ontwikkeljaren positief (2025 maar +5,73R); winrate 39,0%, gemiddelde winst 1,70R, gemiddeld verlies 0,82R.
- 200 willekeurige richtingen: mediaan +37,92R, één haalde +154,28R. Bootstrap: verwachting +0,075 tot +0,251R per trade.
- Zelf genoemd als voorbehoud: "These checks support further investigation rather than proving an edge." De eerste MT5-versie verloor geld; een EA wordt getest over 2016-2025, uitslag nog niet bekend. Het resultaat van 2026 van een eerdere basisversie was al gezien.
- Alternatieven volgens de kijker: zonder ruisfilter +196,53R (PF 1,215, daling 35,72R); zonder ER +210,46R; zonder EMA +153,27R; zonder meelopende stop +222,44R (PF 1,412); zonder ruisfilter en ER +118,72R (PF 1,055).

## 2. Toetsbare claims (beslissend: de cijfers van het testkanaal, de titelclaim)

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | Profit factor 1,40 | Netto profit factor in R met 95%-interval (bootstrap per dag) |
| C2 | +197R over 1.020 trades, dus gemiddeld +0,193R per trade [geverifieerd, rekenkunde] | Gemiddeld netto R per trade met 95%-interval |
| C3 | Geen geluk: beter dan dezelfde instapmomenten met willekeurige richting (impliciet ook: de filters kiezen betere momenten dan toeval) | Gemiddeld netto R tegen Null A en Null B (paragraaf 6) |
| C4 | Elk jaar positief | Netto R per kalenderjaar |

De cijfers van de kijker (PF 1,329, 0,164R per trade, 39,0%) staan in elke tabel ernaast, als vergelijking, niet beslissend.

## 3. Zwakke plekken, vooraf benoemd

1. **Selectie-effect** [geverifieerd, samenvatting kijker]: 3.750 configuraties op 2020-2023 (EMA, uitbraak, ER-drempel, beginstop, meeloop, ruisfilter aan of uit), gekozen op de Sharpe van de buren. 2024-2025 was validatie, maar de buren zijn onderling verwant en 47 configuraties verloren in 2024-2025. Het testkanaal draaide 80 instellingen op dezelfde jaren. Daarom een beslissende periode vóór 2020 (K6).
2. **Exits geven op een stijgende markt al winst** [geverifieerd]: willekeurige richting gaf mediaan +60R (testkanaal) en +37,92R (kijker). Null A gebruikt daarom precies dezelfde exits.
3. **Drie versies van de regels** [geverifieerd, frames en broncode]: de scriptnabouw van een derde wijkt op vijf punten af van de samenvatting van de kijker: SMA16 in plaats van EMA16; stijging over 1 bar in plaats van 3; ruisband in punten vanaf de open in plaats van in procent vanaf max(open, slot gisteren); ATR volgens Wilder in plaats van een gewoon gemiddelde; geen herbewapening na een exit. Concept 0.9 volgde die nabouw; dat was de verkeerde bron. Wij volgen nu de kijker (K1). De code van het testkanaal kennen wij niet; het zegt de regels van de kijker te hebben nagebouwd [geverifieerd, transcript].
4. **Kosten** [geverifieerd, test R K5]: onze vaste kosten op USTEC (spread plus 1 punt slippage per kant) zijn hoger dan bij de kijker (spread plus 0,25) en het testkanaal (één tick plus commissie, geen spread). De kijker meldt zelf PF 1,219 bij 1 punt slippage per vulling. C1, C2 en C4 kunnen dus vallen door de kosten alleen. C3 niet: de controlegroepen betalen dezelfde kosten. Wij rapporteren alle drie de kostenniveaus.
5. **Andere data** [geverifieerd, datacontrole R2]: USTEC-CFD van één broker, bid-minuutbars met spreadkolom [aanname: MT5-export is bid]. De kijker gebruikte ook bid-kaarsen van een CFD-broker; het testkanaal futures. Geldige dagen vanaf 2017 (186, 246, 248). In 2017 heeft 13,7% van de minuten geen spread. De twee eerdere datacontroles noemen een andere mediane spread voor 2018 (2,00 tegen 1,00 punt); de eenheid controleren we opnieuw (paragraaf 8).
6. **Overlap met test R** [geverifieerd, Register doorstaan]: de ruisband (met aanpassing voor het slot van gisteren) komt uit hetzelfde paper als test R. Volgens de kijker zelf voegt de ruisband bij deze regel geen R toe (+196,53R zonder), wel een kleinere daling. Een positieve uitkomst is dus geen onafhankelijk tweede bewijs voor de band.
7. **De winst zit in weinig dagen** [geverifieerd, video]: zonder de beste 5% van de trades -48R (testkanaal).
8. **Samenvatting, geen volledige pdf** [geverifieerd]: wij lazen de regels van een post die drie seconden in beeld staat, niet de 32 pagina's. "Rearm after an inside-channel close" en "absolute percentage movement ... to the signal's clock time" laten elk één interpretatie open (K2, 5.2).

## 4. Keuzes (Nullius kiest; het voorstel staat erbij)

| Keuze | A | B | C | Voorstel |
|---|---|---|---|---|
| **K1 leidende bron** | De samenvatting van de kijker (frames): EMA16 boven zijn waarde 3 bars eerder, ruisband in procent met max/min(open, slot gisteren), ATR als gewoon gemiddelde, herbewapening | De scriptnabouw (SMA16, 1 bar, band in punten, Wilder-ATR, geen herbewapening) | | **A** leidend; B aanvullend, omdat veel lezers die nabouw zullen gebruiken |
| **K2 herbewapening ("rearm after an inside-channel close while flat, or a new New York date")** | Na een exit pas een nieuwe instap als een 5-minutenslot binnen het uitbraakkanaal viel (niet boven het hoog en niet onder het laag van de vorige 8 bars), of op een nieuwe dag | Als A, maar "kanaal" = de ruisband (slot tussen onder- en bovenrand) | | **A**: de uitbraak over 8 kaarsen heet in de regel het kanaal [aanname] |
| **K3 venster ("09:40 inclusive to 15:00 exclusive")** | Instap (open na het signaal) van 9:40 tot en met 14:55; signaalkaarsen 9:35 tot en met 14:50 | Zoals de nabouw: signaalkaarsen 9:40 tot en met 14:55, instap 9:45 tot en met 15:00 | | **A**: "Entries between 9:40 and 15:00" (testkanaal) en "Entry: market order after the completed signal" (kijker) |
| **K4 meelopende stop aan of uit** | Aan (3,5 x ATR), beslissend | Uit: beginstop plus 15:55, aanvullend | | **A** beslissend, **B** aanvullend (kijker +222,44R, testkanaal +270R) |
| **K5 aanvullende varianten uit de bron** | Alleen K1 B en K4 B | Ook "zonder ruisfilter" en "zonder ruisfilter en ER", zoals de kijker ze zelf meldt | | **B**: vooraf vastgelegd, niet beslissend, alleen ter vergelijking met zijn eigen cijfers |
| **K6 beslissende periode** | **P1 = eerste geldige dag 2017 (na opwarmen) tot en met 31 dec 2019, beslissend.** 2020 tot 27 nov 2026 = naloop van de claim, niet beslissend | 2020 tot 27 nov 2026 beslissend, 2017-2019 aanvullend | Beide beslissend | **A**: 2020-2026 is gebruikt om de regel te kiezen of al gezien; 2017-2019 door niemand gepubliceerd. Verwacht ca. 400 trades in P1 [aanname: 0,59 per dag x ca. 680 geldige dagen] |
| **K7 kosten** | Onze vaste methode: spread op de instapminuut plus 1 punt slippage per kant | Niveau van de kijker: spread plus 0,25 punt per kant | Niveau van het testkanaal: 0,25 punt plus 0,125 punt commissie per kant, geen spread | **A** beslissend, **B**, **C** en zonder kosten aanvullend |
| **K8 Null B** | Willekeurige geldige dag en instapmoment in het venster, richting per munt, dezelfde stop-, meeloop- en exitregels (ATR van dat moment), evenveel trades. Toetst de filters samen | Dezelfde dag als de echte trade, willekeurig moment | | **A** beslissend, **B** aanvullend |
| **K9 markten** | Alleen USTEC | USTEC beslissend, US500 aanvullend (slippage 0,25 punt) | | **B** |

**Gekozen door Nullius (9 dec 2026): K1 A, K2 A, K3 A, K4 A, K5 B, K6 C (beide periodes beslissend), K7 A, K8 A, K9 B.** Bij K6 week de keuze af van het voorstel (A): P1 en P2 beslissen allebei, zie paragraaf 9 en 10.

Geen parameters gekozen: alle getallen (16, 3, 8, 20, 0,40, 14, 14, 2, 3,5, 9:40-15:00, 15:55) komen uit de bron. Na de run geen varianten.

## 5. Mechanische vertaling (vast, na de keuzes; volgt K1 A)

**5.1 Tijd en bars.** Opening 9:30 New Yorkse tijd = 16:30 servertijd, vast zoals na de audit openingsdetectie (21 nov). 5-minutenbars (bid) uit de minuutbars, uitgelijnd op 9:30, rond de klok ("including overnight indicator history"). Een dag telt mee met minstens 90% van de 390 beursminuten. Weekenden, feestdagen en korte dagen tellen niet mee, ook niet als sessie voor de ruisband. Een signaalkaars met ontbrekende minuten: geen signaal.

**5.2 Indicatoren (op het 5-minutenslot).**
- EMA16 van het slot (standaard EMA, alfa 2/17). Long: slot > EMA16 en EMA16 > EMA16 drie bars eerder. Short gespiegeld.
- Uitbraak long: slot > hoogste high van de 8 bars vóór de signaalkaars. Short: slot < laagste low van die 8 bars.
- ER20 = |slot - slot 20 bars eerder| / som van |slot - vorig slot| over 20 bars; strikt boven 0,40.
- ATR14 = gewoon gemiddelde van de true range over 14 bars ("simple-average true range").
- Ruisband: k = de kloktijd van het einde van de signaalkaars. Per eerdere sessie d: beweging(d, k) = |slot van de 5-minutenbar die om k eindigt / open van 9:30 - 1|. m = gemiddelde over de vorige 14 volledige sessies. O = open van 9:30 vandaag, P = slot van gisteren om 16:00 (laatste minuut van de vorige geldige sessie). Bovenrand = max(O, P) x (1 + m), onderrand = min(O, P) x (1 - m). Minder dan 14 eerdere sessies: geen signaal [aanname: "movement to the signal's clock time" = slot op dat tijdstip].

**5.3 Signaal.** Long als alle vijf: slot > EMA16 en EMA16 hoger dan 3 bars eerder; uitbraak long; ER20 > 0,40; slot > bovenrand; instap valt in het venster (K3). Short gespiegeld. Geen signaal met een open positie, en na een exit pas weer na herbewapening (K2) of op een nieuwe dag.

**5.4 Instap, stops en uitstap.** Instap op de open van de eerste minuut na de signaalkaars. Beginstop = instap min (long) 2 x ATR14 van de signaalkaars. Meelopend: extreem sinds instap (bid) min 3,5 x de ATR14 van de laatst gesloten 5-minutenbar, bijgewerkt op elk 5-minutenslot, alleen strenger. Pad minuut voor minuut: raakt een minuut de stop, dan uit op de stop; opent een minuut voorbij de stop, dan uit op die open. Long-stops op bid, short-stops op ask (bid plus spread van die minuut). Plat op de open van de minuut van 15:55.

**5.5 R.** 1 R = 2 x ATR14 van de signaalkaars, vóór kosten. Resultaat per trade in R, netto na kosten, en in punten.

## 6. De drie vaste regels

**Kosten.** K7 A beslissend. Gevoeligheid: slippage 0, 1 en 2 keer, K7 B, K7 C, en zonder kosten.

**Volgorde.** Het pad minuut voor minuut (5.4). Er is geen vast doel; een stop gaat altijd voor op een gunstiger prijs in dezelfde minuut.

**Controlegroep (eerst bekijken).**
- **Null A (beslissend voor C3):** per echte trade één toevalstrade op hetzelfde instapmoment, met dezelfde stop-, meeloop- en 15:55-regels en dezelfde kosten, richting per eerlijke munt. Dezelfde toets als het testkanaal (100 runs) en de kijker (200 runs), hier 10.000 runs. Seed 41.
- **Null B (beslissend voor C3, K8 A):** evenveel trades, elk op een willekeurige geldige dag en een willekeurige instapminuut in het venster (één positie tegelijk), richting per munt, dezelfde exitregels met de ATR van dat moment, dezelfde kosten. 10.000 runs, seed 42.
- C3 is gefalsifieerd als het echte gemiddelde netto R niet boven percentiel 95 van Null A ligt, of niet boven percentiel 95 van Null B.

## 7. Ruiscontrole vóór de echte data (vast)

24 nepmarkten van 1.500 handelsdagen met minuutbars rond de klok (23 uur, zoals de data), opgebouwd uit 60 stapjes per minuut, zonder trend, zonder openingseffect en zonder momentum, vaste spread 1 punt, slippage 1 punt per kant, seed 7, 2.000 runs per controlegroep. Vereist: gemiddeld percentiel tegen Null A en tegen Null B tussen 35 en 65, hooguit 2 van 24 boven 95. Eerst een zelftest op handgemaakte dagen (signaal, herbewapening, stop, meeloop, 15:55). Haalt het script de ruiscontrole niet: eerst de oorzaak, dan een nieuwe versie van dit document, vóór de echte data.

## 8. Data (vast)

USTEC M1 en US500 M1 van één CFD-broker, MT5-export tot 27 nov 2026 (`USTEC_M1_201208060000_202611272014.csv` en `US500_M1_...`, niet in deze repository) [geverifieerd, bestanden aanwezig, 223 MB en 202 MB; inhoud niet geopend voor deze test]. Datacontrole vóór de run, alleen metadata: eerste geldige dag 2017, geldige sessies per jaar, aandeel lege spread per jaar, eenheid van de spreadkolom (zwakke plek 5), aantal 5-minutenbars per dag.

## 9. Periodes (vast, K6 C)

| Run | Periode | Rol |
|---|---|---|
| P1 | Eerste geldige dag 2017 plus 14 sessies tot en met 31 dec 2019 | **Beslissend**: door niemand gepubliceerd, buiten de zoektocht |
| P2 | 2 jan 2020 tot en met 27 nov 2026 | **Beslissend**: de periode van de titelclaim (1.020 trades, +197R, PF 1,40); naloop op onze data en kosten |
| P2a | 2 jan 2020 tot en met 31 dec 2025 | Deel van P2, vergelijking met +154,28R (kijker) en +156R (testkanaal). Niet apart beslissend |
| P2b | 2 jan 2026 tot en met 27 nov 2026 | Deel van P2, vergelijking met +32,96R en +41R. Onder 100 trades: onvoldoende |

[aanname] Twee beslissende periodes betekent twee kansen om te falsifiëren; een claim die in beide blijft staan, staat sterker. P2 is wel de periode waarop gezocht en gekozen is: blijft een claim alleen in P2 staan, dan melden we dat expliciet als resultaat binnen de zoekperiode.

## 10. Wanneer is het idee dood (vooraf)

Een claim is gefalsifieerd als hij in P1 **of** in P2 aan de regel hieronder voldoet. We melden per periode apart.

| Claim | Gefalsifieerd in een periode als |
|---|---|
| C1 | De bovengrens van het 95%-interval van de netto profit factor ligt onder 1,40 |
| C2 | De bovengrens van het 95%-interval van het gemiddelde netto R ligt onder +0,193R |
| C3 | Het gemiddelde netto R ligt niet boven percentiel 95 van Null A, of niet boven percentiel 95 van Null B (controlegroepen per periode) |
| C4 | Een kalenderjaar in die periode heeft netto R ≤ 0 (jaren met minder dan 100 trades: onvoldoende voor dat jaar) |

Daarnaast beschrijvend, niet beslissend: ligt het netto resultaat boven 0? Onder 100 trades in een periode: "onvoldoende" voor die periode. Onder 100 in een deelgroep: die deelgroep onvoldoende. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

## 11. Wat ik rapporteer, ongeacht de uitkomst

De trechter per filter. Per periode en per markt: trades, winrate (95%), gemiddeld netto R (95%), profit factor (95%), mediane trade, gemiddelde winst en verlies (naast 1,70R en 0,82R), aandeel beginstop, meeloopstop en 15:55, mediane stop in punten en kosten als deel van 1 R. Percentielen tegen Null A en Null B (ook mediaan en maximum van Null A, naast +60R/+131R en +37,92R). Kostengevoeligheid. Jaartabel. Zonder de beste 5% van de trades, langste verliesreeks, langste periode zonder nieuwe top. Long en short apart. K1 B, K2 B, K3 B, K4 B, K5 B, K8 B. Ruiscontrole.

## 12. Volgende stap

1. Keuzes gemaakt (9 dec). SHA-256 van deze versie in het meetlog.
2. Script `nasdaq_5min_breakout.py` op basis van test R en R2; zelftest, dan de ruiscontrole uit 7.
3. Datacontrole uit 8, dan de run. Controlegroep eerst bekijken.
4. Code en data op GitHub vóór publicatie.
