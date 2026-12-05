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

### v14 ezelvacht, ezelstaart, ruwere paardenstaarten (2026-12-05) — `v14.jpg`
Boven: ezel opzij (beide kanten) en hoofd; onder: ezel van achteren (staartwortel), paardenstaartwortel van achteren
(~1 m), paardenstaarten tot de punt (`ew.Cam -16700 16650 1330 -12 0 60`). Ezelcamera's als bij v13.
- **Ezelvacht** (P6, P7): was roze-wit. Oorzaak: in de BaseColor-buffer was de ezel middengrijs en koel, in de
  woestijnzon leest dat bijna wit (+ fuzz). Nu `paard_vachten.py` Ezel romp (92,85,74) i.p.v. (118,106,96) en in
  `import_paard.py` `VACHT_PARAMS["Ezel"]` `Kleur` (0,64, 0,58, 0,5), minder fuzz: grijsbruin. Nieuw in
  `M_EW_Paard` (`HLSL_KLEUR`, standaard uit voor paarden): **aalstreep** over de rug (`Aal`, `AalBreedte`, `AalZ`,
  `AalAchterY`/`AalVoorY`) en **schouderkruis** (`Kruis`, `KruisY`, `KruisTopZ`, `KruisBreedte`, `KruisOnderZ`), **lichte
  snoet en oogring** in de rustpositie (`EzelLicht`, `LichtZone`, `SnoetA/B`, `SnoetR`, `OogPos`, `OogR`; posities in cm
  van SK_Ezel). De oude route via vertexkleur (`Lichtheid`) staat voor de ezel op 0. Lichtere buik via `BuikLicht` 1,45,
  donkere onderbenen (`Punten` 0,55 tot 38 cm) met stof.
- **Zwarte stip op de staartwortel**: zat in de textuur, niet in groom of mesh (bleef met `r.HairStrands.Strands 0`). Het
  UV-eiland van het staartstompje (UV ~0,84/0,56) heeft in de bronvacht een zwarte vlek (bij het paard onder de staart
  verborgen). `paard_vachten.py` vult dat eiland voor de ezel met de rompkleur (`STOMP_UV`, `_stomp`).
- **Ezelstaart** (P6): was een dun stokje. Nu twee grooms: `GR_Ezel_Staart` = touw van 6.600 korte haren (2,5-5 cm) rond
  de staartbotten tot ongeveer de hak, dik bij de wortel, plus korte haren over het stompje; vachtkleur
  (`MI_Paard_Strand_EzelVacht`, `EZEL_STAART_KLEUR` in `setup_paard_groom.py`). `GR_Ezel_Kwast` = 3.400 lange donkere
  haren aan het onderste derde, uitwaaierend, rafelige punt rond de hak. `setup_paard_groom.py` kent per dier de delen
  (`DELEN_DIER`) en plaatst voor elke ezel drie GroomActors (16 in totaal).
- **Paardenstaarten** (P4, "pruik"): plukken met wisselende dichtheid (24-52 haren, klontering 0,4-0,8), 450 losse haren
  tussen de plukken, meer zijwaarts uitwaaieren, haarlengtes per haar sterk wisselend (`frac_rafelig`: 55 % 0,8-1, 30 %
  0,5-0,8, 15 % 0,25-0,5) -> punt dunner en rafelig; 1.300 korte ruwe haren plat langs de wortel (ref #1) i.p.v. een prop.
  5.473 haren / 82.914 punten (was 5.520 / ~88.600). Strandmateriaal ruwer (0,5) en minder spiegeling (0,35).
- **Blender-crash opgelost**: `foreach_set` op het INT8-attribuut `curve_type` gaf in Blender 5.2 heapcorruptie
  (EXCEPTION_ACCESS_VIOLATION, verderop in het script, vaker bij meer curves). `paard_haar.py` zet het type niet meer
  (de abc houdt dezelfde punten, gecontroleerd door terug te importeren) en exporteert elk deel direct na het maken.
- Opnieuw maken: `blender -b --factory-startup -P Tools/Blender/animals/paard_haar.py -- ezel` (en `-- paard`),
  `python Tools/Textures/paard_vachten.py Ezel`, in de editor met L_Karavaan_Gebied1 geladen:
  `import_paard.py --vacht` en `setup_paard_groom.py --plaats`, kaart opslaan.

Meting (`Run-PerfBaseline.ps1`, kamp, 1600x900 venster, `docs/perf/2026-12-05_0609_L_Karavaan_Gebied1_DoelPC.md`):
**105 fps gem., 1% low 88 fps**, GPU 8,0 ms, renderthread 9,5 ms (begrenzer), VRAM piek 4,3 GB. Voxelisatie blijft uit.

Eigen score: P6 1-2 (grijsbruin met aalstreep, touwstaart met donkere kwast; kruis nog zwak, stompje bol), P4 1-2
(wortel met korte haren, rafelige punten in verschillende lengtes; losse haren geven in tegenlicht witte glinsters).
Open: (1) het staartstompje van het model steekt bij de ezel als een bolle kap uit (mesh, `ezel_spel.py`); (2) losse
paardenharen glinsteren wit zonder zelfschaduw (voxels uit); (3) haarkleur in het Hair-model is sterk niet-lineair
(0,06 = lichtgrijs in de zon), vos-staart leest grijsbruin i.p.v. rood; (4) ezelbenen zonder zebrastrepen/donkere ringen.

### v15 beweging, hoofden en halster (2026-12-05) — `v15.jpg`, `v15_beweging.mp4`, `v15_beweging_contact.jpg`
(oordeel v14: P5 0, P11 0, P8 1). `v15.jpg` boven: ezelkop opzij en schuin (~1,8 m), staarten midden in een zwiep;
onder: paardenkoppen (bruin, vos), staarten. Camera's: staarten `ew.Cam -16700 16650 1420 -8 0 50`; ezelkop opzij
`3010 3128 4515 -3 -85 45`, schuin `2899 3076 4530 -3 -45 45`; paardenkop bruin `-16127 16354 1490 -3 171 45`,
vos `-16451 16276 1485 -3 36 45`.
- **Waarom de staarten stilhingen (P5)**, drie oorzaken:
  1. *Simulatie stond nooit aan.* `setup_paard_groom.py` paste kopieën van de structs aan (`for p in phys:`), dus
     `EnableSimulation` bleef False (en de haarbreedte werd ook nooit gezet). Nu per index terugschrijven; simulatie aan
     voor manen, staart en kwast, met buigstijfheid/demping/zwaartekrachtvoorbelasting per deel (`SIM`).
  2. *Staartzwiep draaide om de verkeerde as.* De staartbotten hangen bijna loodrecht; `paard_anim.py` draaide om
     wereld-Z, wat alleen een draaiing om het bot zelf geeft. Nu om wereld-Y (opzij) en X (wortel tilt).
  3. *Te weinig leven in de lussen.* `AS_*_Staan` en `AS_*_Grazen` nu 12 s, elk beeld gesleuteld: vijf vliegenzwiepen
     (wortel eerst, punt 0,12 s per bot later, wisselende kant/sterkte), hoofdschudden (rollen + opzij, 3,5 Hz,
     uitdempend), oren die af en toe snel naar achteren flikken; Staan snuffelt 4,5 s met de hals omlaag; Grazen tilt
     tussendoor het hoofd op, kijkt rond, schudt en graast weer. Zelfde script voor ezels.
  Bewijs: 10 s met vaste camera; bewegende pixels (verschil > 25) 51 % van het beeld (v14: 18 %), staarten zwiepen en
  waaieren uit en zwaaien na. Manen volgen hoofd en hals (simulatie aan); in de clip vooral staarten.
- **Crash**: gidstype Imported -> Generated zetten (+ dichtheid) liet de editor 2x crashen (assert `DataFlags_HasData`
  in `GroomResources.cpp`). Gidsen blijven nu Imported (Unreal maakt ze zelf als de abc er geen heeft); instellingen en
  bindings in twee aparte aanroepen (`--instellingen`, daarna `--binding --plaats`).
- **Halster (P8)**: nieuw `Tools/Blender/animals/halster.py`: riemen over de huid (BVH) i.p.v. ringen loodrecht op de
  hoofdas met rechte wangriemen die door de wang staken: kopstuk achter de oren naar de keel, neusband rond de snuit
  (ezel 72 %, paard 62 % van oog naar neus), wangriemen van het kopstuk (9 cm onder het oog) naar de neusband, 2,4 cm
  breed. Kleinste afstand wangriem-oog: ezel 18,8 cm, paard 21,9 cm. `ezel_spel.py` en `paard_spel.py` roepen het aan.
- **Hoofden (P11)**, in `M_EW_Paard` (`HLSL_KLEUR`, rustpositie, cm; paard = standaard, ezel in `VACHT_PARAMS`):
  donkere rand om het oog (`OogRandR`, `RandKleur`), neusgaten (`NeusPos`, `NeusR`) en mondlijn (`MondA/B`) donker,
  kale donkere huid van snuit en lippen (`SnuitHuid`, `HuidKleur`), oor binnen licht met korrel en donkere punt (`OorA/B`,
  `OorR`, `OorBinnen`, `OorPunt`). Posities gemeten in Blender (botten + holle punten van de snuit). Ezel: lichte
  oogring zacht en breder (was een harde ring, "schietschijf"), lichte snoet minder fel (`LichtZone` 0,17).
- **Aalstreep ezel**: smaller en scherper (`AalBreedte` 2,2, harde rand), volle sterkte.
- Opnieuw maken: `blender -b Art/Blender/Era1500/Animals/Paard_spel.blend -P Tools/Blender/animals/paard_anim.py` (en
  `Ezel_spel.blend ... -- --dier Ezel`); `blender -b <Paard|Ezel>_spel.blend -P Tools/Blender/animals/halster.py --
  --fbx Art/Export/Era1500/Animals/SK_<Paard|Ezel>.fbx`; in de editor `import_paard.py --anim` (+ `--anim --ezel`),
  `import_paard.py --mesh`, `import_paard.py --ezel`, `import_paard.py --vacht`, `setup_paard_groom.py --instellingen`,
  (nieuwe editorsessie of na het bouwen) met de kaart geladen `setup_paard_groom.py --binding --plaats`, opslaan.

Meting (`docs/perf/2026-12-05_0849_L_Karavaan_Gebied1_DoelPC.md`, kamp, 1600x900): **88 fps gem., 1% low 58**, GPU
8,7 ms (v14 8,0), renderthread 10,6 ms (begrenzer, v14 9,5), 1,1 % frames boven 16,7 ms, VRAM piek 4,3 GB. De
simulatie kost ~0,7 ms GPU en ~1 ms renderthread; 1% low net onder 60.

Eigen score: P5 1-2 (staarten zwiepen zichtbaar en zwaaien na; manen niet apart in een clip bewezen), P11 1 (oog, rand,
neusgaten, mondlijn, oorbinnenkant zichtbaar; geen echt oorhaar of wimpers als strengen, snoet ezel nog vrij licht), P8 2
(halster ligt op de huid, van het oog af). Open: (1) staartwortel-kap ezel/paard niet aangepakt (stompje in de mesh is
klein; de bol in v14 komt waarschijnlijk van de korte haren op de wortel); (2) staart zwiept zonder botsing door de
achterbenen (geen physics asset op de groom); (3) 1% low < 60: simulatie per LOD uitzetten op afstand; (4) haarbreedte
wordt nu wel gezet (0,03-0,05 cm): staarten lezen voller/grijzer, controleren tegen v14; (5) oorhaar als groom.

### v16 prestaties, staart achter de benen, halster (2026-12-05) — `v16.jpg`, `v16_beweging.mp4`, `v16_manen.mp4`
(oordeel v15: 1% low 58, staart zwiept door de achterbenen, halster "lichte platte linten"). `v16.jpg` boven: ezelkop
opzij/schuin, manen van boven (simulatie); midden: paardenkoppen (halster), staarten; onder: staartwortel v15 (haar
0,035 cm, links) tegen v16 (0,02 cm, rechts), zelfde camera en beeld. Clips met vaste camera: staarten
`ew.Cam -16700 16650 1420 -8 0 50` (10 s, `v16_beweging_contact.jpg`), manen `-16243 16500 1560 -42 -144 55` (12 s,
`v16_manen_contact.jpg`: plukken verschuiven bij snuffelen en hoofdschudden).
- **Prestaties**: nieuw `UEWGroomLODSubsystem` (`Source/ExoworldGameplay`, C++): kiest 4x per seconde per GroomComponent
  een vaste LOD op afstand tot de camera, met 50 cm marge: < 4 m LOD0 (simulatie), tot 11 m LOD1 (geen simulatie, 60 %
  van de haren), verder LOD2 (30 % van de haren, halve punten). Cvars `ew.GroomLOD.Sim`, `ew.GroomLOD.Far`,
  `ew.GroomLOD.Enable`. De grooms kregen daarvoor 3 LOD's (`setup_paard_groom.py`, `LODS`, modus Manual). De ingebouwde
  keuze op schermgrootte werkte niet: de groepsgrens is ongeveer het hele dier, het kamp bleef op LOD0 (GPU 9,8 ms) en
  wisselde heen en weer.
- **Metingen** (1600x900 venster). Let op: met het standaardcommando (`-Frames 2000`, opwarmen 900) valt de cameraverschuiving
  van `ew.After 20 ew.Cam` binnen het meetvenster (streamingpiek van 0,6 s): 1% low wisselde daardoor tussen 24 en 81
  bij dezelfde instellingen. Daarom gemeten met `-Frames 6000 -WarmupFrames 3500` (alleen na de camerasprong):

  | meting | fps gem. | 1% low | GPU ms | renderthread ms | rapport |
  |---|---:|---:|---:|---:|---|
  | kamp, v16 (LOD-subsysteem aan) | **106** | **91** | 8,2 | 9,4 | `docs/perf/2026-12-05_0949_..._DoelPC.md` |
  | ezel bij de poort, v16 | **96** | **83** | 7,9 | 10,4 | `docs/perf/2026-12-05_0951_..._DoelPC.md` |
  | kamp, LOD-subsysteem uit (`ew.GroomLOD.Enable 0`) | 92 | 80 | 9,7 | 10,8 | `docs/perf/2026-12-05_0953_..._DoelPC.md` |
  | kamp, standaardcommando (cam in meetvenster) | 86 | 47 | 8,2 | 9,4 | `docs/perf/2026-12-05_0946_..._DoelPC.md` |
  | ezel, standaardcommando | 91 | 42 | 8,0 | 10,3 | `docs/perf/2026-12-05_0947_..._DoelPC.md` |
- **Staart achter de benen**: geen physics asset (een eigen asset met alleen dij/sprong is niet via Python te maken),
  maar de zwiep zelf aangepast (`paard_anim.py`, `ZWIEP_AMP`, `ZWIEP_TIL`): de wortel tilt 25 graden naar achteren en
  zwiept opzij, de onderste staartbotten buigen iets terug (S-vorm). Gezocht met een meting in Blender (kleinste afstand
  staartbotten 2-4 tot dij/onderbeen/sprong over de hele lus): ezel 15,3 cm, paard 20,7 cm (v15: 1,6 / 3,6 cm, er
  doorheen; rust 16,7 / 22 cm). Eerst -35 graden: de staart stak als een vlag uit.
- **Halster**: `halster.py` 2,0 cm breed, 0,6 cm dik, 0,5 cm boven de huid, gewichten van de huid eronder (het kopstuk zweefde
  als de hals boog); eigen materiaal `M_EW_PaardHalster` (`import_paard.py`, donker versleten leer, ruwheid 0,72,
  vlekkerig via de haarkorrel) i.p.v. het lichte `MI_K_Leer`.
- **Ezelsnoet**: `LichtZone` 0,135, `SnoetR` 3,5 (minder wit); leest nu grijs-licht met donkere neusgaten en mondlijn.
- **Haarbreedte**: v14 gebruikte de standaard 0,01 cm (de instelling werd nooit opgeslagen), v15 0,035/0,05. Nu manen
  0,018, staart 0,02, kwast 0,022, ezelstaart 0,03. In de vergelijking (onder in `v16.jpg`) is het verschil 0,035 tegen
  0,02 klein: het grijze uiterlijk in de zon komt van het haarmateriaal/licht, niet van de breedte.
- **Gevonden fouten**: (1) `save_loaded_asset(g)` sloeg de grooms stil niet op (niet 'dirty'): de v15-instellingen
  (simulatie, breedte) waren alleen voor `GR_Paard_Staart` echt bewaard. Nu `g.modify()` + opslaan zonder dirty-check.
  (2) LOD's of simulatie wijzigen en meteen opslaan laat de editor crashen (miniatuur maken -> assert `DataFlags_HasData`).
  Werkwijze: instellingen zetten met `--later-opslaan`, ~60 s wachten, dan opslaan, één groom per keer
  (scratchpad-hulpje `groom_een.sh`); soms crasht de editor na het opslaan, het bestand is dan wel weggeschreven.
  (3) Simulatie aan op de ezelgrooms crasht bij elk opslaan: ezels hebben geen simulatie (de staart beweegt via de botten).
- Opnieuw maken: Blender `paard_anim.py` (paard + `-- --dier Ezel`) en `halster.py -- --fbx ...` (paard en ezel); editor:
  `import_paard.py --anim` (+ `--anim --ezel`), `--mesh`, `--ezel`, `--vacht`; per groom de instellingen (zie hierboven);
  C++ bouwen.

Eigen score: P5 1-2 (staarten zwiepen achter de benen, manen volgen hoofd en hals van dichtbij; ezel zonder simulatie),
P8 2 (donkere, smalle riemen strak op de huid), P9 2 (kamp 106 fps / 1% low 91, ezel 96 / 83). Open: (1) staarten lezen
grijs in de zon (haarmateriaal, niet de breedte); (2) ezelgrooms zonder simulatie (crash bij opslaan); (3) de middelste
staart in de clip tilt nog vrij ver uit (geen simulatie op > 4 m: stijf); (4) `Run-PerfBaseline.ps1`: standaard
opwarmen langer dan de camerasprong maken.

### v17 haarkleur, zelfschaduw, staart op afstand, vacht (2026-12-05) — `v17.jpg`, `v17_beweging.mp4`, `v17_manen.mp4`
(oordeel v16: 13/22; P4 "staart bruin paard grijs/blond i.p.v. zwart", P5 "middelste staart stijf als vlag", P7 "bruin
oranje, zwart grijsbruin, geen stof"). `v17.jpg` (1600 breed opnamen, harde zon 10.30 u): boven staartwortel bruin en
zwart van achteren (~1,3 m), manen van opzij/boven; midden zwart paard van boven, kamp, zijaanzicht paard (valk, stof
op de onderbenen); onder ezel opzij, en dezelfde twee staarten **zonder** voxels (`r.HairStrands.Voxelization 0`, zoals
v12-v16) ter vergelijking. Camera's: staart bruin `ew.Cam -16525 16707 1440 -12 -54 50`, zwart `-16330 16844 1420 -10 -63
50`, manen `-16243 16500 1560 -42 -144 55`, zwart van boven `-16300 16800 1650 -35 -63 50`, zijaanzicht `-15455 16418
1400 -4 -156 55`, ezel `3110 3500 4600 -8 -90 50`. Clips 1600 breed, vaste camera: staarten (10 s, 1,6 MB), manen (12 s,
2,1 MB), met contactvellen.
- **Waarom de staarten grijs waren**: de kleur (`hair_rgb`, Bruin 0,018) was al bijna zwart. Het grijs kwam van (1) de
  spiegeling: zonder zelfschaduw kreeg elke haar de volle hemel en zon in de R-lob, en (2) het ontbreken van voxels
  (sinds v12 uit om prestaties): geen zelfschaduw en geen hemelocclusie in de pluk. Getest met cvars in één spelsessie
  (`shotvar.sh`): `r.HairStrands.SkyLighting 0` en `ScatterSceneLighting 0` hielpen weinig; voxels aan maakte het zwarte
  paard echt zwart.
- **Oplossing**: (a) `Config/DefaultEngine.ini`: voxels weer aan in de **lichte variant** uit de meting van v12
  (`VoxelWorldSize 1`, `VoxelPageCountPerDim 8`, `InjectOpaqueDepth 0`); (b) `setup_paard_groom.py` `STRAND`: per vacht
  spiegeling/ruwheid (Bruin 0,1/0,38, Zwart 0,07/0,35, Vos 0,22/0,42, was 0,35/0,5); alleen de instanties, met
  `--strand` (veilig: er wordt geen groom opgeslagen).
- **Vlagstaart op 4-11 m**: (a) `UEWGroomLODSubsystem`: staarten (groom met "Staart" in de naam) gesimuleerd tot 8 m
  (`ew.GroomLOD.SimTail`), manen tot 4 m; (b) `paard_anim.py` `ZWIEP_HANG`: de onderste staartbotten buigen tijdens de zwiep
  terug omlaag, zodat de staart onder de opgetilde wortel hangt; afstand tot de benen ezel 13 cm, paard 18 cm.
- **Vacht** (`import_paard.py` `VACHT_PARAMS`): bruin minder rood (`Kleur` 0,78/0,84/0,92), zwart donkerder (`Kleur` 0,55,
  minder fuzz, die maakte het grijs), meer stof op onderbenen en buik (`Stof` 0,55-0,6, `BuikStof` 0,8, `StofHoogte` 75).

Meting (`Run-PerfBaseline.ps1` met de nieuwe standaard 6000/3500 frames, 1600x900):

| meting | fps gem. | 1% low | GPU ms | renderthread ms | rapport |
|---|---:|---:|---:|---:|---|
| kamp v17 | **89** | **81** | 10,1 (v16: 8,2) | 11,1 | `docs/perf/2026-12-05_1034_L_Karavaan_Gebied1_DoelPC.md` |
| ezel bij de poort v17 | **99** | **85** | 8,1 | 10,1 | `docs/perf/2026-12-05_1037_L_Karavaan_Gebied1_DoelPC.md` |

Voxels + staartsimulatie tot 8 m kosten in het kamp ~1,9 ms GPU; 1% low blijft net boven 80.

Eigen score: P4 1-2 (bruine en zwarte staart lezen zwart/donkerbruin met diepte en zelfschaduw; wortel nog een gladde
donkere band, punt dunner maar weinig rafelig), P3 1-2 (manen donker met plukken en schaduw), P5 1-2 (middelste staart
hangt nu met een bocht en zwaait na), P7 1-2 (zwart leest zwart, stof op de onderbenen zichtbaar; bruin nog roodbruin in
de zon). Open: (1) wortel: korte ruwe haren opnieuw genereren in `paard_haar.py` (dan groom-herimport + instellingen met
de opslaan-workaround), (2) zuivere zijfoto's van bruin en zwart (staan tussen andere paarden; alleen het valk-paard en
de ezel vrij), (3) vos-staart nog oranjeblond, (4) kamp 1% low 81: weinig marge.

### v18 staartwortel, zijfoto's, prestatiemarge, ezelkwast met simulatie (2026-12-05) — `v18.jpg`, `v18_beweging.mp4`, `v18_ezelstaart.mp4`
`v18.jpg` (1600 breed, harde zon): boven zijaanzicht bruin (`ew.Cam -16633 16345 1420 -8 36 65`), vos schuin van boven
(`-16511 16494 1700 -22 27 60`), ezel opzij (`3110 3500 4600 -8 -90 50`); midden bruin schuin van boven
(`-15941 16784 1700 -22 -153 60`), ezelstaart met kwast (`3328 3063 4440 -8 -135 55`), staarten uit de clip; onder:
staartwortel van achteren v17 (links), **v18 bruin** (midden), v18 zwart (rechts) (`-16525 16707 1440 -12 -54 50` en
`-16330 16844 1420 -10 -63 50`). Clips 1600 breed, vaste camera: staarten 10 s (1,7 MB), ezelstaart 12 s (1,2 MB).
- **Staartwortel (P4)**, `paard_haar.py`: 2.100 korte ruwe haren (`ruw_kort`: 4-16 cm, per stuk een willekeurige knik,
  2,5 mm boven de huid, rondom de wortel, dakpansgewijs langer naar beneden, 30 % staat af) i.p.v. 1.300 gladde; de lange
  haren beginnen pas onder die laag (t >= 0,07) en waaieren daar uit; minder haren per pluk (20-44) zodat het totaal
  gelijk blijft (5.750, was 5.473); punt rafeliger: 30 % van de haren 20-55 % lang, eindhoogtes verder uit elkaar. De
  wortel leest nu als ruwe borstel met losse haren in plaats van een gladde band (onder in `v18.jpg`).
- **Oorzaak van de groom-crashes gevonden**: de Content Browser stond open op `Animals/Paard` en maakte direct een nieuwe
  miniatuur van een gewijzigde groom terwijl die nog opnieuw gebouwd werd (assert `DataFlags_HasData`, callstack via
  HairStrandsEditor). `setup_paard_groom.py` stuurt de browser nu eerst naar een andere map (`weg_uit_browser`). Daarna
  liepen simulatie aanzetten en opslaan zonder crash, ook voor de ezel. Volgorde bij een nieuwe groom: importeren en
  opslaan (instellingen dan standaard), nieuwe editorsessie, instellingen zetten, ~60 s wachten, opslaan.
- **Ezelkwast** heeft nu simulatie (`GR_Ezel_Kwast`); het korte haar van het staarttouw en de ezelmanen niet (kosten).
- **Zijfoto's (P10)**: bruin en vos zijn vrij van opzij/schuin van boven te zien; het **zwarte paard staat tussen bruin en vos**
  (1,9 m aan beide kanten): geen zuiver zijaanzicht zonder dieren te verplaatsen, alleen van boven (v17).
- **Prestaties**: manen alleen < 3 m gesimuleerd (`ew.GroomLOD.Sim` 300, was 400), voxelpool 6 i.p.v. 8 pagina's per as.

  | meting | fps gem. | 1% low | GPU ms | rapport |
  |---|---:|---:|---:|---|
  | kamp v18 | **92** | **83** | 9,7 (v17 10,1) | `docs/perf/2026-12-05_1122_L_Karavaan_Gebied1_DoelPC.md` |
  | ezel bij de poort v18 (ook staarttouw gesimuleerd) | 94 | 79 | 8,3 | `docs/perf/2026-12-05_1124_..._DoelPC.md` |
  | ezel bij de poort v18 (alleen kwast gesimuleerd) | **97** | **80** | 8,1 | `docs/perf/2026-12-05_1130_..._DoelPC.md` |
- **Kleur**: vosstaart donkerder roodbruin (`STRAND["Vos"]` Kleur 0,05/0,02/0,009, was 0,10/0,04/0,017), bruin minder rood
  (`Kleur` 0,7/0,78/0,9).
- Opnieuw maken: `blender -b --factory-startup -P Tools/Blender/animals/paard_haar.py -- paard`; editor: groom importeren
  (zie hierboven), `setup_paard_groom.py --strand`, `import_paard.py --vacht`; C++ bouwen.

Eigen score: P4 2- (ruwe wortel, uitwaaierend, rafelige punt; korte haren lichten in de zon wat grijs op), P10 1-2
(bruin, vos en ezel van opzij; zwart niet vrij), P9 2 (kamp 92/83, ezel 97/80). Open: (1) zwart paard van opzij alleen
door de opstelling te wijzigen (`setup_karavaan_map.py` `spots`), (2) korte wortelharen iets donkerder/minder glans,
(3) ezel 1% low precies 80 (ruis 79-85 tussen metingen).

### v19 laatste ronde paarden: kleur, blokjes, ezeltouw, zijfoto's (2026-12-05) — `v19.jpg`
(oordeel v18: 13/22, "plateau"; prioriteit 1: vacht en kleur). `v19.jpg` (1600 breed, harde zon): boven bruin van opzij op
3,2 m ooghoogte (`ew.Cam -16649 16333 1440 -3 36 62`; verder weg staat de tent ertussen), zwart schuin van boven
(`-16048 16730 1800 -50 -153 70`, het zwarte paard staat tussen bruin en vos), ezel van opzij op 5,5 m ooghoogte
(`3102 3498 4533 -2 -85 50`); midden kamp, zwart + vos van boven (`-16404 16548 1800 -50 27 70`), ezelstaart
(`3328 3063 4440 -8 -135 55`); onder ezelkop, vos-kop, staartpunt bruin op ~1 m (`-16508 16683 1340 -5 -54 50`).
- **Bruin zonder zwarte benen**: de punten (`Punten`) stonden er wel, maar het stof van v17 (`Stof` 0,6 tot 75 cm) lag
  er in het materiaal ná de punten overheen. Nu bruin: `Punten` 1,0 tot 60 cm, `Stof` 0,35 tot 38 cm, `BuikStof` 0,5. In de
  zijfoto en het kamp zijn de onderbenen donker.
- **Vlekken/blokjes in de vacht**: vlekkerige glans kwam van de ruwheidstextuur (`RuwBereik` 0,34 -> 0,15) en spikkels van
  de korrelkleur (`Korrel` 0,18 -> 0,08); beide standaardwaarden in `M_EW_Paard`.
- **Grijze blokjes in de zwarte staart**: voxelschaduw met 1 cm voxels (getest met cvars: 0,5 cm, paginapool 8, jitter,
  dichtheid, voxels uit). Nu `VoxelWorldSize 0.5` (`Config/DefaultEngine.ini`); geen meetbare GPU-kosten (kamp 9,7 ms).
- **Korte wortelharen zilver**: minder spiegeling voor bruin/zwart (`STRAND` 0,05/0,045, ruwheid 0,42/0,4).
- **Vos minder oranje**: vacht `Kleur` 0,78/0,82/0,92, staart `Kleur` 0,035/0,016/0,009, spiegeling 0,1.
- **Ezelstaart = touw + kwast** (`paard_haar.py`): touw van 4.200 korte haren (1,2-2,8 cm, plat langs de staart, dunner:
  ~4-5 cm dik i.p.v. ~13), haarbreedte 0,02; kwast alleen aan het onderste derde (wortels t 0,45-0,6, 2.440 haren, smal),
  met simulatie. Groom opnieuw geïmporteerd met de veilige volgorde (browser weg, importeren+opslaan, nieuwe sessie,
  instellingen, wachten, opslaan): geen crash.

Meting (nieuwe standaard 6000/3500 frames, 1600x900): kamp **92 fps / 1% low 79** (GPU 9,7 ms; v18 92/83, binnen de ruis
79-85), ezel **99 / 86** (GPU 8,1 ms). Rapporten `docs/perf/2026-12-05_1200_L_Karavaan_Gebied1_DoelPC.md` en `..._1202_...`.

#### Open na v19 (geparkeerd, uit OORDEEL_v18 en eigen controle)
1. **Vacht (P1/P2)**: haarrichting volgt het lijf niet (strepen lopen overal recht omlaag); van 3-5 m gladde huid; brede
   ronde glansvlek op de rug van het zwarte paard; vos glanst glad. Mogelijke route: haarrichting als vectorveld in de
   rustpositie (gebakken in Blender) i.p.v. drie vaste projectierichtingen.
2. **Manen (P3)**: plukken als zachte vegen, allemaal even lang -> ongelijke lengtes en punten in `paard_haar.py` `mane()`.
3. **Staart (P4)**: korte wortelharen in de zon nog iets licht; zwarte staart zwiept als één blok (simulatie, meer
   gidsen of andere buigstijfheid).
4. **Beweging (P5)**: geen lopen of grazen in een clip; paarden staan stil aan de paal (geen loopanimatie in de wereld).
5. **Ezel (P6)**: kop te klein en paardachtig, gespierd kruis, gladde vacht (moet wollig/dof) — `ezel_spel.py` (kop,
   oren, kruis) en een eigen ezel-korrel/fuzz.
6. **Kleur (P7)**: bruin in de zon nog roodbruin; vos nog vrij rood.
7. **Lijf (P10)**: zwart paard nooit vrij van opzij (staat tussen bruin en vos): opstelling in `setup_karavaan_map.py`
   `spots` aanpassen; bruin alleen op 3,2 m (tent).
8. **Hoofd (P11)**: oog nat met wimpers, neusgat als vorm in de mesh, oorhaar als groom.
9. **Tuig (P8)**: ringen/gespen.
10. **Prestaties (P9)**: kamp 1% low 79-83 (marge klein); opties: staartsimulatie tot 6 m i.p.v. 8, voxels alleen bij
    LOD0, gecookte build meten.
