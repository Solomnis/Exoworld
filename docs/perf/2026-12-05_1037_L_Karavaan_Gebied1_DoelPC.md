# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.13 | 10.04 | 11.15 | 11.74 | 102.37 |
| GPU | 8.12 | 8.10 | 8.31 | 9.02 | 9.57 |
| Game thread (CPU) | 5.80 | 5.65 | 6.91 | 7.94 | 102.39 |
| Render thread (CPU) | 10.07 | 10.02 | 11.14 | 11.70 | 12.92 |
| RHI thread (CPU) | 3.05 | 3.03 | 3.47 | 3.64 | 4.37 |

- Gemiddelde fps: **99** (1% low: 85 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.2%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4325 MiB**, mediaan 4108 MiB
