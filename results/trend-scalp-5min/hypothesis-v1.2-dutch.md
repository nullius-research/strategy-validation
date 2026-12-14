# Hypothese: 5-minuten trendscalp AUD/USD, London-sessie (test Z)

Datum: 14 december 2026 · Bron: een scalpingvideo van een tradingkanaal op YouTube (2021) en een open TradingView-indicator van dezelfde maker voor de signaalkaarsen (`bron\claim-bron.md`, privé) · Status: **versie 1.2, 14 december 2026 (na de datacontrole, vóór de run; v1.1 bewaard als `hypothesis-v1.1-dutch.md`, SHA-256 924080eb...). Wijziging 1.2: K7 A krijgt de commissie van de broker erbij (keuze Nullius 14 dec, optie B), omdat de spreadkolom vanaf 2018 bijna altijd 0 is. Versie 1.1 (na de ruiscontrole, vóór de echte data; v1.0 bewaard als `hypothesis-v1.0-dutch.md`, SHA-256 06a8cb50...). Wijziging alleen in paragraaf 7, Null B: hoe de toevalskaars getrokken wordt; geen keuze veranderd. Versie 1.0: Goedgekeurd door Nullius op 14 dec: alle voorstellen (K1 A, K2 A, K3 A, K4 A, K5 A, K6 A, K7 A, K8 A, K9 A, K10 A). Gebaseerd op concept 0.91. Inhoud van de koersdata niet geopend voor deze test.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim [geverifieerd, transcript met handmatige ondertitels, 14 dec 2026]

- Titel: "HIGHEST WIN RATE". In de video: "so that you can have the highest success rate". Beschrijving: "Finally a 5 Minute scalping strategy that works!" Er wordt **geen winrate genoemd**.
- Rekensom (9:47): "So if every day you're gaining 2% and you trade 3 days a week, you're getting 6% of your account balance per week, that's 24% gain on your account each month over time." Risico 1% per trade, doel 2%.
- De rekensom telt alleen winnende trades. Bij 1% risico en doel 2R is 24% per maand het resultaat van 12 trades die alle twaalf winnen [geverifieerd, rekenkunde: 12 x 2% = 24%].
- Markt en tijd: AUD/USD, 5 minuten, London-sessie.

## 2. Vooraf bekend: meting door een ander kanaal [geverifieerd, scriptpagina en eigen notities]

Een ander testkanaal heeft deze regel op 10 dec 2026 gepubliceerd, met open code:
- AUD/USD 5 min, 2 jan 2024 tot 13 nov 2026: 537 trades, 34% gewonnen vóór kosten (break-even 33,3%); muntworp 200 runs, ongeveer 4 van 10 beter; geen maand haalde 24%, beste 10%.
- TradingView Deep Backtest 1 mei 2017 tot 10 dec 2026: 1.826 trades, 33,24%, PF 0,944 vóór kosten.

Gevolg: onze beslissende periode (2017-2026) is **niet ongezien**; een bruto-uitkomst over bijna dezelfde jaren is al publiek. Wat deze test toevoegt, vooraf vastgelegd:
1. **Null B** (besluit Nullius 14 dec): voegt de signaalkaars iets toe boven de trendstand alleen?
2. **Pad minuut voor minuut met spread in elke trade** (besluit Nullius 14 dec), op eigen brokerdata, in plaats van 5-minutenkaarsen met een broker-emulator.
3. Het hoofdgetal van de claim (24% per maand) als toetsbare claim, niet alleen als beschrijving (K10).

## 3. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | De strategie werkt ("a 5 Minute scalping strategy that works") | Gemiddeld netto R per trade met 95%-interval (bootstrap per dag) |
| C2 | "24% gain on your account each month" bij 1% risico per trade | Gemiddeld maandrendement bij 1% risico per trade (enkelvoudig, som van netto R x 1%) met 95%-interval |
| C3 | De regels zijn beter dan toeval | Gemiddeld netto R tegen Null A (muntworp) en Null B (willekeurige kaars in dezelfde trend) |

Beschrijvend, niet beslissend: winrate tegen de break-even-winrate na kosten ("highest success rate" heeft geen getal).

## 4. Zwakke plekken, vooraf benoemd

1. **Signaaldefinities uit de broncode** [geverifieerd, code gelezen 14 dec, broncode, privé kopie]. Engulfing long: open <= vorig slot en open < vorige open en slot > vorige open; de kleur van de vorige kaars doet niet mee. Three-line strike long ("3s-Bull"): drie **dalende** kaarsen op rij (slot < open), dan een kaars met slot > open van de kaars ervoor. Het signaal gaat dus tegen de drie kaarsen in, zoals de maker zegt ("three bullish and one engulfing, bearish to the downside"). Short gespiegeld. Gelijk aan de lezing van het andere kanaal.
2. **Sessievenster** [geverifieerd, code]: de indicator heeft als standaard tijdzone America/Chicago (label "CME Open") met twee vakken: 7:00 tot en met 12:00 en 8:30 tot en met 12:00, op de openingstijd van de kaars (de kaars van 12:00 valt er nog in). De maker zegt "the London session" en dat de tijdzone te kiezen is; welke tijdzone en uren in zijn video stonden, weet ik niet [aanname]. Het andere kanaal las 7:00-12:00 Londen af (K5).
3. **"All going up"**: volgorde plus slot voorbij alle drie is zeker [geverifieerd, 11:52]; of de gemiddelden ook moeten stijgen, en over hoeveel kaarsen, zegt de maker niet (K1).
4. **"Twice the length of the candle which consequently is the swing low"** (8:02): de afstand vanaf de instap, of vanaf het laag van de kaars? (K3).
5. **RSI-lengte** niet genoemd; de maker gebruikt een eigen RSI-indicator ("not your typical rsi"). Standaard 14 is een keuze [aanname].
6. **Kosten wegen zwaar**: de stop is twee keer één 5-minutenkaars, vaak enkele pips; in het voorbeeld 8 pips [geverifieerd, 8:30]. Een spread van enkele tienden pip is al een merkbaar deel van 1 R.
7. **Andere data**: IC Markets AUDUSD, bid-minuutbars met spreadkolom [aanname: MT5-export is bid]. Het andere kanaal gebruikte kaarsen van een andere broker.
8. **Discretionaire delen buiten de toets**: S/R op 1 uur, verborgen divergentie en 80% sluiten bij een zone noemt de maker als extra, niet verplicht ("these two confluences are enough") [geverifieerd, 7:08]. Die toetsen we niet.

## 5. Keuzes (Nullius kiest; mijn voorstel staat erbij)

| Keuze | A | B | C | Voorstel |
|---|---|---|---|---|
| **K1 trend** | 21 > 50 > 200 (SMMA = RMA van het slot) en slot voorbij alle drie | Als A, en elk gemiddelde hoger dan 1 kaars eerder ("all going up") | | **A** beslissend (zelfde als het andere kanaal, vergelijkbaar), **B** aanvullend |
| **K2 signaalkaars** | Engulfing en three-line strike precies volgens de code (zwakke plek 1) | Engulfing volgens het leerboek (vorige kaars andere kleur, lichaam omsloten); three-line strike gelijk aan A | | **A** beslissend; B aanvullend |
| **K3 stop** | Instap min 2 x (high - low) van de signaalkaars | Laag van de signaalkaars min 2 x (high - low) | Instap min 2 x het lichaam | **A**: "Stop lost twice. The length of this entry candle" (12:15); zelfde lezing als het andere kanaal |
| **K4 één trade per dag** | Ja, het eerste geldige signaal | Nee, elk signaal, één positie tegelijk | | **A** beslissend ("be completely done trading for the day", 9:08), **B** aanvullend |
| **K5 venster** | Signaalkaars opent 7:00 tot en met 12:00 Londen (vak 1 van de code, tijdzone op Londen) | 8:30 tot en met 12:00 Londen (vak 2) | 7:00 tot en met 12:00 Chicago (standaard van de code, ongeveer 13:00-18:00 Londen) | **A** beslissend: "the London session" en de uren van het eerste vak; verschilt van het andere kanaal alleen in de kaars van 12:00. **B** aanvullend. C past niet bij "London" |
| **K6 open trade na het venster** | Loopt door tot stop of doel; vrijdag 21:00 Londen dicht | Plat op 12:00 Londen | | **A**: "let it play out", "hop on the next day and see if your trade played out" (12:28, 13:02) |
| **K7 kosten** | Spread op de instapminuut plus 0,1 pip slippage op instap en stop; doel als limietorder zonder slippage. **v1.2: plus 0,7 pip commissie per trade** | Alleen spread | Zonder kosten | **A** beslissend; **B** en **C** aanvullend (C vergelijkbaar met de bruto cijfers van het andere kanaal) |
| **K8 Null B, trekking** | Per echte trade een willekeurige kaars uit **dezelfde kalendermaand** die aan de trend voldoet, in het venster, richting van de trend, stopafstand van die echte trade, doel 2R | Als A, maar uit de hele periode | | **A**: houdt de volatiliteit van die maand gelijk |
| **K9 RSI** | RSI(14) van het slot, boven 50 en hoger dan de vorige kaars (short gespiegeld) | RSI(14) alleen boven 50 | | **A** ("above the 50. Going up", 6:37) |
| **K10 rol van C2 (24% per maand)** | Beslissend, zoals C1 en C3 | Alleen beschrijvend | | **A**: het is het enige getal van de maker en wordt het titelgetal |

**Gekozen door Nullius (14 dec 2026): alle voorstellen.** Aanvullend vooraf vastgelegd, niet beslissend: K1 B, K2 B, K4 B, K5 B, K7 B, K7 C, K9 B.

## 6. Mechanische vertaling (vast, volgt de gekozen voorstellen)

**6.1 Tijd.** MT5-servertijd van IC Markets = New Yorkse tijd + 7 uur (vast sinds de audit openingsdetectie, 21 nov) [aanname: geldt ook voor AUDUSD]. Omrekenen: server min 7 uur = New York, dan via de tijdzones naar Londen (zomertijd beide kanten). 5-minutenkaarsen (bid) uit de minuutbars, uitgelijnd op hele 5 minuten. Een 5-minutenkaars met ontbrekende minuten: geen signaal. Weekenden tellen niet mee.

**6.2 Indicatoren.** SMMA 21, 50, 200 = RMA van het slot (alfa 1/n), RSI(14) volgens Wilder. Opwarmen: de eerste 2.000 5-minutenkaarsen van de export geven geen signaal.

**6.3 Signaal long.** Op het slot van een 5-minutenkaars die opent in het venster (K5): trend long (K1), signaalkaars long (K2), RSI long (K9), geen open positie, nog geen trade vandaag (K4). Short gespiegeld.

**6.4 Instap, stop, doel.** Instap op de open van de eerste minuut na de signaalkaars: long op ask (bid plus spread van die minuut), short op bid. D = 2 x (high - low) van de signaalkaars (K3 A). Long: stop = instap - D, doel = instap + 2D, beide afgerekend op bid; short gespiegeld op ask. Pad minuut voor minuut: raakt een minuut de stop, dan uit op de stop (opent een minuut voorbij de stop: uit op die open); raakt een minuut het doel, dan uit op het doel; stop en doel in dezelfde minuut = stop. Stop wordt nooit verplaatst. Vrijdag 21:00 Londen: uit op de open van die minuut (K6 A).

**6.5 R.** 1 R = D. Resultaat per trade in R, netto na kosten (K7), en in pips.

**6.6 Maandrendement (C2).** Per kalendermaand: som van de netto R x 1%. Enkelvoudig, geen samengestelde groei (bij 1% per trade wijkt dat weinig af) [aanname].

## 7. De drie vaste regels

**Kosten.** K7 A beslissend. Gevoeligheid: K7 B, K7 C, slippage 0, 0,1 en 0,2 pip.
- **v1.2, na de datacontrole** [geverifieerd, `datacheck.txt`]: de spreadkolom is vanaf 2018 in 89 tot 99% van de vensterminuten 0 (mediaan 0 pip). De broker rekent op het Raw Spread-account (MT5) $3,50 per lot per kant [geverifieerd, website broker 14 dec], voor AUD/USD 0,7 pip per trade heen en terug [geverifieerd, rekenkunde]; die commissie zit niet in de data. **K7 A wordt: spread uit de data, plus 0,1 pip slippage op instap, stop en vrijdagsluiting, plus 0,7 pip commissie per trade** (gekozen door Nullius, 14 dec, optie B). Geldt ook voor Null A en Null B. Aanvullend: de kosten van v1.1 (zonder commissie), alleen spread, zonder kosten, slippage 0 en 0,2 pip, en een vaste spread van 0,8 pip met 0,1 pip slippage (optie C). Of de spreadkolom de kleinste spread van de minuut is, is niet nagegaan [aanname].

**Volgorde.** Het pad minuut voor minuut (6.4); stop en doel in één minuut telt als stop.

**Controlegroep (eerst bekijken).**
- **Null A (muntworp):** per echte trade één toevalstrade op hetzelfde instapmoment met dezelfde D, doel 2D en kosten, richting per eerlijke munt. 10.000 runs, seed 41.
- **Null B (besluit Nullius 14 dec, K8 A):** per echte trade één willekeurige 5-minutenkaars in hetzelfde venster en dezelfde kalendermaand waarop de trendstand (K1) geldt, richting van de trend, dezelfde D als die echte trade, doel 2D, dezelfde instap-, uitstap- en kostenregels, één positie tegelijk en één per dag. 10.000 runs, seed 42. Vraag: voegt de signaalkaars (met RSI) iets toe boven de trend alleen?
  - **Trekking (v1.1, vast):** per maand de dagen met minstens één trendkaars in willekeurige volgorde; per dag een willekeurig moment in het venster (61 kaarsplaatsen, onafhankelijk van de data) en dan de **eerste** trendkaars vanaf dat moment; zoveel dagen als die maand echte trades heeft. Daarna in tijdvolgorde afgewikkeld; valt een instap binnen een nog open toevalstrade, dan vervalt die (het vulpercentage wordt gerapporteerd).
  - **Waarom gewijzigd** [geverifieerd, ruiscontrole 14 dec]: de eerste uitwerking koos een willekeurige kaars uit alle trendkaarsen van een dag, en wees toevalstrades af die overlapten met een eerder gekozen trade. Op nepkoersen zonder enig patroon gaf dat Null B een gemiddelde van ongeveer -0,30 R tegen -0,10 R voor alle trendkaarsen samen, dus percentiel 100 voor de regel in elke set. Twee oorzaken: (1) afwijzen na de afloop hield vooral snelle trades over, en snelle trades zijn vaker stops; (2) de verzameling trendkaarsen van een dag hangt af van later die dag: op een dag met weinig trendkaarsen eindigde de trend doordat de koers ertegenin liep, en een gelijke kans per dag gaf die kaarsen te veel gewicht (de laatste trendkaars van een dag gaf gemiddeld -0,48 R). De nieuwe trekking beslist per kaars alleen met wat op dat moment bekend is, net als de echte regel ("het eerste geldige signaal").
- C3 is gefalsifieerd als het echte gemiddelde netto R niet boven percentiel 95 van Null A ligt, of niet boven percentiel 95 van Null B.

## 8. Ruiscontrole vóór de echte data (vast)

24 nepmarkten van 1.500 handelsdagen met minuutbars rond de klok (vijf dagen per week), opgebouwd uit 60 stapjes per minuut, zonder trend en zonder momentum, prijsniveau en minuutbeweging in de orde van AUD/USD, vaste spread 0,6 pip, slippage 0,1 pip, seed 7, 2.000 runs per controlegroep. Vereist: gemiddeld percentiel tegen Null A en tegen Null B tussen 35 en 65, hooguit 2 van 24 boven 95. Eerst een zelftest op handgemaakte dagen (engulfing, three-line strike, trend, RSI, stop en doel in één minuut, vrijdagsluiting, één per dag). Haalt het script de ruiscontrole niet: eerst de oorzaak, dan een nieuwe versie van dit document, vóór de echte data.

## 9. Data (vast)

AUDUSD M1, IC Markets, MT5-export door Nullius (14 dec 2026): `data\AUDUSD_M1_201601040000_202612142035.csv`, 248.906.788 bytes, servertijd 4 jan 2016 00:00 tot 14 dec 2026 20:35 volgens de bestandsnaam [geverifieerd, bestandsnaam en grootte; inhoud niet geopend]. 2016 dient als opwarmjaar, dus P kan op de eerste werkdag van 2017 beginnen. Datacontrole vóór de run, alleen metadata: eerste en laatste minuut, minuten per werkdag in het venster per jaar, aandeel lege of nul-spread per jaar, eenheid van de spreadkolom (punten van 0,00001 [aanname]), mediane spread in pips per jaar, eerste jaar met volledige data.

## 10. Periodes

| Run | Periode | Rol |
|---|---|---|
| P | Eerste volledige werkdag 2017 (na opwarmen) tot de laatste volledige week van de export | **Beslissend** (besluit Nullius 14 dec) |
| Pa | 2017 tot en met 2023 | Deel van P, beschrijvend |
| Pb | 2 jan 2024 tot 13 nov 2026 | Deel van P, vergelijking met 537 trades en 34% van het andere kanaal; beschrijvend |

Begint de export na 2017, dan start P op de eerste volledige werkdag na opwarmen, en meld ik dat. Verwacht in P ongeveer 1.800 trades [aanname: zoals de 1.826 van het andere kanaal].

## 11. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd als |
|---|---|
| C1 | De bovengrens van het 95%-interval van het gemiddelde netto R ligt onder 0 |
| C2 | De bovengrens van het 95%-interval van het gemiddelde maandrendement ligt onder +24% |
| C3 | Het gemiddelde netto R ligt niet boven percentiel 95 van Null A, of niet boven percentiel 95 van Null B |

Onder 100 trades in een deelgroep: "onvoldoende" voor die deelgroep. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

## 12. Wat ik rapporteer, ongeacht de uitkomst

De trechter per filter (alleen signaal, plus trend, plus RSI, plus één per dag). Trades, winrate (95%) tegen break-even-winrate na kosten, gemiddeld netto R (95%), profit factor, aandeel stop, doel en vrijdagsluiting, mediane D in pips en kosten als deel van 1 R. Maandrendement: gemiddelde, mediaan, beste maand, aandeel maanden boven 0 en boven 24%. Percentielen tegen Null A en Null B. Kostengevoeligheid. Jaartabel. Long en short apart. Engulfing en three-line strike apart. K1 B, K2 B, K4 B, K9 B. Pb naast de cijfers van het andere kanaal. Ruiscontrole.

## 13. Volgende stap

1. Broncode van de signaalindicator gelezen (14 dec, via Chrome) en verwerkt in zwakke plek 1 en 2, K2 en K5 [geverifieerd].
2. Keuzes gemaakt (14 dec). SHA-256 van deze versie in het meetlog.
3. Script `trend_scalp_5min.py`; zelftest geslaagd (23 van 23), ruiscontrole met v1.1 geslaagd: gemiddeld percentiel Null A 55,8 (2 van 24 boven 95), Null B 54,8 (1 van 24), mediaan 1.264 trades per nepmarkt (`noise_v1.1.txt`) [geverifieerd].
4. Datacontrole uit 9 (alleen metadata), dan de run. Controlegroep eerst bekijken.
5. Code en data op GitHub vóór publicatie (zonder naam van maker, kanaal of indicator).
