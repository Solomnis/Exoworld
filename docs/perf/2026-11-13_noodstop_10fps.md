# Prestatie-noodstop 2026-11-13 — "het spel draait op misschien 10 fps"

Kaart `L_Hattem_1535`, Markt, zelfde camera als 7-11 (`ew.Time 10`, `BugItGo 5000 -3600 850 -4 90 0`), DoelPC,
2560x1440. Losse metingen met `Run-PerfBaseline.ps1` (900 beelden, 300 opwarmen); in de editor met
`pie_test.py --atfile` (getimede commando's uit een bestand) + `csvprofile start/stop`.

## Waar komen de 10 fps vandaan?

| | 7-11 (-game) | 13-11 (-game) | 13-11 Play in de editor |
|---|---:|---:|---:|
| fps | 59 | 48-50 | ~10 (gebruiker) |
| GPU | 15,4 ms | 18-19 ms | 35 ms |
| Game thread | 7,6 ms | 13-15 ms | 29 ms |
| VRAM-piek | 5,5 GB | 6,5-6,7 GB | 7,3 GB (van 8) |

- **De editor is de grootste oorzaak.** Bij Play blijft de editorwereld geladen (de hele kaart, World Partition) en
  tekent de editor mee: GPU 35 ms tegen 18 ms los, game thread 29 tegen 15 ms (editor-UI 4,5 ms, landschap in de editor
  3,2 ms). Het videogeheugen zit dan op 7,3 GB; met een browser of ander programma ernaast is de 8 GB vol en zakt het
  naar ~10 fps (geheugen wordt heen en weer geschoven).
- Let op bij eigen metingen in de editor: een editor op de achtergrond tekent maar 3 beelden per seconde
  ("CPU minder gebruiken op de achtergrond"); de frametijd stond toen vast op 333 ms.
- Het DoelPC-profiel werd bij Play wel toegepast (`r.ScreenPercentage 67`, sinds 4-11).

## Wat is er gedaan

1. **Play start nu het spel als apart proces** (Standalone Game): `Config/DefaultEditorPerProjectUserSettings.ini`,
   `LastExecutedPlayModeType=PlayMode_InNewProcess`, venster 1920x1080. Het spel draait dan zoals `-game` (~48-50 fps op
   1440p, meer op 1080p). Andere keuze blijft mogelijk via het pijltje naast Play.
2. **`Speel Exoworld.bat`** in de projectmap: start Hattem zonder editor (snelst, minste geheugen).

## Wat kost er los (-game) nog tijd? (Unreal Insights-trace, Markt, per beeld)

| Post | ms | Opmerking |
|---|---:|---|
| Animatie (game thread) | 5,8 | GASP-AnimBP (motion matching) 2,7, MetaHuman-gezichten 2,2 |
| Character movement | 2,0 | 14 personages |
| Mass | 1,1 | onduidelijk wat Mass gebruikt; uitzoeken |
| Fysica-botten | 0,6 | MetaHuman-lichamen |
| Render thread: wachten op zichtbaarheid | 7,3 | |
| GPU: wolken (schaduw + wolken) | 2,9 | |
| GPU: TSR | 2,7 | |

A/B-metingen (-game, Markt):
- Zonder NPC's (`DestroyAll BP_EW_NPC_C`): 56 fps (game thread -6 ms, GPU -1,5 ms).
- Zonder landschapsgras (`grass.Enable 0`): 52 fps; zonder instanties (begroeiing/rekwisieten): 52 fps — geen grote winst.
- **Mislukt:** NPC-MetaHumans op een gedwongen lagere LOD (LODSync ForcedLOD 1/3/5/7), gezicht in het tikritme van het
  lichaam, geen fysica-botten: **44 fps tegen 48** (twee keer gemeten, met dezelfde build aan/uit) -> teruggedraaid.

## Volgende stappen (roadmap)

- NPC's een lichtere AnimBP dan de GASP-motion-matching van de speler (2,7 ms voor 9-13 NPC's).
- Uitzoeken wat Mass doet (1,1 ms) en het zo nodig uitzetten.
- Wolken: 2,9 ms GPU — met de gebruiker afwegen (wolkenschaduw is zichtbaar).
- VRAM onder 6 GB houden (texture pool, MetaHuman-texturen van NPC's).
