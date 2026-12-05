# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.61 | 10.47 | 11.98 | 12.59 | 107.81 |
| GPU | 8.32 | 8.32 | 8.54 | 9.27 | 9.83 |
| Game thread (CPU) | 6.00 | 5.87 | 7.16 | 8.09 | 108.64 |
| Render thread (CPU) | 10.56 | 10.45 | 11.96 | 12.58 | 13.41 |
| RHI thread (CPU) | 3.28 | 3.27 | 3.71 | 3.89 | 4.19 |

- Gemiddelde fps: **94** (1% low: 79 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4360 MiB**, mediaan 4066 MiB
