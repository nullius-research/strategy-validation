# Hypothese: strategieën van een AI-agent in een grafiekenplatform (AI-agent-backtest), versie 1.3

Datum: 29 november 2026 · Status: **goedgekeurd door Nullius op 29 november 2026 (keuzes 4 A en 7 A).** Wijziging op versie 1.2 na de ruiscontrole, **vóór enige run op onze koersdata**. Alleen de metadata van de bijgewerkte bestanden is bekeken (`datacontrole_aab.txt`); geen signaal, geen rendement [geverifieerd, deze chat].

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Alles uit 1.1 en 1.2 blijft gelden, behalve wat hieronder staat. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. Aanleiding [geverifieerd, `meetlog-ai-agent-backtest.md`, `ruis_v1.2.txt`]

Ruiscontrole volgens 1.2 (24 nepmarkten, seed 7): zeven strategieën geslaagd, twee gezakt.

- **Strategie 4** gemiddeld percentiel 74,0. Oorzaak gevonden: vullen precies op het niveau van een koopstop geeft een cadeau dat de gespiegelde controle niet krijgt (de prijs springt over het niveau; na de aanraking sloot de instapminuut op drie nepmarkten gemiddeld 0,15 tot 0,31 punt in de richting van de trade). Verwant: een minuut die beide kanten raakt overslaan haalt zekere verliezen weg.
- **Strategie 7** gemiddeld percentiel 46,9 maar 4 van 24 boven 95 (grens 3). Geen fout gevonden: kans 3,0% per strategie, 23,8% dat minstens één van negen zo zakt; spreiding van de z-waarde op 100 andere nepmarkten 0,98 (zuiver 1,00).

## 2. Wijzigingen

**2.1 Strategie 4 (keuze 4 A), vervangt de instapregel in 1.2 sectie 3.**
- Vulling op het **slot van de minuut** waarin de koopstop (range-high) of verkoopstop (range-low) geraakt wordt. Het pad begint bij de minuut erna; daar geldt de gewone regel (stop en target in één minuut telt als stop).
- Stop: de andere kant van de range. Target: 2 x de rangehoogte vanaf de vulling.
- Raakt één minuut beide kanten: de kant die het dichtst bij de open van die minuut ligt telt als eerst geraakt; vulling op dat niveau, en de trade is in diezelfde minuut gestopt op de andere kant (verlies van één rangehoogte plus kosten). Vervangt "dan geen trade die dag" uit 1.2.
- Controlegroep ongewijzigd: muntworp met dezelfde vulling en dezelfde afstanden.
- Gevolg [aanname]: iets strenger voor de strategie dan de letterlijke prompt (bij doorlopen na de aanraking mist zij een stukje). Voor C4 (hun cijfers naast de onze) is dit een mogelijke verklaring voor een verschil.
- Ruiscontrole met deze regel (24 nepmarkten): gemiddeld percentiel 54,2, 0 van 24 boven 95 [geverifieerd, `ruis_s4_vulA.txt`].

**2.2 Ruiscontrole (keuze 7 A), vervangt de grens in 1.1 sectie 6, voor alle strategieën.**
- 100 nepmarkten per strategie in plaats van 24, seed 7, verder zoals 1.2 sectie 5.1.
- Grens: gemiddeld percentiel tussen 35 en 65, en hooguit 10 van 100 boven percentiel 95. Kans bij een zuivere controle om op het tweede deel te zakken: 1,1% per strategie [geverifieerd, binomiaal].
- Zakt een strategie toch, dan eerst het script herstellen; vindt Claude geen fout, dan beslist Nullius vóór de echte data.

## 3. Datacontrole (metadata) [geverifieerd, `datacontrole_aab.txt`]

| Bestand | Bereik (serveertijd) | Bevinding |
|---|---|---|
| US500 M1 | 6 aug 2012 - 27 nov 2026 20:14 | Geen dubbele tijden, geen lege waarden, OHLC consistent. Volledige RTH-sessies (90%) per jaar 2019-2026: 248, 250, 250, 250, 247, 249, 247, 226. Spreadkolom in RTH vanaf 2019 vrijwel overal gevuld (nul in 0,01%). Sprong in tickvolume om 16:30 (mediaan per jaar 2,5 tot 4,6): tijdzone NY + 7 klopt |
| USTEC M1 | 6 aug 2012 - 27 nov 2026 20:14 | Idem; spread nul in 0,09% (2026: 0,56%). Sprong om 16:30 neemt af tot 1,26 in 2026, past bij open 58 (vlakker tickvolume sinds april 2026) |
| EURUSD H1 | 2 jan 1990 - 27 nov 2026 23:00 | Ca. 6.200 bars per jaar; 21 gaten op werkdagen vanaf juni 2014 (feestdagen, een paar losse uren) |
| XAUUSD H1 en M30 | 22 apr 1998 - 27 nov 2026 | M30 pas vanaf april 2017 echt per 30 minuten; vanaf mei 2017 komt H1 volledig overeen met H1 gebouwd uit M30 (open, high, low, close 100% gelijk; 50 uren met één M30-bar). PV goud begint 1 jun 2017: in orde |
| BTCUSDT 30 min | 1 jan 2019 - 28 nov 2026 23:30 UTC | Via data.binance.vision (maand- en dagbestanden, elk gecontroleerd met de checksum van Binance), `fetch_binance_vision.py`, 138.542 bars, 21 gaten (130 bars), geen dubbele, OHLC consistent, 10 bars met volume 0. Gelijk aan het API-bestand van test J op 99,998% van de 137.887 gedeelde bars (enkele bars wijken in de laatste cijfers af). SHA-256 4733b380...b545 |

Gevolgen voor PH [geverifieerd]: 26 nov (Thanksgiving) en 27 nov 2026 (korte dag) zijn onvolledige sessies en vallen weg bij de indices (regel 90% uit 1.2). Het venster van de agent eindigt op 27 nov; onze PH voor 1 tot 4 eindigt dus op 25 nov. 7 sep 2026 (Labor Day) valt ook weg. Dat raakt PH (beschrijvend), niet PV.

## 4. Uitkomst ruiscontrole volgens 2.2 [geverifieerd, `ruis_v1.3.txt`]

100 nepmarkten per strategie, seed 7, 10.000 runs per controlegroep. **Alle negen geslaagd.**

| # | Trades per set | Gem. percentiel | Boven 95 (grens 10) |
|---|---|---|---|
| 1 | 1.627 | 51,8 | 5 |
| 2 | 8.409 | 47,8 | 7 |
| 3 | 76 | 49,2 | 5 |
| 4 | 1.925 | 48,8 | 1 |
| 6 | 720 | 49,8 | 9 |
| 7 | 1.691 | 46,4 | **10** (precies op de grens) |
| 8 | 564 | 46,5 | 4 |
| 9 | 262 | 46,4 | 9 |
| 10 | 114 | 41,4 | 0 |

Samen 50 van 900 boven 95 (verwacht 45). De eerste 24 nepmarkten per strategie zijn dezelfde als in de controle van 1.2.

## 5. Volgende stap

1. Scriptdeel voor echte data (inlezen, PV en PH, rapport volgens 1.1 sectie 9).
2. Vertaalcontrole in PH (1.2 sectie 5.2), dan run 01 op PV en PH.
