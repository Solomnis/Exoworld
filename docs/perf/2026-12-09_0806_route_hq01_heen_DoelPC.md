# Prestatiemeting 2026-12-09 — L_Hattem_1535 (route HQ01) · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535 (route HQ01)` · profiel **DoelPC** · 2560x1440 in een venster · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 9144 gemeten (eerste 0 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 23.08 | 22.19 | 26.32 | 39.97 | 1149.36 |
| GPU | 20.62 | 20.63 | 23.63 | 25.23 | 42.75 |
| Game thread (CPU) | 6.53 | 5.42 | 11.24 | 18.68 | 300.93 |
| Render thread (CPU) | 22.68 | 22.15 | 26.10 | 37.23 | 488.93 |
| RHI thread (CPU) | 3.80 | 3.51 | 4.71 | 5.78 | 52.59 |

- Gemiddelde fps: **43** (1% low: 25 fps)
- Frames boven het budget van 16,7 ms (60 fps): 98.8%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)

## Vergeleken met 0717 (zelfde route, opgewarmd)
- 43 fps gem. (was 41), 1% low 25 (was 22), max frame 1,1 s (eerste rit na opwarmen, PSO's).
- ew.DrawStats bij de touwslager: 19194 secties, 18759 Nanite. Niet-Nanite: NPC-menigte (InstancedSkinnedMesh 123,
  SkeletalMesh 59, groom 18) en gevel-decals (SM_Kit_Decal_*, ~190 ISM's, alle met schaduw) -> decals schaduw uit.
