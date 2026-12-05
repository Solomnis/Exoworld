# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 9.46 | 9.32 | 10.42 | 11.00 | 99.47 |
| GPU | 8.18 | 8.16 | 8.36 | 8.88 | 9.59 |
| Game thread (CPU) | 5.00 | 4.87 | 5.69 | 6.74 | 98.54 |
| Render thread (CPU) | 9.42 | 9.32 | 10.40 | 10.97 | 11.99 |
| RHI thread (CPU) | 2.73 | 2.66 | 3.26 | 3.44 | 3.92 |

- Gemiddelde fps: **106** (1% low: 91 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4349 MiB**, mediaan 3901 MiB
