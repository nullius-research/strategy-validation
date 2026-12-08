# Hypothese: 9:30-kaars opening range met retest (test R2), versie 2.0

Datum: 8 december 2026 (avond) · Bron: dezelfde twee video's als v1 (`claim-bron.md`, privé) · Status: **versie 2.0, goedgekeurd door Nullius op 8 december 2026 (K1 A, K2 A, K3 A, K4 A). Uitkomsten van v2 nog niet bekeken: vóór dit document zijn alleen aantallen geteld (`tel_v2.py`, `tel_v2b.py`), zonder koersen na de instap.**

Legenda: **[geverifieerd]** = zelf gecontroleerd of berekend · **[aanname]** = niet zelf gecontroleerd, of een keuze in de meting

## 0. Waarom een tweede versie

v1 (1.1, gemeten 8 dec) is gefalsifieerd op C1-C3 en blijft staan. Na de run zag Nullius in de video dat de retest pas komt nadat de koers eerst wegloopt van de lijn. v1 eiste dat niet: bij 48,9% van de v1-trades kwam de "retest" op de minuut direct na de uitbraak [geverifieerd, `retest_vorm.txt`]. Ook bleef in v1 na een vervallen kant de andere kant open, terwijl de video de richting laat bepalen door de eerste close buiten de range. v2 meet de regel zoals de video hem tekent (schermbeelden "Step 2" en "Step 3", video 1). Dit is een nieuwe meting met een nieuwe datum, geen reparatie: v1 wordt met v2 gepubliceerd.

## 1. Claim en toetsbare claims

Gelijk aan v1: 1.306 trades, 773 winst (59,2%), profit factor 4,15.

| # | Claim | Toetsbaar als |
|---|---|---|
| C1 | 59,2% wint | Winrate met 95%-interval (Wilson) |
| C2 | Profit factor 4,15 | Netto profit factor met 95%-interval (bootstrap per trade) |
| C3 | Uitbraak plus retest kiest richting en moment beter dan toeval | Gemiddeld netto R tegen Null A en Null B |

## 2. De regel (vast)

1. **Range:** high en low van de minuutbars 9:30 tot en met 9:34 New Yorkse tijd (16:30 server). Dag geldig met minstens 90% van 390 bars.
2. **Richting:** de eerste minuutbar vanaf 9:35 die sluit boven de range-high (long) of onder de range-low (short). De andere kant telt die dag niet meer.
3. **Loskomen (K1 A):** daarna moet minstens één hele minuutbar volledig voorbij de lijn liggen (long: low > range-high; short: high < range-low). De uitbraakbar zelf telt mee als hij al volledig voorbij de lijn ligt.
4. **Retest (K2 A):** de eerste bar daarna die de lijn raakt (long: low ≤ range-high) en weer buiten de range sluit (long: slot > range-high). Geen kleureis.
5. **Einde van de dag zonder trade:** sluit een bar vóór de retest terug in de range (long: slot < range-high), dan geen trade die dag. Signaalbar na 10:29: geen trade.
6. **Instap:** open van de volgende minuut (uiterlijk 10:30).
7. **Stop:** 0,01 voorbij de wick van de retestkaars (long: low - 0,01; short: high + 0,01). Instap op of voorbij de stop: geen trade (gemeld).
8. **Doel (K3 A):** het dagextreem tot en met de retestkaars (long: hoogste high vanaf 9:30; short: laagste low) als dat minstens 2R van de instap ligt, anders 2R.
9. **Slot:** stop, doel, of het slot van de bar van 10:59 (11:00).
10. **R:** afstand instap tot stop vóór kosten; resultaat netto in R.

## 3. Vaste regels

**Kosten.** Spread op de instapminuut plus slippage per kant: 0,25 punt US500, 1 punt USTEC. Spread 0 of leeg: mediane spread van dat jaar; heeft een jaar geen spread (US500 2017), dan de mediaan van het eerstvolgende jaar met spread. Gevoeligheid 0x en 2x slippage, en zonder kosten.

**Volgorde.** Minuut voor minuut; in de instapbar alleen de stop; stop en doel in één bar: stop.

**Controlegroep (eerst bekijken).**
- Null A: zelfde dag, instapminuut, stop- en doelafstand en kosten; richting per muntworp. 10.000 runs, seed 31.
- Null B: zelfde dag, willekeurige instapminuut 9:37 tot en met 10:30, richting per muntworp, stop- en doelafstand van de echte trade, slot 11:00, kosten met de spread van die minuut. 10.000 runs, seed 32.

## 4. Ruiscontrole vóór de echte data

Zoals v1: 24 nepmarkten van 1.500 dagen, 60 stappen per minuut, spread 1 punt, slippage 0,25, seed 7, 2.000 runs per set. Vereist: gemiddeld percentiel tegen Null A en Null B tussen 35 en 65, hooguit 2 van 24 boven 95.

## 5. Data en periodes (K4 A)

US500 M1 en USTEC M1, zelfde bestanden als v1 (export tot 27 nov 2026).

| Run | Periode | Rol |
|---|---|---|
| **PV2** | 1 jan 2017 tot de laatste dag (US500) | **Beslissend** |
| P1 | 2 jan 2020 tot 13 dec 2024 | Apart gemeld, naast v1 |
| P3 / P0 / P2 | 2017-2019 / 16 dec 2024 - 15 dec 2025 / daarna | Beschrijvend |
| USTEC | 2017 tot de laatste dag | Aanvullend |
| K1 B, K1 C | loskomen 0,5x en 1x range | Aanvullend |

Verwacht aantal (geteld, zonder uitkomst): US500 598 trades in PV2, 330 in P1 [geverifieerd, `tel_v2b.txt`].

## 6. Wanneer is het idee dood (vooraf, in PV2)

| Claim | Gefalsifieerd als |
|---|---|
| C1 | Bovengrens 95%-interval winrate < 59,2% |
| C2 | Bovengrens 95%-interval netto profit factor < 4,15 |
| C3 | Gemiddeld netto R niet boven percentiel 95 van Null A, of niet boven percentiel 95 van Null B |

Onder 100 trades: onvoldoende. Na de run verandert niets; blijft een claim staan, dan "niet gefalsifieerd in deze meting".

## 7. Rapportage

Trechter (geldige dagen, met richting, losgekomen, retest, geldige stop, trades), winrate, netto R, PF met intervallen, aandeel stop/doel/tijd, aandeel doel = dagextreem, mediane stop en kosten in R, percentielen, per periode en per jaar, kostengevoeligheid, USTEC, K1 B en C. Naast v1 in één tabel.
