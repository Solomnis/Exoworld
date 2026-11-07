# Analyse GPU-tijd Markt Hattem — 2026-11-07 (QA)

Aanleiding: `2026-11-07_1829_L_Hattem_1535_DoelPC.md` (Markt: 43 fps, GPU 21,6 ms, game thread 7,4 ms, VRAM-piek 5,8 GB)
na de huizen v2 (6,2 mln driehoeken), fotoscan-texturen, verwering, keien, grassoorten en MetaHuman-speler.

**Kort:** de nieuwe huizen zijn *niet* de oorzaak. Twee instellingen kosten samen ~7,5 ms: **TSR op Episch** (history op
200 %, 4,8 ms) en de **wolkenschaduwkaart** (4,2 ms bij 512²). Na twee cvar-wijzigingen in het DoelPC-profiel:
**GPU 21,6 → 15,4 ms, 43 → 59 fps** (zie onderaan). Alle Nanite-geometrie samen kost ~3 ms, waarvan ~1 ms van het aantal driehoeken afhangt.

## Methode
- Zelfde camera als de meting van 18:29: `ew.After 12 ew.Time 10`, `ew.After 14 BugItGo 5000 -3600 850 -4 90 0`, DoelPC, 2560x1440, -game (editor-build).
- **Per-pass GPU-tijden in de CSV** met `r.GPUCsvStatsEnabled 1` (kolommen `GPU/<pass>`), plus één `ProfileGPU`-boom in het log.
- **A/B in één sessie:** CSV-opname via `ew.After 32 CsvProfile START`; daarna elke 20 s een variant (cvar/ShowFlag aan via
  `ew.After`, 0,5 s voor het einde weer terug). Per segment de mediaan, eerste 5 s en laatste 1,5 s overgeslagen (~500-700 frames).
  De console-commando's staan als CSV-event in het log (`CSVEvent "Cmd: ..."`) en vallen samen met de segmentgrenzen.
- Ruis tussen baselines in dezelfde run: ±0,2 ms; de wolkenschaduw schommelt 3,4-4,2 ms met de zonnestand (tijd loopt door).
- Hulpscripts (tijdelijk, niet in de repo): `ab_run.ps1` (bouwt de ExecCmds) en `ab_analyze.py` (segmenteert de CSV).
  Voorstel: zet ze in `Tools/Scripts/` als `Run-PerfAB.ps1` / `analyze_perf_ab.py` (zie onderaan).

## Waar gaat de 21,6 ms heen (Markt, DoelPC, vóór de wijziging)

Mediaan per pass over de baseline-segmenten (run 2+3). De `ProfileGPU`-boom (frame van 22,5 ms) bevestigt deze verdeling.

| Blok | GPU-ms | Grootste onderdelen |
|---|---:|---|
| **TSR (anti-aliasing/upscaling)** | **4,8** | `TSR UpdateHistory ... Quality=Epic 5120x2880` 2,85 ms; RejectShading 1,33; DetectThinGeometry 0,38 |
| **Volumetrische wolken** | **5,1** | `VolumetricCloudShadow/CloudShadow` **4,2** (512²); CloudView 0,9 |
| Lumen | 2,6 | ScreenProbeGather 1,63; SceneLighting 0,40; Reflections 0,31; SceneUpdate (37 kaarten) 0,25 |
| Schaduwen (VSM) | 1,75 | ShadowDepths 1,14 (waarvan Nanite 1,0); ShadowProjection 0,6 |
| Nanite-geometrie (beeld) | 1,8 | VisBuffer 0,95 (cull 0,19, SW-raster 0,21); ShadeGBufferCS 0,70; depth/velocity 0,21 |
| Basepass niet-Nanite | 0,8 | vrijwel alles landschap (ShowFlag.Landscape 0: 0,87 → 0,16) |
| Belichting (deferred + zon) | 0,6 | RenderDeferredLighting 0,47; Lights 0,16 |
| Post (zonder TSR) | 0,75 | Postprocessing 0,5; MotionBlur 0,25 |
| Wind (DynamicWind, bomen) | 0,34 | 2064 blokken |
| Skylight realtime capture | 0,25 | al time-sliced (standaard 1) |
| Water | 0,26 | depth prepass + SingleLayerWater |
| MetaHuman (haar + SSS + skin cache) | ~0,5 | HairGuide/Cards 0,21; SSS 0,16; SkinCache 0,2 |
| Niagara, volumetrische mist, lucht, translucency, overig | ~0,9 | |
| Unaccounted | 0,8 | |
| **Totaal** | **~21,5** | |

## A/B-resultaten (GPU-mediaan, zelfde camera)

| Variant | GPU ms | Δ t.o.v. baseline | Opmerking |
|---|---:|---:|---|
| Baseline (run 2 / run 3) | 21,7 / 21,6 | 0 | |
| **TSR High** (`r.TSR.History.ScreenPercentage 100`, `UpdateQuality 2`, `RejectionAntiAliasingQuality 1` = `sg.AntiAliasingQuality 2`) | 19,4-19,6 | **-2,1 / -2,3** | TSR 4,8 → 2,6 ms |
| **Wolkenschaduw 256²** (`r.VolumetricCloud.ShadowMap.MaxResolution 256`) | 18,7-18,9 | **-2,9** | CloudShadow 4,2 → 1,5 ms |
| Wolkenschaduw 384² | 20,1 | -1,5 | 2,7 ms |
| Wolkenschaduw uit (`r.VolumetricCloud.ShadowMap 0`) | 17,3 | -4,5 | alleen ter referentie |
| Wolkenschaduw 64 samples (`RaySampleMaxCount 64`) | 21,8 | 0 | geen effect: kosten schalen met texels |
| **TSR High + wolk 256 samen** (2 metingen) | 16,8 / 16,6 | **-4,9 / -5,1** | |
| Cloud SkyAO uit | 21,7 | 0 | |
| `r.Nanite.MaxPixelsPerEdge 2` | 21,7 | 0 | VisBuffer -0,2, maar ShadowDepths +0,5 |
| VSM `ResolutionLodBiasDirectional 1` | 21,0 | -0,7 | ShadowDepths maar -0,07; rest valt samen met de schommeling van de wolkenschaduw, dus vermoedelijk ruis |
| Lumen `ScreenProbeGather.DownsampleFactor 24` (hoger dan de 32 van High) | 21,4 | ~0 | ScreenProbe +0,2 ms; omlaag levert dus weinig op |
| `r.ScreenPercentage 58` (i.p.v. 67) | -1,7 | -1,7 | alleen als reserve; TSR/Lumen/basepass worden kleiner |
| Speler als mannequin (`ew.Appearance -1`) | -0,5 | -0,5 | **Game thread 7,0 → 4,7 ms** (MetaHuman kost ~2,3 ms CPU) |
| Tijd stil (`ew.Time 10.5 0`) | +0,3 | ~0 | de bewegende zon kost hier niets meetbaars |
| ShowFlag.InstancedGrass / InstancedFoliage 0 | ~0 | ~0 | op de markt staat geen gras in beeld |
| ShowFlag.Landscape 0 | -1,0 | -1,0 | landschap kost ~1 ms (basepass + schaduw + Lumen) |
| ShowFlag.DynamicShadows 0 | -1,9 | -1,9 | wat alle schaduwen samen kosten |
| ShowFlag.Nanite 0 | 0 | — | werkt niet in -game (NaniteVisBuffer bleef 0,93 ms): huizen verbergen kon zo niet |

Let op: na mijn `r.SkyLight.RealTimeReflectionCapture.TimeSlice 1|0`-test stond de capture verkeerd op 0 (de standaard is 1).
Daardoor zijn de segmenten erna (base3, sp58, mannequin, tijd stil) +3,6 ms duurder (CaptureConvolveSkyEnvMap 3,9 ms).
Ik heb die segmenten daarom met base3 vergeleken. Les: de skylight-capture moet **time-sliced blijven**, want anders kost hij 3,6 ms.

## Toegepast (mocht: winst aangetoond, geen zichtbaar verlies op stilstaande beelden)
`Config/DefaultGame.ini`, profiel **DoelPC**:
- `sg.AntiAliasingQuality 3` → **2** (TSR-history 100 % i.p.v. 200 %, UpdateQuality 2, RejectionAAQuality 1; de overige TSR-cvars zijn gelijk aan Episch)
- `r.VolumetricCloud.ShadowMap.MaxResolution 512` → **256**

Beeldcontrole: HighResShot vóór/na (`Saved/Screenshots/WindowsEditor/HighresScreenshot00444` (baseline), `00445` (TSR High),
`00446` (wolk 256), `00447` (beide), `00448` (baseline)). Op deze stilstaande opnames zie ik geen verschil (de wolken waren
wel verschoven). **Nog niet beoordeeld:** het beeld in beweging (TSR-stabiliteit op dunne randen zoals dakpannen,
vakwerk en bladeren) en de wolkenschaduw in het weiland. Laat de gebruiker even rondlopen. Terugdraaien kan per regel.

### Meting vóór/na (Run-PerfBaseline, zelfde opdracht)
| | vóór (18:29) | na (18:53) |
|---|---:|---:|
| GPU gemiddeld / mediaan | 21,56 / 21,65 ms | **15,42 / 15,29 ms** |
| Frame gemiddeld | 23,21 ms (43 fps) | **17,06 ms (59 fps)**, 1% low 50 fps |
| Game thread | 7,37 ms | 7,55 ms |
| VRAM-piek / mediaan | 5772 / 5327 MiB | 5477 / 4716 MiB |
| Frames boven 16,7 ms | 99,9 % | 63,1 % |

Rapport: `docs/perf/2026-11-07_1853_L_Hattem_1535_DoelPC.md`. Het script zegt nu "begrensd door CPU", omdat de frametijd
(17,0 ms) ~1,7 ms boven de GPU-tijd (15,3) ligt en de game thread maar 7,3 ms is. Dat gat is vermoedelijk wachten op
GPU/present in de editor-build (niet onderzocht). In een gecookte build kan dat anders zijn.

## Top-5 vervolgmaatregelen (geschatte winst op de Markt, na de wijziging hierboven)
1. **Wolkenschaduw slimmer in plaats van alleen grover: ~1-1,5 ms.** CloudShadow kost nog 1,5 ms bij 256². Voorstel:
   op de zon (`EWTimeWeatherSubsystem`, waar `bCastCloudShadows` aangezet wordt) `CloudShadowExtent` verkleinen (standaard
   150 km, naar bv. 30-50 km). Dat is scherper per texel, en dan kan de resolutie naar 128-192 met evenveel detail.
   Of de wolkenschaduw uit bij volle bewolking/nacht, als het weer die toch wegdrukt. Eerst meten in het weiland, waar de
   wolkenschaduw goed zichtbaar is.
2. **MetaHuman-speler: game thread ~2,3 ms, GPU ~0,5 ms.** Nu niet GPU-kritiek, maar wel de grootste CPU-post (GT 7,0 → 4,7
   ms met de mannequin). LOD-sync/Groom-LOD voor de derde persoon en een check of `GroomComponent`/`LODSyncComponent`
   elke frame tikken. Daarnaast spamt de GASP-AnimBP **~20 logwaarschuwingen per frame** (`Failed to find console variable
   'DDCvar.*'`, 182.000 regels in 4 min, log 25 MB). Dat kost GT en schijf-I/O. Oplossing: de DDCvar-cvars registreren
   (C++ `TAutoConsoleVariable`) of de `GetConsoleVariable*`-nodes uit de AnimBP halen. Schatting: 0,2-0,5 ms GT.
3. **Huizen: afronding naar 1 segment (`BEVEL_SEGS` in `hattem_houses.py`): ~0,2-0,4 ms GPU.** Driehoeksafhankelijk
   is maar ~1 ms van alle Nanite-werk (cull + SW-raster in beeld en VSM), voor alle Nanite-meshes samen. -40 % driehoeken in
   de huizen levert dus hooguit een paar tienden op. De grotere winst zit in importtijd/-geheugen (de import liep vast
   op geheugen) en schijf/streaming. Wel doen, maar niet voor fps.
4. **ScreenPercentage 67 → 58 als reserve: -1,7 ms.** Pas inzetten als er na de vervolgstappen in andere scènes
   (weiland/bos, regen) geen ruimte meer is; bij voorkeur via dynamische resolutie (`r.DynamicRes.*`) met 60 fps als doel,
   zodat de 67 % blijft waar dat kan.
5. **Landschap (~1 ms) en schaduwen (~1,9 ms totaal): ~0,3-0,5 ms.** VSM `ResolutionLodBiasDirectional` 0,5-1 gaf
   hooguit 0,1 ms in ShadowDepths. Meer kans: kleine props/keien/rekwisieten zonder schaduw buiten X m, en bekijken of het
   landschapsmateriaal (16 grassoorten, 2 maskers) goedkoper kan (basepass 0,7 ms). Gras en foliage kostten op deze plek
   niets meetbaars; grascull-afstanden moeten in het weiland gemeten worden, niet op de markt.

Niet doen (gemeten, geen winst): Nanite MaxPixelsPerEdge 2, wolken-RaySampleMaxCount, Cloud SkyAO uit, Lumen
probe-downsample, de tijd stilzetten. Skylight-capture `TimeSlice` **niet** op 0 zetten (+3,6 ms).

## Voorstel scripts (niet doorgevoerd)
- `Tools/Scripts/Run-PerfAB.ps1`: varianten als `"label|cmd;cmd;@10 HighResShot 1|revert"`, één -game-sessie, CSV + log
  naar een map; met `r.GPUCsvStatsEnabled 1` standaard aan.
- `analyze_perf_csv.py`: tabel met de top-15 `GPU/*`-passes toevoegen als die kolommen er zijn.
- Let op: CSV's van `CsvProfile START` komen in `<project>/Saved/Profiling/CSV`, die van `-csvCaptureFrames` soms in
  `%LOCALAPPDATA%/UnrealEngine/5.8/Saved/...` (het script zoekt al op beide plekken).

## Herhalen
```
.\Tools\Scripts\Run-PerfBaseline.ps1 -Map /Game/Exoworld/Maps/Era1500/L_Hattem_1535 -Extra "ew.After 12 ew.Time 10,ew.After 14 BugItGo 5000 -3600 850 -4 90 0"
```
Per-pass: voeg `r.GPUCsvStatsEnabled 1` toe aan `-Extra`. A/B van een cvar binnen één sessie: `ew.After <t> <cvar> <waarde>`
en `ew.After <t+20> <cvar> <oude waarde>`, met `CsvProfile START/STOP` via `ew.After`.
