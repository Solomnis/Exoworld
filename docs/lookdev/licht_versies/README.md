# Licht in karavaanland in versies (lichtstudie, vanaf 2026-12-05)

Moodboard en rubric (L1-L10): `docs/moodboards/licht/MOODBOARD.md`. Aanleiding: muren M9 (schaduwkant badhuis ~59 %) en
"muur te donker" (`docs/moodboards/muren/OORDEEL_v16.md`). Kaart `L_Karavaan_Gebied1`, breedte 34 graden, half mei.

## Vaste bewijsset (script `licht_foto.sh vNN`, scratchpad; `-game`, 1280x800, `HighResShot 1`)
| # | Tijd | `ew.Cam` | Wat |
|---|---|---|---|
| 01 | 10.30 | `2500 500 4600 2 135 80` | hof naar de ZW-hoek: zuidmuur (binnen) in schaduw, westvleugel met bogen in de zon |
| 02 | 10.30 | `6800 -3800 4900 -4 135 60` | **kapot**: camera onder het land (buitenhoek NO; hoogte opzoeken voor v02) |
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
