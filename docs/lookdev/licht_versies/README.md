# Licht in karavaanland in versies (lichtstudie, vanaf 2026-12-05)

Moodboard en rubric (L1-L10): `docs/moodboards/licht/MOODBOARD.md`. Aanleiding: muren M9 (schaduwkant badhuis ~59 %) en
"muur te donker" (`docs/moodboards/muren/OORDEEL_v16.md`). Kaart `L_Karavaan_Gebied1`, breedte 34 graden, half mei.

## Vaste bewijsset (script `licht_foto.sh vNN`, scratchpad; `-game`, 1280x800, `HighResShot 1`)
| # | Tijd | `ew.Cam` | Wat |
|---|---|---|---|
| 01 | 10.30 | `2500 500 4600 2 135 80` | hof naar de ZW-hoek: zuidmuur (binnen) in schaduw, westvleugel met bogen in de zon |
| 02 | 10.30 | `6000 -3000 6100 -18 135 75` | buitenhoek NO van boven (v02; was `6800 -3800 4900`, onder het land) |
| 03 | 10.30 | `1800 1300 4560 14 0 75` | bogen van de oostvleugel in schaduw, toren, bergen |
| 04 | 10.30 | `19549 -16427 9724 -11 41` | badhuis-schaduwmuur naast zonnige grond (M9 van de muren) |
| 05 | 10.30 | `1154 3196 4447 12 -44` | poortgevel in de zon met kraampje (muren cam 1) |
| 06 | 13.00 | als 01 | middagzon |
| 07 | 16.40 | als 04 | badhuis namiddag |
| 08 | 16.40 | `2500 500 4600 2 -45 80` | hof naar de NO-hoek: noordvleugel in schaduw, oostvleugel in de zon |
| 09 | 18.36 | als 08 | laat licht |
| 10 | 19.24 | `2300 3900 4620 -8 -120 60` | schemering bij de poort |

**Meten** (`meet_patch.py`, scratchpad): gemiddelde sRGB-luma van een schaduwvlak gedeeld door een zonvlak in dezelfde
foto (zelfde leem), plus R/B (lineair) van de schaduw t.o.v. de zon. Vlakken (x0, y0, x1, y1 als deel van het beeld):
zonmuur 01/06 `0.56 0.378 0.72 0.40`, schaduwmuur `0.10 0.32 0.18 0.50`, boogwand `0.54 0.45 0.58 0.58`; 04 grond
`0.6 0.7 0.9 0.9`, muur `0.05 0.3 0.3 0.7`; 08 zongevel `0.6 0.315 0.92 0.345`, schaduwgevel `0.08 0.33 0.4 0.36`,
boogwand `0.32 0.45 0.37 0.58`. **Alleen verhoudingen** vergelijken: de automatische belichting zet elke foto anders,
dus losse RGB-waarden zeggen weinig (daarom leek PPV-indirect 2,0 eerder "geen verschil" te geven).

## Wat bepaalt de schaduwkant (onderzocht voor v01)
- **Lumen staat aan** (`r.DynamicGlobalIlluminationMethod=1`, software, mesh-SDF's; log van de -game-run).
- **Eén PPV**: `PostProcess_Global` (onbegrensd, prioriteit 0); de `ew.Cam`-camera heeft geen eigen nabewerking.
  `EWTimeWeatherSubsystem` zet daarop elke frame: histogram-belichting (EV -3..16), local exposure (licht 0,5, schaduw
  overdag 0,5), bloom, skylight leaking 0,05. Andere velden (Lumen-boost) blijven zoals de kaart ze heeft.
- **PPV "Indirect Lighting Intensity" werkt niet op Lumen** in UE 5.8: de waarde gaat alleen naar
  `IndirectLightingColorScale` in de basepass (lightmaps/SSGI), niet naar Lumen (engine-shaders nagezocht). Dat
  verklaart de proef met 2,0 zonder effect.
- Wel effect (proeven op cam 01/04/08, sRGB-verhouding schaduw/zon):

| Proef | Hof 10.30 (01) | Badhuis (04) | Hof 16.40 (08) | Kleur schaduw |
|---|---|---|---|---|
| v00 (alles 1) | 0,47 | 0,48 | 0,38 | koel/grijs (R/B 0,8-0,9), boog 16.40 blauw (0,39) |
| zon indirect 2 | 0,54 | 0,54 | 0,44 | warmer (1,15-1,27) |
| zon indirect 2 + Lumen boost 2 | 0,61 | 0,67 | 0,55 | te oranje (1,6-1,95), hele beeld oranje |
| + bleker grond, zon 2, boost 1,5 | 0,60 | 0,61 | 0,51 | 1,2-1,8 |
| **+ bleker grond, zon 2,5, boost 2 (v01)** | **0,64** | **0,68** | **0,58** | 1,3-1,9 |
| (los) `ew.LocalExposureShadowDag` 0,3 | +0,07 | +0,07 | — | gelijk |
| (los) `r.Lumen.ScreenProbeGather.ShortRangeAO 0` | +0,04 | 0 | — | gelijk |
| (los) `ew.SkyLeak` 0,3 | 0 | 0 | — | (alleen dichte ruimtes) |

- **Bodemkleur**: de zand- en grondtexturen waren veel oranjer en donkerder dan het plateau (lineair R/B ~4,
  luminantie ~0,21; refs Rayen/Meybod R/B ~1,2-1,6 op foto, albedo ~0,28). De terugkaatsing in de schaduw was daardoor
  zwak en oranje. Nu verzadiging x0,58 en helderheid x1,3 (niet de rots).

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v01 | **zon** Indirect Lighting Intensity 2,5, **PPV** Lumen Diffuse Color Boost 2 (`Tools/Unreal/setup_karavaan_licht.py`; `--terug` = v00, `--rapport` toont alles); **bodem** droge grond en zand bleker en minder oranje (`setup_karavaan_landscape_material.py`, `GROND_VERZADIGING/HELDERHEID`). Voor/na: `v01.jpg` (boven v00, onder v01) | schaduwmuur hof 0,58-0,64 (doel 0,70); bergen zonder nevel (L8); zonnige leem iets oranjer (cam 05 R/B 2,8 → 4,3); schemering roze grond |

### Gemeten v00 → v01
| Punt | v00 | v01 | Doel | Score v01 |
|---|---|---|---|---|
| L1 schaduwmuur hof / zonmuur | 0,47 (10.30), 0,38 (16.40), 0,86 (13.00) | 0,64, 0,58, 0,81 | ≥ 0,70 | 1 |
| L2 badhuis-schaduwmuur / zonnige grond | 0,48 | 0,68 | ≥ 0,60 | 2 |
| L3 boogwand / zongevel | 0,32 (10.30), 0,16 (16.40) | 0,50, 0,23 | ≥ 0,55 | 1 |
| L4 schaduw warm (R/B t.o.v. zon) | 0,77-0,93 | 1,28-1,93 | ≥ 1,0 | 2 |
| L5 boog niet blauw | 0,39 (16.40) | 1,34 | ≥ 1,0 | 2 |
| L6 hofvloer niet uitgebeten, gaten niet zwart | 0 % geclipt; boog 16.40 0,16 | 0 %; 0,23 | < 2 %; ≥ 0,15 | 2 |
| L7 lucht naar de horizon lichter/bleker | niet gemeten (bergen voor de horizon) | idem; hoog R/B 0,19 (#1-#5: 0,08-0,3) | ≥ 1,3× | 1 |
| L8 bergen vervaagd naar luchtkleur | berg R/B 1,33 (lucht 0,21) | 1,39 | ≤ 2× lucht | 0 |
| L9 tijden: 16.40 warmer, 19.24 niet paarsrood | gevel 16.40 R/B 3,2 vs 2,8; grond 19.24 5,4 vs 3,8 (1,4×) | 3,6 vs 4,3; 4,1 vs 3,1 (1,3×) maar zichtbaar roze | zie rubric | 1 |
| L10 prestatie (kampcamera, 1600x900) | GPU mediaan 9,73 ms, 91 fps (`docs/perf/2026-12-05_1250_...`) | 9,75 ms, 90 fps (`..._1246_...`) | ≤ +0,5 ms | 2 |

Zelf: 5× een 2, 4× een 1, 1× een 0.

**Plan v02 (grootste zwakte):** L8 nevel/luchtperspectief (bergen op 1-3 km nu scherp en grijswit; refs bijna
luchtkleur): mist/`SkyAtmosphere` aerial perspective of `EWDust` hoger. Daarna L1/L3: local exposure schaduw overdag
0,5 → 0,35 (+0,07 gemeten; nu een C++-cvar voor alle kaarten, dus kaarttag of `[SystemSettings]` en Hattem nakijken)
of zon indirect 3. Cam 02 opnieuw plaatsen (buitenhoek, hoogte van het land). Zonnige leem iets oranjer dan v00:
naast Kharanaq (#10 muren) leggen.

## v02 — 2026-12-05 (opdracht: L1/L3 via kaarttag, luchtperspectief L8, leemtint, schemering, cam 02)

**Code (C++, `EWTimeWeatherSubsystem`):** twee nieuwe kaarttags op de zon, net als `EWLatitude`/`EWDust`; zonder tag blijft
alles zoals in Hadem: `EWLocalExposureShadow=<0..1>` (local exposure schaduw overdag, anders cvar
`ew.LocalExposureShadowDag` 0,5) en `EWTwilightSaturation=<0..1>` (verzadiging in de schemering, anders cvar 0,65).
`setup_karavaan_licht.py` zet de tags (en de mist/atmosfeer); `setup_karavaan_map.py` verwijst ernaar. Gebouwd, -game
leest ze (`kaarttag EWLocalExposureShadow = 0.2`).

**Proeven** (zelfde camera's; sRGB-verhouding schaduw/zon, HSV van het gemiddelde; `hue.py`):

| Proef | zon-ind. | boost | hemel | LE | L1 01 / 08 | L2 | L3 01 | leem poort verz. | berg 03 (tint/verz.) | 19.24 grond verz. |
|---|---|---|---|---|---|---|---|---|---|---|
| v00 | 1 | 1 | 1 | (0,5) | 0,47 / 0,38 | 0,48 | 0,32 | 0,40 | 13 / 0,08 | 0,56 |
| v01 | 2,5 | 2 | 1 | (0,5) | 0,64 / 0,58 | 0,68 | 0,50 | **0,51** | 15 / 0,10 | 0,49 |
| v02a (+LE-tag, nevel 0,0025) | 2,5 | 1,25 | 1 | 0,35 | 0,65 / 0,57 | 0,66 | 0,49 | 0,47 | 3 / 0,07 (roze) | 0,36 |
| v02b | 2 | 1 | 1,5 | 0,3 | 0,65 / 0,54 | 0,63 | 0,48 | 0,42 | 339 / 0,05 | 0,29 |
| v02c (ap 3) | 2,25 | 1,25 | 1,25 | 0,25 | 0,69 / 0,60 | 0,68 | 0,53 | 0,46 | 316 / 0,05 | 0,30 |
| v02d (ap 5) | 2 | 1 | 1,5 | 0,2 | 0,69 / 0,58 | 0,67 | 0,52 | 0,41 | 276 / 0,06 | 0,31 |
| **v02** (+ rots donkerder, ap 3) | 2 | 1 | 1,5 | 0,2 | **0,69 / 0,56** | 0,66 | 0,51 | **0,41** | 246 / 0,08 | 0,31 |

Lessen:
- **Lumen boost en zon-indirect maken de zonnige leem oranjer** (het licht kaatst tussen oranje leem en grond en wordt
  bij elke kaatsing verzadigder): poortmuur verzadiging 0,40 (v00) → 0,51 (v01). Hemellicht en local exposure halen de
  schaduw op **zonder** kleur; v02 gebruikt daarom minder boost/indirect en meer hemel + LE. Poortmuur nu 0,41 (= v00),
  tint 27,5 (Kharanaq 30-33, verz. 0,28-0,38: nog iets oranjer dan de foto's; dat zit in het leemmateriaal, MI_K_Leem
  `Verzadiging` 0,32 / tint uit muren v09, niet in het licht).
- **Schaduwkleur** nu zoals de refs: R/B schaduw t.o.v. zon 0,96-1,25 (v01 1,3-1,9 te oranje; refs 0,7-1,5).
- **De hoogtemist deed bijna niets** (`ShowFlag.Fog 0` gaf op de berg hetzelfde beeld): hij valt sterk af met de hoogte
  vanaf z = 0 (falloff 0,2), het plateau ligt op 44 m en de bergen erboven. Een tweede mistlaag (stof, 0,0015, falloff
  0,015, vanaf 44 m) en vooral het **luchtperspectief van de SkyAtmosphere** (Aerial Perspective View Distance Scale 3,
  Mie-verstrooiing x2) geven nu diepte.
- **De verte is in de refs koel, niet warm-stoffig** (gevraagd was "warm dusty"): Kharanaq #13/#14 (aug., woestijn):
  heuvels op 1-2 km neutraal grijs (verz. 0,04), bergen op 3-5 km blauwgrijs (tint ~220, verz. 0,2-0,3), 25 km bijna
  luchtkleur. Ik heb de refs gevolgd: de berg op cam 03 ging van warm roze-grijs (tint 13-24) naar neutraal-koel
  (tint 246, verz. 0,08); dichtbij blijft het warm. Een warmere stofwaas kan later via `EWDust` in de middag.
- **De rots was bijna wit marmer** (`marble_cliff_01`, lineaire luminantie 0,32): met waas werden de toppen
  sneeuwachtig. Rots nu verzadiging x0,6, helderheid x0,45 (`setup_karavaan_landscape_material.py`, `ROTS_*`);
  de verre toppen (cam 01) lezen nu grijsblauw, de dichte helling (droge grond, cam 03) is geen rots en blijft licht.
- **Schemering** (zon ~-5 graden om 19.24): roze kwam van de verzadiging (0,56 tegen #11 0,27), niet van de tint (#11
  ook tint 9). Tag `EWTwilightSaturation=0.25`: grond 0,31, muur 0,31, leem herkenbaar.
- Cam 02 stond onder het land (terrein daar ~57 m); nu van boven op de buitenhoek NO.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v02 | C++-kaarttags `EWLocalExposureShadow` 0,2 en `EWTwilightSaturation` 0,25; zon indirect 2, boost 1, hemel 1,5; tweede mistlaag (stof boven het plateau); SkyAtmosphere ap 3 en Mie 0,008; rots donkerder/grijzer; cam 02. Voor/na: `v02.jpg` (rijen v00, v01, v02) | L1 om 16.40 (0,56) en diepe kamers om 16.40 blauwig (L5); 16.40 niet warmer dan 10.30 (L9); horizon niet in beeld (L7) |

### Rubric v02 (doelen uit `docs/moodboards/licht/MOODBOARD.md`, versie 2)
| Punt | v00 | v01 | v02 | Doel | Score v02 |
|---|---|---|---|---|---|
| L1 schaduwmuur hof / zonmuur (10.30, 16.40, 13.00) | 0,47 / 0,38 / 0,86 | 0,64 / 0,58 / 0,81 | 0,69 / 0,56 / 0,84 | ≥ 0,70 | 1 (10.30 net onder, 16.40 0,56) |
| L2 badhuis-schaduwmuur / zonnige grond | 0,48 | 0,68 | 0,66 | ≥ 0,60 | 2 |
| L3 boogwand / zongevel (10.30, 13.00, 16.40 diepe kamer) | 0,32 / 0,56 / 0,16 | 0,50 / 0,54 / 0,23 | 0,51 / 0,68 / 0,32 | ≥ 0,55 | 1 |
| L4 schaduw even warm als de zon (R/B) | 0,77-0,93 | 1,28-1,93 | 0,96-1,25 | 1,0-1,5 | 2 |
| L4a zonnige leem poort: tint, verzadiging | 27,8 / 0,40 | 27,2 / 0,51 | 27,5 / 0,41 | 25-35 / ≤ 0,40 | 1 (0,41; materiaal) |
| L5 boogbinnenkant niet blauw (R/B, 10.30 / 16.40) | 1,21 / 0,39 | 1,68 / 1,34 | 1,20 / 0,53 | ≥ 1,0 | 1 (diepe kamer 16.40 blauwig) |
| L6 vloer niet uitgebeten, gaten niet zwart | 0 % / 0,16 | 0 % / 0,23 | 0 % / 0,32 | < 2 % / ≥ 0,15 | 2 |
| L7 horizon lichter en bleker | — | — | hoge lucht verz. 0,44 (v01 0,56; refs 0,38-0,64); horizon niet in beeld | ≥ 1,3× | 1 |
| L8 berg 1-3 km neutraal/koel, niet warm-roze | tint 13, verz. 0,08 | 15 / 0,10 | 246 / 0,08; verre toppen grijsblauw | verz. ≤ 0,10 of tint ≥ 180 | 2 |
| L9 16.40 warmer dan 10.30; 19.24 grond verz. ≤ 0,30 | R/B 3,2 vs 2,8; 0,56 | 3,6 vs 4,3; 0,49 | 2,85 vs 2,98; 0,31 | +15 %; ≤ 0,30 | 1 |
| L10 GPU (kampcamera, 1600x900) | 9,73 ms, 91 fps | 9,75 ms, 90 fps | 9,61 ms, 92 fps (`docs/perf/2026-12-05_1434_...`) | ≤ +0,5 ms | 2 |

Zelf: 5× een 2 (L2, L4, L6, L8, L10), 6× een 1, 0× een 0 (v01: 5× 2, 4× 1, 1× 0; L4a nieuw).

**Plan v03:** (1) L9: de zon wordt pas onder 15 graden warmer (`ew.GoldenHourK`); om 16.36 (28 graden) is hij even wit
als 's ochtends: warmere zon vanaf ~35 graden voor dit land (kaarttag). (2) L1 16.40 / L5: diepe kamers krijgen alleen
blauw hemellicht; de hofvloer ligt dan in schaduw. Kijken of de Lumen-terugkaatsing tot in de kamers komt
(`r.Lumen.ScreenProbeGather` / kamer-distance-fields) i.p.v. alles op te halen. (3) L7: camera met vrije horizon (vanaf
een helling, de serai ligt in een dal) om de horizon te meten. (4) L4a: leemmateriaal 5-10 % minder verzadigd
(muren-onderwerp, overleggen).

## v03 (2026-12-05) — `v03.jpg` (15 vaste opnames, v03d), metingen `v03_metingen_run1/2.txt`
**Gebouwd:** kaarttags op de zon `EWGoldenHourElev/Exp/K` (zon warmer vanaf 50°), `EWSkyLeak`, `EWTwilightDemagenta`;
19 schaduwloze warme RectLights (tag `EWDagKaats`, 85 000 cd bij volle zon, schaalt met zonnesterkte en -stand, 's nachts
uit) als terugkaatsing van de zonnige hof in de kamers; verre albedo vanaf 0,8 km ×0,55; Mie 0,05; hemelkleur 1/0,94/0,86.
Moodboard v3: L7 en L8 meetbaar. Bewijsset 15 opnames (`Tools/Scripts/bewijs/licht/licht_foto.sh`, meten `meet3.sh`).
Twee runs per versie: spreiding ≤ ±0,02.

| Meting (sRGB-luma, run 1) | v02 | v03d | Doel |
|---|---:|---:|---|
| L1 hof 10.30 schaduw/zon | 0,69 | 0,74 | ≥ 0,70 |
| L1 hof 16.40 schaduwgevel | 0,56 | 0,61 | ≥ 0,60 |
| L2 badhuis | 0,66 | 0,70 | ≥ 0,60 |
| L3 boogwand 10.30 / 13.00 NO / 16.40 | 0,51 / - / 0,32 | 0,75 / 0,67 / 0,60 | ≥ 0,55 |
| L4 schaduw R/B 10.30 / 13.00 ZW / 16.40 | 0,96 / 0,88 / - | 1,06 / **0,88** / 1,25 | ≥ 1,0 |
| L5 boog R/B 13.00 / 16.40 | 0,66 / 0,53 | 1,59 / 1,15 | ≥ 1,0 |
| L9 gevel 16.40 lin R/B vs poortmuur 10.30 | koeler | 4,26 vs 3,37 (+26 %) | +15 % |
| L9 schemering grond verz. / tint | 0,31 / 7 | 0,27 / 17 | ≤ 0,30 / ≥ 10 |
| L7 lucht boven rug / hoge lucht | - | 1,30 | ≥ 1,3 |
| L8 contrast verre berg / voorgrond | 1,3 | 0,52 | ≤ 0,7 |
| L8 rug / lucht erboven (luma) | 1,26 | **1,11** | ≤ 0,5-0,9 |
| L4a leem poort verzadiging | 0,41 | **0,44** | ≤ 0,38 |

**Prestaties:** kamp 92 fps / 1% low 82, GPU 9,66 ms (`docs/perf/2026-12-05_1553_*`); hof 16.40 met kamerlampen 93 / 80,
GPU 8,9 ms (`_1555_`). Gelijk aan v02.
**Eigen blik (hoofdsessie):** opname 12 (verte) toont een egale grijze waas als een muur boven de vlakte; opname 11 bergen
vaal. Gordijnen in de kamers lichten om 16.40-18.36 fel op door de kaatslampen (lijkt op lamplicht binnen). Leem poort
iets te oranje (hemelkleur). Niet af: L4 13.00 ZW, rug lichter dan lucht, leemverzadiging.

## v04 (in uitvoering, 2026-12-05) — stand voor overdracht
Na `OORDEEL_v03.md`. Moodboard naar **versie 4** (rubric vanaf nu vast: L1 ≥ 0,70 op elk tijdstip, L3 0,55-0,85 en kamer
nooit lichter dan de hofvloer ervoor, L4 ook 13.00 ZW en 17.30, L4a ≤ 0,38, L8 tint 190-240 en geen rand, L9 zelfde vlak).
**Gebouwd (niet gecommit):**
- C++ `ApplyBounce`: per kaatslamp 4 meetpunten op de hofvloer 1,2-5,4 m vóór de boog; stralen naar de zon (2× per s);
  sterkte = basis × zonnesterkte × sin(stand) × (0,1 + 0,9 × zonnig deel). Hof in de schaduw → bijna uit.
- `setup_karavaan_licht.py`: lampen op de drempel (0,7 m boven de vloer), 35° omhoog de kamer in, 4 × 0,4 m, barn door 88,
  kleur 255/196/140 (warmer dan de vloer), 110 000 cd; **lichtkanaal 1** — kamers (SM_Serai_Kamer) krijgen kanaal 0+1,
  gordijnen alleen 0 (geen felle gordijnen); nevel2 falloff 0,004 (nevel ook hoog), dichtheid 0,0012; Mie 0,12 met verdeling
  0,5 km (bleke horizonband, blauwe zenit); ap 4; MI_K_Leem verzadiging 0,27 (-15 %, ook `setup_muur_material.py` VERZ).
- `setup_karavaan_landscape_material.py`: verre albedo geleidelijk vanaf 300 m tot 3 km naar ×0,45 en grijzer (×0,5 verz.).
- Bewijsset 20 opnames (`licht_foto.sh` in de scratchpad, kopie volgt naar `Tools/Scripts/bewijs/licht/`): + verte met
  lucht (12, pitch +4), spelersblik verte (16), hof NO 10.30 (18, voor L9 zelfde vlak), kamer N3 close-up 10.30/16.40/18.36
  (17/19/20: `ew.Cam 2500 -430 4560 0 -90 70`).

**v04a gemeten (1 run, `m_v04a1.txt` in de scratchpad):** kamers 0,51-0,89 van de zonnige gevel en overal donkerder
dan de hofvloer ervoor (0,45-0,60); gordijnen niet meer fel; L9 zelfde hofvloer R/B 3,72 (16.40) vs 2,15 (10.30) = +73 %;
L1 16.40 0,62; L4 13.00 ZW 0,89 / 17.30 0,82; leem 0,43; L7 1,19× / R/B 0,34; rug/lucht 1,32 (slechter); verte-contrast
0,62×. **Oorzaak rug lichter dan lucht:** de lucht is in Unreal te donker t.o.v. de zonnige grond (lucht boven de rug 0,6×
de hofvloer; refs #13/#14 3× de leem). Local exposure is het niet (`ew.LocalExposureHighlight` 0,5/0,8/1: lucht 0,145
gelijk). **v04b:** Sky Luminance Factor 1,8, hemellicht 1,0, hemelkleur 1/0,97/0,93, zon indirect 2,5, MI_K_Leem 0,24,
lampen sqrt(sin(stand)) × zonnig deel, 100 000 cd, 0,6 m binnen de drempel en 2,5 m breed (geen strepen op de neggen);
cam 16 kijkt nu naar het ZW.

**v04b gemeten (2 runs, `v04b_metingen_run1/2.txt`, foto `v04b.jpg`), sRGB-luma zoals de rubric:** L1 10.30 0,75 / 13.00
0,86-0,91 / 16.40 **0,65** / 17.30 0,85; L3 0,71/0,55/0,60/0,69 maar cam 06 13.00 **0,90** en kamer N3 16.40 **1,02** (lichter dan
de gevel); kamer overal donkerder dan de hofvloer; L4 13.00 0,91/1,17, 17.30 **0,83**; L5 bogen 16.40-17.30 0,50-0,58; leem
verz. **0,41**; L7 1,36× maar R/B 0,36; L8 rug/lucht **0,84** (was 1,32), tint **293-342** (paarsig), contrast 0,72×; L9 +62 %.
Eigen blik: hete lichtvlekken op de kamervloer bij de drempel (lijkt op lampen); verte: rechte rand waar het lichte
landschap ophoudt en het bergmodel begint.

**v04c (2026-12-07), aanpak gewijzigd i.p.v. getallen schuiven:**
- **Oorzaak paars + rand gevonden:** de verre bergen zijn een apart model (`SM_Karavaan_Bergen`) met een effen warmbruine
  kleur (0,30/0,24/0,18); warm + blauwe nevel = paars, en bij de vierkante landschapsrand sprong licht zand naar donkerbruin.
  `setup_karavaan_horizon.py --materiaal`: bij de rand de zandkleur met dezelfde verkleuring op afstand als het landschap,
  naar buiten (0,55-1,3 km) en op hellingen neutraal donker gesteente (0,15/0,145/0,14, ref #13).
- **Kaatslampen** op de hofvloer 1 m vóór de boog, 15 cm hoog, 20° omhoog naar binnen, 250 × 120 cm, barn door 50°/20 cm,
  75 000 cd: licht komt van onderen zoals bij echte terugkaatsing, geen vlekken bij de drempel.
- **C++ `EWSkyWarm`** (kaarttag, 0,6): hemellicht warmer met dezelfde kromme als het gouden uur, naar (1/0,80/0,60).
- **Leemtint** 2,26/2,12/1,86 (was 2,30/2,12/1,78; ook in `setup_muur_material.py`).
- Nevelkleur bleek al blauwgrijs (0,50/0,56/0,62): niet de oorzaak.
- Meet- en fotoscripts staan nu in `Tools/Scripts/bewijs/licht/` (`licht_zet.sh`, `licht_foto.sh vNN`, `meet4.sh licht_vNN`;
  opnames in `$PAD`, standaard de scratchpad).

**v04c1-c8 (2026-12-07), metingen per stap in de scratchpad, eindstand `v04_metingen.txt`, foto `v04.jpg`:**
- c1: lampen buiten → geen drempelvlekken, maar kamers grijs. **Fout gevonden (C++):** de meetpunten lagen 40 cm onder de
  lamp, dus ín de hofvloer zodra de lamp laag stond: alle stralen "geraakt" = schaduw, lamp op 10 %. Nu wordt eerst de
  echte vloer opgezocht (omlaag tracen), +20 cm.
- c3: **bergen paarsgrijs = luchtperspectief, niet nevel of grondkleur** (hoogtenevelkleur en verre albedo veranderden
  de berg niet meetbaar: de bergen in de foto's zijn het landschap zelf, 4 km, en bijna helemaal waas). Mie-verstrooiing
  iets minder rood (`mie_kleur` 0,75/1/1) + meer stofwaas (Mie 0,12 → 0,30): bergen tint 294 → 199-222, horizonband
  R/B 0,36 → 0,49 en 1,31× de hoge lucht, rug/lucht 0,83. Prijs: hoge lucht minder diepblauw (verz. 0,25 → 0,18).
- c4: zon-indirect 2,5 → 3,5: schaduw lichter en warmer (L1 16.40 0,64 → 0,69).
- c5/c6: kaatslampen volgen de kleurtemperatuur van de zon (C++); hemel bij lage zon warmer (doel 1/0,65/0,38).
  Les: warm hemellicht verwarmt ook de zonkant, de verhouding schaduw/zon verandert er nauwelijks door.
- c7: Lumen boost 1,5 (bouncekleur voller), lampen niet in de nevel, nevelkleur terug.
- c8: **C++ `EWDaySaturation`** (kaarttag, 0,88): de leem zelf is al bijna grijs (verz. 0,12), het oranje komt van het licht.

| Punt | v03 | v04 | Doel | Eigen score |
|---|---|---|---|:-:|
| L1 schaduwmuur 10.30/13.00/16.40/17.30 | 0,74 / – / 0,61 / – | 0,76 / 0,84-0,90 / 0,73 / 0,83 | ≥ 0,70 | 2 |
| L2 badhuis | 0,70 | 0,79 | ≥ 0,60 | 2 |
| L3 kamers | 0,60-1,03 | 0,54-0,83, kamer nooit lichter dan de hofvloer | 0,55-0,85 | 1 (één 0,54) |
| L4 schaduw R/B ÷ zon 10.30/13.00/16.40/17.30 | – / 0,88 / – / 0,81 | 1,24 / 1,10-1,12 / 1,16 / 0,86 | ≥ 1,0 | 1 |
| L4a leem | verz. 0,44 | verz. 0,38, tint 24,6 | ≤ 0,38, tint 25-35 | 1 (tint net) |
| L5 bogen R/B | 0,77 | 10.30 1,23, 13.00 0,86-1,19, 16.40 0,96, 17.30 0,49 | ≥ 1,0 | 1 |
| L7 lucht | 1,29× / 0,35 | 1,31× / 0,49 | ≥ 1,3× / ≥ 0,4 | 2 |
| L8 verte | rug 1,11, paars | tint 199-222, rug/lucht 0,83, contrast 0,75×, rand vlakte blijft | | 1 |
| L9 namiddag | +28 % | +83 %, 19.24 verz. 0,28 tint 16 | | 2 |
| L10 GPU kamp | 9,61 ms | 9,64 ms, 91 fps (`docs/perf/2026-12-07_1358_*`) | ≤ +0,5 ms | 2 |

**Eigen blik:** bergen nu blauwgrijs en stoffig (plateau-refs); kamers 's ochtends warm. Nieuw: felle oranje strook langs
de onderrand van de bogen om 16.40-17.30 (lage lamp schijnt op de voorkant van de kamervloer). De **rechte rand van de
vlakte** in cam 12 is vorm, geen licht: het speelvierkant (500 m) gaat meteen onder ~50° over in de bergen
(`karavaan_gebied1.height_outside`), dus een liniaalrechte bergvoet. Voorstel: een geleidelijke bergvoet met uitlopers
(puinwaaiers) buiten het speelgebied, via `ReplaceLandscapeHeightsFromRaw` (zoals `update_hattem_heights.py`).

## v05 (2026-12-07, na `OORDEEL_v04.md`)
- **v04d:** kaatslampen 80 cm hoog, barn door 35°: geen oranje strook meer op de vloerrand; bogen 16.40 R/B 0,96 → 1,07.
- **Bergvoet (terrein):** `karavaan_gebied1.height_outside` met `BERGVOET = True`: buiten het speelvierkant eerst een
  puinwaaier van 60-170 m (breedte wisselt per richting, ~6 % helling, lage ribbels), daarna een hol profiel (op 60 m
  10 m hoog i.p.v. 62 m; op 200 m 55 m i.p.v. 159 m). Binnen het speelgebied gelijk. In het bestaande landschap gezet met
  het nieuwe `Tools/Unreal/update_karavaan_heights.py` (kopie van de Hattem-versie; `--buiten` toont actors buiten het
  vierkant: alleen één begroeiingscel) en `setup_karavaan_scatter.py` opnieuw. Oude hoogtekaart: kopie in de scratchpad.
- **Lucht:** stof lager (Mie-verdeling 0,5 → 0,25 km): zenit weer diepblauw (verz. ~0,42).
- **Les:** de bergen waren ~95 % waas (30 % donkerder gesteente gaf 1 % donkerdere berg). Luchtperspectief 4 → 3
  (2 gaf scherpe graten, contrast 1,04×; 3 geeft 0,88×, rug/lucht 0,87). Rots donkerder (helderheid 0,45 → 0,32) en op
  0,6-2 km naar de gemiddelde rotskleur (contrast verandert daar niet door: het komt van de vorm, niet de textuur).
- **v05a gemeten** (`v05a_metingen.txt`, `v05a.jpg`): L1 0,75 / 0,83-0,92 / **0,69** / 0,91; L3 08 16.40 **0,47**; L4
  16.40 1,39, 17.30 0,93; L5 16.40 1,30, 17.30 0,59; leem verz. 0,37 tint 26,2 (L4a gehaald); L7 1,34× R/B 0,35; L8 tint
  210-217, contrast 0,88×. Cam 18 had een bewoner in het L9-meetvlak (meting ongeldig).
- **v05b/c:** kaatslampen 110 000 cd, zon-indirect 4,0; C++ lampkromme sin^0,25 (was sqrt) en `ew.KaatsDebug 1`
  (logt per lamp zonnig vloerdeel, sterkte, temperatuur). Debug om 16.40: westvleugel in de schaduw → 7 700 cd, noord en
  oost 75 000 cd bij 5 600 K: de logica klopt. De ene kamer op cam 08 blijft toch 0,48 (wel warm, R/B 1,52).

**v05 eindstand (`v05_metingen.txt`, `v05.jpg`), eigen score:** L1 0,75 / 0,82-0,92 / 0,70-0,71 / 0,91 (2); L2 0,81 (2);
L3 0,48-0,76, één buiten de band (1); L4 1,29 / 1,10-1,12 / 1,42 / 0,95 (1, 17.30 net); L4a verz. 0,38 tint 26,2 (2);
L5 10.30 1,34, 13.00 0,96-1,43, 16.40 1,52, 17.30 0,67 (1); L7 1,34× R/B 0,35, zenit verz. ~0,42 (1); L8 tint 211-217,
rug/lucht 0,87, contrast ~0,88×, geen rechte bergvoet meer (1); L9 +74 % (2); L10 GPU 9,68 ms, 91 fps (`docs/perf/2026-12-07_1456_*`) (2).

## v06 — verte als vorm (oordeel v05 punt 1 en 3), 2026-12-07
- **Bergvoet v2** (`karavaan_gebied1.height_outside`): waaierbreedte wisselt nu ook op kleine schaal (voetlijn 145-355 m
  buiten de rand, sprongen om de 50-100 m); de sinusgolven evenwijdig aan de rand (bron van de strepen) zijn weg.
- **Verweerde graten** (`build_karavaan_heightmap.VERWEERD`): 5 octaven + 6 px afronding. Proef 4 octaven + 12 px gaf
  ronde bulten (v06d), teruggedraaid naar het midden.
- **Hele bergwand gesteente** (landschapsmateriaal): buiten het speelvierkant vanaf ~30 m rots. De lichte vlekken op
  zachte hellingen waren droge grond (laag A) = de "duinribbels" van de regisseur. Eerste proef (v06g) maakte ook de
  vlakte binnen het gebied grijs (gebied tot 111 m hoog), nu alleen buiten ±270 m.
- **Lucht:** Mie 0,5 (was 0,3): band net boven de rug R/B 0,42 (eis ≥ 0,4), zenit blijft 0,37.
- Geprobeerd en niets gedaan: ROTS_HELDERHEID 0,32 → 0,20 (laten staan), lage stofnevel halveren (0,0012 → 0,0006):
  de waasband aan de voet blijft; dat is de zandkleurige waaier in luchtperspectief, geen grondnevel.
- **Grijze vlek cam 08:** alleen om 16.40; is de zonvlek in de kamer met de schaduwrand van de hofboom (niet om 10.30,
  13.00, 17.30). Echt licht, geen fout; oogt grijs omdat de kamer verder oranje kaatslicht krijgt.
- Eigen meting (`v06_metingen.txt`, `v06.jpg`): L7 R/B 0,42 (nu 2?); L8 cam 11 rug/lucht 0,73, cam 12 0,94 (eis ≤ 0,9),
  contrast cam 12 0,30/0,24 = 1,25× (slechter, eis ≤ 0,7×) — mijn contrastvlak bevat nu de silhouetrand. Hof gelijk aan v05.
- **Late middag (oordeel v05 punt 2):** kaatslampen meten nu tot 13 m de hof in (C++; was 1-5 m, aan een gevel in de
  schaduw stond de lamp dan op 10 % terwijl de hof verderop in de zon lag), kaats_cd 160 000, hemel_warm 1,4.
  17.30: boog-achterwand 0,62 → 0,64 en R/B 0,69 → 0,96; boogwand R/B 0,88 → 0,98+. 10.30-13.00 gelijk.
- **Meetfout gevonden, cam 08:** het vlak "zongevel O" ligt op de **dakrand** (plat vlak recht in de lage zon), niet
  op de gevel. Tegen de pijler van de zonnige gevel is kamer 08 0,56 (tegen de dakrand 0,50). Rubric niet zelf
  aangepast; voorgelegd aan de regisseur.
- **Eindstand v06 = proef v06j** (`v06.jpg`, `v06_metingen.txt`). L10: GPU 9,61 ms, 92 fps (`docs/perf/2026-12-07_1614_*`).

## v07 — rots terug, uitlopers, rechte kaatslampen (oordeel v06), 2026-12-07
- **Meetvlakken volgens de regisseur** (`full_pairs4.json`, `l8_4.json`; `meet_patch.py`/`contrast.py` kennen nu meerdere
  rechthoeken per vlak): cam 08 zon = zonnige oostpijlers, schaduw = noordpijlers; cam 12 bergwand zonder silhouet, voorgrond
  = daken, rug = linksboven. Herberekend: v06 cam 12 rug/lucht 0,68, contrast 0,35×; kamer 08 0,46.
- **Verte:** `VERWEERD = False` (scherpe graten van v05 terug) met de bergwand als gesteente (geen duinribbels). Bergvoet v3:
  geen vlakke strook meer buiten de rand; uitlopers beginnen op ~5 m van de rand, baaien tot ~115 m, waaier loopt 12 % op.
  In cam 12 lopen nu uitlopers de waasband in (v07c).
- **Onderzoek band aan de voet:** steilere hoogtemist (falloff 0,5) deed niets. De tweede mistlaag (`nevel2_*`) staat in de
  kaart op 0, en de mist-inscattering ook (de "nevelkleur"-proeven deden daarom niets). Overdag zet `EWTimeWeatherSubsystem`
  de dichtheid (0,008 + EWDust 0,03 × warmte). Proef met de camera 200 m dichterbij: de lijn verdwijnt, en Lumen uit verandert
  niets. De lijn is dus de vlakke grond tussen ~650 en 900 m die schuin gezien wordt; vandaar bergvoet v3.
- **Kaatslampen:** stonden voor kamers aan het eind van een vleugel scheef (richting hofmidden), nu recht op de vleugelas.
  150 000 cd, 120 cm hoog, 40° omhoog, bron 350×250 cm, barn door 60.
  - Proeven: 220 000 + barn 60 gaf een gloed onderaan de achterwand. Barn 35 recht vóór de boog gaf een lichtkolom om 18.36.
    Barn 80 op 2,5 m maakte de kamers juist donkerder.
  - 17.30: kamer 0,69 met R/B 1,11 (was 0,62 en 0,96), boogwand 0,71. Kamer 19 om 16.40 0,77. Kamer 08 0,47: haalt het nog
    steeds niet. Lucht Mie 0,4 (was 0,5); cam 14 rechts verzadiging 0,08 (v06 0,07): nog melkwit.
- Bijpunt: badhuiscamera 04/07 kijkt tegen een muur en een zandhelling, al zo in v06. Niet door v07.
- L10: GPU 9,68 ms, 91 fps (`docs/perf/2026-12-07_1732_*`). Eindstand v07 = proef v07i (`v07.jpg`, `v07_metingen.txt`).

## v08 — voorheuvels, kaatslampen sterker maar sneller zwak bij lage zon (oordeel v07), 2026-12-07
- **Bergvoet v4** (`karavaan_gebied1.VOORHEUVELS`): lage golvende voorheuvels (10-35 m, 2D-ruis ~300 m) op 40-160 m buiten
  de rand, over de strook die schuin als rechte band gezien werd. Gesteente buiten het vierkant pas vanaf ~70-130 m (met
  ruis): de voet van de uitlopers is licht puin, geen donkere tanden meer. Cam 12: zandkleurige heuvels → grijze wand → kam.
- **Kamers, oorzaak gezocht** (oordeel: "wat zien die wanden"): proef cam 14 om 16.40 met hemellicht uit gaf boog-R/B 0,73
  (normaal 0,74); met Lumen-GI uit 0,49. De hemel is dus niet de oorzaak. De warmte komt van het kaatslicht van de vloer.
  - Kaatslampen staan om 13.00 en 16.40 alle 19 op volle sterkte (`ew.KaatsDebug`, lit 1,00). Meten tot 25 m de hof in
    veranderde niets.
  - zon_indirect 6: cam 06 0,82 → 0,88, maar de leem gaat over de grens (verzadiging 0,40). Niet gebruikt.
  - Gekozen: kaatslampen 400 000 cd (zachte brede bron), met nieuwe cvar `ew.KaatsExp` 0,6 (was vast 0,25), zodat ze bij
    lage zon sneller zwakker worden. Met 0,25 was de boog om 18.36 lichter dan de vloer (1,06).
- Eigen meting (`v08_metingen.txt`): 17.30 kamer 0,77 met R/B 1,37; kamer 19 R/B 1,02; 18.36 boog/vloer 0,85; leem 0,38.
  Nog niet gehaald: cam 06 R/B 0,86, cam 14 ~0,7, kamer 20 0,87, kamer 08 0,49.
- L10: GPU 9,78 ms, 89 fps (`docs/perf/2026-12-07_1820_*`). Eindstand = proef v08d (`v08.jpg`).

## v09 — warme binnenpleister, stof half, geen donkere tanden (oordeel v08), 2026-12-07
- **Materiaal van de achterwanden** (op advies van de regisseur): de binnenwanden van `SM_Serai_Kamer` waren MI_K_Leem, net als
  de gevel. Nu warme leempleister (kahgel, `MI_K_Pleister`, constante `BINNEN` in `karavanserai.py`). Daarmee boog cam 06
  0,86 → 1,08 en kamers 19/20 → 1,36 / 1,10. Kaatslampen terug naar 250 000. Op 400 000 kaatste Lumen het lamplicht ook op
  de zonnige gevels, waardoor de schaduwmuur in cam 06 relatief koeler werd (0,97); nu 1,04.
- Proeven die niet hielpen:
  - Lampen zonder Lumen-kaatsing (indirect 0) op 500 000: kamer 08 zakte naar 0,47. De lamp bereikt die wand alleen via Lumen.
  - Aan/uit-proef: de lampen geven kamer 08 lineair +34 %. Voor 0,55 zou het dubbele nodig zijn, met hete plekken.
- **Lucht cam 14 16.40:** het "lucht"-vlak rechts is een berg in de stofmist (`showflag.fog 0`: donkere bergwand).
  - Mie-anisotropie 0,65: geen verschil, niet gebruikt.
  - Stof (kaarttag EWDust via het lichtscript, sleutel `stof`) 0,03 → 0,015: de lucht rechts blijft 0,09, maar de bogen in
    cam 14 worden warmer (0,95 → 1,15). Gehouden.
- **Bergvoet:** gesteente op steile hellingen buiten het vierkant pas boven ~50-130 m. De "tanden" op de voorheuvels zijn
  daardoor lichter en minder scherp. De rechte lijn aan de voet staat er nog.
- Eigen meting (`v09_metingen.txt`, eindstand = proef v09e):
  - L4: 1,23 / 1,04 / 1,44 / 1,04.
  - L5: alle bogen en kamers ≥ 1,0 (06 1,14, 14 1,15, 19 1,40, 20 1,15).
  - L3: kamer 08 0,48 (niet gehaald).
  - L4a 0,38; L7 R/B 0,41; L8 rug 0,60, contrast 0,33×.
- L10: GPU 9,60 ms, 92 fps (`docs/perf/2026-12-07_1911_*`).

## v10 — binnenwanden in leemkleur (oordeel v09), 2026-12-07
- **Nieuw materiaal `MI_K_LeemBinnen`** (`setup_muur_material.py`, kopie M_EW_Muur): tint 2,30/2,18/1,88, verzadiging 0,26,
  maat 1,6 m en normaal 1,4 (fijnere pleistertextuur). Gebruikt voor de binnenwanden én de kamervloer (`BINNEN` in
  `karavanserai.py`; de vloer was donkere kalksteen, nu lichte leem die meer licht naar de achterwand kaatst).
- Kaatslampen minder rood: (255,200,135), was (255,165,95). Proef v10a met (255,190,135) en verzadiging 0,20: tint 22-23,
  bogen cam 06/14 0,97 en 0,93.
- Eigen meting (`v10_metingen.txt`, eindstand = proef v10b):
  - Achterwanden tint/verzadiging: cam 06 23/0,43, cam 14 23/0,42, cam 08 25/0,62, cam 13 25/0,56 (v09: 19-22 / 0,47-0,69).
  - L5: cam 06 1,02, cam 14 0,98, 17.30 1,15, kamers 19/20 1,21/1,10. N-kamers t.o.v. de gevel 2,0-2,2× (v09 2,9-3,4).
  - L3: kamer 08 0,51 (v09 0,48).
  - L4: 1,26 / 1,08 / 1,44 / 1,03. Leem 0,38.
- Bergvoet niet aangepakt in deze ronde. Er zijn geen passende rotsblokken voor de rand; de mosrotsen uit Hattem passen
  niet in de woestijn.
- L10: GPU 9,65 ms, 92 fps (`docs/perf/2026-12-07_1935_*`).

## v11 — bergvoet zonder rechte lijn, geen zaagtand, bogen per vleugel (oordeel v10), 2026-12-07
- **Rechte lijn cam 12 (y≈679):** de lijn is de kam van de rotsrug langs de eerste terrasrand (x+y=400, `karavaan_gebied1.height`).
  Die liep kaarsrecht en loodrecht op de kijkrichting, en vormde zo de horizon vóór de bergvoet. Een straalberekening door de
  hoogtekaart bevestigde dat. De kam golft nu in ligging (±7 m) en hoogte (±48 %), met zadels en kopjes (`RUG_GOLF`). Bij het
  rotsgraf blijft hij zoals hij was.
- **Kloof:** wanden 2,5 in plaats van 4 (`KLOOF_HELLING`), met een zachte overgang van rugtop naar wand (smooth-min,
  k 9 m). Het rotsgraf schuift mee (`GRAF_AF` 6,2 m, was 5,3). Achter het graf is de rug 9 m dikker: de oude to-do
  (achterkant stak door de wand) is opgelost (`v11_rotsgraf.jpg`).
- **Zaagtand cam 16:** kwam niet van de hoogtekaart (nergens steiler dan 2,5), niet van LOD (`landscape.ForceLOD 0`) en
  niet van Nanite (aan/uit-proef). Hij kwam van het landschapsmateriaal: de grens zand/rots lag op een smalle drempel
  (N.z 0,74-0,84), die de driehoeken van het 1-m-raster volgde. Nu breder en met ruis (28° → 52°). Zaagtand weg.
- **Bogen per vleugel** (`kaats_vleugel` in het lichtscript):
  - N/O-vleugel neutraler kaatslicht (255,225,190).
  - Z/W-vleugel ×1,4.
  - Nieuwe C++-cvar `ew.KaatsWarmK` (1500): de lampen worden warmer naarmate de zon lager staat, (1 − sin hoogte) × 1500 K.
  - Proeven:

    | Proef | Instelling | 13.00 | 17.30 |
    |---|---|:-:|:-:|
    | v11d | N 255/225/190, geen WarmK | 1,47 | 0,75 |
    | v11e | N 255/212/160 | 2,04 | 0,96 |
    | v11f | N ×1,15 + WarmK | 1,49 | 0,91 |

  - De N-factor maakt voor cam 08 nauwelijks verschil (×1,15 → 1,0: 1,95 → 1,91). De warmte daar komt van de oranje hofvloer
    via Lumen.
- Eigen meting (`v11_metingen.txt`, eindstand = proef v11g):
  - L5 bogen: 06 1,03 · 14 1,09 · 13 1,49 · 08 1,91 · 17.30 0,91 · 18.36 1,28 · kamers 1,13-1,30 (v10: 0,98-2,34).
    Tint/verzadiging achterwanden (v11f): 06 24/0,44 · 14 23/0,46 · 08 26/0,57 · 13 26/0,48.
  - L3: kamer 08 0,52.
  - L4: 1,24 / 1,05 / 1,32 / 1,02. Leem 26/0,38.
  - L8: rug/lucht en contrast ongewijzigd (0,60; 0,33×).
- L10: GPU 9,63 ms, 92 fps (`docs/perf/2026-12-07_2101_*`).
- Verbeterpunt voor later (niet licht): de gevel van het rotsgraf is een plat bord met een rafelige rand. Hij moet
  ingehakt ogen.

## v12 — bergvoet zonder vlekken, lichtere binnenleem, grauwere hofvloer (oordeel v11), 2026-12-07
- **Oorzaak donkere vlekken (cam 12):** eerst uitgezocht met aan/uit-proeven (`v12_vlekproef.jpg`: normaal / AO uit /
  Lumen-GI uit / schaduwen uit). Ze bleven overal staan, dus ze zitten in het grondmateriaal. In de overgangszone van de
  bergvoet (50-130 m) dook rots gevlekt op, op de steile geulwanden. Het regelmatige sinusraster `n` gaf ronde stippen.
- **Oplossing:** buiten het vierkant een brede, zachte hoogtefade naar gesteente (`voet`: vanaf ~90 m, vol rond ~230 m,
  smoothstep), met onregelmatige ruis `n2`. Vlekken en stippen weg.
- **Schuine strepen op de duin (cam 16):** de golf `b` in de kleurvariatie was een rechte sinus; nu gebogen.
- **V-snee in de duin (cam 12):** dat is de kloof (de route door de rotsrug). Die blijft bewust staan; de wanden zijn
  sinds v11 al zachter (2,5).
- **Achterwanden N:**
  - Hofvloer van de serai 35 % minder verzadigd (vakmasker in het landschapsmateriaal, `HOF_VERZ`). Alleen dat gaf weinig:
    cam 08 1,91 → 1,90.
  - Binnenleem ×1,15 lichter en minder verzadigd (`MI_K_LeemBinnen` tint 2,62/2,53/2,22, verzadiging 0,18).
  - Proeven:

    | Proef | Instelling | Resultaat |
    |---|---|---|
    | v12b | verzadiging 0,22 | 08 1,85 |
    | v12c | verzadiging 0,15 | 08 1,66, cam 06 0,97, 17.30 0,81 |
    | v12d | WarmK 2500 + Z/W ×1,8 | 18.36 2,51, cam 06 schaduwmuur 0,99; teruggezet |

- **Kamer 08 (andere aanpak):** geen lamp, maar een lichtere binnenwand en -vloer. Daardoor kaatst Lumen meer licht in
  de diepe kamer: 0,52 → 0,55.
- Eigen meting (`v12_metingen.txt`, eindstand = proef v12e):
  - L3: 01 0,69 · 06 0,77 · 13 0,72 · 15 0,90 · **08 0,55**.
  - L5 bogen: 08 1,72 · 13 1,32 · 14 1,22 · 06 0,98 · 17.30 0,84 · 18.36 1,40 · kamers 1,05-1,20.
  - Tint/verzadiging achterwanden: 06 25/0,38 · 14 24/0,44 · 08 27/0,54 · 13 27/0,43 · 15 28/0,52.
  - L4: 1,16 / 1,02 / 1,27 / 0,99. Leem 26/0,38.
- L10: GPU 9,71 ms, 90 fps (`docs/perf/2026-12-07_2150_*`).

## v13 — uitlopende kloofmond, grijze rotsvoet, rustiger duin, lampen zwakker bij lage zon (oordeel v12), 2026-12-07
- **V-snee cam 12:** kloofwand boven 10 m flauwer (1,1 in plaats van 2,5), een uitlopende kloofmond in de rug. Het graf
  (vloer + 6 m) zit in het steile deel en blijft gelijk (`ROTSGRAF` ongewijzigd).
- **Beige gordijn bergvoet:** gesteente buiten het vierkant al vanaf ~50 m, vol rond ~170 m (was 90/230). De voet gaat
  nu over in grijze rots in nevel.
- **Strepen duin cam 16:** het zijn de rimpels van de grondtextuur zelf; ze blijven staan in `viewmode unlit`
  (`v13_streepproef.jpg`: lit / unlit / 13.00). Detailcontrast van de grondtexturen naar 55 % (`DETAIL_CONTRAST`).
- **Bogen:**
  - `ew.KaatsExp` 0,6 → 0,8: de kaatslampen worden bij lage zon sneller zwakker. Om 17.30 is de kamer daardoor minder
    licht (0,90 → 0,83) en verhoudingsgewijs warmer (R/B 0,84 → 1,02). Om 16.40 verandert vrijwel niets.
  - Binnenleem ×1,18 en iets geler (2,70/2,63/2,30), verzadiging 0,18.
  - Proeven:

    | Proef | Binnenleem | Resultaat |
    |---|---|---|
    | v13a | ×1,07 | kamer 08 0,53, 17.30 0,86 |
    | v13b | ×1,15, verzadiging 0,21 | 06 1,01, kamer 08 0,54, tint 14 24 |

- Eigen meting (`v13_metingen.txt`, eindstand = proef v13c):
  - L3: 01 0,70 · 06 0,78 · 13 0,70 · 15 0,83 · 08 0,55.
  - L5 bogen: 08 1,69 · 13 1,33 · 14 1,15 · 06 0,99 · 17.30 1,02 · 18.36 1,36 · kamers 0,98-1,20.
  - Tint/verzadiging achterwanden: 06 25/0,39 · 14 25/0,42 · 08 27/0,54 · 13 28/0,43 · 15 27/0,56.
  - L4: 1,17 / 1,02 / 1,27 / 1,00. Leem 26/0,38.
- L10: GPU 9,66 ms, 91 fps (`docs/perf/2026-12-07_2227_*`).
