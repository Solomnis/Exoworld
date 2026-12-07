# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.28 | 11.14 | 12.49 | 13.08 | 66.60 |
| GPU | 9.77 | 9.78 | 10.03 | 10.63 | 12.23 |
| Game thread (CPU) | 5.86 | 5.69 | 6.86 | 7.82 | 67.27 |
| Render thread (CPU) | 11.25 | 11.13 | 12.42 | 13.03 | 14.62 |
| RHI thread (CPU) | 3.49 | 3.39 | 4.19 | 4.39 | 5.05 |

- Gemiddelde fps: **89** (1% low: 76 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4218 MiB**, mediaan 4008 MiB
