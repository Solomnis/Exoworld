# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 12.52 | 9.91 | 13.51 | 44.89 | 641.57 |
| GPU | 8.04 | 7.99 | 8.41 | 9.08 | 11.76 |
| Game thread (CPU) | 8.24 | 5.09 | 13.25 | 30.07 | 605.06 |
| Render thread (CPU) | 9.65 | 9.57 | 11.41 | 15.61 | 34.68 |
| RHI thread (CPU) | 2.83 | 2.79 | 3.38 | 4.14 | 6.09 |

- Gemiddelde fps: **80** (1% low: 22 fps)
- Frames boven het budget van 16,7 ms (60 fps): 2.9%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4369 MiB**, mediaan 3471 MiB
