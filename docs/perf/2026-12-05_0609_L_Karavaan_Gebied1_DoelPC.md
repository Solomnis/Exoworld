# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 9.52 | 9.36 | 10.74 | 11.41 | 12.28 |
| GPU | 8.03 | 8.01 | 8.19 | 8.68 | 9.44 |
| Game thread (CPU) | 4.86 | 4.78 | 5.61 | 6.05 | 7.53 |
| Render thread (CPU) | 9.51 | 9.35 | 10.71 | 11.40 | 12.25 |
| RHI thread (CPU) | 2.73 | 2.73 | 3.21 | 3.39 | 3.93 |

- Gemiddelde fps: **105** (1% low: 88 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4312 MiB**, mediaan 1463 MiB
