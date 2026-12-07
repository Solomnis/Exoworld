# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.86 | 10.79 | 11.61 | 12.34 | 63.70 |
| GPU | 9.64 | 9.60 | 9.87 | 10.44 | 12.05 |
| Game thread (CPU) | 5.55 | 5.44 | 6.39 | 7.36 | 63.14 |
| Render thread (CPU) | 10.83 | 10.78 | 11.59 | 12.31 | 13.85 |
| RHI thread (CPU) | 3.05 | 2.98 | 3.65 | 4.11 | 4.49 |

- Gemiddelde fps: **92** (1% low: 81 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4287 MiB**, mediaan 4007 MiB
