# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.00 | 10.90 | 11.87 | 12.57 | 64.68 |
| GPU | 9.73 | 9.66 | 10.36 | 10.96 | 12.95 |
| Game thread (CPU) | 5.62 | 5.51 | 6.59 | 7.63 | 64.10 |
| Render thread (CPU) | 10.97 | 10.89 | 11.85 | 12.56 | 14.37 |
| RHI thread (CPU) | 3.11 | 3.05 | 3.70 | 4.16 | 4.69 |

- Gemiddelde fps: **91** (1% low: 80 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4490 MiB**, mediaan 4122 MiB
