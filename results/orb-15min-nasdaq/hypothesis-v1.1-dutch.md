# Hypothese: 15-minuten opening range breakout met ruisband, Nasdaq 100 (test AE)

Datum: 29 december 2026 · Bron: een video van een tradingkanaal op YouTube (27 dec 2026), de open broncode en de resultatenpagina van de maker · Status: **versie 1.1, 29 december 2026 (na de ruiscontrole en de datacontrole, vóór de echte run; v1.0 bewaard, SHA-256 cf2361d0...). Wijziging, gekozen door Nullius: de dalingstoets C6 schaalt Null B naar gelijke tradegrootte, omdat de ongeschaalde toets de ruiscontrole niet haalde (paragraaf 7). Verder niets gewijzigd. Versie 1.0: Gekozen door Nullius op 29 dec: K1 C, K2 A, K3 A, K4 A. Gebaseerd op concept 0.9 (SHA-256 60e97dca...). Inhoud van de koersdata niet geopend voor deze test.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de eerste echte run verandert er niets; een nieuwe versie krijgt een nieuwe datum.

## 1. De claim [geverifieerd, video, broncode en resultatenpagina, 29 dec 2026]

- Beschrijving: "had a 54% win rate over seven years".
- Markt: MNQ (micro Nasdaq 100-future), één contract, 30 mei 2019 tot en met 11 dec 2026, na commissie ($0,94 per kant) en één tick slippage.
- Met ruisband: 1.150 trades, 54,1% winnend, profit factor 1,24, +$24.111,50, grootste daling $3.074.
- Zonder ruisband (zelfde regel): 2.437 trades, 49,7%, +$29.959, grootste daling $8.279.
- Uitleg van de maker (video): "the band is what kept the drawdown small".
- Omrekening [geverifieerd, rekenkunde]: MNQ is $2 per punt, dus $24.111,50 / 1.150 = $20,97 = **10,48 punt per trade**.

## 2. Toetsbare claims

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | 54,1% winnend | Winrate netto, 95%-interval (Wilson) |
| C2 | Profit factor 1,24 | Netto profit factor, 95%-interval (bootstrap per dag) |
| C3 | 10,48 punt per trade | Gemiddelde netto punten, 95%-interval (bootstrap per dag) |
| C4 | De uitbraak is beter dan toeval | Gemiddelde netto punten tegen Null A (paragraaf 6) |
| C5 | De band kiest betere uitbraken | Gemiddelde netto punten tegen Null B |
| C6 | De band houdt de daling klein | Grootste daling tegen Null B, geschaald naar gelijke tradegrootte (v1.1) |
| - | "Passed about 74%" van de prop-uitdagingen | Niet getoetst: eigen simulatie van de maker, regels van één firma |

**Waarom C6 een eigen toets nodig heeft.** Met de band blijven er 1.150 van de 2.437 trades over. Ook als je blind de helft van de trades weglaat, wordt de grootste daling meestal kleiner [aanname, te meten]. De vraag is dus niet of de daling kleiner is dan zonder band, maar of hij kleiner is dan bij evenveel willekeurig gekozen uitbraken.

## 3. Zwakke plekken, vooraf benoemd

1. **Selectie.** De maker probeerde 13 versies en meldt zelf dat de regel één van zijn vier gelukstoetsen niet haalt, precies die over de keuze uit 13 [geverifieerd]. De periode vanaf mei 2019 is dus al gebruikt.
2. **Andere markt.** Wij meten op een CFD op de Nasdaq 100 (USTEC), niet op MNQ. Prijsverloop vrijwel gelijk [aanname].
3. **Kosten.** Onze kosten (spread plus 1 punt slippage per kant) liggen hoger dan die van de maker (ongeveer 0,94 punt commissie plus 0,25 punt per markt- of stopvulling). C1 tot en met C3 kunnen daar iets door dalen; C4 tot en met C6 niet, want de controlegroepen betalen hetzelfde.
4. **Dagen.** Onze data eindigt op 27 nov 2026, die van de maker op 11 dec. Verkorte beursdagen doen bij ons niet mee (zoals in eerdere tests), bij de maker wel, met uitstap om 13:00. De eerste dag van een nieuw contract slaat de maker over; een CFD heeft geen contractwissel, dus wij niet.
5. **Overlap.** De ruisband zat ook in test R en test Y, die beide standhielden. Een positieve uitkomst is geen onafhankelijk bewijs voor de band.
6. **Dollars en punten.** Eén contract betekent dat latere jaren, met een hogere index, zwaarder tellen. We rapporteren daarom ook R en per jaar.

## 4. Keuzes (Nullius kiest; mijn voorstel staat erbij)

| Keuze | A | B | C | Voorstel |
|---|---|---|---|---|
| **K1 beslissende periode** | P2: 30 mei 2019 tot 27 nov 2026, de periode van de claim | P1: 4 apr 2017 tot 29 mei 2019, door de maker niet getoond | Beide, per periode apart gemeld | **C**, zoals test Y. P1 heeft naar schatting ruim 300 trades [aanname], dus C1 tot en met C3 kunnen daar "onvoldoende precisie" worden |
| **K2 kosten** | Spread uit de data plus 1 punt slippage per kant | Kosten van de maker: 0,94 punt per trade plus 0,25 punt per markt- of stopvulling, geen spread | | **A** beslissend, **B** en zonder kosten aanvullend |
| **K3 toets van de band** | Null B: evenveel uitbraken, willekeurig gekozen uit alle uitbraken zonder band, per kalenderjaar hetzelfde aantal. Beslissend voor C5 en C6 | Alleen met en zonder band naast elkaar, zonder controlegroep | | **A** |
| **K4 tradelijst van de maker** | Vóór de run alleen datum, instaptijd en richting vergelijken met onze signalen; de resultaatkolommen worden eerst verwijderd. Na de run ook de resultaten | Pas na de run bekijken | Niet gebruiken | **A**: vangt een verkeerde lezing van de regel op vóór de meting |

**Gekozen door Nullius (29 dec 2026): K1 C (beide periodes beslissend, apart gemeld), K2 A, K3 A, K4 A.**

Geen parameters gekozen door ons: 15 minuten, 14 sessies, 1,75R, 10 punten, 15:00 en 15:55 komen uit de broncode.

## 5. Mechanische vertaling (vast, volgt de broncode)

**5.1 Tijd en dagen.** Opening 9:30 New York = 16:30 servertijd, vast. Een geldige dag heeft minstens 90% van de 390 beursminuten en een slot voor elk van de 26 kwartieren. Overgeslagen, zoals in de broncode: 9, 12 en 16 maart 2020 (handelsstop tijdens de range). Een ontbrekende minuut op een geldige dag krijgt het laatste slot; een ontbrekende spread krijgt de jaarmediaan.

**5.2 Range.** Hoog en laag van 9:30 tot 9:45 (bid).

**5.3 Ruisband.** Per kwartier k: gemiddelde over de vorige 14 geldige sessies van |slot van kwartier k / open van 9:30 - 1|. O = open van 9:30 vandaag, P = laatste slot van de vorige beursdag, ook als die verkort was. Bovenrand = max(O, P) x (1 + gemiddelde), onderrand = min(O, P) x (1 - gemiddelde). Minder dan 14 sessies: geen signaal.

**5.4 Signaal.** Op elk kwartierslot van 10:00 tot en met 15:00, alleen zonder open positie. Long: slot boven het hoog van de range én boven de bovenrand. Short: slot onder het laag én onder de onderrand. Een slot buiten de range maar binnen de band telt niet; volgende kwartieren tellen gewoon weer. Hoogstens één long en één short per dag. Overslaan als 1,75 x de afstand van slot tot stop kleiner is dan 10 punten.

**5.5 Instap en uitstap.** Instap op de open van de volgende minuut (long op ask, short op bid). Stop op de andere kant van de range. D = afstand instap tot stop, doel = instap plus of min 1,75 D. Pad minuut voor minuut; opent een minuut voorbij de stop, dan uit op die open. Longs sluiten op bid, shorts op ask. Anders uit op de open van 15:55.

**5.6 Resultaat.** Netto punten per trade (beslissend), ook in R (punten / D) en in dollars per MNQ. Grootste daling op gesloten trades in punten, zoals de maker.

## 6. De drie vaste regels

- **Kosten** in elke trade, ook in de controlegroepen. Gevoeligheid: slippage 0, 1 en 2 punt, K2 B, zonder kosten.
- **Financiering over nacht**: niet van toepassing, de regel sluit elke dag.
- **Volgorde**: pad minuut voor minuut; stop en doel in één minuut telt als stop.
- **Controlegroepen, eerst bekijken**, elk 10.000 runs per periode:
  - **Null A** (C4, seed 41): zelfde instapmomenten, zelfde D, doel, uitstap en kosten, richting per eerlijke munt.
  - **Null B** (C5 en C6, seed 42): uit alle trades van dezelfde regel zonder band per kalenderjaar evenveel trades als de echte regel, willekeurig en zonder teruglegging, in tijdsvolgorde. Vergeleken worden het gemiddelde en de grootste daling. De keuze gebruikt geen kennis van later op de dag.
  - **Schaling voor C6 (v1.1):** het resultaat vóór kosten van elke gekozen trade maal k, met k = standaardafwijking van de echte trades gedeeld door die van alle trades zonder band (per periode, vóór kosten). Daarna gaan de gewone kosten eraf. De ongeschaalde daling wordt aanvullend gemeld. C5 blijft ongeschaald.

## 7. Ruiscontrole vóór de echte data

Zelftest op handgemaakte dagen (range, band, overslaan en later alsnog instappen, stop en doel in één minuut, gat door de stop, uitstap 15:55, long en short op één dag, minimumdoel). Daarna 200 nepmarkten van 1.500 dagen zonder trend of patroon, spread 1 punt, slippage 1 punt, seed 7, 2.000 runs per controlegroep. Vereist voor Null A, Null B gemiddelde en Null B daling: gemiddeld percentiel tussen 45 en 55 en hooguit 10% van de nepmarkten boven 95. Strenger dan het sjabloon (24 nepmarkten, 35 tot 65), omdat 24 te vaak toevallig afvalt (test AD). Niet gehaald: eerst de oorzaak, dan een nieuwe versie.

**Uitkomst v1.0** [geverifieerd, `ruis_v1.0_ongeschaald.txt`]: Null A 47,0, Null B gemiddelde 46,8, Null B daling **39,5: niet gehaald**. Oorzaak: trades met band hebben een wijdere stop (gemiddeld 95 tegen 57 punt op nepdata) en dus grotere uitslagen; de ongeschaalde toets benadeelt de claim. Twee herstelvormen op nepdata geprobeerd: schalen van het nettoresultaat gaf 57,0 en 56,8 (afgekeurd, de vaste kosten schalen dan mee), schalen vóór kosten gaf 48,9 en 49,3 (gekozen). Aandeel boven 95: 3,0% bij seed 7 en 10,5% bij een tweede seed, samen 6,8%. De toets kan dus iets te mild zijn voor de claim [geverifieerd, `diagnose_v1.1\`].

## 8. Minimale precisie

Een oordeel over C1 tot en met C3 vraagt minstens 100 trades en een 95%-interval van hooguit 10 procentpunt (C1), 0,40 (C2) en 15 punt (C3). Anders "onvoldoende precisie". De 15 punt volgt uit de cijfers van de maker: winst en verlies van gemiddeld ongeveer 100 punt over 1.150 trades geven een interval van ongeveer 12 punt [berekend uit de claim, niet uit onze data].

## 9. Wanneer is het idee dood (per periode)

- C1 gefalsifieerd: bovengrens winrate onder 54,1%.
- C2 gefalsifieerd: bovengrens profit factor onder 1,24.
- C3 gefalsifieerd: bovengrens gemiddelde onder 10,48 punt.
- C4 gefalsifieerd: gemiddelde niet boven percentiel 95 van Null A.
- C5 gefalsifieerd: gemiddelde niet boven percentiel 95 van Null B.
- C6 gefalsifieerd: grootste daling niet kleiner dan bij 95% van de runs van Null B.
- Minder dan 100 trades: onvoldoende. Na een nulresultaat: geen varianten, geen reparatie.

## 10. Wat ik rapporteer, ongeacht de uitkomst

Per periode: trades, winrate, profit factor, gemiddelde in punten, R en dollars, grootste daling, alle percentielen; per jaar naast de jaren van de maker; long en short apart; zonder band; zonder de beste 5% van de trades; kostengevoeligheid; aandeel stop, doel en 15:55; de ruiscontrole; hoeveel signalen gelijk zijn aan de tradelijst (K4).

## 11. Volgende stap

Versie 1.1 vastgelegd (SHA in het meetlog). Script, zelftest, ruiscontrole, datacontrole (alleen metadata), signaalvergelijking (K4), run. Code en data op GitHub vóór publicatie.
