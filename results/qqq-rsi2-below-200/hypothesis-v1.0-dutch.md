# Hypothese: RSI(2) onder 20 met QQQ onder de 200-daagse (test AB)

Datum: 20 december 2026 · Bron: Instagram-post van een website voor strategie-onderzoek, 14 dec 2026 · Status: **versie 1.0, keuzes K1 tot en met K7 door de dagtaak (aanbevolen optie), vooraf akkoord 22 nov 2026. Voor deze test nog geen koersdata geopend.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim

[geverifieerd, caption gelezen 20 dec 2026] Regels, letterlijk:
- "Buy at the next open when RSI(2) is below 20 and QQQ is below MA200; exit at the next open when RSI(2) is above 50."

Uitkomst, letterlijk:
- "539 trades, 70% win rate, +1.16% average trade, and a 2.50 profit factor"
- "Operates with no stop-loss, recording a -19.3% worst trade and a -27.5% maximum drawdown."
- Gepresenteerd als "a promising mean-reversion edge".

Niet genoemd: periode, kosten, soort RSI, soort MA.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | Profit factor 2,50 | Netto profit factor, met 95%-interval (bootstrap per trade) |
| C2 | Winrate 70% | Aandeel trades met netto rendement boven nul, 95%-interval (Wilson) |
| C3 | Gemiddelde trade +1,16% | Gemiddeld netto rendement per trade, 95%-interval (bootstrap) |
| C4 | Een voordeel ("edge"): de regel kiest betere instapdagen dan toeval | Gemiddeld netto rendement per trade tegen Null A (willekeurige instapdagen, zelfde ticker, richting en looptijden) |
| C5 | 539 trades, slechtste trade -19,3%, maximale drawdown -27,5% | Beschrijvend: periode van de bron onbekend; naast de claim gezet |

## 3. Zwakke plekken, vooraf benoemd

1. [geverifieerd] De periode van de bron staat er niet bij. De QQQ-reeks in `data/` begint op 10 mrt 1999. Of 539 trades op die reeks haalbaar zijn, weet ik niet en mag ik niet nakijken vóór de commit; een veel kleiner aantal zou op een langere reeks of andere data bij de bron wijzen [aanname].
2. [geverifieerd] Het QQQ-koersbestand is al geopend bij test T (28 nov) en test U (3 dec). Deze regel (RSI(2) onder 20 met de koers ONDER de 200-daagse) is in de repo nooit gedraaid [geverifieerd, grep op scripts en runs van T en U]. Het bestand wordt voor deze test pas geopend na de commit van dit document.
3. [geverifieerd, logboek] Zesde long-only mean-reversiontest op een Amerikaanse index (na Buy the Dip, E, I, T, U). Die lagen tegen willekeurige instapdagen hoog. Verschil: deze regel koopt alleen in een dalende markt, het omgekeerde van het gebruikelijke filter "boven de 200-daagse". Vooraf verwacht ik een hoog percentiel tegen Null A, maar met grote spreiding, want de trades vallen in weinig periodes (2000-2003, 2008, 2022) [aanname].
4. [aanname, beredeneerd] Weinig trades mogelijk. Komt P1 onder ongeveer 100 trades, dan meld ik C1 tot en met C4 als onvoldoende en trek ik geen conclusie.
5. [aanname, beredeneerd] Geen stop. Het risico zit in dagdalen tijdens een trade en in koerssprongen tot de open waarop verkocht wordt. Trades in dezelfde berenmarkt zijn niet onafhankelijk; het bootstrap-interval per trade is daardoor te smal [aanname].
6. [aanname, beredeneerd] Bij een stijgende index wint een korte trade vaak, ook bij toeval. Daarom beslist de vergelijking met Null A, niet de winrate.
7. [geverifieerd] Kosten van de bron onbekend. Onze vaste kosten zijn 2 basispunten per round trip (K5); 6 en 10 bp als gevoeligheid.

## 4. Mechanische vertaling (vast)

Alle punten hieronder zijn **[aanname]**: keuzes om de tekst naar regels te vertalen.

**4.1 Markt en data.** QQQ dagkoersen (open, hoog, laag, slot) uit `data/QQQ_yahoo_D1_19990310_20261127.csv.xz` (Yahoo v8 chart, opgehaald 28 nov 2026, SHA-256 van het origineel 5e0d59de... volgens `data/README.md`). Splitsingen zijn in de Yahoo-reeks verwerkt. Prijsreeks volgens K7.

**4.2 RSI(2).** Volgens K1. Wilder: verschil d(t) = slot(t) - slot(t-1), winst = max(d, 0), verlies = max(-d, 0); startwaarde = eenvoudig gemiddelde van de eerste 2 verschillen (dag 2); daarna gemiddelde(t) = gemiddelde(t-1) × 1/2 + waarde(t) × 1/2. RSI = 100 - 100 / (1 + gem. winst / gem. verlies); gem. verlies 0 geeft 100.

**4.3 MA200.** Volgens K2: eenvoudig gemiddelde van de laatste 200 sloten tot en met dag t. Eerste waarde op de 200e handelsdag; daarvoor geen signaal.

**4.4 Signaal op dag t.** RSI(2)(t) < 20 en slot(t) < MA200(t), beide op het slot van dag t (stand, geen kruising).

**4.5 Instap.** Op de open van dag t+1 (de instapdag e).

**4.6 Uitstap.** Eerste controledag k (volgens K3) waarop RSI(2)(k) > 50, strikt groter. Verkopen op de open van dag k+1. Geen stop, geen target, geen tijdslimiet. Valt k+1 voorbij het einde van de periode: sluiten op het laatste slot en apart melden.

**4.7 Eén positie tegelijk.** Een signaal tijdens een open trade vervalt. Een signaal op de dag k zelf kan niet (RSI > 50 en < 20 tegelijk) [geverifieerd, definitie].

**4.8 Rendement per trade.** open(uitstap) / open(instap) - 1 - kosten. Bij een open trade aan het eind: slot(laatste dag) / open(instap) - 1 - kosten.

**4.9 Drawdown zoals de bron (C5).** Beschrijvend: vermogen 100% belegd per trade, rendementen samengesteld, dagelijks gewaardeerd op het slot tijdens een trade (instap op de open, uitstap op de open). Grootste daling van top tot dal. Daarnaast de drawdown bij $100.000 per trade (niet samengesteld), zoals eerdere tests.

## 5. De drie vaste regels

**Kosten.** Volgens K5, als round trip van elk rendement afgetrokken. Gevoeligheid: 0, 2, 6 en 10 bp.

**Volgorde.** Instap en uitstap op de open. De regel kent geen stop of target binnen de dag, dus het pad binnen de dag beslist niets [geverifieerd, regels]. Wel gemeten per trade: het laagste dagdal tegen de instapprijs.

**Controlegroepen.** 10.000 runs, seed 38. Eerst de controle bekijken, dan de regel.
- **Null A, beslissend voor C4:** willekeurige signaaldagen uit alle handelsdagen vanaf de eerste dag met een MA200, evenveel trades als de regel, één positie tegelijk; elke nep-trade krijgt de looptijd van een echte trade (de echte looptijden van de gesloten trades, geschud). Zelfde ticker, richting, aantal trades en tijd in de markt. Dit is de vaste nul voor long-only aandelen (willekeurige instapdatums), met looptijd in plaats van stop omdat de regel geen stop heeft.
- **Null B, aanvullend:** een opeenvolgend proces met de uitstapregel van de regel zelf (RSI(2) > 50): elke handelsdag wordt met kans p een nep-signaal, daarna precies de verwerking van de regel; p zo dat het gemiddelde aantal trades gelijk is aan dat van de regel (bisectie, 18 stappen van 40 runs). Niet beslissend.
- **Null C, aanvullend:** als Null A, maar de signaaldagen alleen uit dagen met slot onder MA200. Toetst of RSI(2) onder 20 binnen de dalende markt iets toevoegt. Niet beslissend.

## 6. Ruiscontrole vóór de echte data (vast)

24 nepmarkten van 6.950 handelsdagen (ongeveer 27,6 jaar), willekeurige wandeling met dagrendementen zonder geheugen, drift 0,04% en volatiliteit 1,8% per dag [aanname: ruwweg QQQ], zoals test T en U. Open = vorig slot × (1 + N(0; 0,4%)); hoog en laag = hoogste en laagste van open en slot, × (1 ± |N(0; 0,6%)|). Seed 7, 2.000 runs per set, kosten 2 bp.

Grens: percentiel tegen Null A gemiddeld tussen 35 en 65, hooguit 2 van 24 boven 95. Zakt de controle, dan eerst het script of de controlegroep herstellen (nieuwe versie, reden in het meetlog), vóór de echte data; maximaal twee herstelrondes. Null B en Null C worden ook gemeten; valt een van beide buiten dezelfde grens, dan wordt die in run 01 niet gerapporteerd (vooraf zo vastgelegd).

Zelftest vóór de ruiscontrole: RSI(2) Wilder op een handberekende reeks, MA200 op een korte reeks, signaal (beide voorwaarden, rand 20 en MA zelf niet), uitstapdag (K3), verkoop op de volgende open, vervallen signaal tijdens een trade, open trade aan het eind, kosten, samengestelde drawdown, controlegroepen zonder overlap.

## 7. Periodes (vast)

| Run | Periode | Rol |
|---|---|---|
| P1 | 10 mrt 1999 tot en met 27 nov 2026 (alle data, volgens K4; signalen vanaf de eerste dag met MA200) | **Beslissend** voor C1 tot en met C4 |
| P2 | 1999-2008, 2009-2019, 2020 tot en met 27 nov 2026 | Verdeling. Per deel onder 100 trades: onvoldoende. 2020-2026 is ook de standaardperiode van de dagtaak (alternatief van K4) |
| P3 | SPY, 29 jan 1993 tot en met 27 nov 2026 (volgens K6) | Andere markt, zelfde regels. Aanvullend, niet beslissend |

Gevoeligheid naast P1 (beschrijvend, niet beslissend): kosten 0, 6 en 10 bp; Cutler-RSI (K1 B); EMA200 (K2 B); eerste controledag de dag na de instap (K3 B); adjclose (K7 B); zonder MA-filter (RSI(2) < 20 op alle dagen); de klassieke spiegel (RSI(2) < 20 met slot BOVEN MA200).

## 8. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd in P1 als |
|---|---|
| C1 | De bovengrens van het 95%-interval van de netto PF (2 bp) ligt onder 2,50 |
| C2 | De bovengrens van het 95%-interval (Wilson) van de winrate ligt onder 70% |
| C3 | De bovengrens van het 95%-interval van het gemiddelde netto rendement ligt onder +1,16% |
| C4 | Het gemiddelde netto rendement per trade ligt niet boven percentiel 95 van Null A |
| C5 | Niet falsifieerbaar (periode van de bron onbekend); alleen naast de claim gezet |

Heeft P1 minder dan 100 trades: C1 tot en met C4 "onvoldoende", met de getallen erbij.

Na de run: geen andere RSI-periodes, drempels, uitstappen, filters of periodes. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

## 9. Keuzes (dagtaak 20 dec 2026, aanbevolen optie A, vooraf akkoord 22 nov 2026)

| Keuze | A (gekozen) | B |
|---|---|---|
| K1 RSI-variant | Wilder (afvlakking 1/2), de standaard in Amibroker en de meeste grafiekprogramma's; zoals test T | Cutler (eenvoudig gemiddelde over 2 dagen); als gevoeligheid |
| K2 MA200 | Eenvoudig gemiddelde (SMA) van 200 sloten, slot vergeleken met de MA op dezelfde dag | Exponentieel (EMA 200); als gevoeligheid |
| K3 Eerste controledag uitstap | Het slot van de instapdag zelf (de instap is op de open, het slot komt daarna), zoals test U | Pas vanaf het slot van de dag na de instapdag, zoals test T; als gevoeligheid |
| K4 Beslissende periode P1 | Alle QQQ-data, 10 mrt 1999 tot 27 nov 2026: de claim gaat over 539 trades, wat op een lange periode wijst; zoals test T en U | 2020 tot 27 nov 2026 (standaard van de dagtaak); staat als deel van P2 in de run |
| K5 Kosten beslissend | 2 bp round trip, onze vaste kosten (zoals Buy the Dip, E, I, T, U) | 6 bp; als gevoeligheid |
| K6 SPY als extra markt (P3) | Ja, aanvullend; SPY dag staat in `data/` | Nee |
| K7 Prijsreeks | Slot en open zonder dividendcorrectie (close), zoals E, I, T en U; adjclose als gevoeligheid | Adjclose beslissend |

## 10. Wat ik rapporteer, ongeacht de uitkomst

De trechter: handelsdagen met MA200, dagen onder MA200, dagen met beide voorwaarden, signalen die vervallen tijdens een open trade, trades. Per periode: trades, winrate (95%, Wilson), gemiddeld netto rendement (95%), PF (95%), slechtste trade, laagste dagdal, gemiddelde looptijd, tijd in de markt, samengestelde drawdown (4.9), drawdown bij $100.000 per trade, en kopen en vasthouden over dezelfde periode. Percentielen tegen Null A, B en C. De gevoeligheden uit 7. De ruiscontrole en de zelftest.

## 11. Volgende stap

1. Dit document committen vóór enige echte data (SHA in het meetlog).
2. Script `qqq_rsi2_below_200.py` op basis van test U, zelftest, ruiscontrole uit 6.
3. Datacontrole (alleen metadata), dan run 01, één keer.
4. Code en data op GitHub vóór publicatie (eerst akkoord).
