# Hypothese: strategieën van een AI-agent in een grafiekenplatform (AI-agent-backtest), versie 1.2

Datum: 29 november 2026 · Status: **goedgekeurd door Nullius op 29 november 2026 met K1 A, K2 A, K3 A (zie 7).** Aanvulling op versie 1.1 (goedgekeurd 29 nov), geschreven nadat alle tien prompts zijn uitgevoerd en **vóór enige run op onze koersdata**. Er is voor deze test nog geen koersbestand geopend [geverifieerd, deze chat: alleen bestandsnamen bekeken].

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel (uit 1.1): versie 1.2 legt vast (a) de vertaling van elk antwoord naar vaste regels, (b) het venster van elke backtest, (c) de controlegroep per strategie. Alles uit 1.1 blijft gelden, tenzij hieronder anders. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

Bronnen: de claimtabel (privé; de cijfers staan in de README), antwoorden en code van de agent (privé; code SHA gelijk aan het platform) [geverifieerd, overdracht 41].

## 1. Uitgangspunten voor de vertaling

**1.1 Regelprompts (2, 4, 6, 8, 10): de tekst van de prompt is de regel.** De claim is: de agent bouwde onze regels en bewees ze. Wij meten dus de regels uit de prompt, niet de code. Waar de code van de agent afwijkt van de prompt, staat dat in 4 als mogelijke verklaring voor C4, niet als regel.

**1.2 Gebruikersprompts (1, 3, 7, 9): de strategie van de agent is de regel**, met parameters en instaptiming uit zijn code en de bedoeling uit zijn eigen beschrijving. Keuze K1 (zie 7) bepaalt wat er gebeurt waar code en beschrijving uit elkaar lopen. Voorstel A: bedoeling. Eigenaardigheden van de platformmotor (wanneer een order binnen een bar vult, toestandsfouten in de code) horen niet bij de strategie; ze staan in 4.

**1.3 Gemeenschappelijk, alle strategieën** [aanname, vaste keuzes]:
- Indicatoren zoals het platform ze definieert: EMA met startwaarde volgens het platform (opwarmen ruim vóór de eerste trade, minimaal 5x de langste periode), RSI en ATR met Wilder-gemiddelde (RMA), Bollinger met populatiestandaardafwijking, Supertrend zoals het platform hem definieert (ATR met RMA, banden vastgezet tot een flip).
- "Volgende open" = open van de eerstvolgende bar in dezelfde reeks.
- Een stop die bij instap al aan de verkeerde kant van de instapprijs ligt (door een gat): trade overslaan, telt niet mee. Komt naar verwachting zelden voor; aantal wordt gemeld.
- Eén positie tegelijk. Een signaal terwijl er een positie open is, telt niet.
- Positiegrootte vast; resultaat per trade in punten (indices, goud), pips (EURUSD) en procent (BTC), en in R waar een stop bestaat.

**1.4 Indices: SPY wordt US500, QQQ wordt USTEC (uit 1.1, 4.6).**
- Alleen reguliere uren 09:30 tot 16:00 New Yorkse tijd. 5-minutenbars opgebouwd uit M1 (IC Markets), tijdomzetting serveertijd naar New York zoals in test N en R [aanname: dezelfde functie hergebruikt; vergelijking met de code van test N vóór run 01].
- Indicatoren alleen over de RTH-bars (keuze K3, voorstel A), zoals een SPY-grafiek met reguliere sessie [aanname: de grafiek van de agent stond op reguliere uren; de trade-lijsten van prompt 2 en 4 bevatten alleen tijden binnen 09:30 tot 16:00, geverifieerd].
- VWAP: (H+L+C)/3 gewogen met tickvolume, reset op de 09:30-bar. Bekend: USTEC-tickvolume is vanaf april 2026 vlakker (open 58); geldt ook hier, vooral in PH [geverifieerd eerder, effect hier onbekend].
- Omrekening van dollarbedragen is **niet nodig**: geen van de vier indexstrategieën gebruikt een vast bedrag; alles is ATR, range of indicator [geverifieerd, code 1 tot 4]. De verhoudingsreeks uit 1.1 (4.6) vervalt.
- Volgorde binnen een bar: M1 beslist. Stop en target in dezelfde minuut telt als stop. In de minuut van instap telt alleen de stop (bij een stop-orderinstap weten we binnen die minuut de volgorde niet) [aanname, conservatief].

**1.5 Overige markten.** EURUSD H1 (geen fijnere data: stop en target in één bar = stop). Goud H1, volgorde via M30. BTCUSDT 4 uur opgebouwd uit 30 minuten Binance (UTC, bars 00, 04, 08, 12, 16, 20 uur zoals Binance), volgorde via 30 minuten.

## 2. Vensters en periodes per strategie

Venster = eerste tot laatste dag van de backtest van de agent, uit het backtestpaneel [geverifieerd, claimtabel], tenzij anders vermeld. PN voor allemaal: 30 nov 2026 tot en met 31 mei 2027 (meten in juni 2027).

| # | Markt (ons) | Venster agent (= PH) | PV (beslissend) | Opmerking |
|---|---|---|---|---|
| 1 | US500 5m RTH | 28 aug - 27 nov 2026 | 2 jan 2019 - 27 aug 2026 | |
| 2 | US500 5m RTH | 27 aug - 27 nov 2026 | 2 jan 2019 - 26 aug 2026 | |
| 3 | USTEC 5m RTH | 28 aug - 27 nov 2026 | 2 jan 2019 - 27 aug 2026 | [aanname] Paneel gaf alleen het bereik van de trades (16 sep - 24 nov). Zelfde markt, tijdframe en dag als prompt 4 (4 minuten later), dus zelfde 5.000-barvenster genomen |
| 4 | USTEC 5m RTH | 28 aug - 27 nov 2026 | 2 jan 2019 - 27 aug 2026 | |
| 5 | EURUSD 1h | - | - | Mislukt: geen strategie, niet gemeten |
| 6 | EURUSD H1 | 26 feb - 25 nov 2026 | 2 jan 2015 - 25 feb 2026 | |
| 7 | XAUUSD H1 | 24 feb - 24 nov 2026 | 1 jun 2017 - 23 feb 2026 | |
| 8 | XAUUSD H1 | 2 mrt - 25 nov 2026 | 1 jun 2017 - 1 mrt 2026 | |
| 9 | BTCUSDT 4h | 1 okt 2024 - 27 nov 2026 | 1 jan 2019 - 30 sep 2024 | |
| 10 | BTCUSDT 4h | 1 okt 2024 - 27 nov 2026 | 1 jan 2019 - 30 sep 2024 | [aanname] Paneel gaf alleen de enige trade (11 okt 2024). Zelfde markt en tijdframe als prompt 9, dus zelfde venster genomen |

Opwarmen van indicatoren mag de data vóór PV-start gebruiken; de eerste trade valt op of na de PV-start. PV eindigt op de dag vóór het venster: een trade die in PV opent, mag in het venster sluiten (komt bij intraday niet voor; bij H1 en 4 uur zelden) [aanname].

Lengte van het venster in balken [geverifieerd, berekend, afgerond]: 5 minuten RTH ca. 3 maanden (ca. 64 handelsdagen), 1 uur ca. 9 maanden, 4 uur ca. 26 maanden.

## 3. Regels per strategie

Elke kaart: instap, uitstap, kosten (uit 1.1, 5), controlegroep (uit 1.1, 5), stappen per bar in de ruiscontrole (uit 1.1, 6).

### Strategie 1 · US500 5m · opening range 30 min + VWAP- en EMA-filter (gebruikersstijl)

- Opening range: hoogste high en laagste low van de bars 09:30 tot en met 09:55.
- Signaal long: een bar met open tussen 10:00 en 15:25 sluit boven de range-high terwijl de vorige bar daar niet boven sloot, en slot > VWAP, en EMA 20 > EMA 50 (van het slot). Short gespiegeld (onder range-low, slot < VWAP, EMA 20 < EMA 50).
- Hooguit één trade per dag. Instap op de open van de volgende bar.
- Stop: 1,25 x ATR(14) van de signaalbar, gemeten vanaf de instapprijs. Target: 1,5 x die afstand vanaf de instapprijs.
- Uit op het slot van de 15:55-bar als stop of target niet geraakt is (keuze K1 A, zie 4).
- Controlegroep: muntworp (zelfde instapmomenten en -prijzen, richting willekeurig, stop en target gespiegeld op dezelfde afstand, zelfde uitstap op 15:55, zelfde kosten).
- Ruiscontrole: 60 stappen per bar.

### Strategie 2 · US500 5m · VWAP + EMA 9 (regels, kern test N)

- Regels letterlijk uit prompt 2. Signaal long: bar sluit boven VWAP en boven EMA 9, terwijl de vorige bar onder de VWAP sloot (VWAP van die vorige bar). Short gespiegeld.
- "Vorige bar" = vorige RTH-bar, ook de laatste bar van gisteren bij een signaal op de 09:30-bar (keuze K2, voorstel A; zo deed de agent het ook, trades "09:35" in zijn lijst [geverifieerd]).
- Instap op de open van de volgende bar. Geen instap op een signaal van de 15:55-bar.
- Uit long: op de open van de volgende bar nadat een bar onder EMA 9 sluit; short gespiegeld. Altijd uit op het slot van de 15:55-bar (ook een instap op de 15:55-open sluit daar).
- Een instap kan niet op dezelfde open als een uitstap: een nieuw signaal telt pas op een bar waarop bij het slot geen positie meer open is [aanname, prompt zegt "one position at a time", gelijk aan de code].
- Controlegroep: zelfde instapmomenten, richting willekeurig, looptijd in bars uit de echte trades geschud; reikt de looptijd voorbij 15:55, dan uit op het slot van de 15:55-bar. Zelfde kosten.
- Ruiscontrole: 60 stappen per bar.

### Strategie 3 · USTEC 5m · Bollinger-herintrede + RSI(2) "hoge winrate" (gebruikersstijl)

- Indicatoren: Bollinger 20, 2 (SMA, populatie-sd), EMA 50, VWAP, RSI(2), ATR(14).
- Signaal long: bar met open tussen 09:45 en 15:40, slot > EMA 50, slot < VWAP, slot kruist boven de onderband (vorige slot op of onder de vorige onderband), RSI(2) < 40. Short gespiegeld: slot < EMA 50, slot > VWAP, slot kruist onder de bovenband, RSI(2) > 60.
- Instap **op het slot van de signaalbar** (de code vult op het slot: instelling "orders op het slot") [geverifieerd, code].
- Target 0,75 x ATR(14) van de signaalbar vanaf de instapprijs; stop 1,5 x ATR(14).
- Geen instap op of na de 15:55-bar; uit op het slot van de 15:55-bar.
- Controlegroep: muntworp (gespiegeld, zelfde afstanden).
- Ruiscontrole: 60 stappen per bar.

### Strategie 4 · USTEC 5m · opening range 5 min, 2x target (regels)

- Regels letterlijk uit prompt 4. Range = high en low van de 09:30-bar. Van 09:35 tot 11:00 een koopstop op de range-high en een verkoopstop op de range-low; de eerste die geraakt wordt telt (volgorde via M1; raakt één minuut beide, dan geen trade die dag [aanname, richting onbekend; aantal gemeld]).
- Instapprijs: het stopniveau, of de open van de minuut als die er al voorbij ligt.
- Stop: de andere kant van de range. Target: 2 x de rangehoogte vanaf de instapprijs. Uit op het slot van de 15:55-bar.
- Hooguit één trade per dag. Range van hoogte 0: geen trade.
- Controlegroep: muntworp (zelfde instapmoment en -prijs, richting willekeurig, stop en target op dezelfde afstand gespiegeld).
- Ruiscontrole: **600 stappen per bar** (instap met een stop-order, besluit open 52).

### Strategie 6 · EURUSD H1 · Supertrend 10, 3 + EMA 200 (regels, test M)

- Regels letterlijk uit prompt 6. Long: Supertrend flipt van bearish naar bullish en slot > EMA 200; instap op de volgende open. Short gespiegeld.
- Stop: Supertrend-waarde op de signaalbar. Target: 1,5 x de stopafstand vanaf de instapprijs.
- Controlegroep: muntworp. Ruiscontrole: 60 stappen per bar.

### Strategie 7 · XAUUSD H1 · trend-pullback EMA 20/50/200 + RSI (gebruikersstijl)

- Long: slot > EMA 200, EMA 50 > EMA 200, RSI(14) > 50, en slot kruist boven EMA 20. Short gespiegeld (RSI < 50, kruist onder EMA 20). Instap op de volgende open.
- Stop: 1,5 x ATR(14) van de signaalbar vanaf de instapprijs. Target: 2 x die afstand.
- Stop en target gelden vanaf de instapbar (K1 A; in de code pas vanaf de bar erna, zie 4).
- Controlegroep: muntworp. Ruiscontrole: 60 stappen per bar.

### Strategie 8 · XAUUSD H1 · EMA 9/21 + EMA 200, swing-stop, 2R (regels, verwant aan test F)

- Regels letterlijk uit prompt 8. Long: EMA 9 kruist boven EMA 21 en slot > EMA 200; instap op de volgende open. Short gespiegeld.
- Stop long: laagste low van de laatste 10 bars inclusief de signaalbar; short: hoogste high. Target: 2 x de stopafstand vanaf de instapprijs.
- Controlegroep: muntworp. Ruiscontrole: 60 stappen per bar.

### Strategie 9 · BTCUSDT 4h · uitbraak 20 bars + EMA 50/200 (gebruikersstijl)

- Long: EMA 50 > EMA 200, slot > EMA 50, en slot kruist boven het hoogste high van de 20 bars vóór de huidige. Short gespiegeld (laagste low). Instap op de volgende open.
- Stop: 2,5 x ATR(14) van de signaalbar vanaf de instapprijs. Target: 4 x ATR(14).
- Stop en target gelden vanaf de instapbar (K1 A).
- Controlegroep: muntworp. Ruiscontrole: 60 stappen per bar.

### Strategie 10 · BTCUSDT 4h · MACD 12/26/9 + EMA 200 (regels, verwant aan test L)

- Regels letterlijk uit prompt 10. Long: MACD-lijn kruist boven de signaallijn terwijl beide onder nul zijn, en slot > EMA 200; instap op de volgende open. Short gespiegeld (beide boven nul, slot < EMA 200).
- Stop: EMA 200 op de signaalbar. Overslaan als de stopafstand kleiner is dan 0,5% van de instapprijs. Target: 1,5 x de stopafstand.
- Controlegroep: muntworp. Ruiscontrole: 60 stappen per bar.

### Samenvatting controlegroepen [geverifieerd, toewijzing volgens 1.1, 5]

| Soort | Strategieën |
|---|---|
| Long en short, vaste stop en target: muntworp | 1, 3, 4, 6, 7, 8, 9, 10 |
| Long en short, uitstap op een signaal: geschudde looptijd | 2 |
| Eén richting of iets anders | geen |

## 4. Verschillen tussen code en regels (voor C4, mogelijke verklaringen)

Gelezen in de code, niet op het platform getest. Alles hieronder is **[aanname]**: mijn lezing van hoe de motor van het platform deze code uitvoert. Het verandert niets aan PV, want PV gebruikt de regels uit 3.

| # | Wat in de code staat | Mogelijk gevolg in hun backtest |
|---|---|---|
| 1 | Uitstap om 15:55 met een sluitopdracht zonder directe uitvoering, en vullen op de volgende open | Op een grafiek met alleen reguliere uren vult die order op de open van de volgende dag: posities blijven dan een nacht open. De agent schreef zelf "aims to exit before the close" |
| 1 | Stop en target in de instapbar berekend vanaf het slot van de signaalbar, daarna vanaf de instapprijs | Kleine verschuiving in de eerste bar |
| 2 | Geen inhoudelijk verschil gevonden | |
| 3 | VWAP via de ingebouwde functie (reset op de dagwissel van de grafiek) | Bij een grafiek met verlengde uren telt de voorbeurs mee |
| 4 | Volgorde stop en target binnen een bar via het OHLC-model van de motor | Door de agent zelf gemeld: stop-eerst niet gegarandeerd [geverifieerd, antwoord 4] |
| 6 | Signaal telt alleen als ook de bar ervoor zonder positie was | Een signaal direct na een uitstap valt weg: minder trades dan de prompt |
| 6, 8, 10 | Stop-eerst binnen een bar niet gegarandeerd | Door de agent gemeld bij 6, 8 en 10 [geverifieerd, antwoorden] |
| 7, 9 | Stop en target pas gezet na het slot van de instapbar | In de instapbar zelf geen stop of target |
| 8 | Stop en target worden alleen gewist als de positie een bar later dicht is | Opent en sluit een trade in dezelfde bar, dan kan de volgende trade de oude stop en target meekrijgen |
| 10 | Na een geweigerde instap (stop te dichtbij) wordt de wachtende stop niet gewist als de positie in dezelfde bar opent en sluit; nieuwe instappen vragen een lege wachtende stop | Na de eerste geweigerde instap geen trades meer. Past bij één trade in ca. 26 maanden |

## 5. Vertaalcontrole en ruiscontrole (vóór de beslissende run)

**5.1 Synthetisch eerst.** Elk script draait eerst op nepdata en de ruiscontrole uit 1.1 (6): 24 nepmarkten per strategie, seed 7, stappen per bar volgens 3, lengte gelijk aan PV in bars, volatiliteit per stap uit de markt, voor de indices sessies van 09:30 tot 16:00 met een vast tickvolume per stap en een vaste mediane spread [aanname]. Grens: gemiddeld percentiel tegen de controlegroep tussen 35 en 65, hooguit 3 van 24 boven 95. Zakt een strategie, dan eerst het script herstellen.

**5.2 Vertaalcontrole in PH, na goedkeuring van 1.2.** Voor 2 en 4 (trade-lijsten van 50 trades [geverifieerd, antwoorden]) leggen we onze trades in PH naast de hunne: datum, richting, tijd van in- en uitstap. Prijzen verschillen (US500 en USTEC tegen SPY en QQQ). Doel: vertaalfouten vinden. Toegestaan is alleen het herstellen van code die afwijkt van de regels in dit document, elke herstelling gelogd met reden. **Regels wijzigen mag niet.** PV wordt pas na deze controle gedraaid.

**5.3 Daarna run 01**: PV en PH voor de negen geldige strategieën, controle eerst.

## 6. Overige vastleggingen

- C3: n = 10 uitgevoerde prompts, grens minstens 3 van 10 boven percentiel 95 (kans bij toeval 1,2%) [geverifieerd, 1.1 tabel 8]. Strategie 5 telt als niet erboven.
- C2 bij strategie 10: de agent gaf 1 trade, 100% winst, PF zonder verliezen (paneel toonde 0,000). PF is dan niet gedefinieerd: C2 voor PF "niet toetsbaar", alleen de winrate wordt getoetst [aanname, keuze].
- C2 bij strategie 3 (5 trades) en 10 (1 trade): de claim zelf berust op zeer weinig trades; dat staat naast de uitkomst.
- Data: vóór run 01 bijwerken tot minstens 27 nov 2026 (nodig voor PH): MT5-export US500 M1, USTEC M1, EURUSD H1, XAUUSD H1 en M30 (Nullius), BTCUSDT 30 minuten van Binance (Claude). Datacontrole alleen op metadata.

## 7. Keuzes voor Nullius

| | A (voorstel) | B |
|---|---|---|
| **K1** Gebruikersprompts 1, 3, 7, 9: waar code en beschrijving verschillen | **Bedoeling**: de beschreven strategie met de parameters en instaptiming uit de code; eigenaardigheden van de motor (overnachten bij 1, geen stop in de instapbar bij 7 en 9) niet. Strenger voor het idee, eerlijker naar de strategie zelf | **Letterlijk**: de code zoals de motor hem (volgens mijn lezing) uitvoert, met overnachten en zonder stop in de instapbar. Dichter bij hun backtest, maar hangt af van aannames over de motor |
| **K2** Strategie 2: signaal op de 09:30-bar met de laatste bar van gisteren als "vorige bar" | **Toestaan**: letterlijk de prompt, en zo deed de agent het (trades om 09:35). Maakt de vertaalcontrole zuiver | **Niet toestaan**: alleen binnen dezelfde dag. Dichter bij de geest van een VWAP die om 09:30 opnieuw begint |
| **K3** Indices: indicatoren over welke bars | **Alleen RTH-bars**, zoals een SPY-grafiek op reguliere uren | **Alle CFD-bars** (bijna 24 uur), VWAP wel vanaf 09:30. Andere EMA- en ATR-waarden dan op SPY |

Beide B-varianten van K1 en K2 kunnen in PH aanvullend worden gedraaid voor C4 (beschrijvend), niet in PV.

## 8. Volgende stap

1. Gedaan 29 nov 2026: K1 A, K2 A, K3 A gekozen, 1.2 goedgekeurd.
2. Claude schrijft de scripts (Python, deterministisch), synthetische test en ruiscontrole (5.1).
3. Data bijwerken (6), vertaalcontrole in PH (5.2), run 01 op PV en PH.
4. Code en data op GitHub vóór publicatie, zonder de naam van het platform.
