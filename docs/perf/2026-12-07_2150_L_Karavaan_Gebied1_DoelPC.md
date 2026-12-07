# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.05 | 10.97 | 11.88 | 12.44 | 65.88 |
| GPU | 9.78 | 9.71 | 10.39 | 10.93 | 13.21 |
| Game thread (CPU) | 5.60 | 5.52 | 6.50 | 7.34 | 64.86 |
| Render thread (CPU) | 11.03 | 10.97 | 11.85 | 12.40 | 13.98 |
| RHI thread (CPU) | 3.08 | 3.04 | 3.56 | 4.09 | 4.66 |

- Gemiddelde fps: **90** (1% low: 80 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4488 MiB**, mediaan 4157 MiB
