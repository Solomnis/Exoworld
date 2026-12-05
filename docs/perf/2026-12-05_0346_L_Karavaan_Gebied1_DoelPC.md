# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.67 | 11.50 | 13.52 | 15.24 | 75.48 |
| GPU | 8.31 | 8.38 | 8.64 | 9.09 | 9.45 |
| Game thread (CPU) | 6.73 | 7.05 | 8.52 | 9.34 | 73.40 |
| Render thread (CPU) | 4.40 | 0.00 | 11.92 | 12.97 | 20.29 |
| RHI thread (CPU) | 1.26 | 0.19 | 3.16 | 3.48 | 4.13 |

- Gemiddelde fps: **86** (1% low: 66 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.6%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4361 MiB**, mediaan 1396 MiB
