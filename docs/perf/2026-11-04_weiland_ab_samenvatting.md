# Weiland L_Hattem_1535: A/B-metingen (2026-11-04)

Camera vast: `BugItGo -46000 0 727 -6 -129.8 0`, 12:00, helder, profiel DoelPC, 2560x1440, 900 frames na 600 opwarmen.
Elke meting met een onderdeel uit (via `-Extra`). Let op: het meetscript waarschuwde soms dat er nog een Unreal-proces draaide;
absolute getallen zijn daardoor iets pessimistisch, de verschillen zijn duidelijk.

| Meting | GPU ms | fps |
|---|---|---|
| basis (oud profiel) | 26,5 | 36 |
| zonder verspreiding (bomen/hagen) | 23,3 | 40 |
| zonder volumetrische mist | 23,1 | 40 |
| zonder landschapsgras | 22,1 | 42 |
| zonder volumetrische wolken | 18,3 | 49 |
| wolken: VolumetricRenderTarget.Mode 2 | 23,3 | 39 |
| wolken: ShadowMap 0 (geen wolkenschaduw) | 18,4 | 50 |
| wolken: SkyAO 0 | 21,0 | 44 |
| wolken: ShadowMap.MaxResolution 512 | 20,2 | 45 |
| idem + SkyAO 0 | 20,4 | 45 |
| **nieuw profiel DoelPC (schaduwkaart 512)** | **20,0** | **46** |
| idem + VolumetricFog.GridPixelSize 16 | 20,4 | 45 |

Conclusie: de wolkenschaduwkaart (aangezet door het tijd/weer-systeem, `bCastCloudShadows`) kostte ~6 ms op volle resolutie;
op 512 blijft de schaduw en kost hij weinig. Opgenomen in de profielen Hoog en DoelPC (`Config/DefaultGame.ini`).
Nog boven budget (16,6 ms): volgende kandidaten zijn gras (~4 ms), verspreiding (~3 ms) en volumetrische mist (~3 ms;
grover raster hielp niet).
