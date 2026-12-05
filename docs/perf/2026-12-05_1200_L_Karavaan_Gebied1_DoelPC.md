# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.90 | 10.78 | 11.74 | 12.60 | 98.46 |
| GPU | 9.73 | 9.67 | 10.35 | 11.11 | 13.01 |
| Game thread (CPU) | 5.34 | 5.21 | 6.27 | 7.34 | 98.17 |
| Render thread (CPU) | 10.85 | 10.77 | 11.72 | 12.58 | 15.54 |
| RHI thread (CPU) | 2.89 | 2.83 | 3.41 | 3.88 | 4.69 |

- Gemiddelde fps: **92** (1% low: 79 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.1%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4382 MiB**, mediaan 3991 MiB
