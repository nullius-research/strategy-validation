# Hypothese: Squeeze Momentum op BTCUSDT 30 min (test J)

Datum: 15 november 2026 · Bron: video van een tradingkanaal over de populairste indicator op TradingView (bronbestand privé) · Status: **versie 1.1, goedgekeurd op 15 november 2026, na gezakte ruiscontrole van versie 1.0. Alleen de controlegroep verandert (paragraaf 5, zie 11). Versie 1.0 (SHA-256 423cae66...) blijft bewaard. Nog geen koersdata geopend (alleen een proef van drie bars om te zien of de bron bereikbaar is).**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim

[geverifieerd, transcript gelezen 15 nov 2026] BTCUSDT op 30 minuten, getest "all the way to 2019" tot de video (17 mei 2024). Trendfilter ALMA 50, squeeze-uitbraak als instap, Stiffness Index boven 25 als bevestiging, stop op een ATR-band van 2,5, doel 2R, geen trade bij een stop boven 3% of een doel onder 1%. Long en short. 10x hefboom met 10% van het portfolio, met rente op rente.

| Getal | In de video |
|---|---|
| Trades | 216 |
| Winrate | 64,35% |
| Profit factor | 2,442 |
| Max drawdown | 21% (met 10x hefboom) |
| Netto winst | 7.229% met rente op rente; 154% zonder |

De beschrijving van de video noemt een winrate van 93%. Dat getal komt in de video niet terug [geverifieerd]; wij toetsen de getallen uit de video.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | Winrate 64,35% | Winrate met 95%-interval (Wilson) |
| C2 | Profit factor 2,442 | Profit factor netto per trade in procent, zonder hefboom en zonder rente op rente, met 95%-interval (bootstrap per trade) |
| C3 | De combinatie kiest betere instapmomenten dan toeval (impliciet: "so good it's going to squeeze every last penny out of the market") | Gemiddeld netto resultaat per trade in R tegen Null A |

Niet getoetst, wel gemeld: netto winst en drawdown. Die hangen af van hefboom, sizing en rente op rente, niet alleen van de regel [aanname, beredeneerd].

## 3. Zwakke plekken, vooraf benoemd

1. [geverifieerd] De drie indicatoren van de maker zijn niet openbaar (alleen via een aanmeldapp). Wij bouwen ze na met openbare versies (paragraaf 4). Wijkt onze uitkomst af, dan kan dat ook aan de reconstructie liggen. Dat staat in elke publicatie.
2. [geverifieerd] De openbare squeeze-code berekent de bollingerband met 1,5 in plaats van de ingestelde 2,0 standaarddeviatie. Wij volgen de code zoals hij is, omdat de maker zegt die versie te gebruiken.
3. [aanname, beredeneerd] Bij een doel van 2R en een stop van 1R geeft willekeurig instappen een winrate rond een derde, minus kosten. Een winrate van 64% bij 2R zou dus uitzonderlijk zijn. De controlegroep laat zien wat toeval hier geeft.
4. [aanname, beredeneerd] De Stiffness Index meet de sterkte van een stijgende trend (hoe vaak de koers boven een gemiddelde sloot). De video gebruikt hem ook voor shorts. Wij volgen de video letterlijk; shorts vallen daardoor waarschijnlijk vaak af.
5. [geverifieerd] Op welke beurs de video testte, staat er niet. Wij nemen Binance spot. Kleine verschillen in koersen tussen beurzen zijn mogelijk.
6. [geverifieerd, rekenkunde] Bij ongeveer 200 trades loopt het 95%-interval rond 64% van ongeveer 57,5% tot 70,7%. C1 valt pas als de gemeten winrate onder ongeveer 57,5% ligt.

## 4. Mechanische vertaling (vast)

Alle punten hieronder zijn **[aanname]**: keuzes om de video naar regels te vertalen.

**4.1 Markt en data.** Binance spot BTCUSDT, bars van 30 minuten (UTC), via de publieke API in het browserpaneel. Vanaf 1 januari 2019 00:00 UTC tot en met de laatste afgesloten bar vóór de run. Opwarmperiode: de eerste 300 bars tellen niet mee voor signalen.

**4.2 ALMA.** ALMA op het slot, venster 50, offset 0,85, sigma 6 (de standaard van TradingView naast het venster). Trend long als slot boven ALMA, short als slot onder ALMA, op de signaalbar.

**4.3 Squeeze.** Exact de openbare Squeeze Momentum-code van TradingView, standaardinstellingen: lengte 20 voor beide banden, BB-factor 2,0 (in de code effectief 1,5, zie 3.2), KC-factor 1,5, KC met true range.
- sqzOn: onderste BB boven onderste KC en bovenste BB onder bovenste KC.
- sqzOff: onderste BB onder onderste KC en bovenste BB boven bovenste KC.
- Momentum val: lineaire regressie (lengte 20, offset 0) van slot min het gemiddelde van (gemiddelde van hoogste hoog en laagste laag over 20) en SMA20.
- **Groene stip:** de eerste bar met sqzOff na een bar met sqzOn (de squeeze "vuurt").
- **Richting:** val boven 0 is long, val onder 0 is short.

**4.4 Stiffness.** De Amibroker-code van de bedenker, met zijn standaardwaarden: MA2 = SMA100 van het slot min 0,5 maal de standaarddeviatie over 100 bars; per bar 1 als slot boven MA2; som over 60 bars, maal 100, gedeeld door 60; daarna EMA met lengte 2. Bevestiging: stiffness boven 25 op de signaalbar, voor long en short.

**4.5 Signaal op bar t.** Alle drie tegelijk: groene stip op t, richting uit val gelijk aan de trend uit de ALMA, stiffness boven 25.

**4.6 Instap.** Op de open van bar t+1.

**4.7 Stop en doel.** ATR(14) met Wilder-afvlakking op bar t. Stop long: slot(t) min 2,5 maal ATR; stop short: slot(t) plus 2,5 maal ATR. R = afstand van instapprijs tot stop. Doel: 2R vanaf de instapprijs. Stop en doel liggen vast tot de uitstap.

**4.8 Filters op de trade.** Geen trade als de stop meer dan 3% van de instapprijs afligt, of als het doel minder dan 1% afligt (dus R onder 0,5%). Ligt de stop bij de instap al aan de verkeerde kant (open voorbij de stop), dan ook geen trade.

**4.9 Eén positie tegelijk.** Een signaal tijdens een open trade vervalt. Open aan het eind van de data: sluiten op het laatste slot en apart melden.

## 5. De drie vaste regels

**Kosten.** 0,06% per kant (0,05% takerfee plus 0,01% slippage), dus 0,12% per round trip, verrekend in R per trade. Gevoeligheid: 0, 0,12% en 0,20% per round trip. Funding van de hefboom telt niet mee (we meten zonder hefboom).

**Volgorde.** Bar voor bar op de 30-minutenbars, vanaf de instapbar zelf (de bar na het signaal). Raakt een bar stop en doel allebei, dan telt de stop.

**Controlegroep.** 10.000 runs, seed 37.
- **Null A, beslissend:** een opeenvolgend proces door de tijd. Vanaf het begin, en na elke uitstap, wacht de controlegroep een willekeurig aantal bars (geometrisch verdeeld, gemiddeld zoveel vrije bars per trade als de regel nodig heeft voor zijn aantal trades), en stapt dan in op de eerste bar vanaf daar die door de filters uit 4.8 komt. Richting met een muntworp (50/50), dezelfde stop (2,5 ATR), hetzelfde doel (2R), instap op de open van de volgende bar, één positie tegelijk. Het aantal trades per run schommelt rond dat van de regel; per run telt het gemiddelde netto R. Toetst of de combinatie betere momenten kiest dan toeval met dezelfde uitstap.
- **Null B, aanvullend:** zoals Null A, maar de richting volgt de ALMA-trend op die bar. Toetst of squeeze en stiffness iets toevoegen bovenop het trendfilter.

## 6. Ruiscontrole vóór de echte data (vast)

24 nepmarkten van 95.000 bars van 30 minuten (ongeveer 5,4 jaar, zoals de periode van de claim), willekeurige wandeling zonder geheugen, drift 0, volatiliteit 0,6% per bar [aanname: ruwweg BTC op 30 minuten], hoog en laag per bar uit een willekeurig pad binnen de bar. Seed 7.

Grens, gelijk aan de audit van 10 nov: percentiel tegen Null A gemiddeld tussen 35 en 65, hooguit 3 van 24 boven 95.

## 7. Periodes (vast)

| Run | Periode | Rol |
|---|---|---|
| P1 | 1 jan 2019 tot en met de laatste bar | **Beslissend** voor C1 tot en met C3 |
| P0 | 1 jan 2019 tot en met 16 mei 2024 (dag vóór de video) | Reproductie: komen we bij 216 trades, 64,35%, PF 2,442? Niet beslissend |
| P2 | 17 mei 2024 tot en met de laatste bar | Na de video, ongezien voor de maker. Aanvullend. Onder 100 trades: onvoldoende |
| P3 | Per jaar en per richting (long, short) binnen P1 | Verdeling. Onder 100 trades: onvoldoende |

## 8. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd in P1 als |
|---|---|
| C1 | De bovengrens van het 95%-interval van de winrate ligt onder 64,35% |
| C2 | De bovengrens van het 95%-interval van de profit factor ligt onder 2,442 |
| C3 | Het gemiddelde netto resultaat per trade in R ligt niet boven percentiel 95 van Null A |

Na de run: geen andere lengtes, drempels, filters of uitstappen. Blijft een claim staan, dan "niet gefalsifieerd in deze meting", niet "werkt".

Gevoeligheid, vooraf vastgelegd en niet beslissend: stiffness met 0,2 standaarddeviatie (de waarde uit de tekst van de bedenker) in plaats van 0,5, en de kosten uit 5.

## 9. Wat ik rapporteer, ongeacht de uitkomst

De trechter: bars na de opwarmperiode, groene stippen, met richting gelijk aan de trend, met stiffness boven 25, signalen, vervallen door het stopfilter, door het doelfilter, tijdens een open trade, trades. Per periode: trades, winrate (95%), gemiddeld netto R (95%), profit factor (95%), gemiddeld netto rendement per trade in procent, langste reeks verliezen, gemiddelde looptijd, aandeel long en short. Percentielen tegen Null A en Null B. Kostengevoeligheid en de stiffness-variant. Ter vergelijking (niet getoetst): de equitycurve met de sizing uit de video (10% van het portfolio, 10x hefboom, rente op rente) en kopen en vasthouden. De ruiscontrole.

## 10. Volgende stap

1. Goedkeuring (of aanpassing). SHA-256 in het meetlog.
2. Script `squeeze_control.py`: eerst de squeeze-berekening controleren tegen een handmatig nagerekende bar, dan de ruiscontrole uit 6.
3. Data via het browserpaneel ophalen, datacontrole (alleen metadata: aantal bars, gaten, eerste en laatste tijdstip), dan de run.
4. Code en data op GitHub vóór publicatie.

## 11. Wijziging naar versie 1.1 (vóór de echte data)

[geverifieerd] De ruiscontrole van versie 1.0 zakte: gemiddeld percentiel 86,6, 10 van 24 boven 95 (`noise_24sets_v1.0.txt`). Oorzaak gemeten (`diag2.py`): de controlegroep van 1.0 koos willekeurige bars in willekeurige volgorde en paste ze zonder overlap in. Korte trades passen makkelijker, dus de controlegroep kreeg kortere trades (gemiddeld 18,1 bars tegen 19,8 tot 20,0 voor alle bars) met een lager resultaat (bijvoorbeeld -0,192 R tegen -0,051 R). De regel leek daardoor beter dan toeval op markten zonder patroon. Zelfde soort fout als bij test F, opgelost op dezelfde manier: de controlegroep als opeenvolgend proces.

Ruiscontrole met versie 1.1: gemiddeld percentiel 46,9, 1 van 24 boven 95 (`noise_24sets.txt`). Geslaagd. Regel, data, periodes, criteria en kosten blijven gelijk aan versie 1.0.
