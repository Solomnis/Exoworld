# Opdracht: voorpoort van de Dijkpoort (Poorten v4, B2) — 2026-11-15

Bron: `docs/research/POORTEN_1535_VERGELIJKING.md` §3.1/B2. Bekend ✅ [P5]: de Dijkpoort had een voorpoort, met een
verbindingsmuur aan de noordwestzijde (in 1923 vrijgelegd). Al het andere (maten, vorm, dak) is een keuze ❓.
Game design: brug -> voorpoort -> hofje -> Dijkpoort = de eerste keer dat de speler de stad binnenkomt.

## Terrein (gemeten, lokaal stelsel van de Dijkpoort)
Oorsprong = midden van de Dijkpoort op maaiveld (4,58 m NAP); +X = naar buiten (noord), +Y = langs de muur (west), Z omhoog.
Hoogteraster (1 m, maaiveld min 4,58): `Art/Terrain/Hattem_1535/bridges.json` -> `outworks` -> id `Voorpoort_Dijkpoort`
-> `grid` (`x0`, `y0`, `step`, `nx`, `ny`, `dz[ix][iy]`, x van -2 tot 26, y van -16 tot 16).
- Dijkpoort: x -3,9..3,9, y ±3,6, hoog 11 m (`hattem_dijkpoort.py`). De stadsmuur sluit aan op y = ±3,6, buitenkant ~x 0,75.
- Vlak (±0,3 m) tot x ≈ 11, daarna een talud: x 12 -> -0,3, x 15 -> -1,1, x 18..22 -> -2,1 (vlak, brughoofd),
  x 23 = rand van de binnengracht. Brugeinde (stadszijde) op x = 22,9, y = -0,3; brug 18,3 m, dek op 2,45 m NAP.

## Wat er moet komen (voorstel, ❓)
1. **Hofje** x 3,9 .. 10,5 (6,6 m diep), tussen twee verbindingsmuren met de binnenkant op y = ±7,5. Vloer = het
   terrein (keien komen uit het grondmasker, geen vloer-mesh). Iets om het hof te vullen: een stenen drinkbak, een bank
   tegen de muur, een haak met lantaarn bij de poort (socket `SOCKET_Lantaarn`).
2. **Verbindingsmuren**: baksteen, ~1,0 m dik, ~5,5 m boven het hof, borstwering met kantelen (zoals de stadsmuur),
   tufstenen voet; van de stadsmuur (x ≈ 0) tot de voorpoort; de fundering volgt het raster (tot maaiveld - 0,5).
   De noordwestmuur (+Y) ✅; de oostmuur ❓ mag eenvoudiger/lager.
3. **Voorpoort**: poortgebouw x 10,5 .. 14,5, y ±4,2, ~7,5 m hoog, kleiner en eenvoudiger dan de Dijkpoort; doorgang
   spitsboog 3,2 m breed, aanzet 3,4 m (zelfde als de Dijkpoort, zodat later dezelfde deuren passen); geen valhek;
   twee open eiken deurvleugels plat tegen de dagkanten (statisch, in de mesh); dak: zadeldak met de nok langs de muur
   (Y) of een borstwering met kantelen. Aan de veldzijde een bussengat of schietsleuven. De veldzijde staat op het talud:
   fundering/tufstenen voet tot het laagste maaiveld eronder - 0,5 (aan de voorkant ~1 m zichtbaar).
4. Verwering zoals de andere poorten: `weather_and_finish()` uit `hattem_gates_1535.py`; materialen op slotnaam:
   `MI_Baksteen_Groot`, `MI_Tufsteen`, `MI_Zandsteen`, `MI_Leien`, `MI_Eiken`, `MI_IJzer`.
5. Collision: UCX-dozen per muur/pijler; de doorgang en het hof blijven vrij en beloopbaar.

## Techniek
- Nieuw script `Tools/Blender/generators/dijkpoort_voorpoort.py` -> `Art/Blender/Era1500/Architecture/Hattem_Dijkpoort_Voorpoort.blend`,
  collectie `SM_Poort_Dijkpoort_Voorpoort`, draaipunt = oorsprong van de Dijkpoort (dus `instance_offset` (0,0,0)).
  Hergebruik de bouwstenen uit `hattem_church.py` / `hattem_gates_1535.py` (`Group`, `Openings`, `bm_box`, `bm_hull`,
  `arch_profile`, `wall_frame`, `battlements`, `corbel_frieze`, `saddle_roof`, `weather_and_finish`, ...).
- Leest het raster uit bridges.json (eerst `python Tools/Terrain/build_hattem_bridges.py` als het ontbreekt).
- Budget ~15-25k driehoeken. Valideren: `Tools/Scripts/Export-BlenderAssets.ps1 -Path <blend> -ValidateOnly`.
- Plaatsing in Unreal doet de hoofdsessie (`setup_hattem_walls.py`, outworks).
