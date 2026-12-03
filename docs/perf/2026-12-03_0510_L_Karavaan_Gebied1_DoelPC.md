# Prestatiemeting 2026-12-03 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 9.63 | 9.03 | 11.51 | 16.98 | 634.46 |
| GPU | 6.29 | 5.97 | 7.71 | 8.11 | 10.94 |
| Game thread (CPU) | 4.96 | 4.57 | 6.63 | 12.03 | 30.65 |
| Render thread (CPU) | 9.52 | 8.98 | 11.38 | 15.79 | 637.96 |
| RHI thread (CPU) | 2.73 | 2.40 | 2.97 | 3.39 | 625.69 |

- Gemiddelde fps: **104** (1% low: 59 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.1%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4285 MiB**, mediaan 3263 MiB
