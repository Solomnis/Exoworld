# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 17.33 | 16.79 | 19.18 | 22.72 | 346.51 |
| GPU | 15.55 | 15.45 | 16.86 | 17.71 | 18.35 |
| Game thread (CPU) | 5.94 | 5.13 | 8.32 | 12.21 | 307.63 |
| Render thread (CPU) | 16.96 | 16.79 | 18.97 | 21.94 | 27.97 |
| RHI thread (CPU) | 3.36 | 3.19 | 4.75 | 5.83 | 9.19 |

- Gemiddelde fps: **58** (1% low: 44 fps)
- Frames boven het budget van 16,7 ms (60 fps): 54.9%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4679 MiB**, mediaan 1453 MiB
