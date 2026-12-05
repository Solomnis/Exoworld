# Paard in tien versies (werkwijze gebruiker 2026-12-03)

Elke versie: dezelfde drie beelden in het roverskamp om 10.00 uur (spel, 1280x800), samengevoegd tot `vNN.jpg`.

| Beeld | Camera (`ew.Cam x y z pitch yaw fov`) |
|---|---|
| A kamp vanaf de tenten | `-15300 17500 1650 -12 -131 60` |
| B kamp andere kant | `-17100 15500 1650 -12 40 60` |
| C hoofd en hals van dichtbij | `-16380 16220 1620 -12 36 35` |

| Versie | Wat veranderde | Grootste zwakte daarna |
|---|---|---|
| v01 | uitgangspunt: vachten, haarkaarten, animaties, vollere manen | manen zijn harde, blokkerige stroken |
| v02 | manen/staart: meer en dunnere kaarten (1106 manen), fijnere haartextuur (900 strengen, uitlopende punten) | verschil klein op deze afstand; lijf ziet er glad/plastic uit (spierdetail uit Blender-multires zit niet in het spel) |
| v03 | normal map met spier- en huiddetail gebakken uit de multires van het bronmodel (`paard_normaal.py`, Cycles hoog->laag) | meer vorm in het hoofd; vacht mist nog de glans van kort haar (te mat/plastic in de zon) |
| v04 | vachtglans: Fresnel-randlicht in de vachtkleur (`Glans` 0,35) en iets gladder (`Ruwheidsfactor` 0,82) | paarden ronder, zwart paard beter leesbaar; ze staan "vastgebonden" zonder halster of touw |
| v05 | leren halster (neusband, band achter de oren, wangriemen), gemeten op de hoofdvorm en aan DEF-head (`paard_spel.py halster`), MI_K_Leer | halster zichtbaar maar te licht/grijs; nog geen touw naar de paal |
| v06 | touw van paal naar kin (CableActor, eind aan bot DEF-jaw_001, beweegt mee), halsterleer donkerder; paal weer terug (`--paarden` haalde per ongeluk ook `Rovers_Paardenpaal` weg; labels nu `Rovers_Ros*`) | alle vijf staan stil op dezelfde manier; geen kleine bewegingen (staart zwaaien, gewicht verplaatsen, hoef optillen) |
| v07 | staart met 4 botten (DEF-tail.001-004, `staartbotten`), zwiept twee keer per lus opzij met golf naar de punt (Staan + Grazen); gewicht verplaatsen in de heup. Gemeten: pixelverandering staart 14,1 vs lijf 4,3 (`v07_staart.jpg`) | staart ziet eruit als platte stroken (kaarten van dichtbij te zien) |
| v08 | staart: 3 kaarten per streng op 60 graden, per streng willekeurig gedraaid (was 2 vaste richtingen) | weinig verschil (`v08_staart.jpg`): strengen vertrekken van één lijn en de lichte strepen in de haartextuur verraden de kaarten |
| v09 | staart: 300 strengen (was 150), kaarten 45% smaller, per streng een kleine verschuiving (niet meer van één lijn); haartextuur rustiger (1400 strengen, minder lichte strepen) | staart fijner en voller, punt dunner (`v09_staart.jpg`, v07-v08-v09); nog lichte strepen. Laatste ronde: alles nalopen (foutjes normal map bij het oog, prestaties, ezel) |
| v10 | eindronde: vlekken bij de oogkassen uit de normal map (geel of te weinig blauw -> neutraal); alles opnieuw ingelezen; meting roverskamp 113 fps, 1% low 71, VRAM 4,6 GB (`docs/perf/2026-12-03_1330_...`) | zie hieronder |
| v11 (Blender) | echt haar als groom: `paard_haar.py` maakt haarcurves (paard: manen naar één kant + kuif 4.100 haren, staart 5.500; ezel: korte rechte manen 3.100, touwstaart met kwast 3.800) -> `GR_*.abc`; vacht v11 in `import_paard.py` (Cloth/Fuzz-glans, fijne detail-normal, stof op de benen). Nog niet in het spel: `Tools/Unreal/setup_paard_groom.py`, onderzoek `docs/research/PAARD_HAAR.md` (`v11_blender.jpg`) | in Unreal: binding, nabewegen en kosten meten |

## Na tien versies (`v01_v10.jpg`: boven v01, onder v10)
**Af:** spelskelet met staartbotten, echte maat, 5 vachten met glans en spierdetail (normal map), vollere manen en een
staart die zwiept, leren halster en touw naar de paal (kabel), animaties staan/grazen/stappen met staart en gewicht.
Ezels delen alles. Kost weinig: 113 fps in het kamp.
**Nog niet af (voor later):** staart en manen blijven kaarten (van heel dichtbij streperig; echt haar = Groom, duur);
stappen: achterbenen buigen te weinig; geen draf/galop; bouwvarianten alleen via schaal; paard is een werkmodel tot de
licentie bekend is (V15).

### v11 in het spel (2026-12-05) — `v11_spel.jpg`
Echte haren (groom-strengen) voor manen en staart aan alle paarden en ezels (14 GroomActors, `setup_paard_groom.py
--plaats`); oude haarkaarten onzichtbaar. Vacht matter (Cloth-model; fuzz-hoeveelheid kan niet via Python in UE 5.8).
Opgeloste fouten onderweg: plugin **AlembicHairImporter** stond uit (".abc onbekend"); `GroomBlueprintLibrary` heet in
5.8 `GroomLibrary`; paarden niet gevonden door World Partition (eerst actors laden); materiaal kwam niet in de kaart
zonder `modify()`; PreSkinnedPosition alleen via een VertexInterpolator (M_EW_Paard compileerde niet: grijs raster).
Nog doen: prestaties meten (stat GPU, roverskamp), zwiepen van de staart en nabewegen bekijken, regisseur.

**Prestaties v11 (2026-12-05, roverskamp, 1600x900, DoelPC):** met groom-haar GPU 15,4 ms / 59 fps (was 7,35 ms / 113 fps
op 12-03); `r.HairStrands.Strands 0` → GPU 6,9 ms / 109 fps, dus het haar kost ~8,5 ms. Niet geholpen: simulatie uit,
MSAA 1 monster, schaduwresolutie 512, en curve-decimatie naar 30 % (15,2 ms). Kosten zijn dus geen haaraantal maar een
vaste haarstap (vermoedelijk voxels/schaduw/Lumen per groom of 14 losse simulaties). Onderzoek loopt (`docs/perf/2026-12-05_*`).
