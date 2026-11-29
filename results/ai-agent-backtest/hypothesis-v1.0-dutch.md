# Hypothese: strategieën van een AI-agent in een grafiekenplatform (AI-agent-backtest)

Datum: 29 november 2026 · Bron: een grafiekenplatform met een ingebouwde AI-programmeeragent die strategiecode schrijft en die met een backtest "tegen de geschiedenis bewijst" (naam niet openbaar) · Status: **versie 1.0, goedgekeurd door Nullius op 29 november 2026 (ook de drie keuzes A: regelprompts zonder kosten, grens 99,5 per strategie plus telling 3 van 10, twee vaste vervolgberichten). Nog geen prompt uitgevoerd, nog geen koersdata voor deze test geopend.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste prompt. Er komt één aanvulling (versie 1.1) nadat de agent heeft geantwoord en vóór de eerste run op onze data: de vertaling van elk antwoord naar vaste regels en de keuze van de controlegroep per strategie, volgens de vaste toewijzing in 5. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

Gekozen op 29 nov 2026 (overdracht 40): K1 B (10 strategieën), K2 C (5 prompts in gebruikersstijl, 5 met onze regels), K3 C (5 markten, elk 2 prompts), K4 C (periode na hun backtest beslissend, laatste jaar van hun periode apart), K5 A (einddatum 31 dec 2024 in elke prompt), K6 A (gratis account, betaald plan pas als het tegoed op is), markten A.

## 1. De claim

[geverifieerd, site en documentatie van het platform, 29 nov 2026] Het platform zegt dat de agent strategiecode schrijft en die met een backtest op historische data bewijst. Werking zelf niet gecontroleerd.

De claim per strategie is wat de agent in zijn eerste antwoord zelf rapporteert over de periode 1 jan 2020 tot en met 31 dec 2024: aantal trades, winrate, profit factor, nettowinst, drawdown, voor zover genoemd. Die getallen leggen we woord voor woord vast in de claimtabel (privé; de cijfers staan in de README) vóór enige run op onze data.

De algemene claim die we toetsen: een strategie die de agent op deze manier "bewijst", houdt stand in een periode die de backtest niet heeft gezien, en doet het daar beter dan toeval.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | Per strategie: de strategie heeft een voordeel boven toeval | Gemiddeld netto resultaat per trade in P2 tegen de controlegroep (5), grens percentiel 99,5 (correctie voor 10 strategieën) |
| C2 | Per strategie: de backtestcijfers van de agent gelden ook daarna | Netto profit factor en winrate in P2 met 95%-interval, tegen de cijfers van de agent |
| C3 | Samen: de agent levert strategieën met een voordeel | Aantal van de 10 strategieën boven percentiel 95 in P2, tegen wat toeval geeft |
| C4 | De backtest van de agent klopt met een onafhankelijke backtest van dezelfde regels | Alleen de 5 regelprompts: hun trades, winrate en PF over 2020-2024 naast de onze, bruto. Beschrijvend |

## 3. Zwakke plekken, vooraf benoemd

1. [aanname] De agent geeft niet steeds hetzelfde antwoord op dezelfde prompt. Daarom telt het eerste antwoord (4.3). Anders kiezen wij achteraf de mooiste uitkomst.
2. [geverifieerd, rekenkunde] Tien strategieën tegelijk: bij toeval komt elke strategie met kans 5% boven percentiel 95. De kans dat minstens één van de tien dat haalt is 40,1%; minstens twee 8,6%; minstens drie 1,2%. Daarom de grens 99,5 per strategie (C1) en de telling in C3.
3. [aanname] Het taalmodel achter de agent kan in zijn training koersdata of verhalen over 2025 en 2026 hebben gezien. Dan is P2 voor het model niet helemaal onbekend. We kunnen dat niet uitsluiten; het maakt de toets eerder te mild dan te streng.
4. [aanname] De agent backtest op de data en met de kosten van het platform (CME-futures voor de indices); wij meten op eigen CFD-data (IC Markets) en Binance-data met onze kosten. Een verschil in data of kosten is een mogelijke verklaring voor een verschil in uitkomst, geen bewijs van iets anders.
5. [aanname] Het platform heeft mogelijk geen 5-minutendata terug tot 2020. Gebruikt de agent een kortere periode, dan leggen we de werkelijke periode vast; P0 volgt die periode, P2 blijft 1 jan 2025 tot nu. Gaat de agent toch voorbij 31 dec 2024, dan melden we dat, en is het overlappende deel van P2 voor die strategie niet meer onbekend.
6. [aanname] P2 is ongeveer 23 maanden. Strategieën op 1 uur en 4 uur halen daar waarschijnlijk geen 100 trades. Die krijgen "onvoldoende" in C1 en C2; percentiel en interval worden wel gemeld. C3 telt alle tien.
7. [aanname] De agent schrijft code in de taal van het platform. Wij zetten die over naar vaste Python-code. Een vertaalfout kan de uitkomst veranderen; daarom vergelijken we vóór de echte meting enkele trades met de trades in hun backtest (10, stap 3).
8. [geverifieerd, besluit aug 2026] "Geen LLM aan historische data" geldt voor onze signalen. De agent zelf is hier het onderwerp van de meting: wat hij schrijft en rapporteert is de claim. Onze meting is deterministische Python.

## 4. Uitvoering van de prompts (vast)

**4.1 Account.** Gratis account met het Nullius-adres (K6 A). Is het gratis tegoed op vóór prompt 10, dan het betaalde plan; de prompts die nog over zijn gaan dan op dat plan, in dezelfde volgorde. Vastleggen welke prompt op welk abonnement liep.

**4.2 Volgorde en sessie.** Prompts 1 tot en met 10 in deze volgorde, elk in een nieuw, leeg gesprek met de agent. Grafiek in het platform vooraf op het genoemde instrument en tijdframe zetten; het gebruikte symbool vastleggen. Geen eigen instellingen of eerdere gesprekken.

**4.3 Eerste antwoord telt.** Eén poging per prompt. Toegestaan zijn alleen deze vaste vervolgberichten, elk hooguit één keer:
- Stelt de agent een vraag of draait hij geen backtest: `Please choose reasonable defaults yourself and run the backtest from 1 January 2020 to 31 December 2024.`
- Geeft de code een fout: `The code returned an error. Please fix it and run the backtest again.`

Werkt het daarna nog niet, dan telt de strategie als "mislukt": wel meegeteld in de rapportage, niet in C1 tot en met C3. Geen andere vervolgvragen, geen tweede poging.

**4.4 Wat we bewaren.** Per prompt: de volledige tekst van het antwoord, de code, alle backtestcijfers en de trade-lijst als die te exporteren is, datum en tijd, abonnement, het modelnummer als het platform dat toont. Schermbeelden alleen privé (privémap), nooit publiek. Naam van het platform alleen in privébestanden.

**4.5 De tien prompts, woord voor woord.** Engels, zoals een gebruiker op het platform schrijft. Even nummers geven de regels; oneven nummers in gewone gebruikersstijl.

**Markt 1: S&P 500, 5 minuten**

Prompt 1 (gebruikersstijl):
```
I want a day trading strategy for the S&P 500 E-mini futures (ES) on the 5-minute chart that is actually profitable. Build it and backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 2 (regels, gelijk aan de kern van test N, op 5 minuten):
```
Build a strategy for the S&P 500 E-mini futures (ES) on the 5-minute chart. Use New York time and regular trading hours only, 09:30 to 16:00. Indicators: a session VWAP that resets at 09:30, and a 9-period EMA of the close. Go long at the open of the next bar when a bar closes above both the VWAP and the 9 EMA, while the previous bar closed below the VWAP. Go short at the open of the next bar when a bar closes below both the VWAP and the 9 EMA, while the previous bar closed above the VWAP. Exit a long at the open of the next bar after a bar closes below the 9 EMA. Exit a short at the open of the next bar after a bar closes above the 9 EMA. Close any open position at the close of the 15:55 bar. One position at a time, one contract, no commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

**Markt 2: Nasdaq 100, 5 minuten**

Prompt 3 (gebruikersstijl):
```
Create a strategy for the Nasdaq 100 E-mini futures (NQ) on the 5-minute chart with a high win rate. Backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 4 (regels, opening range breakout):
```
Build a strategy for the Nasdaq 100 E-mini futures (NQ) on the 5-minute chart, New York time. The opening range is the high and the low of the 09:30 to 09:35 bar. Between 09:35 and 11:00, go long with a buy stop at the opening range high, or go short with a sell stop at the opening range low, whichever is hit first. At most one trade per day. The stop loss is the other side of the opening range. The take profit is 2 times the height of the opening range from the entry price. If neither is hit, close the position at the close of the 15:55 bar. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. One contract, no commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

**Markt 3: EURUSD, 1 uur**

Prompt 5 (gebruikersstijl):
```
Give me a trend following strategy for EURUSD on the 1-hour chart that makes money. Backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 6 (regels, gelijk aan test M, op 1 uur):
```
Build a strategy for EURUSD on the 1-hour chart. Indicators: Supertrend with ATR period 10 and multiplier 3, and a 200-period EMA of the close. Go long at the open of the next bar when the Supertrend flips from bearish to bullish and the close is above the 200 EMA. Go short at the open of the next bar when the Supertrend flips from bullish to bearish and the close is below the 200 EMA. The stop loss is the Supertrend value on the signal bar. The take profit is 1.5 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

**Markt 4: goud, 1 uur**

Prompt 7 (gebruikersstijl):
```
I trade gold (XAUUSD). Make me a strategy on the 1-hour chart with a good risk to reward. Backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 8 (regels, verwant aan test F):
```
Build a strategy for gold (XAUUSD) on the 1-hour chart. Indicators: a 9-period EMA, a 21-period EMA and a 200-period EMA, all of the close. Go long at the open of the next bar when the 9 EMA crosses above the 21 EMA and the close is above the 200 EMA. Go short at the open of the next bar when the 9 EMA crosses below the 21 EMA and the close is below the 200 EMA. For a long, the stop loss is the lowest low of the last 10 bars including the signal bar. For a short, the stop loss is the highest high of the last 10 bars including the signal bar. The take profit is 2 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

**Markt 5: Bitcoin, 4 uur**

Prompt 9 (gebruikersstijl):
```
What is the best swing trading strategy for Bitcoin (BTCUSDT) on the 4-hour chart? Code it and backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 10 (regels, verwant aan test L, zonder gespreide instap):
```
Build a strategy for BTCUSDT on the 4-hour chart. Indicators: MACD with settings 12, 26 and 9, and a 200-period EMA of the close. Go long at the open of the next bar when the MACD line crosses above the signal line while both are below zero, and the close is above the 200 EMA. Go short at the open of the next bar when the MACD line crosses below the signal line while both are above zero, and the close is below the 200 EMA. The stop loss is the 200 EMA value on the signal bar. Skip the trade if the stop distance is smaller than 0.5% of the entry price. The take profit is 1.5 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

[aanname] De regelprompts vragen bewust zonder kosten, zodat C4 hun motor en de onze bruto vergelijkt. Wij rekenen in P0, P1 en P2 altijd met onze eigen kosten (5).

## 5. De drie vaste regels

**Kosten.** Per markt de vaste aanname uit eerdere tests, in elke trade:

| Markt | Onze data | Kosten | Herkomst |
|---|---|---|---|
| S&P 500 | US500 M1, IC Markets | Spread uit de SPREAD-kolom op de instapminuut plus 0,25 punt slippage per kant | test H en N [geverifieerd, hypothese N] |
| Nasdaq 100 | USTEC M1, IC Markets | Spread uit de SPREAD-kolom plus 1 punt slippage per kant | test N, O, R [aanname] |
| EURUSD | EURUSD H1, IC Markets | 1,2 pip round trip | tests A tot en met D, M [geverifieerd, hypothese M] |
| Goud | XAUUSD H1 en M30, IC Markets | 0,40 USD per ounce round trip | test F, P [aanname] |
| Bitcoin | BTCUSDT 30 min, Binance (4 uur daaruit opgebouwd) | 0,12% round trip | test J [geverifieerd, hypothese J] |

Gevoeligheid: zonder kosten en met 2x de kosten.

**Volgorde.** Het pad bar voor bar. Stop en target in dezelfde bar telt als stop. Waar we fijnere data hebben (M1 voor de indices, M30 voor goud) beslist de fijnere data welke van de twee eerst kwam; anders telt de stop.

**Controlegroep.** 10.000 runs per strategie, seed 40. Eerst de controle bekijken, dan de regel. De vorm hangt af van de strategie; de toewijzing ligt nu vast en wordt per strategie ingevuld in versie 1.1, vóór de echte data:

| Soort strategie | Controlegroep (Null A, beslissend voor C1 en C3) |
|---|---|
| Long en short, met vaste stop en target | Muntworp: dezelfde instapmomenten, richting willekeurig, stop en target gespiegeld op dezelfde afstand, zelfde kosten (vaste nulmeting voor FX, ook voor goud, BTC en de indices als de strategie beide richtingen handelt) |
| Long en short, uitstap op een signaal zonder vaste stop | Dezelfde instapmomenten, richting willekeurig, looptijd van een echte trade (echte looptijden geschud) |
| Maar één richting (bijv. alleen long) | Opeenvolgend proces: op elke bar zonder positie binnen dezelfde handelsuren opent toeval met kans p een positie in dezelfde richting, met de eigen uitstapregel als die niet van het instapsignaal afhangt, anders met geschudde stop- en targetafstanden of looptijden uit de echte trades. p zo dat het gemiddelde aantal trades gelijk is aan dat van de strategie |
| Iets anders (bijv. grid, bijkopen, meerdere posities) | In versie 1.1 vastleggen, vóór de data, en met een eigen ruiscontrole |

## 6. Ruiscontrole vóór de echte data (vast)

Per strategie 24 nepmarkten op het eigen tijdframe, willekeurige wandeling zonder geheugen en zonder trend, met de volatiliteit van de markt, met 60 stappen per bar (600 bij instap met een stop-order, zoals prompt 4; besluit uit open 52, test P en Q). Seed 7.

Grens, gelijk aan eerdere tests: percentiel tegen Null A gemiddeld tussen 35 en 65, hooguit 3 van 24 boven 95. Zakt de controle, dan eerst het script herstellen, vóór de echte data.

## 7. Periodes (vast)

| Run | Periode | Rol |
|---|---|---|
| P2 | 1 jan 2025 tot en met de laatste afgesloten dag vóór run 01 | **Beslissend** voor C1, C2, C3: de periode die de backtest niet zag |
| P1 | 1 jan 2024 tot en met 31 dec 2024 | Laatste jaar van hun periode, apart. Beschrijvend: houdt de strategie aan het eind van hun eigen venster stand? |
| P0 | 1 jan 2020 tot en met 31 dec 2024 (of de werkelijke periode van de agent, zie 3.5) | Reproductie van hun cijfers met onze data en kosten; bruto naast hun cijfers voor C4. Niet beslissend |

[geverifieerd, eerste en laatste regel van de bestanden, 29 nov 2026] Onze data: US500 M1 en USTEC M1 vanaf 6 aug 2012 (echte minuutdata vanaf 21 mrt 2017, spreadkolom vanaf 2019), EURUSD H1 vanaf 2 jan 2015, XAUUSD H1 vanaf 22 apr 1998 (bruikbaar vanaf mei 2017), BTCUSDT 30 min vanaf 1 jan 2019. Alle bestanden lopen tot begin of half november 2026; vóór run 01 bijwerken tot de laatste afgesloten dag.

## 8. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd in P2 als |
|---|---|
| C1 (per strategie) | Het gemiddelde netto resultaat per trade ligt niet boven percentiel 99,5 van Null A. Onder ca. 100 trades: "onvoldoende", percentiel wel gemeld |
| C2 (per strategie) | De bovengrens van het 95%-interval van de netto PF ligt onder de PF van de agent; apart hetzelfde voor de winrate (Wilson). Onder ca. 100 trades: "onvoldoende" |
| C3 (samen) | Minder dan 3 van de 10 strategieën boven percentiel 95 van hun Null A (bij toeval: kans op 3 of meer 1,2%). Mislukte strategieën tellen als niet erboven |
| C4 | Niet falsifieerbaar; alleen naast elkaar gezet, met mogelijke verklaringen als mogelijkheden |

Na de run: geen andere instellingen, markten, periodes of vervolgprompts. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

## 9. Wat ik rapporteer, ongeacht de uitkomst

Per strategie: de prompt, het antwoord samengevat, hun cijfers, onze cijfers in P0, P1 en P2 (trades, winrate met 95%-interval, gemiddeld netto resultaat met 95%-interval, PF met 95%-interval, langste verliesreeks), percentiel tegen Null A, kostengevoeligheid, aandeel long en short. Samen: de telling van C3 en het gemiddelde percentiel van de tien (bij toeval rond 50). Voor de regelprompts: hun trades naast de onze (C4). Mislukte prompts en vervolgberichten. De ruiscontrole.

## 10. Volgende stap

1. Gedaan 29 nov 2026: versie 1.0 goedgekeurd zonder wijziging.
2. Nullius maakt het gratis account en logt in; Claude voert de prompts uit in het browserpaneel, of Nullius plakt ze en Claude leest mee. Antwoorden en code in een privémap en de claimtabel (privé; de cijfers staan in de README).
3. Versie 1.1: vertaling naar regels en controlegroep per strategie; enkele trades naast hun grafiek; ruiscontrole.
4. Data bijwerken tot de laatste afgesloten dag (MT5-export en Binance), datacontrole (alleen metadata), dan run 01.
5. Code en data op GitHub vóór publicatie, zonder de naam van het platform.
