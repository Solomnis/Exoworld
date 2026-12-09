# OORDEEL HQ01 v0.9 — keurronde 2 (2026-12-09)

Order 002 (HQ01 speelbaar, simpele vormen). Maatstaf: T1-T10 + S1-S6 (bon). Input: `INPUT_v09.md` (geen bouwverslag).
Twee verse regisseurs (`OORDEEL_v09_R1.md`, `OORDEEL_v09_R2.md`); verschil op T3, T4, T8 -> derde verse regisseur
(`OORDEEL_v09_R3.md`) besliste alleen die punten.

## Uitslag: **NIET AF** (keurronde 2 van max. 3 voor de stopregel)
| # | R1 | R2 | R3 | Uitslag | t.o.v. v0.8 | Kern |
|---|---|---|---|---|---|---|
| T1 | 2 | 2 | - | **2** | gelijk | start op de stoep, Berend in beeld |
| T2 | 2 | 2 | - | **2** | beter (1) | betalen (10 -> 9, vlag 1) en uitstel beide bewezen |
| T3 | 2 | 1 | 2 | **2** | beter (1) | dijk en kade echt gelopen, touw in de tas; touw op de kraam slecht herkenbaar (-> S3) |
| T4 | 1 | 2 | 1 | **1** | gelijk | zelf roeien alleen headless bewezen; in beide speeltests roeide Berend; geen riemen/hint in beeld |
| T5 | 1 | 1 | - | **1** | gelijk | faalpad in het log; geen golf, touw of knop-hint in beeld; stap 0,0 min |
| T6 | 2 | 2 | - | **2** | beter (1) | Verhaal.HQ = 1 en touw blijven na laden; slaapplek = grijze muur |
| T7 | 1 | 1 | - | **1** | gelijk | ophalen werkt, maar Berend alleen als stem, speler neergezet bij de brug; alleen met 20 s getest |
| T8 | 2 | 1 | 1 | **1** | gelijk | 33 controles groen, maar `Exoworld.Quest.HQ01` bestaat niet; missietest alleen met `-Missie`, geen gemelde groene run zo |
| T9 | 2 | 2 | - | **2** | gelijk | geen gevecht of krachten |
| T10 | 1 | 1 | - | **1** | beter (0) | venster 31-33, maar 1%-low 21-24, pieken tot 1,5 s, eerste start hangt ~20 min |

Spelerseisen: S1 niet bewezen (praten via testcommando) · S2 **niet gehaald** (3,3/3,9 min; V21) · S3 niet gehaald /
niet bewezen (touw op de kraam niet te herkennen) · S4 niet gehaald / niet bewezen (4,0/4,6 min, stapgrenzen wijken af;
niet zelf geroeid) · S5 niet gehaald (0,0 min, niets te zien) · S6 gehaald (0,4 min). Totaal 9,1 / 10,4 min (geen leestijd).

## Verbeteringen (samengevoegd, belangrijkste eerst)
1. **Golf en vaart zichtbaar en voelbaar:** schuit met riemen, touw, golf in beeld, knop-hint "[E] Vasthouden", vasthouden
   als echte toetsactie (T5, S5); zelf roeien met hint in beeld (T4).
2. **Speeltest met echte invoer** (toetsen, niet `ew.Talk`/`ew.Ferry`) en stapgrenzen gelijk aan S1-S6; leestijd mee.
3. **T8:** een echte automatische test `Exoworld.Quest.HQ01` (of de missietest standaard in `Run-Tests.ps1`), één
   gemelde groene run; uitstel bij Gerlach direct gecontroleerd.
4. **Ophalen:** Berend echt in beeld (hij komt of je komt bij hem uit); één test met de echte tijd (~6 min) (T7).
5. **Touwslager leesbaar:** herkenbare rol touw op de kraam, eigen uiterlijk (geen moderne hoodie), praten alleen binnen
   bereik (S3).
6. **Prestatie:** haperingen 1-1,5 s en de hang bij de eerste start (T10).
7. S2/S4-tempo: wacht op V21 (niet versoepelen). Klein: riet op het pad, hoodie bij Berend.

## Over de maatstaf (regisseurs)
Testcommando's tellen nu als bewijs; stapgrenzen van de speeltest vallen niet samen met S1-S6; T10 zonder 1%-low/haperingen
en zonder de opstarthang; geen eis voor zichtbare vorm/terugkoppeling (touw, golf, slaapplek); "Berend haalt je op" niet
omschreven; T8 noemt een testnaam die niet bestaat; S2 (1-2 min) botst met de route (alleen heen al ~1,5-2,9 min).
Strenger maken mag; de hoofdsessie neemt deze mee als BOUW-werk (geen versoepeling).
