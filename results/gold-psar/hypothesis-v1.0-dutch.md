# Hypothese: Parabolic SAR op goud 4 uur, met prop firm-uitdaging (test V), versie 1.0

Datum: 4 december 2026 · Bron: Instagram-reel van 1 november 2026 (korte video op sociale media) · Status: **versie 1.0, goedgekeurd door Nullius op 4 december 2026 met keuzes K1-B, K2-A, K3-A en K4-A. Regels van de firm op 4 dec gecontroleerd op de eigen site van de firm (hoofdstuk 6). Nog geen koersdata bekeken voor deze test.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de run wordt niets aangepast. Blijkt een keuze onhoudbaar, dan komt er een nieuwe versie met een nieuwe datum, en blijft deze uitkomst gewoon staan.

## 0. Niet blind

1. [geverifieerd, logboek] Dezelfde goud-export (XAUUSD M30) is gebruikt in test F (dood), test P (C2 gefalsifieerd) en test Q (C2 en C4 gefalsifieerd, zelfde maker). Ik ken het grove verloop van goud in deze periode, onder meer de sterke stijging in 2025. Een trendvolgend systeem zoals dit heeft daar waarschijnlijk baat bij [aanname].
2. [geverifieerd, caption 4 dec] **Een ander testkanaal heeft deze regel al gemeten** (24 nov 2026): in de twee jaar van de claim 251 trades, profit factor 1,63, 98% van 394 uitdagingen gehaald; sinds 2011 PF 1,22, 45% van de uitdagingen gehaald, beter dan 299 van 300 tweelingen met willekeurige richting. Ik ken dus hun uitkomst vóór onze meting. Elke keuze hieronder volgt de vaste werkwijze van eerdere tests, niet hun uitkomst. Dit staat in elke publicatie.
3. Nieuw voor ons: de Parabolic SAR, het 4-uurs tijdvak, het meelopende stopniveau en het doel van 3R. Die getallen heb ik nog niet gezien.

## 1. Wat de bron belooft

[geverifieerd, caption gelezen op 4 dec 2026 via Firecrawl] Regels in woorden:
- goud (XAUUSD), 4 uur;
- "When the price breaks above the dots, the strategy opens a buy trade." Onder de stippen: verkoop;
- "The dots are the stop, and they follow the price.";
- "The target is 3× the risk, but the dots close most trades before the target.";
- 1% risico per trade, "$1,000 on a $100K account".

[geverifieerd, caption] Getallen van de bron: "two years of real gold prices, with the spread charged": 256 trades, 45% gewonnen, slechtste dag -4%, maximale drawdown 4,1%, 17 van 24 maanden positief, +$61.176 op $100.000. "1,000 simulated [firm A] 2-Step challenges. 92% passed, 2.4% failed, and 5.8% hadn't finished after a year. None broke the daily limit." Mediaan 164 dagen tot beide fasen gehaald. "only 28 of the 256 trades reached the target". Gemiddelde winst twee keer het gemiddelde verlies.

[geverifieerd] Niet genoemd: de instellingen van de SAR, of de instap op het slot van de bar of tijdens de bar gebeurt, het kostenniveau, wat er na het doel gebeurt, hoe de 1.000 uitdagingen zijn getrokken.

Toetsbare claims:

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | De regel verdient geld na kosten | Gemiddelde netto R per trade met 95%-interval |
| C2 | De omslag van de stippen kiest betere momenten en richtingen dan toeval | Echt resultaat tegen de beslissende controlegroep (K2) |
| C3 | 256 trades, 45% winst, max drawdown 4,1%, 28 doelen, +$61.176, 17 van 24 maanden | Alleen beschrijvend naast onze meting (reconstructie, zie 2.1) |
| C4 | 92% van de uitdagingen gehaald | Pass rate in onze simulatie (hoofdstuk 6), met 95%-interval |
| C5 | Die pass rate komt van de regel, niet van de uitdaging zelf | Alleen beschrijvend: dezelfde simulatie met de trades van de controlegroep (zoals test O en Q) |

## 2. Zwakke plekken, vooraf benoemd

1. [geverifieerd] Wij testen een openbare, vooraf vastgelegde vertaling van de caption, niet de EA van de bron (alleen te krijgen via een reactie en een DM; daar is bewust van afgezien, zoals bij test Q). Een andere uitkomst dan 256 trades of 45% kan aan onze vertaling liggen. Daarom is C3 alleen beschrijvend, en zegt elke publicatie dat het een reconstructie is.
2. [geverifieerd, rekensom] De getallen van de bron hangen samen: +$61.176 over 256 trades is +$239 per trade, dus +0,239R. Met 45% winst en gemiddelde winst = 2 × gemiddeld verlies volgt een gemiddeld verlies van ongeveer 0,68R en een profit factor van ongeveer 1,64. Het meelopende stopniveau maakt verliezen dus gemiddeld kleiner dan het volle risico. Het andere testkanaal mat PF 1,63 in dezelfde twee jaar.
3. [geverifieerd, rekensom] 28 van 256 trades (10,9%) haalden het doel. Dus ongeveer 34% van de trades won zonder het doel, gesloten door de stippen. De uitkomst hangt sterk af van hoe precies het stopniveau meeloopt (K1 en de SAR-berekening, 3.3).
4. [aanname] Een slechtste dag van -4% bij 1% risico per trade vraagt meerdere volle verliezen op één dag of een gat over de stop. Met een maximale drawdown van 4,1% valt de grootste daling dan vrijwel samen met die ene dag. Geen oordeel vooraf; wij rapporteren beide.
5. [aanname] Twee jaar is kort voor een trendvolgend systeem, en in die twee jaar steeg goud sterk. Daarom P0 en het aanvullende overzicht per jaar (hoofdstuk 5).
6. [aanname] Brokertijd is waarschijnlijk GMT+2 of GMT+3. H4-bars en handelsdagen zijn in brokertijd. De daglimiet van de firm geldt in CE(S)T; het verschil van 1 tot 2 uur negeer ik, zoals bij test Q.

## 3. Mechanische vertaling

Alle punten hieronder zijn **[aanname]**: keuzes om de tekst naar regels te vertalen.

**3.1 Data.** `XAUUSD_M30_199804220000_202611052200.csv`, dezelfde MT5-export als test F, P en Q, SHA-256 c7d40c32a3d53f7ccfcc199b51d910daccaeafc2e6f996a0a9e1925aa684d7d2 [geverifieerd 4 dec, alleen het bestand, niet de koersen]. H4-bars worden uit de M30-bars gebouwd per blok van 4 brokeruren (0, 4, 8, 12, 16, 20), zoals MT5 dat doet. Het pad van elke trade wordt op M30 doorlopen.

**3.2 Bruikbare data.** Zelfde controle als test F, P en Q: start 1 mei 2017 [geverifieerd, datacontrole test Q]. Opwarmen: de eerste 100 H4-bars na die start tellen niet mee (de SAR vergeet zijn begin snel).

**3.3 Parabolic SAR.** Wilder-standaard met de standaardinstellingen van MT5 en TradingView: versnelling begint op 0,02, stijgt met 0,02 bij elk nieuw extreem, maximaal 0,20. De stip van bar t wordt berekend uit de bars tot en met t−1 en staat dus vast bij de open van bar t. Bij long ligt de stip nooit boven de lows van de twee vorige bars (bij short gespiegeld). Bij een omslag wordt de nieuwe stip het extreem van de vorige trend en begint de versnelling opnieuw op 0,02. Het script wordt getoetst tegen een tweede, losse implementatie. MT5 kan in details afwijken [aanname]; dat hoort bij de reconstructie.

**3.4 Instap en uitstap (K1).** Zie de tabel onder 3.9.

**3.5 Stop.** De stop is de stip van de lopende H4-bar en schuift per H4-bar mee (binnen een H4-bar staat hij stil). Startrisico = afstand van de werkelijke instap tot de stip op het moment van instap. Minimale startafstand 1,00 USD, zoals test F, P en Q; kleiner: geen trade.

**3.6 Doel.** Vast op instap ± 3 × startrisico. Schuift niet mee.

**3.7 Na het doel (K3).** Zie de tabel onder 3.9.

**3.8 Eén positie tegelijk.** Een omslag tijdens een open trade in dezelfde richting bestaat niet; een omslag naar de andere kant sluit de trade via de stop.

**3.9 Overige uitwerking.**
- R = netto resultaat in USD per ounce gedeeld door het startrisico. Winrate = aandeel trades met netto R > 0.
- In de M30-bar van de instap telt alleen de stop; het doel telt pas vanaf de volgende M30-bar (zoals test Q).
- Gaat een trade over een weekend of feestdag, dan geldt de eerste open daarna.
- ATR(14) volgens Wilder op H4, waarde van de afgesloten bar; alleen gebruikt voor de stopafstand van de controlegroep.
- Maximale drawdown in % (C3): over P1 met vast risico van $1.000 op $100.000 zonder herbeleggen, op afgesloten saldo. Slechtste dag en maanden positief op dezelfde manier.

### Gemaakte keuzes (Nullius, 4 dec 2026): K1-B, K2-A, K3-A, K4-A

Gekozen = beslissend. De niet gekozen variant wordt alleen aanvullend gerapporteerd (K1-A, K2-B) of niet gebruikt (K3-B, K4-B als beslissend; de lange periode blijft P0).

| | A | B | Gekozen en waarom |
|---|---|---|---|
| **K1 instap en uitstap** | Tijdens de bar: zodra de koers de stip raakt, uit op de stip en direct omgekeerd in op hetzelfde niveau (de klassieke "stop and reverse") | Uit tijdens de bar op de stip (de stop), nieuwe trade op de open van de volgende H4-bar, als de stippen op die bar aan de andere kant staan | **B (gekozen).** Een MT5-EA leest een indicator meestal op de afgesloten bar en handelt bij de nieuwe bar [aanname]. Bovendien geeft vullen precies op een niveau op ruis een cadeau (ruiscontrole van test Q); bij B komt de instap op een open. A wordt aanvullend gerapporteerd |
| **K2 beslissende controlegroep** | Null A: willekeurig opeenvolgend proces zoals test F, P en Q. Wachttijd uit de wachttijden van de regel, richting muntworp, startafstand uit de startafstanden van de regel (20 kwantielen, als veelvoud van de ATR), daarna dezelfde meelopende SAR vanaf de instap en hetzelfde doel van 3R | Null B: tweelingen op precies dezelfde instapmomenten als de regel, met willekeurige richting en dezelfde startafstand, daarna dezelfde meelopende SAR en 3R. Omslagen tijdens een open tweelingtrade vervallen | **A (gekozen).** Vaste methode: muntworp in een opeenvolgend proces, zoals bij goud in F, P en Q. A toetst timing en richting samen, B alleen de richting. B is de werkwijze van het andere testkanaal en wordt altijd aanvullend gerapporteerd, zodat beide naast elkaar staan |
| **K3 na het doel** | Wachten op de volgende omslag (dus een trade in de andere richting) | Op de volgende H4-open opnieuw instappen in dezelfde richting zolang de stippen aan dezelfde kant staan, met de stip als nieuwe stop | **A (gekozen).** De caption noemt alleen de omslag als instap. B maakt van één trend meerdere trades, wat de bron niet beschrijft |
| **K4 beslissende periode** | P1: de twee jaar van de claim (zie 5); P0 aanvullend | De hele bruikbare periode (mei 2017 tot okt 2026) beslissend; P1 alleen naast de claim | **A (gekozen).** Vaste werkwijze: de periode van de claim beslist (test Q: 5 jaar, test T en U: hun eigen periode). Let op: wie nu B kiest omdat het andere testkanaal over een lange periode een zwakkere uitkomst vond, kiest met kennis van een uitkomst. Dat wil ik niet. P0 laat het lange beeld hoe dan ook zien |

Niet als keuze voorgelegd, wel vast: SAR-instellingen 0,02 / 0,02 / 0,20 (3.3). Een andere instelling zou een gok zijn; de standaard is in beide grote platforms gelijk [aanname: niet in beide platforms opnieuw gecontroleerd]. Wat bij K1 tot K4 niet gekozen wordt, wordt alleen aanvullend gerapporteerd en nooit na de run als reparatie gebruikt.

## 4. De drie vaste regels

**Kosten.** 0,40 USD per ounce round trip (spread plus slippage), gelijk aan test F, P en Q [aanname]. Gevoeligheid: 0, 0,40 en 0,80 USD. Swap niet meegerekend (trades lopen soms dagen) [aanname: beperking, staat in de publicatie].

**Volgorde.** Het pad loopt per M30-bar vanaf de instap. Raakt een bar stop en doel samen, dan telt het als stop. Opent een bar voorbij de stop of het doel, dan uitstap op die open. Bij een nieuwe H4-bar schuift de stop naar de nieuwe stip; staat de open van de eerste M30-bar al voorbij die nieuwe stip, dan uit op die open.

**Controlegroep.** 10.000 runs, seed 31. Beslissend volgens K2; de andere altijd aanvullend. Vergeleken wordt de gemiddelde netto R per trade. Dezelfde kosten en padregels. Volgorde van kijken: eerst de controlegroep, dan de regel.

## 5. Periodes

| Run | Periode | Rol |
|---|---|---|
| P1 | 1 nov 2024 tot en met 31 okt 2026 (brokerdatum) | De "two years" van de bron, eindigend bij de reel van 1 nov 2026 [geverifieerd: datum reel; aanname: de bron eindigt daar]. Beslissend bij K4-A |
| P0 | Start bruikbare data (3.2) tot en met 31 okt 2024 | Aanvullend bij K4-A: dezelfde regel vóór de periode van de claim |
| P3 | per jaar | Verdeling over de jaren, niet beslissend |

De handelsdagen van 2 tot 5 nov 2026 worden niet gebruikt.

## 6. De prop firm-simulatie (vast, gelijk aan test Q)

[geverifieerd, eigen site van de firm, 4 dec 2026] Regels 2-Step, rekening $100.000: doel fase 1 10%, fase 2 5%, gehaald met alle posities gesloten; maximaal dagverlies 5% van het beginkapitaal onder het saldo om 00:00 CE(S)T, op equity; maximaal verlies vast op $90.000, op equity; minimaal 4 handelsdagen per fase (dag met minstens één geopende positie); geen tijdslimiet genoemd. Gelijk aan de controle van 21 nov voor test Q.

[aanname, vertaling naar code, dezelfde functie als test Q]
- **Positie:** risico $1.000 per trade op het startrisico. Ounces = 1.000 / startrisico. Kosten = ounces × 0,40 USD.
- **Dagverlies en maximaal verlies:** op equity inclusief open verlies (laagste koers per M30-bar bij long, hoogste bij short), tegen het saldo aan het begin van de brokerdag.
- **Doel:** fase gehaald zodra het afgesloten saldo het doel haalt én er minstens 4 handelsdagen met een instap in die fase zijn. Fase 2 begint met $100.000 op de volgende handelsdag. Gehaald = beide fasen, zoals de bron ("passing both steps").
- **Trekking:** 1.000 uitdagingen, startdag willekeurig uit de handelsdagen van P1, zonder het laatste jaar (seed 31). Na 365 kalenderdagen of aan het eind van P1 nog bezig: "niet klaar", zoals de bron.
- **Pass rate** met 95%-interval (Wilson, met de kanttekening dat overlappende trekkingen niet onafhankelijk zijn, dus het interval is te smal). Daarnaast: gezakt, niet klaar, mediane duur, aantal keer dat de daglimiet de oorzaak was.
- **C5 (beschrijvend):** dezelfde simulatie met de trades van de beslissende controlegroep, 2.000 runs.
- **Aanvullend:** dezelfde simulatie met startdagen over de hele bruikbare periode (mei 2017 tot okt 2025), om het lange beeld te geven.

## 7. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd als |
|---|---|
| C1 | De bovengrens van het 95%-interval (dagbootstrap) van de gemiddelde netto R per trade in de beslissende periode ligt onder 0 |
| C2 | De gemiddelde netto R per trade in de beslissende periode ligt niet boven percentiel 95 van de beslissende controlegroep |
| C3 | Geen oordeel; alleen naast elkaar gezet |
| C4 | De bovengrens van het 95%-interval van de pass rate ligt onder 92% |
| C5 | Geen oordeel; alleen beschrijvend |

Valt C2, dan is het idee dood: niet repareren, niet optimaliseren, geen andere SAR-instellingen, doelen, filters of tijdvakken. Dat geldt ook voor de varianten die bij K1 tot K4 niet gekozen zijn. Onder 100 trades in de beslissende periode: "onvoldoende trades".

Blijven C1 en C2 staan, dan rapporteer ik "niet gefalsifieerd", met de beperkingen, en niet "werkt".

## 8. Wat ik rapporteer, ongeacht de uitkomst

- Aantal omslagen, trades, aandeel long, hoeveel trades afvallen door de minimale stop.
- Winrate met interval, gemiddelde netto R met dagbootstrap (95%), profit factor, gemiddelde winst en verlies in R.
- Aantal trades dat het doel haalt.
- Percentiel tegen Null A en Null B.
- Resultaat per jaar, de drie kostenniveaus, mediane startafstand in USD tegenover de kosten.
- Langste reeks winsten en verliezen; maximale drawdown in R en in %; slechtste dag; maanden positief.
- Pass rate, gezakt, niet klaar, mediane duur, naast 92%, 2,4%, 5,8% en 164 dagen.
- P0 naast P1; C3 naast 256 trades, 45%, 4,1%, 28 doelen, +$61.176 en 17 van 24.
- De variant die bij K1 niet gekozen is, aanvullend.

## 9. Ruiscontrole vóór de echte data (vast)

24 synthetische reeksen: random walk met de beweeglijkheid van goud (15% per jaar), drift 0 en 8% per jaar, met 600 stappen per M30-bar (zoals test Q v1.1, vanwege stops dicht bij de prijs) [aanname, gekozen vóór het zien van de data]. Vereist: gemiddeld percentiel tegen de beslissende controlegroep tussen 35 en 65, hooguit 3 van 24 boven 95. Haalt het script dat niet, dan eerst de oorzaak zoeken en een nieuwe versie van dit document, vóór de echte data.

## 10. Volgende stap

1. Goedgekeurd op 4 dec (K1-B, K2-A, K3-A, K4-A). SHA-256 vastgelegd vóór de run; de Engelse versie is een vertaling (NL is bindend).
2. Script `gold_psar.py`: SAR tegen een tweede implementatie, uitdaging met de functie van test Q, zelftest, ruiscontrole, datacontrole (alleen metadata), dan run 01.
