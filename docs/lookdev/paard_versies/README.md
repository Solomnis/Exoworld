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

**Prestaties v12 (2026-12-05, roverskamp, 1600x900 venster, DoelPC, camera `ew.Cam -16380 16992 1576 -28 -90`)** — `v12_haar.jpg` (links v11, rechts v12)
Oorzaak gevonden met `ProfileGPU` (`ew.After 27 ProfileGPU` in -ExecCmds, boom in het spellog): van de ~8,3 ms "Hair" was
**~7 ms HairStrandsVoxelization**: voxelpool wissen 1,2 ms (14³ pagina's van 32³ voxels, altijd de hele pool),
opaque diepte in de voxels injecteren 1,8-2,8 ms, dichtheid-mips 1,1 ms, voxeliseren zelf 1,7 ms; plus ~0,35 ms voxel-
belichting in RenderDeferredLighting en ~8 ms extra op de renderthread. Dat zijn vaste kosten per frame, vrijwel los van
het aantal haren: daarom hielpen decimatie, simulatie uit, MSAA en deep-shadow-resolutie niet.

| Meting | GPU gem. (ms) | Haar in ProfileGPU (ms) | Renderthread med. (ms) | fps gem. |
|---|---:|---:|---:|---:|
| v11 zoals het was | 15,1-15,5 | 8,3 (waarvan voxels 5,9-7,0) | 16,2-16,8 | 58-59 |
| zonder haar (`r.HairStrands.Strands 0`) | 6,9-7,1 | 0 | 8,3 | 90-109 |
| voxels lichter (VoxelWorldSize 1, PageCountPerDim 8, InjectOpaqueDepth 0) | 9,2-9,5 | 2,2 (voxels 0,84) | 9,2 | 83-87 |
| idem + PageResolution 16, VoxelWorldSize 1,5 | 9,2 | 1,7 + 0,35 belichting | - | 72* |
| **`r.HairStrands.Voxelization 0` (gekozen)** | **8,0-8,4** | **1,1** (interpolatie 0,5 + zichtbaarheid 0,65) | 9,6 | 75-86* |
| idem + `r.HairStrands.Simulation 0` | 8,3 | 1,1 | - | 86 |

\* fps in deze reeks begrensd door de game thread (7-7,5 ms mediaan, ook zonder haar: los van het haar, ruis/streaming).
Haar kost nu ~1,1-1,3 ms GPU (budget 1,5). Vastgelegd in `Config/DefaultEngine.ini` `[SystemSettings]`
`r.HairStrands.Voxelization=0`. Simulatie blijft aan (kost niets meetbaars).
Beeld: haar leest van dichtbij nog als haar; schaduw via Deep Shadow blijft. Zonder voxels mist het haar zelfschaduw
voor hemel-/omgevingslicht: de rand van een staart in tegenlicht kan een lichte strook geven (verfijnpunt; eventueel
de lichte voxelvariant voor een "Hoog"-profiel, ~+1 ms).

### v13 vacht (2026-12-05) — `v13_vacht.jpg` (oordeel v12: P1, P2, P7)
Camera's: kamp `ew.Cam -16380 16992 1576 -28 -90`; zwart kruis `-16277 16817 1500 -25 -84 50`; zwart flank
`-16369 16567 1430 -5 27 50`; bruin flank `-16528 16422 1420 -6 36 60` (benen: z 1330, pitch -8); vos `-15865 16789 1420 -6 -159 60`.
- **Eigen Substrate Slab** in `M_EW_Paard` (`import_paard.py`, `vacht_v13`; was Cloth-legacy): F0 0,03, F90 0,5,
  ruwheid 0,56-0,9, **anisotrope glans** (0,35) met de raaklijn langs de haarrichting, fuzz 0,45 voor de zachte glans.
  **De ronde witte glansvlek op het kruis van het zwarte paard is weg** (oorzaak: ruwheid ~0,47 isotroop).
- **Haarkorrel langs de haarrichting**: nieuwe tegeltextuur `T_Paard_Haarkorrel` (`Tools/Textures/paard_korrel.py`,
  14.000 haartjes langs V + grove ruis), drievoudig geprojecteerd op de rustpositie (PreSkinnedPosition/-Normal via
  VertexInterpolators, Custom-HLSL) met vaste richting per vlak: lijf naar achteren/omlaag, benen omlaag, hoofd naar de
  neus, rug naar achteren. Geeft normaalverstoring dwars op het haar, kleur- en ruwheidsvariatie per haartje en de
  raaklijn voor de anisotropie. Op het kruis zijn de haarlijnen nu te zien.
- Gebakken normal map 2 mips vager + sterkte 0,6: de fijne klonten van de multires ("gehamerd metaal") zijn minder.
- **Kleur**: vos (102,60,44) en bruin (98,60,42) minder verzadigd (`paard_vachten.py`, was 132,66,38 en 112,60,34);
  zones in het materiaal (rustpositie): zwarte punten op de benen (`Punten`, bruin 0,9 tot 55 cm), lichtere onderbuik
  (`BuikLicht`), donkerdere rug (`RugDonker`); per vacht in `VACHT_PARAMS`. Valk (5e paard) iets minder rood via `Kleur`.
- **Stof**: onderbenen tot `StofHoogte` 70 cm en onderbuik (`BuikStof`), ongelijk via ruis, kleur zand (`StofKleur`),
  maakt ook ruwer. Zichtbaar op de onderbenen; donkere punten blijven erdoor zichtbaar.
- Alleen het materiaal opnieuw: `py Tools/Unreal/import_paard.py --vacht` (mesh, grooms en plaatsing blijven; materiaal en
  instanties worden hergebruikt i.p.v. verwijderd, zodat de kaart ernaar blijft wijzen).

Eigen score: P1 1 (haarlijnen op het kruis zichtbaar, op de flank vooral spikkels), P2 1-2 (geen vlek meer; zachte
glans, maar zwart paard leest grijzig), P7 1-2 (bruin gedempt met zwarte benen en stof; vos in de zon nog oranjerood).
Open: (1) bovenlijn van het zwarte paard in scherend zonlicht klonterig wit (vorm/normal map, niet de glans: F90 en
normaalsterkte veranderden het niet); (2) zwart paard grijzig in de zon; (3) korrel op de flank leest als spikkels i.p.v.
strepen (fijner/langer haar of anisotropie sterker nodig); (4) ezel niet in beeld gecontroleerd (deelt het materiaal,
eigen parameters `BeenZ` 73, `KopY` 92); (5) tussentijdse compileerfouten in het log tijdens het bouwen van de nodes
(eindresultaat compileert); (6) prestaties niet opnieuw gemeten (5 texture-samples + 4 Custom-nodes extra per pixel).

### v13 ezel in beeld (2026-12-05) — `v13_ezel.jpg`
Ezel1 bij de poort (bounds rond x 3110, y 2946, z 4350-4590). Camera's: opzij `ew.Cam 3110 3500 4600 -8 -90 50`,
andere kant `3110 2400 4600 -8 90 50`, achter `3560 2946 4600 -8 180 50`, hoofd `3330 3150 4580 -10 -135 40`.
Eigen blik: vorm, oren en korte rechtopstaande manen lezen als ezel. Fout: vacht te licht en roze-wit (moet grijsbruin
met donkere aalstreep en schouderkruis, lichte snoet en buik); staart is een dun stokje zonder pluim; zwarte stip op de
staartwortel; benen zonder donkere ringen/stof.
