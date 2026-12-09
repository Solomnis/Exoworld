# OPLEVERING — laat de klant het resultaat en het verbruik zien

## Doel
De klant ziet wat er af is, wat het kostte, en kan zelf spelen.

## Binnen
Bon met alle punten 2 (of testeisen gehaald), of AF door de stopregel (`werkwijze/WERKWIJZE.md` §4); `KOSTEN.md`.

## Stappen
1. Kort verslag aan de klant: wat er af is, één overzichtsbeeld of video, scores per punt, verbruik (uit `KOSTEN.md`). **AF door de stopregel:** dat
   noemen, met de reden (regel in DECISIONS) en welke open punten naar `docs/VERFIJNEN.md` gingen.
2. Bon op AF, `KOSTEN.md` bijgewerkt, `docs/STATUS.md` en `docs/SESSION_LOG.md` bijgewerkt, commit + push.
3. **Wekelijks een speelbare build** (Development, Win64) in `Saved/Builds/<datum>/` (niet in git), met een korte
   speelinstructie: waar beginnen, wat is nieuw, wat is bekend kapot.
4. Vraag de klant zelf te spelen; zijn reactie komt in `vragen/` of `Saved/Feedback/` en gaat naar VOORBEREIDING.

## Uit
Bon AF, verslag, (wekelijks) build. Daarna kiest VOORBEREIDING de volgende order.

## Mag NIET
Iets opleveren zonder dat TEST (controle en waar nodig speeltest) en waar nodig REGISSEUR goedkeurde; verbruik schatten zonder bron.

## Volgende
VOORBEREIDING.

## Weekbuilds (`Tools/Scripts/Build-Week.ps1`)
| Datum | Map | Soort | Grootte | Duur | Commit | Starten |
|---|---|---|---|---|---|---|
| 2026-12-08 | `E:\Builds\Exoworld_2026-12-08` | Development Win64 | 5,6 GB | 33 min | `d43f20e9` | start: `Speel Exoworld.bat` in de buildmap; rooktest: laadt Hadem 1535, sluit netjes; bekend: water zonder meshdata (VERFIJNEN) |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 8 min | `f447168a` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 11 min | `10bb5781` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 11 min | `10bb5781` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 13 min | `200e3407` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 9 min | `a63fa08b` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 10 min | `52635105` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 8 min | `57a37850` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 9 min | `b9d207a6` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 9 min | `b806284a` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 8 min | `60a4f88e` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 8 min | `be7eb278` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 7 min | `67d06dbd` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 8 min | `93dd6046` | start: `Speel Exoworld.bat` in de buildmap |
| 2026-12-09 | `E:\Builds\Exoworld_2026-12-09` | Development Win64 | 5,5 GB | 7 min | `99e07258` | start: `Speel Exoworld.bat` in de buildmap |
