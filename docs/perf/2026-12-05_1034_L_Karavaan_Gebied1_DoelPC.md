# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.17 | 11.12 | 11.86 | 12.41 | 100.95 |
| GPU | 10.05 | 10.04 | 10.39 | 10.87 | 11.70 |
| Game thread (CPU) | 5.39 | 5.28 | 6.19 | 7.37 | 100.52 |
| Render thread (CPU) | 11.13 | 11.11 | 11.85 | 12.37 | 13.33 |
| RHI thread (CPU) | 2.96 | 2.90 | 3.43 | 4.02 | 4.40 |

- Gemiddelde fps: **89** (1% low: 81 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4394 MiB**, mediaan 4038 MiB
