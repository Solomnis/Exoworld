# OORDEEL HQ01 v0.9 — keurronde 2, regisseur 1 (2026-12-09)

Input: `INPUT_v09.md`, foto's `docs/orders/002/test_v09_A_*`, `test_v09_B_*` (en `B1_*`), `v09_pad_*`, `v09_route_straten.png`,
`v09_aankomst_lopend.jpg`, ter vergelijking `test_v07_a/b`, `test_v08_pad`, `veer_v0_oog`; `QUESTS.md` § HQ01,
`Test-Missie-HQ01.ps1`, `Run-Tests.ps1`, perf-rapporten `2026-12-09_1207/1220/1224/1229`, `OORDEEL_v08.md`.
Orderbon en commits niet gelezen.

## Uitslag: **NIET AF**

| # | Score | Waarom (bewijs) | t.o.v. v0.8 |
|---|---|---|---|
| T1 | **2** | A_00/B_00: start op de stoep, Berend staat midden in beeld; opdracht staat in het log. (Hadem 1535 wordt nog steeds nergens getoond.) | gelijk |
| T2 | **2** | Betalen bewezen (missietest deel 5: stuiver 10 -> 9, `TolBetaald_Dijkpoort = 1`, ook na laden), uitstel bewezen (deel 2, run B). Op A_02/B_03 staat wel geen tolgaarder of Gerlach in beeld. | beter (1 -> 2) |
| T3 | **2** | Dijk (A) en kade (B) allebei echt gelopen (777 m / 820 m, botsing aan); touw in de tas 3/3; markt is nu een echte markt (A_03, B_04) i.p.v. de kale keienvlakte van v07_a 4-6. | beter (1 -> 2) |
| T4 | **1** | Zelf roeien, Berend laten roeien en overgeven staan groen in het log (deel 4), maar alles via `ew.Ferry`-testcommando's, nooit met toetsen; op A_05/B_06 staan twee figuren stil op een grijze plaat in open water: geen roeien te zien. | beter (score gelijk) |
| T5 | **1** | Missen -> opnieuw bij vastgrijpen staat in het log (deel 5), maar ook via testcommando; A_06/B_07 tonen geen touw, geen golf, geen knop-hint (v07_b "9 golf" had nog "[E] Vasthouden Touw"); stap 5 duurt 0,0 min. | gelijk |
| T6 | **2** | `Verhaal.HQ = 1` voor en na laden (2/2), touw en tolvlag blijven; run A en B laden goed. Zwak: de "slaapplek" is een grijze schaakbordmuur zonder deur (A_07 = B_08, speler met de neus tegen de muur). | beter (1 -> 2) |
| T7 | **1** | Ophalen werkt (deel 3, stap 2 en 4; run B 562 m), maar Berend is er niet: alleen zijn stem, en je wordt bij de brug van de Dijkpoort neergezet (B_02), niet bij hem. Echte 360 s nooit gelopen (15/20 s testwaarde). "Nergens vast te lopen" alleen op de route bewezen; de eerste start van een nieuwe build hangt ~20 min. | beter (score gelijk) |
| T8 | **2** | 33/33 groen, beide tolkeuzes, faalpaden, laden; gekoppeld in `Run-Tests.ps1`, wel alleen met `-Missie` (niet in de pre-push hook). | beter (1 -> 2) |
| T9 | **2** | Geen gevecht of kracht nodig in run A of B. | gelijk |
| T10 | **1** | Laagste 10 s-venster 31-33 fps (gehaald zoals de eis schrijft), maar 1%-low 21-24 fps in alle vier rapporten, p99 42-47 ms, haperingen 1,28 s en 1,46 s (1207, 1220), plus de ~20 min hang bij eerste start. Twijfel = 1. | beter (0 -> 1) |

## Spelerseisen (run A / run B)
- **S1** niet bewezen — 0,2 / 0,2 min (doel 1-1,5). Berend staat in beeld (gehaald), maar praten ging via testcommando: rondkijken en lezen zijn niet gemeten.
- **S2** niet gehaald — 3,3 / 3,9 min (doel 1-2). Uitstel werkt (B), maar de stap is te lang.
- **S3** niet bewezen — 0,5 / 0,5 min (doel 2-3). Touwslager op een vaste plek niet aangetoond: op A_03 staat geen verkoper in beeld, B_04 is een andere plek (een pottenkraam, geen touw te zien).
- **S4** niet gehaald — 4,0 / 4,6 min (doel 1-2). Uitweg uit de proef bestaat (Berend neemt over), maar het tempo klopt niet.
- **S5** niet gehaald — 0,0 / 0,0 min (doel 0,5-1). De golf is niet te voelen; herstart bij vastgrijpen werkt wel in het log.
- **S6** gehaald — 0,4 / 0,4 min; stand en `Verhaal.HQ = 1` blijven na laden.
- Totaal 9,1 / 10,4 min valt binnen 8-12 min, maar zonder leestijd van de gesprekken.

## Verbeteringen in volgorde van belang
1. **De golf en de vaart zichtbaar en voelbaar maken** (T4, T5, S5): schuit als vorm met riemen/touw, golf die de plaat kantelt of het water optilt, knop-hint en ondertitel in beeld; stap 5 >= 0,5 min.
2. **Speeltest met echte toetsen** voor praten, roeien en vastgrijpen (geen `ew.Ferry`/`ew.Talk`), met ondertitels in de foto's (T4, T5, S1).
3. **Tempo per stap:** stapgrenzen van de meting gelijk aan S1-S6 (lopen naar de markt hoort bij S3, terugweg bij S4?), dan stap 2 en 4 inkorten of de doeltijden eerlijk herzien (S2, S4).
4. **Berend haalt je echt op** (T7): Berend in beeld bij het neerzetten, of je komt bij Berend uit; één keer met de echte 360 s lopen.
5. **Haperingen en eerste start** (T10, T7): 1,3-1,5 s haperingen bij de stad en de ~20 min hang bij de eerste start weg; 1%-low >= 30 als doel.
6. **Touwslager en touw in beeld** (S3): vaste kraam met touw, foto vanaf dezelfde plek in A en B.
7. Kleiner: riet nog op het pad (`v09_pad_gras_b`), Berend en touwslager hetzelfde model in een moderne hoodie (A_05, B_04), slaapplek als muur zonder deur (A_07), poortwachter/tolgaarder niet in beeld (A_02, B_03).

## Zwaktes in de maatstaf (niet veranderd)
- De T-eisen laten bewijs met testcommando's toe; geen eis dat een speler het met toetsen kan.
- De stapgrenzen van de speeltest vallen niet samen met S1-S6, dus de tijden per S zijn niet eerlijk te vergelijken.
- T10 meet het laagste 10 s-venster: dat verbergt 1%-low en haperingen > 1 s; de eerste-start-hang valt buiten alle eisen.
- Geen eis op zichtbare terugkoppeling (ondertitel, knop-hint, touw in beeld); de foto's van v0.9 tonen minder dan die van v0.7.
- "Berend haalt je op" is niet omschreven (zwart beeld + stem telt nu mee).
- Tempo telt geen leestijd van gesprekken; één meet-PC (RTX 2070 Super).
