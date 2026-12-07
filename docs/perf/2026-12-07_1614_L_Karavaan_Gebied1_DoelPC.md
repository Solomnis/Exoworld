# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.85 | 10.78 | 11.58 | 12.38 | 77.03 |
| GPU | 9.61 | 9.61 | 9.87 | 10.52 | 12.13 |
| Game thread (CPU) | 5.58 | 5.45 | 6.45 | 7.51 | 76.83 |
| Render thread (CPU) | 10.81 | 10.77 | 11.54 | 12.26 | 13.26 |
| RHI thread (CPU) | 3.09 | 3.02 | 3.78 | 4.15 | 4.47 |

- Gemiddelde fps: **92** (1% low: 81 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4218 MiB**, mediaan 4016 MiB
