# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.13 | 10.13 | 12.57 | 27.29 | 629.04 |
| GPU | 7.06 | 7.18 | 7.47 | 8.03 | 8.70 |
| Game thread (CPU) | 8.52 | 7.40 | 11.92 | 14.96 | 596.64 |
| Render thread (CPU) | 4.13 | 0.01 | 10.21 | 15.76 | 46.15 |
| RHI thread (CPU) | 1.32 | 0.28 | 2.93 | 3.65 | 19.75 |

- Gemiddelde fps: **90** (1% low: 37 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.4%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4229 MiB**, mediaan 1396 MiB
