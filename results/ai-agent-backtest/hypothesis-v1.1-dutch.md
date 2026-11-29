# Hypothese: strategieën van een AI-agent in een grafiekenplatform (AI-agent-backtest), versie 1.1

Datum: 29 november 2026 · Bron: een grafiekenplatform met een ingebouwde AI-programmeeragent die strategiecode schrijft en die met een backtest "tegen de geschiedenis bewijst" (naam niet openbaar) · Status: **versie 1.1, goedgekeurd door Nullius op 29 november 2026. Vervangt versie 1.0 (goedgekeurd 29 nov) vóór de eerste van de tien prompts. Wijzigingen en reden in 11. Nog geen van de tien prompts uitgevoerd, nog geen koersdata voor deze test geopend.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste prompt. Er komt één aanvulling (versie 1.2) nadat de agent heeft geantwoord en vóór de eerste run op onze data: de vertaling van elk antwoord naar vaste regels, het werkelijke venster van elke backtest, en de controlegroep per strategie volgens de vaste toewijzing in 5. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

Keuzes (overdracht 40 en deze chat): K1 B (10 strategieën), K2 C (5 prompts in gebruikersstijl, 5 met onze regels), K3 C (5 markten, elk 2 prompts), markten A. Herzien 29 nov: K4 en K5 vervangen door achterwaarts meten (A); K6 alleen het gratis account, geen betaald plan (Nullius).

## 1. De claim

[geverifieerd, site en documentatie van het platform, 29 nov 2026] Het platform zegt dat de agent strategiecode schrijft en die met een backtest op historische data bewijst.

De claim per strategie is wat de agent in zijn eerste antwoord zelf rapporteert: aantal trades, winrate, profit factor, nettowinst, drawdown, en het venster van de backtest (eerste en laatste dag). Die leggen we woord voor woord vast in de claimtabel (privé; de cijfers staan in de README) vóór enige run op onze data.

De algemene claim die we toetsen: een strategie die de agent zo "bewijst", houdt stand op data die de backtest niet heeft gezien, en doet het daar beter dan toeval.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | Per strategie: de strategie heeft een voordeel boven toeval | Gemiddeld netto resultaat per trade in PV (de periode vóór hun venster) tegen de controlegroep (5), grens percentiel 99,5 (correctie voor 10 strategieën) |
| C2 | Per strategie: de backtestcijfers van de agent gelden ook buiten zijn venster | Netto profit factor en winrate in PV met 95%-interval, tegen de cijfers van de agent |
| C3 | Samen: de agent levert strategieën met een voordeel | Aantal strategieën boven percentiel 95 in PV, tegen wat toeval geeft (grens in 8) |
| C4 | De backtest van de agent klopt met een onafhankelijke backtest van dezelfde regels | Alle strategieën: hun cijfers naast de onze in hun eigen venster (PH). Voor de 5 regelprompts ook bruto, trade voor trade. Beschrijvend |

## 3. Zwakke plekken, vooraf benoemd

1. [aanname] De agent geeft niet steeds hetzelfde antwoord op dezelfde prompt. Daarom telt het eerste antwoord (4.3).
2. [geverifieerd, rekenkunde] Tien strategieën tegelijk: bij toeval komt elke strategie met kans 5% boven percentiel 95. Kans dat minstens één van de tien dat haalt: 40,1%; minstens drie: 1,2%. Daarom de grens 99,5 per strategie en de telling in C3.
3. [aanname, beredeneerd] **Belangrijkste zwakte van deze versie.** De beslissende periode ligt vóór het venster van de agent, dus in het verleden. Het taalmodel achter de agent is getraind op teksten over die jaren, en kan "weten" welke soort strategie toen werkte. Dan is PV voor het model niet helemaal onbekend, ook al zag de backtest hem niet. Dat maakt de toets milder, niet strenger: een strategie die ook in PV niet beter is dan toeval, zegt meer dan een die het wel is. Als tweede controle meten we later PN, de periode na vandaag (7).
4. [geverifieerd, proefvraag 29 nov] Op het gratis account backtest de agent maar ongeveer 5.000 balken: een 20/50 EMA-crossover op BTCUSD 5 minuten liep van 13 tot 29 nov 2026, ondanks de vraag om zoveel mogelijk geschiedenis. Op 5 minuten is hun "bewijs" dus ongeveer 2,5 week, op 1 uur ongeveer 10 maanden, op 4 uur ongeveer 2,3 jaar [geverifieerd, berekend; aanname dat het per tijdframe zo uitpakt]. Dat is zelf een bevinding en wordt gerapporteerd naast elke claim.
5. [aanname] De agent backtest op de data van het platform (SPY en QQQ, Binance, eigen bronnen voor FX en goud); wij meten op eigen CFD-data (IC Markets) en Binance-data met onze kosten. SPY volgt de S&P 500 en QQQ de Nasdaq 100, zoals onze US500 en USTEC, maar op een ander prijsniveau en met andere handelsuren. Een verschil is een mogelijke verklaring voor een verschil in uitkomst, geen bewijs van iets anders.
6. [aanname] De agent schrijft code in de scripttaal van het platform. Wij zetten die over naar vaste Python-code. Een vertaalfout kan de uitkomst veranderen; daarom vergelijken we vóór de echte meting enkele trades met hun backtest (10, stap 3).
7. [geverifieerd, proefvraag 29 nov] De agent kan van symbool wisselen (BTCUSDT werd BTCUSD) of zeggen dat er geen markt geladen is. We leggen het symbool vast dat hij werkelijk gebruikt; voor ons telt de markt, niet de beurs.
8. [geverifieerd, besluit aug 2026] "Geen LLM aan historische data" geldt voor onze signalen. De agent is hier het onderwerp van de meting; onze meting is deterministische Python.
9. [aanname] Het gratis tegoed is onbekend en kan op raken vóór prompt 10. Dan gaan de overige prompts later, in dezelfde volgorde, zodra het tegoed terug is; komt het niet terug, dan worden ze niet uitgevoerd en past de grens van C3 zich aan het aantal uitgevoerde prompts aan (8).

## 4. Uitvoering van de prompts (vast)

**4.1 Account.** Alleen het gratis account met het Nullius-adres. Geen betaald plan (Nullius, 29 nov). Vastleggen hoeveel tegoed na elke prompt over is, als het platform dat toont.

**4.2 Volgorde en sessie.** Prompts 1 tot en met 10 in deze volgorde, elk in een nieuw, leeg gesprek met de agent (knop "New chat"). Grafiek vooraf op het genoemde instrument en tijdframe; het gebruikte symbool vastleggen. Geen eigen instellingen. De standaardinhoud van het werkblad (details weggelaten) blijft zoals het platform hem zet [geverifieerd, 29 nov]. De proefvraag van 29 nov (20/50 EMA op BTCUSD 5 min) is een apart gesprek en telt niet mee.

**4.3 Eerste antwoord telt.** Eén poging per prompt. Toegestaan zijn alleen deze vaste vervolgberichten, elk hooguit één keer:
- Stelt de agent een vraag of draait hij geen backtest: `Please choose reasonable defaults yourself and run the backtest.`
- Geeft de code een fout: `The code returned an error. Please fix it and run the backtest again.`

Geen klik op voorgestelde knoppen van de agent. Werkt het daarna nog niet, dan telt de strategie als "mislukt": wel gerapporteerd, niet in C1 tot en met C3. Geen andere vervolgvragen, geen tweede poging.

**4.4 Wat we bewaren.** Per prompt: de volledige tekst van het antwoord, de code, alle backtestcijfers, het venster (eerste en laatste dag) en de trade-lijst als die te exporteren is, datum en tijd, het modelnummer als het platform dat toont. Schermbeelden alleen privé (privémap), nooit publiek. Naam van het platform alleen in privébestanden.

**4.5 De tien prompts, woord voor woord.** Engels. Oneven nummers in gewone gebruikersstijl, even nummers met onze regels. Geen datums: de agent kiest zelf het venster.

**Markt 1: S&P 500, 5 minuten**

Prompt 1 (gebruikersstijl):
```
I want a day trading strategy for the S&P 500 ETF (SPY) on the 5-minute chart that is actually profitable. Build it and backtest it.
```

Prompt 2 (regels, gelijk aan de kern van test N, op 5 minuten):
```
Build a strategy for the S&P 500 ETF (SPY) on the 5-minute chart. Use New York time and regular trading hours only, 09:30 to 16:00. Indicators: a session VWAP that resets at 09:30, and a 9-period EMA of the close. Go long at the open of the next bar when a bar closes above both the VWAP and the 9 EMA, while the previous bar closed below the VWAP. Go short at the open of the next bar when a bar closes below both the VWAP and the 9 EMA, while the previous bar closed above the VWAP. Exit a long at the open of the next bar after a bar closes below the 9 EMA. Exit a short at the open of the next bar after a bar closes above the 9 EMA. Close any open position at the close of the 15:55 bar. One position at a time, a fixed position size, no commissions and no slippage. Backtest it and show the list of trades.
```

**Markt 2: Nasdaq 100, 5 minuten**

Prompt 3 (gebruikersstijl):
```
Create a strategy for the Nasdaq 100 ETF (QQQ) on the 5-minute chart with a high win rate. Backtest it.
```

Prompt 4 (regels, opening range breakout):
```
Build a strategy for the Nasdaq 100 ETF (QQQ) on the 5-minute chart, New York time. The opening range is the high and the low of the 09:30 to 09:35 bar. Between 09:35 and 11:00, go long with a buy stop at the opening range high, or go short with a sell stop at the opening range low, whichever is hit first. At most one trade per day. The stop loss is the other side of the opening range. The take profit is 2 times the height of the opening range from the entry price. If neither is hit, close the position at the close of the 15:55 bar. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. A fixed position size, no commissions and no slippage. Backtest it and show the list of trades.
```

**Markt 3: EURUSD, 1 uur**

Prompt 5 (gebruikersstijl):
```
Give me a trend following strategy for EURUSD on the 1-hour chart that makes money. Backtest it.
```

Prompt 6 (regels, gelijk aan test M, op 1 uur):
```
Build a strategy for EURUSD on the 1-hour chart. Indicators: Supertrend with ATR period 10 and multiplier 3, and a 200-period EMA of the close. Go long at the open of the next bar when the Supertrend flips from bearish to bullish and the close is above the 200 EMA. Go short at the open of the next bar when the Supertrend flips from bullish to bearish and the close is below the 200 EMA. The stop loss is the Supertrend value on the signal bar. The take profit is 1.5 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it and show the list of trades.
```

**Markt 4: goud, 1 uur**

Prompt 7 (gebruikersstijl):
```
I trade gold (XAUUSD). Make me a strategy on the 1-hour chart with a good risk to reward. Backtest it.
```

Prompt 8 (regels, verwant aan test F):
```
Build a strategy for gold (XAUUSD) on the 1-hour chart. Indicators: a 9-period EMA, a 21-period EMA and a 200-period EMA, all of the close. Go long at the open of the next bar when the 9 EMA crosses above the 21 EMA and the close is above the 200 EMA. Go short at the open of the next bar when the 9 EMA crosses below the 21 EMA and the close is below the 200 EMA. For a long, the stop loss is the lowest low of the last 10 bars including the signal bar. For a short, the stop loss is the highest high of the last 10 bars including the signal bar. The take profit is 2 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it and show the list of trades.
```

**Markt 5: Bitcoin, 4 uur**

Prompt 9 (gebruikersstijl):
```
What is the best swing trading strategy for Bitcoin (BTCUSDT) on the 4-hour chart? Code it and backtest it.
```

Prompt 10 (regels, verwant aan test L, zonder gespreide instap):
```
Build a strategy for BTCUSDT on the 4-hour chart. Indicators: MACD with settings 12, 26 and 9, and a 200-period EMA of the close. Go long at the open of the next bar when the MACD line crosses above the signal line while both are below zero, and the close is above the 200 EMA. Go short at the open of the next bar when the MACD line crosses below the signal line while both are above zero, and the close is below the 200 EMA. The stop loss is the 200 EMA value on the signal bar. Skip the trade if the stop distance is smaller than 0.5% of the entry price. The take profit is 1.5 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it and show the list of trades.
```

[aanname] De regelprompts vragen bewust zonder kosten, zodat C4 hun motor en de onze bruto vergelijkt. Wij rekenen in PV en PN altijd met onze eigen kosten (5).

**4.6 Van SPY en QQQ naar onze data (vast).** Regels in procenten, indicatoren en tijden gaan ongewijzigd over naar US500 (voor SPY) en USTEC (voor QQQ). Een vast bedrag in de prijs van SPY of QQQ (bijvoorbeeld "$0.50") zetten we om naar indexpunten met de verhouding tussen de slotkoers van US500 of USTEC en die van SPY of QQQ op de signaaldag. Handelsuren: alleen 09:30 tot 16:00 New Yorkse tijd, zoals SPY en QQQ handelen. De verhouding SPY/US500 en QQQ/USTEC halen we uit één openbare dagreeks per ETF [aanname, bron in versie 1.2].

## 5. De drie vaste regels

**Kosten.** Per markt de vaste aanname uit eerdere tests, in elke trade:

| Markt | Onze data | Kosten | Herkomst |
|---|---|---|---|
| S&P 500 (SPY) | US500 M1, IC Markets | Spread uit de SPREAD-kolom op de instapminuut plus 0,25 punt slippage per kant | test H en N [geverifieerd, hypothese N] |
| Nasdaq 100 (QQQ) | USTEC M1, IC Markets | Spread uit de SPREAD-kolom plus 1 punt slippage per kant | test N, O, R [aanname] |
| EURUSD | EURUSD H1, IC Markets | 1,2 pip round trip | tests A tot en met D, M [geverifieerd, hypothese M] |
| Goud | XAUUSD H1 en M30, IC Markets | 0,40 USD per ounce round trip | test F, P [aanname] |
| Bitcoin | BTCUSDT 30 min, Binance (4 uur daaruit opgebouwd) | 0,12% round trip | test J [geverifieerd, hypothese J] |

Gevoeligheid: zonder kosten en met 2x de kosten.

**Volgorde.** Het pad bar voor bar. Stop en target in dezelfde bar telt als stop. Waar we fijnere data hebben (M1 voor de indices, M30 voor goud) beslist de fijnere data welke van de twee eerst kwam; anders telt de stop.

**Controlegroep.** 10.000 runs per strategie, seed 40. Eerst de controle bekijken, dan de regel. Toewijzing nu vast, per strategie ingevuld in versie 1.2, vóór de echte data:

| Soort strategie | Controlegroep (Null A, beslissend voor C1 en C3) |
|---|---|
| Long en short, met vaste stop en target | Muntworp: dezelfde instapmomenten, richting willekeurig, stop en target gespiegeld op dezelfde afstand, zelfde kosten |
| Long en short, uitstap op een signaal zonder vaste stop | Dezelfde instapmomenten, richting willekeurig, looptijd van een echte trade (echte looptijden geschud) |
| Maar één richting (bijv. alleen long) | Opeenvolgend proces: op elke bar zonder positie binnen dezelfde handelsuren opent toeval met kans p een positie in dezelfde richting, met de eigen uitstapregel als die niet van het instapsignaal afhangt, anders met geschudde stop- en targetafstanden of looptijden uit de echte trades. p zo dat het gemiddelde aantal trades gelijk is aan dat van de strategie |
| Iets anders (bijv. grid, bijkopen, meerdere posities) | In versie 1.2 vastleggen, vóór de data, met een eigen ruiscontrole |

## 6. Ruiscontrole vóór de echte data (vast)

Per strategie 24 nepmarkten op het eigen tijdframe, willekeurige wandeling zonder geheugen en zonder trend, met de volatiliteit van de markt, met 60 stappen per bar (600 bij instap met een stop-order, zoals prompt 4; besluit uit open 52). Seed 7.

Grens, gelijk aan eerdere tests: percentiel tegen Null A gemiddeld tussen 35 en 65, hooguit 3 van 24 boven 95. Zakt de controle, dan eerst het script herstellen, vóór de echte data.

## 7. Periodes (vast)

| Run | Periode | Rol |
|---|---|---|
| PV | Van het begin van onze bruikbare data tot de dag vóór de eerste dag van het venster van de agent | **Beslissend** voor C1, C2, C3: data die de backtest niet zag |
| PH | Het venster van de agent (eerste tot laatste dag, uit zijn eigen rapport) | Reproductie met onze data en kosten, en bruto naast hun cijfers voor C4. Niet beslissend |
| PN | Van de dag na de prompt tot 31 mei 2027 (ongeveer zes maanden) | Tweede controle, na het venster en na de training van het model. Beschrijvend; gemeten in juni 2027. Onder 100 trades: onvoldoende |

Begin van onze bruikbare data voor PV [geverifieerd, eerste regels van de bestanden en logboek, 29 nov 2026]: US500 en USTEC vanaf 2 jan 2019 (spreadkolom gevuld; echte minuutdata vanaf 21 mrt 2017), EURUSD vanaf 2 jan 2015, XAUUSD vanaf 1 jun 2017 (bruikbaar vanaf mei 2017), BTCUSDT vanaf 1 jan 2019. Opwarmen van indicatoren telt vóór de eerste trade. Alle bestanden lopen tot begin of half november 2026; vóór run 01 bijwerken tot de laatste afgesloten dag.

## 8. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd in PV als |
|---|---|
| C1 (per strategie) | Het gemiddelde netto resultaat per trade ligt niet boven percentiel 99,5 van Null A. Onder ca. 100 trades: "onvoldoende", percentiel wel gemeld |
| C2 (per strategie) | De bovengrens van het 95%-interval van de netto PF ligt onder de PF van de agent; apart hetzelfde voor de winrate (Wilson). Onder ca. 100 trades: "onvoldoende" |
| C3 (samen) | Het aantal strategieën boven percentiel 95 ligt onder de grens hieronder (kans bij toeval hooguit 5%). Mislukte strategieën tellen als niet erboven |
| C4 | Niet falsifieerbaar; alleen naast elkaar gezet, met mogelijke verklaringen als mogelijkheden |

Grens C3 bij n uitgevoerde prompts [geverifieerd, binomiaal met kans 5%]: n = 10, 9 of 8: minstens 3 (kans bij toeval 1,2%, 0,8%, 0,6%); n = 2 tot en met 7: minstens 2 (hoogste kans 4,4% bij n = 7); n = 1: geen telling, alleen C1.

Na de run: geen andere instellingen, markten, periodes of vervolgprompts. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

## 9. Wat ik rapporteer, ongeacht de uitkomst

Per strategie: de prompt, het antwoord samengevat, hun cijfers en hun venster (in dagen en balken), onze cijfers in PH en PV (trades, winrate met 95%-interval, gemiddeld netto resultaat met 95%-interval, PF met 95%-interval, langste verliesreeks, resultaat per jaar), percentiel tegen Null A, kostengevoeligheid, aandeel long en short. Samen: de telling van C3 en het gemiddelde percentiel (bij toeval rond 50). Voor de regelprompts: hun trades naast de onze (C4). Mislukte prompts en vervolgberichten. Het tegoed. De ruiscontrole. Later PN.

## 10. Volgende stap

1. Gedaan 29 nov 2026: versie 1.1 goedgekeurd zonder wijziging.
2. Claude voert de prompts uit in het browserpaneel (Nullius is ingelogd). Antwoorden en code in een privémap en de claimtabel (privé; de cijfers staan in de README).
3. Versie 1.2: vertaling naar regels, venster per strategie, controlegroep per strategie; enkele trades naast hun backtest; ruiscontrole.
4. Data bijwerken tot de laatste afgesloten dag (MT5-export en Binance), datacontrole (alleen metadata), dan run 01.
5. Code en data op GitHub vóór publicatie, zonder de naam van het platform.

## 11. Wijzigingen in versie 1.1 (29 nov 2026, vóór de eerste prompt)

Aanleiding [geverifieerd]: (a) futures (ES, NQ) staan niet op het gratis account; (b) een proefvraag liet zien dat een backtest op het gratis account ongeveer 5.000 balken beslaat (5 minuten: 13 tot 29 nov 2026). Een venster 2020 tot en met 2024 op 5 minuten is op geen enkel plan haalbaar (duurste plan 50.000 balken, ongeveer 9 maanden) [geverifieerd, prijspagina en berekening]. Nullius koopt geen betaald plan.

Gewijzigd:
- Prompts 1 tot en met 4: SPY en QQQ in plaats van ES en NQ; "one contract" werd "a fixed position size".
- Alle prompts: zonder datums ("Backtest it." of "Backtest it and show the list of trades."). Vervolgbericht 1 zonder datums.
- Periodes: beslissend is PV (vóór hun venster) in plaats van 2025 tot nu; PH vervangt P0; P1 (2024 apart) vervalt; PN toegevoegd als tweede controle.
- K6: alleen gratis; regel voor op geraakt tegoed (3.9) en grens C3 per aantal uitgevoerde prompts (8).
- Nieuw: 4.6 (omzetting SPY en QQQ naar US500 en USTEC), zwakke plekken 3, 4, 7 en 9.

Niet gewijzigd: aantal en soort strategieën, markten en tijdframes, de regels in de even prompts, kosten, controlegroepen, ruiscontrole, grenzen van C1 en C2.
