# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.53 | 10.44 | 13.14 | 18.74 | 608.68 |
| GPU | 9.17 | 9.13 | 9.40 | 9.99 | 10.96 |
| Game thread (CPU) | 6.92 | 5.23 | 12.49 | 15.02 | 570.54 |
| Render thread (CPU) | 10.38 | 10.26 | 12.09 | 17.73 | 28.73 |
| RHI thread (CPU) | 2.75 | 2.67 | 3.40 | 3.94 | 6.50 |

- Gemiddelde fps: **87** (1% low: 53 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.6%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4733 MiB**, mediaan 1396 MiB
