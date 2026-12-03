# Hypothese: Cutler RSI(3) onder 10 op QQQ (test U)

Datum: 3 december 2026 · Bron: Substack-post van een website voor strategie-onderzoek, 12 nov 2026 · Status: **versie 1.0, keuzes K1 tot en met K6 door de dagtaak (aanbevolen optie), vooraf akkoord 22 nov 2026. Voor deze test nog geen koersdata geopend.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim

[geverifieerd, bron gelezen 3 dec 2026] Regels, letterlijk:
- "Calculate the three-day Cutler RSI on daily closes. When it falls below 10, buy QQQ at the next session's open."
- "After entry, watch for the first daily close above the previous session's close. Sell at the following open."
- "Cutler RSI uses simple moving averages of price gains and losses."

Uitkomst: "The backtest recorded 454 trades and a 2.1 profit factor after 0.06% round-trip commissions." De periode staat niet in de tekst. Strategie 1 in dezelfde post (al getest als test T) loopt van maart 1999 tot september 2026. De post: "Cutler RSI offers a simpler daily reversal."

Geen winrate, geen drawdown, geen stop, geen target genoemd.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | Profit factor 2,1 na kosten | Profit factor netto, met 95%-interval (bootstrap per trade) |
| C2 | 454 trades | Beschrijvend: aantal trades in P0 (reproductie); de periode van de bron is onbekend |
| C3 | De regel kiest betere instapdagen dan toeval (impliciet: "a simpler daily reversal") | Gemiddeld netto rendement per trade tegen Null A: willekeurige instapdagen, dezelfde uitstapregel |

## 3. Zwakke plekken, vooraf benoemd

1. [geverifieerd] De periode van de bron staat er niet bij. Waarschijnlijk de hele QQQ-geschiedenis tot ongeveer september 2026, zoals strategie 1 [aanname]. Dan is er geen periode die de bron niet kon zien, behalve oktober en november 2026 (te kort). Reproductie bewijst daarom weinig; C3 (tegen de controlegroep) beslist.
2. [geverifieerd] Het QQQ-koersbestand in `data/` is al geopend bij test T (28 nov). Daar is Cutler RSI(3) alleen als gevoeligheid gemeten met een andere drempel (22) en een andere uitstap (RSI boven 55). De regel van deze test is in de repo nooit gedraaid. Het bestand wordt voor deze test pas geopend na de commit van dit document.
3. [geverifieerd, logboek] Vijfde long-only mean-reversiontest op een Amerikaanse index, na Buy the Dip, E (RSI(2)-pullback), I (Triple RSI) en T (RSI(3) + filters). Die vier lagen tegen willekeurige instapdagen hoog (percentiel 99,9 tot 100). De uitkomsten zijn niet onafhankelijk; ik verwacht vooraf eerder een hoog percentiel dan een laag [aanname].
4. [aanname, beredeneerd] Geen stop. Het risico zit in de dagdalen tijdens een trade en in de nachtelijke koerssprong tot de open waarop verkocht wordt.
5. [geverifieerd] De bron rekent 0,06% commissie per round trip. Onze vaste kosten zijn 2 basispunten (K4). Met onze kosten is de meting dus milder voor de claim; de PF bij 6 bp rapporteer ik ernaast.
6. [aanname, beredeneerd] De uitstapregel ("eerste hogere slot") is kort: gemiddeld een paar dagen. Ook bij een willekeurige instap op een stijgende index wint zo'n uitstap vaak. Een hoge winrate zegt daarom weinig; daarom toetsen we tegen Null A met dezelfde uitstap.

## 4. Mechanische vertaling (vast)

Alle punten hieronder zijn **[aanname]**: keuzes om de tekst naar regels te vertalen.

**4.1 Markt en data.** QQQ dagkoersen (open, hoog, laag, slot) uit `data/QQQ_yahoo_D1_19990310_20261127.csv.xz` (Yahoo v8 chart, opgehaald 28 nov 2026, SHA-256 van het origineel 5e0d59de... volgens `data/README.md`). Splitsingen zijn in de Yahoo-reeks verwerkt. Prijsreeks volgens K6.

**4.2 Cutler RSI(3).** Verschil d(t) = slot(t) - slot(t-1). Winst = max(d, 0), verlies = max(-d, 0). Gemiddelde winst en gemiddeld verlies = eenvoudig gemiddelde over de laatste 3 dagen tot en met t. RSI = 100 - 100 / (1 + gemiddelde winst / gemiddeld verlies). Gemiddeld verlies 0: RSI = 100. Eerste waarde op de vierde handelsdag.

**4.3 Signaal op dag t.** Volgens K1.

**4.4 Instap.** Op de open van dag t+1 (de instapdag).

**4.5 Uitstap.** Eerste controledag k (volgens K2) waarop slot(k) > slot(k-1), strikt groter. Verkopen op de open van dag k+1. Geen stop, geen target, geen tijdslimiet. Is k+1 voorbij het einde van de periode: sluiten op het laatste slot en apart melden.

**4.6 Eén positie tegelijk.** Een signaal tijdens een open trade vervalt. Een signaal op de dag k zelf (de dag van het uitstapsignaal) telt: instap op de open van k+1, dezelfde open als de uitstap (twee keer kosten).

**4.7 Rendement per trade.** open(uitstap) / open(instap) - 1 - kosten. Bij een open trade aan het eind: slot(laatste dag) / open(instap) - 1 - kosten.

## 5. De drie vaste regels

**Kosten.** Volgens K4, als round trip van elk rendement afgetrokken. Gevoeligheid: 0, 2, 6 en 10 bp.

**Volgorde.** Instap en uitstap op de open. De regel kent geen stop of target binnen de dag, dus het pad binnen de dag beslist niets [geverifieerd, regels]. Wel gemeten per trade: het laagste dagdal tegen de instapprijs, omdat zonder stop het risico daar zit.

**Controlegroepen.** 10.000 runs, seed 38. Eerst de controle bekijken, dan de regel.
- **Null A, beslissend voor C3:** een opeenvolgend proces, net als de regel zelf. Elke handelsdag in de periode (na de opwarmdagen) wordt met kans p een nep-signaal; daarna precies de verwerking van de regel: instap op de volgende open, dezelfde uitstapregel (4.5), één positie tegelijk, een signaal tijdens een open trade vervalt. p is zo gekozen dat het gemiddelde aantal trades gelijk is aan dat van de regel (bisectie, 18 stappen van 40 runs). Toetst of RSI(3) onder 10 betere instapdagen kiest dan een willekeurige dag, met dezelfde ticker, richting en uitstap. Dit is de vaste nul voor long-only aandelen (willekeurige instapdatums).
- **Null B, aanvullend:** willekeurige signaaldagen uit alle handelsdagen, evenveel trades als de regel, één positie tegelijk; elke nep-trade krijgt de looptijd van een echte trade (de echte looptijden, geschud). Toetst hetzelfde met dezelfde tijd in de markt. Niet beslissend.

## 6. Ruiscontrole vóór de echte data (vast)

24 nepmarkten van 6.950 handelsdagen (ongeveer 27,6 jaar), willekeurige wandeling met dagrendementen zonder geheugen, drift 0,04% en volatiliteit 1,8% per dag [aanname: ruwweg QQQ], zoals test T. Open = vorig slot × (1 + N(0; 0,4%)); hoog en laag = hoogste en laagste van open en slot, × (1 ± |N(0; 0,6%)|). Seed 7, 2.000 runs per set, kosten 2 bp.

Grens: percentiel tegen Null A gemiddeld tussen 35 en 65, hooguit 2 van 24 boven 95. Zakt de controle, dan eerst het script of de controlegroep herstellen (nieuwe versie, reden in het meetlog), vóór de echte data; maximaal twee herstelrondes. Null B wordt ook gemeten; valt Null B buiten dezelfde grens, dan wordt Null B in run 01 niet gerapporteerd (vooraf zo vastgelegd).

Zelftest vóór de ruiscontrole: Cutler RSI op een handberekende reeks, signaal (K1), uitstapdag (K2), verkoop op de volgende open, vervallen signaal tijdens een trade, signaal op de uitstapsignaaldag, open trade aan het eind, kosten.

## 7. Periodes (vast)

| Run | Periode | Rol |
|---|---|---|
| P1 | 10 mrt 1999 tot en met 27 nov 2026 (alle data, volgens K3) | **Beslissend** voor C1 en C3 |
| P0 | 10 mrt 1999 tot en met 30 sep 2026, kosten 6 bp zoals de bron | Reproductie: 454 trades, PF 2,1? Niet beslissend |
| P2 | 1999-2008, 2009-2019, 2020 tot en met 27 nov 2026 | Verdeling. Per deel onder 100 trades: onvoldoende. 2020-2026 is ook de standaardperiode van de dagtaak (alternatief van K3) |
| P3 | SPY, 29 jan 1993 tot en met 27 nov 2026 (volgens K5) | Andere markt, zelfde regels. Aanvullend, niet beslissend |

Gevoeligheid naast P1: kosten 0, 6 en 10 bp; de andere variant van K1 en van K2; adjclose (K6).

## 8. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd in P1 als |
|---|---|
| C1 | De bovengrens van het 95%-interval van de netto PF (2 bp) ligt onder 2,1. Ook gemeld bij 6 bp |
| C2 | Niet falsifieerbaar (periode van de bron onbekend); alleen naast de claim gezet |
| C3 | Het gemiddelde netto rendement per trade ligt niet boven percentiel 95 van Null A |

Na de run: geen andere RSI-periodes, drempels, uitstappen, filters of periodes. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

## 9. Keuzes (dagtaak 3 dec 2026, aanbevolen optie A, vooraf akkoord 22 nov 2026)

| Keuze | A (gekozen) | B |
|---|---|---|
| K1 Signaal | Stand: RSI(3) < 10 op het slot van dag t, zoals de drempelregels in dezelfde post ("RSI(3) is below 22") | Kruising: RSI(3) < 10 op dag t en ≥ 10 op dag t-1 ("falls below") |
| K2 Eerste controledag uitstap | Het slot van de instapdag zelf, vergeleken met het slot van de signaaldag (letterlijk "After entry": de instap is op de open, het slot komt daarna) | Pas vanaf het slot van de dag na de instapdag |
| K3 Beslissende periode P1 | Alle QQQ-data, 10 mrt 1999 tot 27 nov 2026: de claim gaat over 454 trades, wat op een lange periode wijst; zoals test T | 2020 tot 27 nov 2026 (standaard van de dagtaak); staat als deel van P2 in de run |
| K4 Kosten beslissend | 2 bp round trip, onze vaste kosten (zoals Buy the Dip, E, I, T) | 6 bp zoals de bron; staat in P0 en als gevoeligheid |
| K5 SPY als extra markt (P3) | Ja, aanvullend; SPY dag staat in `data/` | Nee |
| K6 Prijsreeks | Slot en open zonder dividendcorrectie (close), zoals E, I en T; adjclose als gevoeligheid | Adjclose beslissend |

## 10. Wat ik rapporteer, ongeacht de uitkomst

De trechter: handelsdagen, dagen met RSI(3) < 10, signalen die vervallen tijdens een open trade, trades. Per periode: trades, winrate (95%, Wilson), gemiddeld netto rendement (95%), PF (95%), slechtste trade, laagste dagdal, gemiddelde looptijd, tijd in de markt, drawdown bij $100.000 per trade, en kopen en vasthouden over dezelfde periode. Percentielen tegen Null A en Null B. Kostengevoeligheid, adjclose, de varianten van K1 en K2. De ruiscontrole en de zelftest.

## 11. Volgende stap

1. Dit document committen vóór enige echte data (SHA in het meetlog).
2. Script `cutler_rsi3_qqq.py` op basis van test T, zelftest, ruiscontrole uit 6.
3. Datacontrole (alleen metadata), dan run 01, één keer.
4. Code en data op GitHub vóór publicatie (eerst akkoord Nullius).
