# Hypothese: RSI met KDE-filter op vijf markten, 30 minuten (test X), v1.0

Datum: 6 december 2026 · Bron: een video van een tradingkanaal over een gratis RSI-indicator met KDE-filter, en de open broncode van die indicator · Status: **v1.0, vastgelegd 6 december 2026. K1 tot en met K5: A, akkoord Nullius 6 dec. Geen koersdata geopend voor deze test, alleen bestandsnamen en de eerste en laatste regel (datum) van vier bestanden.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de run wordt niets aangepast. Blijkt een keuze onhoudbaar, dan komt er een nieuwe versie met een nieuwe datum, en blijft deze uitkomst gewoon staan.

## 0. Niet blind

1. [geverifieerd, logboek] De goud-, US500- en BTC-bestanden zijn eerder gebruikt (o.a. tests F, P, Q, V, LCE, J, L en de AI-agent-backtest). Ik ken het grove verloop van die markten. Een RSI met KDE heb ik op deze data nooit berekend.
2. [geverifieerd, eerdere tests] Kortlopende terugkeer naar het gemiddelde op Amerikaanse indices op dagbasis kwam vijf keer door onze toets (Buy the Dip, RSI(2)-pullback, Triple RSI, RSI(3) + filters, Cutler RSI(3), alle in deze repository). Dit is 30 minuten, long én short, op vijf markten, met een stop: een andere regel. Toch verwacht ik vooraf dat de longs op de S&P 500 het beter doen dan de shorts [aanname].
3. [geverifieerd] Ik ken de claim en de tabellen per markt vóór onze meting.
4. [geverifieerd, code] De indicator gebruikt geen toekomstige bars in het signaal. Hij rekent wel alleen op de laatste 5.000 bars van de grafiek; wij rekenen hem op de hele reeks uit (zie 3.3).

## 1. Wat de bron belooft

[geverifieerd, transcript en tabellen] Klassieke RSI tegen dezelfde RSI met een KDE-filter boven 50%, vijf markten (BTCUSD, EURGBP, goud, S&P 500, Netflix), 30 minuten, stop 2x ATR, meelopende uitstap 2x ATR, 2% risico per trade, eerste trades in december 2024.

| | Klassieke RSI | KDE boven 50% |
|---|---|---|
| Trades | 1.234 | 280 |
| Winrate | 48,78% | 55,71% |
| Netto | -26,85% | +96,35% |
| Profit factor | 0,96 | 1,72 |
| Max drawdown | -83,37% | -11,37% |

Kernzin: "Every asset that was losing money with a classic RSI turned profitable with a filter applied." Voorbehoud van de bron zelf: "one time frame, one threshold, and one selection of assets".

Toetsbare claims:

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | Het KDE-filter maakt de RSI-signalen beter | Gemiddeld netto R per trade van het filter tegen evenveel willekeurig gekozen RSI-signalen (Null B, beslissend) |
| C2 | Met het filter is de strategie winstgevend na kosten | Gemiddeld netto R per trade, 95%-interval; gefalsifieerd als de bovengrens onder 0 ligt |
| C3 | Winrate 55,71% met het filter | Winrate met 95%-interval; gefalsifieerd als de bovengrens onder 55,71% ligt |
| C4 | Profit factor 1,72 met het filter | PF met 95%-interval (bootstrap per trade); gefalsifieerd als de bovengrens onder 1,72 ligt |
| C5 | De gefilterde strategie kiest betere momenten dan toeval | Gemiddeld netto R tegen Null A (willekeurige bar, munt op de richting, zelfde stop en uitstap), aanvullend |
| C6 | Klassieke RSI verliest; elke verliezende markt wordt winstgevend met het filter | Beschrijvend, per markt (verwacht onder 100 trades per markt na het filter) |

## 2. Zwakke plekken, vooraf benoemd

1. [geverifieerd, tabellen] De claim beslaat ongeveer 1,6 jaar, met 32 tot 70 gefilterde trades per markt. Onder onze grens van 100 per subgroep. Daarom beslist een langere periode (K4).
2. [geverifieerd, code] Het KDE-percentage is een som van dichtheden, niet gedeeld door het totaal. Of "50%" overal hetzelfde betekent, hangt af van de spreiding van de pivot-RSI's [aanname]. Wij nemen de berekening van de code letterlijk over; de zelftest controleert het bereik.
3. [aanname] Elk filter dat signalen weggooit, verandert ook het aantal trades, de tijd in de markt en het kostenaandeel. Een vergelijking met de klassieke RSI zegt dus niets over het filter zelf; alleen de vergelijking met evenveel willekeurig weggegooide signalen (Null B) doet dat. Zo vonden we bij test T dat de filters niets toevoegden.
4. [geverifieerd, tabellen] De bron noemt de exacte instapregel van de klassieke RSI en de werking van de meelopende uitstap niet (K1, K3).
5. [aanname] Onze data komt van een CFD-broker (goud, S&P 500), Binance (BTC) en mogelijk MT5 (EURGBP, Netflix). Het grafiekenplatform van de bron gebruikte andere feeds (FXCM, TVC, Nasdaq). Kleine verschillen in hoog en laag kunnen stops anders laten vallen.
6. [geverifieerd] Voor EURGBP hebben we geen 30-minutendata en voor Netflix niets. Zonder export vallen die twee af (K4).
7. [aanname] Netflix is één aandeel met earnings-sprongen; een stop op 2x ATR kan daar met een gat overslaan. Het pad bar voor bar vangt dat (uitstap op de open als die al voorbij de stop ligt).

## 3. Mechanische vertaling

**3.1 Bars.** 30 minuten. US500 en Netflix: alleen de reguliere sessie (9:30 tot 16:00 New York), omdat de bron de index (TVC SPX500) en het aandeel gebruikte [aanname]. Goud, EURGBP, BTC: alle bars. US500-bars gebouwd uit minuutdata.

**3.2 RSI.** RSI(14) op het slot, Wilder-methode zoals `ta.rsi` [geverifieerd, code: standaardlengte 14].

**3.3 KDE, letterlijk volgens de broncode** [geverifieerd, code]:
- Pivot hoog en laag met lengte 21 aan beide kanten; een pivot is pas bekend op bar t als bar t-21 de pivot was. Dan gaat de RSI van bar t-21 in de lijst. Lijst per kant maximaal 300 (de oudste eruit).
- KDE na elke nieuwe pivot: Gaussische kern met bandbreedte 1/2,71828 in de kernfunctie, 100 stappen, 200 dichtheidspunten vanaf het minimum van de lijst.
- Bullish waarde op bar t: som van de dichtheid vanaf het punt het dichtst bij RSI(t) tot het einde (lage pivots). Bearish: som vanaf het begin tot dat punt (hoge pivots).
- Verschil met de grafiek: wij rekenen op elke bar, niet alleen op de laatste 5.000. De eerste 300 pivots per kant tellen als opwarming; signalen pas daarna [aanname: anders is de KDE op weinig pivots gebouwd].

**3.4 Klassiek RSI-signaal: zie K1.**

**3.5 Filter: zie K2.**

**3.6 Instap.** Op de open van de bar na de signaalbar.

**3.7 Stop en uitstap: zie K3.** 1R = de startafstand van de stop. Pad bar voor bar; raken stop en meelopende stop in één bar beide, dan telt de ongunstigste. Opent een bar voorbij de stop, dan uit op die open.

**3.8 Eén positie per markt tegelijk.** Een signaal tijdens een open trade vervalt. Een signaal in de andere richting sluit de trade niet (de bron noemt alleen stop en meelopende uitstap) [aanname].

**3.9 Resultaat in R**, netto, per trade. Geen 2% van een saldo, zodat markten en periodes optelbaar zijn. Het saldoverloop met 2% risico zonder herbeleggen is aanvullend, voor de vergelijking met de bron.

### Keuzes (K1 tot K5), besloten 6 dec 2026: alles A

| Keuze | A (gekozen) | B (niet gekozen; K3-B als gevoeligheid) | Toelichting |
|---|---|---|---|
| **K1 · Klassiek RSI-signaal** | Long als RSI(14) van onder naar boven 30 kruist, short als hij van boven naar onder 70 kruist (de ingebouwde RSI-strategie van het grafiekenplatform; de tabel zegt "Default") [aanname] | Long als RSI onder 30 zakt, short als hij boven 70 komt | gekozen |
| **K2 · Koppeling filter** | Een RSI-signaal uit K1 telt alleen als op de signaalbar de KDE-waarde in de richting van de trade boven 0,50 ligt (bullish voor long, bearish voor short). "Same setup, only taking trades with KDE above 50%" [geverifieerd, transcript] | Los van de RSI-kruising: instap op het label "Possible pivot" van de indicator zelf, als het percentage op het label boven 50% ligt | gekozen |
| **K3 · Uitstap** | Stop op 2x ATR(14) vanaf de instap; daarna loopt de stop mee op 2x ATR(14) van het gunstigste slot sinds de instap, alleen in de goede richting, bijgewerkt na elke afgesloten bar | Stop op 2x ATR; de meelopende stop gaat pas lopen als de koers 2x ATR in de goede richting is (activering), dan op 2x ATR afstand (zoals "trail points" en "trail offset" van het platform) | A beslissend, B gevoeligheid |
| **K4 · Periode en markten** | Beslissend: zoveel mogelijk geschiedenis op onze data. BTC jan 2019, goud mei 2017, US500 2017 (echte minuutdata) [aanname: als bij USTEC], EURGBP en Netflix alleen als Nullius een M30- of M1-export uit MT5 levert. Einde: laatste afgesloten bar vóór de run. De claimperiode (dec 2024 tot jul 2026) apart als reproductie, beschrijvend | Beslissend alleen de claimperiode op de vijf markten | gekozen. B geeft rond 280 gefilterde trades, onder 100 per markt, en is precies de periode waarin de claim gemaakt is |
| **K5 · Controlegroep** | Null B beslissend voor C1: per markt evenveel willekeurig gekozen klassieke RSI-signalen als het filter overhield, zelfde instap, stop en uitstap, één positie tegelijk, als opeenvolgend proces (zoals test T v1.1). Null A aanvullend voor C5: willekeurige bar, munt op de richting | Null A beslissend | gekozen |

## 4. De drie vaste regels

**Kosten.** Per markt de vaste waarde uit eerdere tests op hetzelfde soort data, verrekend in R per trade. Gevoeligheid 0x en 2x. Swap en funding over nacht niet meegerekend [aanname: beperking, staat in de publicatie].

| Markt | Kosten per round trip | Herkomst |
|---|---|---|
| Goud (XAUUSD) | 0,40 USD per ounce | Tests F, P, Q, V [geverifieerd, hypothese test V] |
| BTCUSDT | 0,12% (0,05% takerfee plus 0,01% slippage, per kant) | Tests J en L [geverifieerd, hypotheses] |
| US500 | Spread uit de SPREAD-kolom op de instap- en uitstapbar plus 0,25 punt slippage per kant | Test R (US500), LCE [geverifieerd, meetlog R en hypothese LCE]; eenheid van de spreadkolom wordt in de datacontrole bevestigd [aanname: 0,01 punt] |
| EURGBP | 1,2 pip | Vaste FX-waarde, test C [geverifieerd, hypothese MACD-ATR] |
| Netflix | Spread uit de export plus 0,01 USD slippage per kant | Nieuw [aanname] |

**Pad.** Bar voor bar op 30 minuten, stop eerst bij twijfel binnen een bar (3.7).

**Controle.** Null B eerst bekijken, dan de regel. 10.000 runs, vaste seed.

## 5. Periodes

| Periode | Wat | Beslissend |
|---|---|---|
| P1 | Hele beschikbare geschiedenis per markt tot de laatste afgesloten bar vóór de run (K4) | Ja, alle markten samen voor C1 tot C5 |
| P0 | 19 dec 2024 tot 22 jul 2026, dezelfde markten | Nee, reproductie van de claim |
| Per markt | P1 per markt | Nee, beschrijvend (C6); onder 100 trades "onvoldoende" |
| Long en short apart | P1 | Nee, beschrijvend |

## 6. Wanneer is het idee dood (vooraf)

- C1 gefalsifieerd als het filter tegen Null B onder percentiel 95 blijft.
- C2 gefalsifieerd als de bovengrens van het netto R per trade onder 0 ligt.
- C3 en C4 gefalsifieerd als de bovengrens onder 55,71% of onder 1,72 ligt.
- C5 aanvullend, zelfde grens 95.
- Na de run: geen andere drempels (25%, 40%), RSI-lengtes, pivotlengtes, stops of markten als redding. Blijft een claim staan: "niet gefalsifieerd in deze meting", niet "werkt".
- Minder dan 100 gefilterde trades in P1: "onvoldoende trades" voor C1 tot C4.

## 7. Wat ik rapporteer, ongeacht de uitkomst

Aantallen per stap (RSI-signalen, door het filter, vervallen tijdens een trade, trades), per markt en samen: trades, winrate (95%), netto R (95%), PF (95%), langste verliesreeks, grootste daling in R, percentiel tegen Null B en Null A, long en short apart, P0 naast de claimtabel, gevoeligheid K3-B en kosten 0x/2x, resultaat zonder de 5 beste dagen.

## 8. Zelftest en ruiscontrole vóór de echte data (vast)

- Zelftest: RSI en KDE nagerekend op een kleine reeks met bekende uitkomst; pivot pas zichtbaar na 21 bars (een signaal mag nooit veranderen als er bars bijkomen: script tweemaal draaien op een afgekapte reeks, gelijke signalen tot het afkappunt); bereik van de KDE-waarde gemeld; handgemaakte paden voor stop, meelopende stop en gat over de stop.
- Ruiscontrole: 24 nepmarkten van 30-minutenbars, geen geheugen. Null B en Null A moeten gemiddeld tussen percentiel 35 en 65 liggen, hooguit 3 van 24 boven 95. Zakt het, dan eerst een herstelronde vóór de echte data.

## 9. Volgende stap

1. K1 tot K5: A (6 dec) [geverifieerd].
2. Nullius exporteert uit MT5 EURGBP en, als de broker het heeft, Netflix, in M1 of M30, zo ver terug als het gaat [aanname: symbool voor Netflix bij de broker onbekend].
3. Claude zet de SHA-256 van deze v1.0 in het meetlog en commit hem in een privé-repository vóór de data, en bouwt script, zelftest en ruiscontrole op nepdata.
4. Datacontrole alleen op metadata, daarna run 01: eerst Null B, dan de regel.
