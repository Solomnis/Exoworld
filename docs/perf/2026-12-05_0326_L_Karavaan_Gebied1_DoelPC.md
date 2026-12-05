# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 17.08 | 16.16 | 18.06 | 23.35 | 663.86 |
| GPU | 15.07 | 14.97 | 16.59 | 17.31 | 20.09 |
| Game thread (CPU) | 8.01 | 6.36 | 13.94 | 17.31 | 621.07 |
| Render thread (CPU) | 11.59 | 15.79 | 17.61 | 19.66 | 35.00 |
| RHI thread (CPU) | 2.24 | 2.89 | 3.59 | 4.14 | 6.57 |

- Gemiddelde fps: **59** (1% low: 43 fps)
- Frames boven het budget van 16,7 ms (60 fps): 23.2%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4735 MiB**, mediaan 1398 MiB
