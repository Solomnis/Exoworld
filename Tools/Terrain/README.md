# Terrein uit echte hoogtedata

`build_hattem_heightmap.py` maakt de hoogtekaart voor `L_Hattem_1535`:
1. downloadt AHN4 (maaiveld, 0,5 m, via PDOK; open data) als 1 m-raster voor RD x 200000–202541, y 497699–499732;
2. haalt moderne werken weg (Apeldoorns Kanaal 1829, jachthaven, sportbaan) en vult gebouwgaten op;
3. houdt water dat in 1535 bestond (IJssel, oude rivierarm, uiterwaardwater, stadsgracht) en geeft het een bodem;
4. schrijft `Art/Terrain/Hattem_1535/heightmap_2541x2033.png/.r16` + `heightmap.json` (Z-schaal 25, NAP = Z 0).

Daarna in de editor: `py "<repo>/Tools/Unreal/setup_hattem_map.py" [--rebuild]` (maakt de World Partition-kaart,
het landschap via `UEWEditorBlueprintLibrary::CreateLandscapeFromRaw`, dageraadlicht en de PlayerStart).

Hulpscripts: `rd.py` (WGS84 -> RD), `preview.py` (reliëfkaart), `gridview.py` (luchtfoto + reliëf met 100 m-raster,
om coördinaten af te lezen). Benodigd: `pip install --user numpy scipy tifffile imagecodecs pillow`.

Assen in Unreal: X = oost, Y = zuid, oorsprong = midden van de binnenstad (RD 201330, 498760).

Bodemmaskers (`build_hattem_landmask.py`): `landmask_4096.png` (R modder, G zand, B bosgrond, A pad) en sinds 2026-11-07
`landmask2_4096.png` (R heide, G akker/enk, B ploegrichting van de akkerstrook (0 = geen enk), A akkerrand). Beide gebruikt
door `Tools/Unreal/setup_landscape_material.py` (bodemlagen + grassoorten) en `build_hattem_scatter.py` (keien, houtwallen).
De laag Akker (`forest_ground_06`) komt van `download_ground_textures.py`.
Gevelstrook (2026-11-07): rond alle gebouwvoetprints (huizen, boerderijen, kasteel, kerk, torens, muur) zet het masker een
vuile strook pad (A) van 30-50 cm (+ ~45 cm uitloop) op volle resolutie, zodat er geen gras tegen de gevels groeit; binnen de
muur zijn de huizen niet meer uit het padmasker geknipt. Daarna opnieuw `setup_landscape_material.py` in de editor.
Gebouwtexturen: `Tools/Textures/download_building_textures.py` (fotoscans) en `Tools/Textures/gen_materials_1535.py`.

## Hoogtes wijzigen in het bestaande landschap (zonder `--rebuild`)
`setup_hattem_map.py --rebuild` gooit alle actors weg. Om alleen de hoogtes te vervangen (water graven/dichten):
1. `python build_hattem_heightmap.py` (nieuwe `heightmap_2541x2033.r16` + `water_mask.npy`; zelfde maat en `zscale_cm`);
2. editor dicht: `UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/update_hattem_heights.py --quit"`
   (laadt alle landschapsproxies, schrijft de r16 in edit layer 0 via `UEWEditorBlueprintLibrary::ReplaceLandscapeHeightsFromRaw`,
   voegt samen, bouwt grass maps/Nanite/fysieke materialen en slaat op; `--dry-run` = alleen controleren);
3. wat op de grondhoogte of het watermasker leunt opnieuw maken:
   - `python build_hattem_landmask.py` + `py setup_landscape_material.py` (oevermodder/zand volgen het water);
   - `python build_hattem_water.py` + `setup_hattem_water.py --quit` (peilen en contouren);
   - `python build_hattem_scatter.py` + `setup_hattem_scatter.py --quit` (z per boom komt uit de r16);
   - de editorstappen los na elkaar draaien (2026-11-24: alles in één sessie gaf een GPU-hang bij het Nanite-bouwen van
     `setup_landscape_material.py`);
   - alleen als er onder huizen/muur/poorten iets veranderde: `setup_hattem_blockout.py` (zet huizen op de r16-grondhoogte) en de PlayerStart (staat op grond + 1,2 m).

## Stadsmuur, torens, bruggen en gracht v2 (2026-11-07)
- `build_hattem_walls.py` -> `walls.json` (+ `walls_preview.png` met `--preview`): verdeelt de bestaande muurlijn (`ring` in
  blockout.json, niet veranderd) in modulaire stukken (10/5/2,5 m, hoekstukken per 5 graden, eindpijlers bij poorten) en zet
  de torens 1 m naar buiten; hoogte volgt een kruinlijn (geen sprongen meer). Meshes: `Tools/Blender/generators/hattem_walls.py`.
- `build_hattem_heightmap.py`: natuurlijker gracht (breedte/as slingeren licht, plas-dras-strook, talud 1:2..1:3, zachte
  overgang, oever gladgestreken), de AHN-kuilen 'stadsgracht' zijn weg (`KEEP_AHN_MOAT`), en de ronde dammen gracht/Streng zijn
  sluisbruggen geworden (`SLUICES`; schrijft `sluices.json` met de dekhoogtes).
- `build_hattem_bridges.py` (na de hoogtekaart) -> `bridges.json`: 5 houten jukbruggen (3 met ophaalbrug) bij de poorten,
  2 sluisbruggen, 60 stukken beschoeiing. Meshes: `Tools/Blender/generators/hattem_bridges.py`.
- Volgorde: heightmap -> water -> bridges -> walls -> landmask -> scatter -> Blender-generators + export -> in de editor
  `update_hattem_heights.py`, `setup_hattem_water.py`, `setup_landscape_material.py`, `setup_hattem_scatter.py`,
  `setup_hattem_walls.py` (vervangt de blokmodel-muur en -torens).
