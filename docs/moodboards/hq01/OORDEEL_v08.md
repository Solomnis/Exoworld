# OORDEEL HQ01 v0.8 — keurronde 1 (2026-12-08)

Order 002 (HQ01 speelbaar, simpele vormen). Maatstaf: testeisen T1-T10 + spelerseisen S1-S6 op de bon.
Twee verse regisseurs, zelfde input (testeisen, spelerseisen, missietest v0.8 GROEN 21:46, tempo-rekensom v0.7,
foto's `docs/orders/002/test_v07_*.jpg`, `test_v08_pad.jpg`, `veer_v0_oog.jpg`; geen bouwverslag). Geen vorige gekeurde
versie: geen vergelijking.

## Uitslag: **NIET AF** (keurronde 1 van max. 3 voor de stopregel)
| # | R1 | R2 | Uitslag | Kern |
|---|---|---|---|---|
| T1 | 2 | 2 | **2** | start bij de stoep, Berend in beeld met opdracht |
| T2 | 1 | 1 | **1** | uitstel werkt; betalen (`TolBetaald_Dijkpoort = 1`) niet doorlopen |
| T3 | 1 | 1 | **1** | touw halen werkt; terugweg via dijk én kade niet gelopen; v0.7 eindigde in de gracht |
| T4 | 1 | 1 | **1** | alleen Berend roeit; QUESTS stap 4 "roei een rustig stukje" ontbreekt (Berend = keuze, geen vervanging) |
| T5 | 1 | 1 | **1** | vasthouden werkt; mislukken -> opnieuw bij vastgrijpen niet getest |
| T6 | 1 | 1 | **1** | opslaan/laden ok; `Verhaal.HQ = 1` en touw in bezit niet in de uitvoer |
| T7 | 1 | 1 | **1** | alleen hulpzin bij stilstaan; "te lang weg" niet getest; route niet gelopen |
| T8 | 1 | 1 | **1** | één tolkeuze; niet aangetoond in `Run-Tests.ps1` |
| T9 | 2 | 2 | **2** | geen gevecht/krachten nodig |
| T10 | 0 | 0 | **0** | fps niet gemeten |

Spelerseisen (beide): S1 gehaald · S2 niet (2,4 min lopen > 1-2 min, pad niet getest, riet op het pad) · S3 niet
bewezen (stad/markt kale vlakte op v07_a 4-6, kade niet gelopen) · S4 niet (geen roeiproef, geen keuze) · S5 niet
bewezen · S6 gehaald (bewijs `Verhaal.HQ` zwak). Totaaltempo op v0.8 niet gemeten.

## Over de maatstaf (beide regisseurs)
T4 te ruim door "of"; T7 zonder getal en zonder looptest; T8 zonder faalpaden; tempo in geen enkele T-eis; T10 zonder
route/meetvorm. R1: de QUESTS-keuze "eerlijk praten of wegkijken" (Berend over het veer) ontbreekt in de eisen.
Strenger maken mag; de hoofdsessie neemt deze punten mee als BOUW-werk (geen versoepeling).

## Verbeteringen in volgorde (samengevoegd)
1. **Route lopen, met stopwatch:** stoep -> poort -> markt -> terug via dijk én kade; geen val in het water; riet en gras
   van het pad; stad en markt zichtbaar bij aankomst (T3, T7, S2, S3).
2. **Te lang weg (> 6 min van de route) = Berend haalt je echt op**, met test (T7).
3. **Rustige roeiproef + keuze "Berend laten roeien"**, beide getest (T4, S4).
4. **Missietest uitbreiden:** tol betalen (vlag = 1), golf mislukt -> opnieuw bij vastgrijpen, te lang weg,
   `Verhaal.HQ` en touw vóór/na laden in de uitvoer; opnemen in `Run-Tests.ps1` (T2, T5, T6, T8).
5. **Run-PerfBaseline op de route**, min. >= 30 fps (T10).
6. **Speeltest v0.9 met tijd per stap** en foto's van de aangeklede Berend en touwslager.
7. Keuze "eerlijk praten / wegkijken" bij Berend (QUESTS) in het gesprek.

---
## Regisseur 1 (volledig)
Scores en redenen zoals hierboven. Extra: T1 graag één beeld vanuit "Nieuw spel" (niet PIE); T6 touw in de inventaris
met naam; S2 "riet staat midden op het pad, paaltjes zijn het enige houvast" (test_v08_pad); S3 "kale keienvlakte zonder
gebouwen" in "4 in de stad" en "5/6 markt" (test_v07_a); verbetering 8: keuze eerlijk praten/wegkijken als extra eis aan
de klant voorleggen.

## Regisseur 2 (volledig)
Scores en redenen zoals hierboven. Extra: T1 datum/plek "Hadem 1535" wordt nergens getoond of gemeten; voorstel
"T11: gemeten speeltijd per stap binnen de doeltijd"; T10 moet route, meetvorm (minimum of 1%-low) en machine noemen;
T5 eist geen meting van de herstart.
