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
