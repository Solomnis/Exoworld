# OORDEEL HQ01 v0.9 — keurronde 2, regisseur (vers) — 2026-12-09

Input: `INPUT_v09.md`, foto's `docs/orders/002/test_v09_A_*`, `test_v09_B_*` (en `B1_*`), `v09_pad_gras_a/b`,
`v09_route_straten.png`, ter vergelijking `test_v07_a/b`, `test_v08_pad`; `QUESTS.md` § HQ01; `Speeltest-HQ01.ps1`,
`Test-Missie-HQ01.ps1`, `Run-Tests.ps1`; perf-rapporten `docs/perf/2026-12-09_12*`. Geen orderbon, geen commits.

Maatstaf: order "speelbaar met simpele vormen". Ik keur functie op bewijs (log/test) én of de foto dat bewijs niet
tegenspreekt. Grijze blokken mogen; een ding dat de speler moet vastpakken of zien, moet er als vorm wél zijn.

## Uitslag: **NIET AF**

| # | Score | v0.8 → v0.9 | Waarom (bewijs) |
|---|---|---|---|
| T1 | 2 | gelijk | A_00/B_00: start bij de stoep, Berend midden in beeld; opdracht in het log. "Hadem 1535" nog nergens in beeld. |
| T2 | 2 | beter | Betalen bewezen (missietest deel 5: stuiver 10→9, `TolBetaald_Dijkpoort = 1` voor en na laden); uitstel in run B (Gerlach-zin in log). |
| T3 | 1 | beter (zelfde score) | Dijk én kade nu echt gelopen (777 m / 820 m), maar A_03 "touwslager" toont géén verkoper binnen bereik en toch lukt het gesprek: `ew.Talk` slaat de afstand over; op B_04 ligt nergens touw. |
| T4 | 2 | beter | Missietest deel 4: zelf roeien (10 slagen), Berend neemt over na stilstaan, overgeven met knop; geen variant kan mislukken. Platte plaat als schuit (A_05/B_06) is als simpele vorm aanvaardbaar. |
| T5 | 1 | beter (zelfde score) | Missen → opnieuw bij vastgrijpen staat in het log (deel 5), maar A_06/B_07 tonen vlak water, geen golf en geen touw; in B_07 staat Berend dwars door de speler; stap duurt 0,0 min. |
| T6 | 2 | beter | `Verhaal.HQ = 1` voor en na laden (2/2), touw in de tas 3/3. Zwak: de "slaapplek" is een grijze dambordmuur in een veld bij vol daglicht (A_07/B_08, identiek aan v07_b nr. 12). |
| T7 | 1 | beter (zelfde score) | Ophalen werkt alleen met testwaarde 20 s/15 s; de echte waarde (~6 min) nooit gedraaid. B_02: speler wordt bij de brug neergezet, Berend is alleen een stem — dat is "teruggezet", niet "Berend haalt je op". Eerste B-run (B1) mislukte. |
| T8 | 1 | beter (zelfde score) | Inhoud goed (33/33, beide tolkeuzes, faalpaden), maar een test `Exoworld.Quest.HQ01` bestaat niet (grep: 0 treffers); de missietest draait alleen met `Run-Tests.ps1 -Missie` en is los van de 11/11 gemeld. |
| T9 | 2 | gelijk | Geen gevecht of kracht nodig in run A of B. |
| T10 | 1 | beter (0→1) | Laagste 10 s-venster 31-33 fps (≥ 30), maar 1%-low 21-24 fps, p95-frame 33-38 ms (onder 30 fps), pieken 0,4-1,5 s (max 1464 ms) en de eerste start hangt ~20 min. Veer/golf niet gemeten. |

Telling: 2 = 5 (T1, T2, T4, T6, T9) · 1 = 5 (T3, T5, T7, T8, T10) · 0 = geen.

## Spelerseisen (speeltest A 9,1 min / B 10,4 min; doel 8-12)
- **S1** niet bewezen — 0,2 / 0,2 min (doel 1-1,5); Berend wel in beeld (A_00), maar het script kijkt niet rond.
- **S2** niet gehaald — 3,3 / 3,9 min (doel 1-2); uitstel werkt (B).
- **S3** niet gehaald — 0,5 / 0,5 min (terugweg zit in stap 4); "doel zichtbaar" faalt: geen touw op de kraam (B_04), verkoper niet in beeld (A_03), verkoper is een kloon van Berend.
- **S4** niet bewezen — 4,0 / 4,6 min (doel 1-2, terugloop zit erin); in de speeltest niet zelf geroeid, alleen headless.
- **S5** niet gehaald — 0,0 / 0,0 min (doel 0,5-1); één commando, niets te zien.
- **S6** gehaald — 0,4 / 0,4 min; opslaan/laden behoudt stap 7 en `Verhaal.HQ = 1`.

Het totaal valt binnen 8-12 min, maar met praten via `ew.Talk` (geen leestijd), geen rondkijken, golf 0 s en 3 s
pauze tussen de loopstukken: het is geen spelerstijd.

## Verbeteringen in volgorde van belang
1. **Eerste start ~20 min op het eerste beeld** wegwerken (een nieuwe speler denkt dat het spel vastzit), en de pieken > 1 s bij het binnenkomen van de stad.
2. **Golf en touw zichtbaar** (simpele vorm mag: golf die de schuit tilt, een touw om vast te pakken), vasthouden als echte toetsactie van 0,5-1 min; Berend niet door de speler (B_07).
3. **Touwslager leesbaar:** touw op de kraam, eigen uiterlijk, praten alleen binnen bereik; speeltest moet echt naar hem toe lopen (A_03).
4. **Ophalen:** Berend staat er echt (niet alleen stem); één keer met de echte tijd (~6 min) testen.
5. **Speeltest met echte invoer** (praten, roeien, vastpakken via toetsen), stapgrenzen gelijk aan S1-S6, zelf roeien in de speeltest, geen kunstmatige pauzes.
6. **S2 tempo** (3,3-3,9 min tegen 1-2): route of poortgesprek inkorten, of de doeltijd aan de klant voorleggen.
7. **T8:** de test zoals genoemd maken of de eis hernoemen, en één resultaat van `Run-Tests.ps1 -Missie` melden.
8. **T10:** 1%-low en p95 meerapporteren en verbeteren; ook veer en golf meten.
9. **Slaapplek en avond:** een herkenbare (simpele) hut met deur, en avondlicht dat past bij "Het wordt al donker" (alle foto's: vol daglicht).

## Zwaktes in de maatstaf (niet veranderd)
- T-eisen vragen geen **zichtbare** vorm voor touw, golf, schuit of slaapplek; zo kan T5/T6 "werken" zonder dat er iets te zien is.
- Spelerstijden worden gemeten met testcommando's en pauzes; stapgrenzen in het script passen niet bij S3/S4.
- T10 noemt geen meetvorm; het 10 s-venster verbergt 1%-low en pieken; de 20 min-hang valt onder geen enkele eis.
- T7 noemt "> 6 min" maar eist geen test met die waarde; "Berend haalt je op" is niet gedefinieerd (verplaatsen of verschijnen).
- T8 noemt een testnaam die niet bestaat; "groen in Run-Tests.ps1" is dubbelzinnig (met of zonder `-Missie`).
- S2 (1-2 min) botst met de eigen route: alleen al heen lopen is ~1,5 min.
