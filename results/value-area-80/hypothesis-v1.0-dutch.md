# Hypothese: de Market Profile "80% rule" op de Nasdaq 100 (test W), versie 1.0

Datum: 5 december 2026 · Bron: Market Profile-onderwijsmateriaal en de meting van een ander testkanaal · Status: **versie 1.0, goedgekeurd door Nullius op 5 december 2026: keuze B (TPO beslissend, tickvolume aanvullend), K1-A, K2-A, K3-A. Nog geen koersdata geopend voor deze test, ook niet de kop of de datums.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

Spelregel: alles hieronder ligt vast vóór de eerste run. Na de run wordt niets aangepast. Blijkt een keuze onhoudbaar, dan komt er een nieuwe versie met een nieuwe datum, en blijft deze uitkomst gewoon staan.

## 0. Niet blind

1. [geverifieerd, logboek] Dezelfde USTEC-export is gebruikt in test G, H, K, N, O, R en S. Ik ken het grove verloop van de Nasdaq 100 in deze periode. Value areas heb ik op deze data nooit berekend.
2. [geverifieerd, caption 5 dec] **Een ander testkanaal heeft deze regel al gemeten**: 7 jaar CME Nasdaq-futures, 631 setups, 44,4% haalde de overkant (strengere versie 48,2%), -$8.245 op 1 microcontract. Ik ken hun uitkomst dus vóór onze meting. Elke keuze hieronder volgt de vaste werkwijze van eerdere tests, niet hun uitkomst. Dit staat in elke publicatie, zoals bij test V.
3. Nieuw voor ons: value area, TPO, de regel van twee periodes.

## 1. Wat de bron belooft

[geverifieerd, onderwijsmateriaal en caption] De regel in woorden:
- neem de value area van de vorige sessie: het gebied rond de drukst verhandelde prijs waar ongeveer 70% van de handel zat;
- de markt opent buiten die value area (erboven of eronder);
- daarna handelt de koers twee opeenvolgende periodes van 30 minuten binnen de value area;
- dan haalt de koers in 80% van de gevallen de andere kant van de value area ("an 80% chance of the market filling the value area").

[geverifieerd] Niet genoemd in de bron: een stop, een uitstap als de overkant niet gehaald wordt, of de value area uit tijd (TPO) of uit volume komt, wat "binnen" precies is (aanraken of sluiten), en hoe lang de koers de tijd heeft.

Toetsbare claims:

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | Na de setup haalt de koers in 80% van de gevallen de overkant | Aandeel setups dat de overkant raakt vóór het slot van de sessie, met 95%-interval |
| C2 | De setup voorspelt die oversteek beter dan toeval | Dat aandeel tegen de beslissende controlegroep (K3) |
| C3 | Wie de regel handelt, verdient na kosten | Gemiddeld netto resultaat per trade in basispunten, met 95%-interval (K2) |
| C4 | De meting van het andere testkanaal (631, 44,4%, 48,2%, -$8.245) | Alleen beschrijvend naast onze meting; andere data, andere value area |

## 2. Zwakke plekken, vooraf benoemd

1. [geverifieerd, logboek] **Geen echt beursvolume.** Wij hebben USTEC-minuutdata van een CFD-broker met tickvolume. Het andere testkanaal gebruikte echt CME-volume. Daarom beslist de klassieke value area uit tijd (TPO), die alleen koersen nodig heeft. De value area uit tickvolume is aanvullend (keuze B, akkoord 5 dec).
2. [geverifieerd, logboek open punt 58] Het tickvolume op USTEC is vanaf april 2026 veel vlakker. De aanvullende volumeversie is daar dus minder betrouwbaar; ik rapporteer die ook zonder april tot november 2026.
3. [aanname] Een CFD op de Nasdaq 100 volgt de future en de index, maar niet tick voor tick. Kleine verschillen in hoog en laag kunnen bepalen of de overkant net wel of net niet geraakt wordt.
4. [aanname] Een koers die vanaf de rand van de value area start, heeft de hele breedte te gaan. Een willekeurig punt binnen de value area ligt gemiddeld dichter bij een rand. Een eerlijke controlegroep moet dus dezelfde afstand en dezelfde resterende tijd hebben (zie K3).
5. [aanname] De bron noemt geen stop. C1 (de kans) meet ik daarom zonder stop; C3 (het geld) heeft er wel een nodig (K2). Een stop kan een trade beëindigen die later alsnog de overkant had gehaald.

## 3. Mechanische vertaling

Alle punten hieronder zijn **[aanname]**: keuzes om de tekst naar regels te vertalen, tenzij anders vermeld.

**3.1 Data.** USTEC M1, IC Markets, `USTEC_M1_201208060000_202611052200.csv`, SHA-256 714b4cc02d61cd547d835239711075f8bd382ac98eb2e3989c4abfaf0ccdad7c [geverifieerd, `data/README.md`, alleen de bestandsnaam en de SHA, niet de koersen].

**3.2 Tijd en sessie.** Servertijd = New Yorkse tijd + 7 uur, het hele jaar [geverifieerd, audit openingsdetectie en test S]. Reguliere sessie 9:30 tot 16:00 New York = 16:30 tot 23:00 servertijd, vaste opening (geen detectie uit tickvolume). Een dag is geldig met minstens 90% van de 390 minuutbars (zoals test R). Een minuutbar heet naar zijn begintijd.

**3.3 Periodes van 30 minuten (brackets).** 13 per sessie: 9:30-10:00 tot en met 15:30-16:00. Hoog, laag en slot per bracket uit de minuutbars.

**3.4 Value area uit tijd (TPO), beslissend.** Uit de vorige geldige sessie. Prijsrijen van 1 indexpunt. Elke bracket telt één keer op elke rij tussen zijn laag en hoog (een TPO). De rij met de meeste TPO's is de POC; bij gelijkspel de rij die het dichtst bij het midden van de dagrange ligt. Vanaf de POC wordt telkens de rij direct boven of direct onder de huidige value area toegevoegd, welke de meeste TPO's heeft; bij gelijkspel beide. Stoppen zodra de value area minstens 70% van alle TPO's bevat. VAH = bovenkant van de hoogste rij, VAL = onderkant van de laagste rij.

**3.5 Value area uit tickvolume, aanvullend.** Zelfde rijen en zelfde opbouw, maar elke minuutbar verdeelt zijn tickvolume gelijk over de rijen tussen zijn laag en hoog.

**3.6 Open buiten.** De open van de minuutbar van 9:30 ligt boven de VAH of onder de VAL van de vorige geldige sessie. Open boven: de regel kijkt naar een short richting VAL. Open onder: long richting VAH.

**3.7 Terug binnen (K1).** Twee opeenvolgende brackets van dezelfde sessie voldoen aan de definitie van "binnen" uit K1. De eerste bracket die meetelt mag de openingsbracket zijn. De setup is compleet bij het slot van de tweede bracket. Die moet uiterlijk om 15:30 sluiten (dus er blijft minstens 30 minuten over). Eén setup per dag, de eerste.

**3.8 Overkant al geraakt.** Raakt de koers de overkant al vóór de instap, dan geen trade die dag. Dit aantal rapporteer ik apart.

**3.9 Instap.** Op de open van de eerste minuutbar na het slot van de tweede bracket. Richting naar de overkant.

**3.10 Overkant gehaald (C1).** Het hoog (long) of laag (short) van een minuutbar vanaf de instapbar bereikt de overkant (VAH bij long, VAL bij short), uiterlijk in de laatste minuutbar van 15:59. Zonder stop. Dit is de kans uit de claim.

**3.11 Trade voor geld (C3, K2).** Doel = de overkant. Stop volgens K2. Uitstap op het doel, de stop, of op het slot van de minuutbar van 15:59. Raakt één minuutbar stop en doel samen, dan telt het als stop. Opent een bar al voorbij stop of doel, dan uitstap op die open. In de instapbar telt alleen de stop.

**3.12 Resultaat.** Per trade in punten en in basispunten van de instapkoers, netto na kosten. Daarnaast in R (netto punten gedeeld door de stopafstand), beschrijvend.

### Gemaakte keuzes (Nullius, 5 dec 2026): K1-A, K2-A, K3-A

Gekozen = beslissend. De niet gekozen variant wordt alleen aanvullend gerapporteerd en nooit na de run als reparatie gebruikt.

| | A | B | Gekozen en waarom |
|---|---|---|---|
| **K1 wat is "binnen"** | Een bracket telt als binnen als zijn range de value area raakt (minstens één TPO binnen). Zo staat het in het onderwijsmateriaal: "trade back inside ... for two consecutive 30-minute periods" | Een bracket telt als binnen als hij binnen de value area **sluit** (strenger) | **A (gekozen).** Het ligt het dichtst bij de tekst van de bron. B wordt aanvullend gerapporteerd; het andere testkanaal had ook een strengere versie (48,2%) |
| **K2 stop voor het geld (C3)** | Stop op het uiterste van de sessie vóór de instap, plus 1 punt (bij short het hoogste punt van de dag tot dan, bij long het laagste). Dat is de "mislukte uitbraak": wordt dat punt weer gehaald, dan klopt het idee niet meer | Geen stop: uit op de overkant of op het slot van 16:00 | **A (gekozen).** Een regel zonder stop is voor de meeste handelaren geen regel, en de bron noemt het buitenste punt van de dag als de plek waar het idee faalt [aanname: veel gebruikte uitleg, niet in de bron zelf]. B aanvullend; C1 is hoe dan ook zonder stop |
| **K3 beslissende controlegroep (C2)** | Null A, tweeling op een willekeurige dag: voor elke echte setup in P1 één toevalstrade op een willekeurige andere geldige dag van P1, op dezelfde tijd van de dag, richting met een eerlijke munt, doel en stop op dezelfde afstand als bij de echte setup, gemeten in veelvouden van de 14-daagse gemiddelde dagrange (ATR 14 op dagbasis). Zelfde slot om 16:00, zelfde kosten | Null B, zelfde dag: op dezelfde setupdag een instap op een willekeurig bracketslot (10:00 tot 15:30) waarop de koers binnen de value area staat, ongeacht de regel van twee periodes, zelfde richting en zelfde overkant als doel | **A (gekozen).** A geeft dezelfde afstand en dezelfde resterende tijd, dus het toetst of de setup meer oversteken geeft dan de beweeglijkheid alleen (zwakke plek 4). Muntworp is onze vaste nul voor indices. B toetst iets smallers (helpt de regel van twee periodes, gegeven een open buiten) en heeft een scheve afstand; B wordt aanvullend gerapporteerd |

## 4. De drie vaste regels

**Kosten.** Spread uit de SPREAD-kolom op de instapminuut (eenheid 0,01, in punten, zoals test R en S), plus 1 punt slippage per kant [geverifieerd, vaste methode test N, O, R, S]. Is de spread 0 of leeg, dan de mediane spread van dat kalenderjaar. Gevoeligheid: slippage 0, 1 en 2 keer, en zonder kosten. C1 (de kans) heeft geen kosten.

**Volgorde.** Pad per minuutbar vanaf de instap. Stop en doel in één bar telt als stop (3.11).

**Controlegroep.** 10.000 runs, seed 41. Beslissend volgens K3; de andere altijd aanvullend. Voor C2 vergelijk ik het aandeel dat de overkant (of bij Null A het doel op dezelfde afstand) haalt, zonder stop, zoals C1. Daarnaast, aanvullend, het gemiddelde netto resultaat met de stop van K2. Volgorde van kijken: eerst de controlegroep, dan de regel.

## 5. Periodes

| Run | Periode | Rol |
|---|---|---|
| P1 | 2 januari 2020 tot en met 5 november 2026 | Ongeveer de "7 years" van het andere testkanaal en onze vaste start voor intraday-tests. Beslissend |
| P0 | 2017 tot en met 2019 | Aanvullend: dezelfde regel ervóór [aanname: echte minuutdata op USTEC vanaf 2017, zoals test R aanvullend gebruikte; wordt in de datacontrole bevestigd] |
| P3 | per jaar | Verdeling, niet beslissend |

## 6. Wanneer is het idee dood (vooraf)

| Claim | Gefalsifieerd als |
|---|---|
| C1 | De bovengrens van het 95%-interval (Wilson) van het aandeel dat de overkant haalt ligt onder 80% |
| C2 | Dat aandeel ligt niet boven percentiel 95 van de beslissende controlegroep |
| C3 | De bovengrens van het 95%-interval (dagbootstrap) van het gemiddelde netto resultaat in basispunten ligt onder 0 |
| C4 | Geen oordeel; alleen naast elkaar gezet |

Onder 100 setups in P1: "onvoldoende setups" voor alle claims. Onder 100 in een deelgroep (long of short apart): die deelgroep "onvoldoende".

Valt een claim, dan geen reparatie: geen andere value area-percentages, rijgroottes, tijdvakken, filters of stops. Dat geldt ook voor de varianten die bij K1 tot K3 niet gekozen zijn. Blijven claims staan, dan schrijf ik "niet gefalsifieerd", met de beperkingen, en niet "werkt".

## 7. Wat ik rapporteer, ongeacht de uitkomst

- Aantal geldige dagen, dagen met een open buiten de value area, setups, dagen waarop de overkant al vóór de instap geraakt werd.
- C1: aandeel dat de overkant haalt met interval; long en short apart; per jaar; naast 80% en naast 44,4% en 48,2% van het andere testkanaal.
- C2: percentiel tegen Null A en Null B, met het gemiddelde aandeel in elke controlegroep.
- C3: winrate, gemiddeld netto resultaat in punten en basispunten met interval, profit factor, gemiddelde winst en verlies, de drie slippageniveaus en zonder kosten, langste verliesreeks, grootste daling van de opgetelde punten.
- Mediane breedte van de value area in punten tegenover de kosten.
- De varianten die bij K1, K2 en K3 niet gekozen zijn.
- Alles ook met de value area uit tickvolume (3.5), en die versie nog eens zonder april tot november 2026.
- P0 naast P1.

## 8. Zelftest en ruiscontrole vóór de echte data (vast)

**Zelftest** op handgemaakte dagen: een bekend profiel met een met de hand uitgerekende POC, VAH en VAL (TPO en volume); open boven, open onder, open binnen (geen setup); "binnen" volgens K1 A en B; overkant al geraakt vóór de instap; doel en stop in één bar; een setup die na 15:30 compleet wordt (geen trade).

**Ruiscontrole:** 24 nepmarkten van 1.500 handelsdagen met minuutbars (9:30 tot 16:00 plus een kleine nachtsprong), opgebouwd uit 60 stapjes per minuut, zonder trend en zonder enig effect, vaste spread van 1 punt, willekeurig tickvolume, beginkoers en jaarvolatiliteit als in test N, seed 7. Vereist: gemiddeld percentiel van C2 tegen de beslissende controlegroep tussen 35 en 65, hooguit 2 van 24 boven 95. Het aandeel dat op ruis de overkant haalt rapporteer ik ook: dat is wat de meetkunde alleen al geeft. Haalt het script de eisen niet, dan eerst de oorzaak zoeken en een nieuwe versie van dit document, vóór de echte data.

## 9. Volgende stap

1. Goedgekeurd door Nullius op 5 dec (K1-A, K2-A, K3-A). SHA-256 in `meetlog-value-area-80.md`; commit vóór het openen van de koersdata. EN-vertaling vóór publicatie (NL is bindend).
2. Script `value_area_80.py`: zelftest, ruiscontrole, datacontrole (alleen metadata), dan run 01.
3. Test W, video Null Test 29 [aanname: volgende vrije nummers volgens het logboek].
