# Input REGISSEUR keurronde 2 — HQ01 v0.9 (2026-12-09)

Alleen eisen, metingen en beelden. Geen bouwverslag, geen scores van de maker.

## Testeisen (0 / 1 / 2)
| # | Eis | Score |
|---|---|---|
| T1 | Nieuw spel start bij de veerstoep (Hadem 1535); Berend geeft de opdracht | |
| T2 | Tol: betalen (`TolBetaald_Dijkpoort = 1`) of Gerlach om uitstel vragen; beide werken | |
| T3 | Touw halen op de markt; terug via dijk of kade | |
| T4 | Roeien: eenvoudige proef met rustige stand, of Berend laten roeien | |
| T5 | De golf: touw vasthouden; mislukt = opnieuw bij het vastgrijpen | |
| T6 | Einde: touw + slaapplek, `Verhaal.HQ = 1`, opslaan en laden behoudt de stand | |
| T7 | Falen: te lang weg = Berend haalt je op; nergens vast te lopen | |
| T8 | Automatische test (`Exoworld.Quest.HQ01`) doorloopt alle stappen en beide tolkeuzes, groen in `Run-Tests.ps1` | |
| T9 | Volledig zonder gevecht en zonder krachten speelbaar | |
| T10 | Fps >= 30 op de route (Run-PerfBaseline) | |


**Spelerseisen (tempo per stap, doel ~8-12 min totaal bij rustig spelen):**
| Stap | Wat de speler doet | Doeltijd | Mag niet |
|---|---|---|---|
| S1 | Start bij de veerstoep, rondkijken, Berend aanspreken (opdracht: touw vóór de avond) | 1-1,5 min | zoeken waar Berend is (hij staat in beeld bij de start) |
| S2 | Naar de Dijkpoort; tol betalen of Gerlach om uitstel vragen | 1-2 min | vastlopen zonder geld: uitstel werkt altijd |
| S3 | Touw kopen of halen op de markt; terug via dijk of kade (beide lopen) | 2-3 min | touw niet te vinden: verkoper staat op een vaste plek, doel zichtbaar |
| S4 | Terug bij Berend; roeien: rustige proef of Berend laten roeien | 1-2 min | falen in de proef zonder uitweg |
| S5 | De golf: touw vasthouden; mislukt = opnieuw vanaf het vastgrijpen | 0,5-1 min | opnieuw vanaf het begin van de quest |
| S6 | Einde: touw + slaapplek, `Verhaal.HQ = 1`, opgeslagen | < 0,5 min | stand kwijt na laden |
Altijd: te lang weg (bijv. > 6 min speltijd van de route af) = Berend haalt je op (T7); nergens een dood punt.


## Metingen v0.9 (verpakte build `E:/Builds/Exoworld_2026-12-09`, Development, DoelPC = RTX-klasse 16 GB RAM)
- `Run-Tests.ps1`: 11/11 groen (laatste 13:13). Missietest `Tools/Scripts/Test-Missie-HQ01.ps1` deel 1-6: 33/33 groen
  (gameplay-doorloop, ophalen, roeiproef zelf + Berend laten roeien, golf mislukt -> opnieuw bij vastgrijpen, tol betalen
  + touw in de tas + feiten voor/na laden, keuze eerlijk/wegkijken). Script: `Tools/Scripts/Test-Missie-HQ01.ps1`.
- Looptest (speler loopt de route stuk voor stuk, botsing en hellingen echt): veerpad heen/terug 777 m, ~2,9 min;
  kade heen/terug 820 m, ~3,0 min; alle stukken gehaald.
- Fps (T10), 2560x1440, laagste 10 s-venster / gemiddeld: veerpad heen (eerste rit na een nieuwe build) 32 / 45;
  veerpad terug 31 / 44; kade heen 33 / 47; kade terug 31 / 46. Haperingen > 1 s: 2 bij binnenkomen stad (heen), 1 bij
  de start in de stad (terug). Rapporten: `docs/perf/2026-12-09_1207_*`, `_1220_*`, `_1224_*`, `_1229_*`.
  Eerste start na een nieuwe build: het spel hangt lang op het eerste beeld (gemeten ~20 min; tweede start normaal).

## Speeltest v0.9 (TEST, verpakte build, `Tools/Scripts/Speeltest-HQ01.ps1`)
Lopen echt; praten en veer via testcommando's (geen toetsaanslagen). 3 s stil tussen de loopstukken.
Run A (tol betalen, terug veerpad, eerlijk): stap 1 0,2 min · 2 3,3 · 3 0,5 · 4 4,0 · 5 0,0 · 6 0,4 = **9,1 min**; klaar,
opslaan/laden behoudt stap 7 en Verhaal.HQ = 1. Foto's `docs/orders/002/test_v09_A_00..07_*.jpg`.
Run B (weglopen -> opgehaald, uitstel bij Gerlach, terug langs de kade, wegkijken): 0,2 · 3,9 · 0,5 · 4,6 · 0,0 · 0,4 =
**10,4 min**; ophalen na 20 s (testwaarde) bij 562 m weg: speler staat bij de brug, Berend alleen als stem; klaar,
opslaan/laden goed. Foto's `docs/orders/002/test_v09_B_00..08_*.jpg` (en een mislukte eerste B: `test_v09_B1_*`).
Ondertitels uit het log (A/B): Berend opdracht; Poortwachter "Eerst het weggeld bij de tolgaarder"; Tolgaarder "Een
stuiver weggeld, dank u"; Gerlach "het weggeld betaalt gij op de terugweg"; Touwslager "Hier, twaalf vadem hennep";
hulpzin "Berend wacht bij de schuit. Het wordt al donker."; wegkijken: "... Kijk maar naar het water."

## Vorige gekeurde versie (v0.8, keurronde 1: NIET AF)
Oordeel: `docs/moodboards/hq01/OORDEEL_v08.md`. Foto's v0.7/v0.8: `docs/orders/002/test_v07_*.jpg`, `test_v08_pad.jpg`,
`veer_v0_oog.jpg`. Extra beelden v0.9 van het pad: `docs/orders/002/v09_pad_gras_a.jpg`, `v09_pad_gras_b.jpg`,
`v09_route_straten.png`.
Bronnen voor de bedoeling: `docs/design/verhaal/QUESTS.md` § HQ01, `docs/design/verhaal/SCRIPT.md`.
