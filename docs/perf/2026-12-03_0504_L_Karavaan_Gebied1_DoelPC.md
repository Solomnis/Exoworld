# Prestatiemeting 2026-12-03 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.10 | 10.26 | 13.14 | 17.54 | 631.36 |
| GPU | 7.74 | 7.63 | 8.44 | 9.06 | 11.43 |
| Game thread (CPU) | 5.42 | 4.93 | 6.58 | 13.53 | 269.20 |
| Render thread (CPU) | 10.86 | 10.23 | 12.85 | 16.80 | 627.56 |
| RHI thread (CPU) | 3.13 | 2.76 | 3.39 | 4.17 | 614.69 |

- Gemiddelde fps: **90** (1% low: 57 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.3%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4402 MiB**, mediaan 1227 MiB
