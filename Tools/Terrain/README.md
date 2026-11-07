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
   - alleen als er onder huizen/muur/poorten iets veranderde: `setup_hattem_blockout.py` (zet huizen op de r16-grondhoogte) en de PlayerStart (staat op grond + 1,2 m).
