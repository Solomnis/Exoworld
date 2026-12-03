# Prestatiemeting 2026-12-03 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 8.86 | 8.38 | 11.33 | 14.11 | 58.13 |
| GPU | 7.35 | 7.25 | 8.04 | 8.33 | 10.86 |
| Game thread (CPU) | 5.54 | 4.73 | 11.18 | 13.90 | 47.00 |
| Render thread (CPU) | 8.32 | 8.28 | 9.51 | 10.85 | 18.01 |
| RHI thread (CPU) | 2.45 | 2.36 | 3.08 | 3.40 | 5.12 |

- Gemiddelde fps: **113** (1% low: 71 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.4%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4563 MiB**, mediaan 1511 MiB
