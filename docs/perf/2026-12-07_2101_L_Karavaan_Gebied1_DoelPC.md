# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.89 | 10.81 | 11.67 | 12.38 | 64.22 |
| GPU | 9.66 | 9.63 | 9.89 | 10.44 | 12.31 |
| Game thread (CPU) | 5.59 | 5.46 | 6.52 | 7.63 | 63.73 |
| Render thread (CPU) | 10.86 | 10.80 | 11.62 | 12.29 | 14.16 |
| RHI thread (CPU) | 3.07 | 3.01 | 3.62 | 4.15 | 4.75 |

- Gemiddelde fps: **92** (1% low: 81 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4389 MiB**, mediaan 4173 MiB
