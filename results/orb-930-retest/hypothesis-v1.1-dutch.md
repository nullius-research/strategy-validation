# Hypothese: 9:30-kaars opening range met retest (test R2), versie 1.1

> Openbare versie. Ten opzichte van het vastgelegde origineel (SHA-256 3598add5ccacd004..., privé) zijn alleen namen vervangen: een voornaam door "Nullius", de naam van een grafiekenplatform en van een videoplatform door een omschrijving (4 plekken). Geen regel, getal of keuze is veranderd.


Datum: 8 december 2026 · Bron: twee video's van een tradingkanaal op een videoplatform, 16 dec 2025 en 3 nov 2026 (`claim-bron.md`, privé) · Status: **versie 1.1, 8 december 2026. Vervangt v1.0 (SHA-256 6f44a71e..., goedgekeurd door Nullius op 8 dec, keuzes K1 A, K2 A, K3 A, K4 B, K5 A, K6 A). Enige wijziging: slippage per markt volgens de vaste methode (0,25 punt US500, 1 punt USTEC) in plaats van 1 punt voor beide; fout van Claude in v1.0, gevonden vóór de echte data. Ruiscontrole opnieuw met 0,25 punt. Geen koersdata geopend voor deze test.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim

[geverifieerd, transcripten 8 dec 2026] Een backtest van "1,000 times", "over a 1year back test": 1.306 trades, 773 winst, 533 verlies, "about 59%", profit factor 4,15. Grootste verlies 11.554 dollar, grootste winst 23.674 dollar. Instrument, periode, kosten en positiegrootte van de backtest worden niet genoemd. Dezelfde cijfers staan in beide video's [aanname: zelfde resultaatpagina; video 2 geeft in de ondertitels 1.308 en 553, zie `claim-bron.md`].

Al getest door een ander testkanaal (script op een grafiekenplatform, losse aandelen, 1 minuut, zonder spread) [geverifieerd]. Wij meten anders: op indexdata met kosten, het pad per minuut en een controlegroep.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | 59,2% van de trades wint (773 van 1.306) | Winrate met 95%-interval (Wilson) |
| C2 | Profit factor 4,15 | Profit factor netto met 95%-interval (bootstrap per dag); gemiddeld netto R met interval erbij |
| C3 | Uitbraak plus retest kiest de goede richting en het goede moment (impliciet: "highest probability entry model") | Gemiddeld netto R tegen de controlegroep (paragraaf 6) |

## 3. Zwakke plekken, vooraf benoemd

1. [geverifieerd, bron] De instap ("weak/strong price action") is niet gedefinieerd. Wij kiezen een vaste kaarsregel (K1). De maker kan zeggen dat zijn oordeel beter is; dat oordeel is niet te meten.
2. [geverifieerd, rekenkunde] Met doel 2R is vóór kosten 33,3% winst genoeg om quitte te spelen. 59% bij 2R is een sterke claim.
3. [geverifieerd, rekenkunde] PF 4,15 bij 59,2% winst betekent een gemiddelde winst van 2,86 keer het gemiddelde verlies (4,15 x 533 / 773). Grootste winst gedeeld door grootste verlies is 2,05. De cijfers zijn in dollars, met wisselende inzet in de voorbeelden (290 tot 2.970 dollar risico), dus niet in R [aanname: PF in R kan anders zijn].
4. [aanname] 1.306 trades in ongeveer een jaar is ongeveer 5 per handelsdag; wij handelen één markt met hooguit één trade per dag (K5). Ons aantal per jaar is daardoor veel lager. Het aantal is beschrijvend, geen claim.
5. [geverifieerd, bron] De stop ligt achter één minuutkaars: vaak een paar punten. Spread en slippage wegen daardoor zwaar in R. Dat hoort bij de regel zoals gegeven; wij rapporteren ook zonder kosten.
6. [geverifieerd, logboek] Overlap met test H (5-minuten ORB, instap op de uitbraak, stop aan de overkant, doel 0,5 range: gefalsifieerd). R2 verschilt: slot buiten de range als bevestiging, instap pas op de retest, stop achter één kaars, doel 2R.

## 4. Keuzes (gekozen door Nullius, 8 dec 2026: K1 A, K2 A, K3 A, K4 B, K5 A, K6 A)

| Keuze | A | B | C | Voorstel (= gekozen) |
|---|---|---|---|---|
| **K1 instap op de retest** | Na het uitbraakslot: de eerste minuutkaars die het doorbroken niveau raakt (long: low ≤ niveau) en in de uitbraakrichting sluit (long: slot > open en slot > niveau). Instap op de open van de volgende minuut | Limietorder op het niveau zelf, zonder bevestiging (instap bij aanraking) | Als A, plus een staart van minstens de lengte van het lichaam aan de kant van het niveau (hamer of shooting star) | **A**: het dichtst bij "weak/strong price action" dat mechanisch kan, en gelijk aan de instap van het andere testkanaal (slot signaalkaars, vulling volgende open) |
| **K2 stop** | Achter de signaalkaars (long: low van de instapkaars min 1 tick) | Achter de uitbraakkaars | Aan de overkant van de 5-minutenrange | **A**: de algemene regel in beide video's |
| **K3 doel** | Vast 2R | Dagextreem tot dan als dat ≥ 2R is, anders 2R | 3R | **A**: "at least 2R", en het enige doel dat in beide video's als regel staat |
| **K4 venster** | Signalen 9:36 tot 11:00, open trade loopt door tot stop, doel of 16:00 | Signalen tot 10:30, open trade dicht om 11:00 (zoals het andere testkanaal) | Signalen tot 11:00, open trade dicht om 11:30 | **B**: "about 60 minutes" in de nieuwste video; vergelijkbaar met de andere meting. A en C aanvullend |
| **K5 trades per dag** | Hooguit één trade per dag. Sluit een minuutkaars terug binnen de range vóór de instap, dan vervalt die kant; de andere kant mag nog | Hooguit één per richting per dag, één positie tegelijk | Elke geldige retest, één positie tegelijk | **A**: het eenvoudigst, en geen herhaalde pogingen die de winrate opblazen of drukken |
| **K6 markt** | US500 beslissend (video 1 handelt "SPY or ES"), USTEC aanvullend | USTEC beslissend, US500 aanvullend | Beide samen beslissend | **A** |

De regel uit video 1 dag 4 ("two candles closing back above") is een uitzondering voor één situatie en wordt niet meegenomen [aanname].

## 5. Mechanische vertaling (vast, na de keuzes)

**5.1 Sessie.** Opening 9:30 New Yorkse tijd, vast 16:30 servertijd zoals besloten na de audit openingsdetectie (21 nov). Een dag telt mee met minstens 90% van de 390 minuutbars. Korte dagen en feestdagen (sessie eindigt vóór 16:00) tellen niet mee [aanname: zelfde regel als `IsShortSession` in de NT18-EA].

**5.2 Range.** Hoogste high en laagste low van de minuutbars 9:30 tot en met 9:34. Range 0: geen trade.

**5.3 Uitbraak.** Vanaf de bar van 9:35: de eerste minuutbar die sluit boven de range-high (long) of onder de range-low (short).

**5.4 Retest en instap (K1 A, K5 A).** Na de uitbraakbar van een kant wordt elke volgende minuutbar per kant zo gelezen:
- Signaal long: low ≤ range-high, slot > range-high en slot > open. Signaal short gespiegeld: high ≥ range-low, slot < range-low en slot < open.
- Vervallen: sluit een bar van die kant terug in de range (long: slot < range-high; short: slot > range-low) zonder signaal, dan vervalt die kant voor de dag. Slot precies op het niveau: geen signaal en niet vervallen.
- De uitbraakbar zelf is nooit de signaalbar. De andere kant blijft open en kan later uitbreken.
- Het eerste signaal van de dag geeft de trade. Instap op de open van de volgende minuutbar. Hooguit één trade per dag.

**5.5 Stop (K2 A).** Long: low van de signaalbar min 0,01. Short: high van de signaalbar plus 0,01 [aanname: 0,01 is de kleinste prijsstap van US500 en USTEC]. Ligt de instap op of voorbij de stop (gat), dan geen trade (gemeld).

**5.6 Doel (K3 A).** Instap plus (long) of min (short) 2 keer de afstand instap tot stop.

**5.7 Venster (K4 B).** Signaalbar uiterlijk de bar van 10:29 (dus instap uiterlijk 10:30). Een open trade sluit op het slot van de bar van 10:59 (11:00). Data die dag stopt eerder: slot van de laatste bar vóór 11:00.

**5.8 R.** 1 R = afstand van instap tot stop vóór kosten. Resultaat per trade in R, netto na kosten.

## 6. De drie vaste regels

**Kosten.** Spread uit de SPREAD-kolom op de instapminuut (eenheid 0,01, in punten), plus slippage per kant: 0,25 punt op US500, 1 punt op USTEC [geverifieerd, vaste methode test N, O, R; hypothese test R K5 A]. Spread 0 of leeg: mediane spread van dat kalenderjaar. Gevoeligheid: slippage 0, 1 en 2 keer, en zonder kosten. C1 meet met kosten.

**Volgorde.** Minuut voor minuut. In de instapbar telt alleen de stop. Raakt een latere bar stop en doel allebei, dan telt de stop.

**Controlegroep (eerst bekijken).**
- Null A (beslissend voor C3): per echte trade één toevalstrade op dezelfde dag, dezelfde instapminuut, dezelfde stop- en doelafstand en dezelfde kosten, richting per eerlijke munt. Toetst de richting. 10.000 runs, seed 31.
- Null B (beslissend voor C3 naast A): op dezelfde dag een willekeurige instapminuut van 9:37 tot en met 10:30 (de vroegst en laatst mogelijke echte instap), richting per munt, stopafstand van de echte trade, doel 2R, zelfde slot om 11:00, zelfde kosten (spread op die minuut). Toetst richting en moment samen. 10.000 runs, seed 32.
- C3 is gefalsifieerd als het echte gemiddelde netto R niet boven percentiel 95 van Null A of niet boven percentiel 95 van Null B ligt.

## 7. Ruiscontrole vóór de echte data (vast)

24 nepmarkten van 1.500 handelsdagen met minuutbars (9:30 tot 16:00), opgebouwd uit 60 stapjes per minuut, zonder trend en zonder openingseffect, vaste spread van 1 punt, slippage 0,25 punt per kant (als US500), beginkoers 4.000 en jaarvolatiliteit ca. 19% (dagstap 1,2%, zoals test W), seed 7. Controlegroepen in de ruiscontrole met 2.000 runs per set (zoals test W) [aanname: genoeg voor een percentiel]. Vereist: gemiddeld percentiel tegen Null A en tegen Null B tussen 35 en 65, hooguit 2 van 24 boven 95. Haalt het script dat niet: eerst de oorzaak, dan een nieuwe versie van dit document, vóór de echte data.

## 8. Data (vast)

US500 M1 en USTEC M1, IC Markets, export tot 27 nov 2026 (`Test\ai-agent-backtest\US500_M1_201208060000_202611272014.csv` en `USTEC_M1_...`) [geverifieerd, bestanden aanwezig; inhoud nog niet geopend]. Een verse export tot de laatste handelsdag mag, als die vóór de run binnen is. Datacontrole vóór de run, alleen metadata: geldige sessies per jaar, aandeel lege spread.

## 9. Periodes (vast)

| Run | Periode | Rol |
|---|---|---|
| P1 | 2 jan 2020 tot en met 13 dec 2024 | **Beslissend**: onze vaste start voor intraday-tests, vóór het jaar van de claim |
| P0 | 16 dec 2024 tot en met 15 dec 2025 | Nagemaakte claimperiode ("over a 1year back test" vóór video 1) [aanname]. Vergelijking met 59,2% en PF 4,15. Niet beslissend |
| P2 | 16 dec 2025 tot de laatste dag | Na video 1. Onder 100 trades: onvoldoende |
| P3 | 2017 tot en met 2019 | Aanvullend |

## 10. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd in P1 als |
|---|---|
| C1 | De bovengrens van het 95%-interval van de winrate ligt onder 59,2% |
| C2 | De bovengrens van het 95%-interval van de netto profit factor ligt onder 4,15 |
| C3 | Het gemiddelde netto R ligt niet boven percentiel 95 van Null A, of niet boven percentiel 95 van Null B |

Onder 100 trades in P1: "onvoldoende" voor alle claims. Onder 100 in een deelgroep (long of short): die deelgroep onvoldoende. Na de run: geen andere instappen, stops, doelen of vensters. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

## 11. Wat ik rapporteer, ongeacht de uitkomst

De trechter: geldige dagen, met uitbraak, met retest, met geldige stop, trades. Per periode en per markt: trades, winrate (95%), gemiddeld netto R (95%), profit factor (95%), aandeel stop, doel en tijdslot, mediane stopafstand in punten en de kosten als deel van 1 R. Percentielen tegen Null A en Null B. Kostengevoeligheid. Jaartabel. Ruiscontrole. K4 A en C aanvullend.

## 12. Volgende stap

1. Goedgekeurd 8 dec 2026. SHA-256 in het meetlog.
2. Script `orb_930_retest.py` op basis van test H en W; eerst een selftest op synthetische data, dan de ruiscontrole uit 7.
3. Datacontrole uit 8, dan de run. Controlegroep eerst bekijken.
4. Code en data op GitHub vóór publicatie.
