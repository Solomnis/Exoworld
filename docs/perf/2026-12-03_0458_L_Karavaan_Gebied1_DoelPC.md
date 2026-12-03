# Prestatiemeting 2026-12-03 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.96 | 10.83 | 14.80 | 21.99 | 626.36 |
| GPU | 8.02 | 7.91 | 8.76 | 9.27 | 11.78 |
| Game thread (CPU) | 7.19 | 6.22 | 12.93 | 21.11 | 440.24 |
| Render thread (CPU) | 11.32 | 10.72 | 13.63 | 17.35 | 626.39 |
| RHI thread (CPU) | 3.48 | 3.16 | 3.82 | 4.26 | 611.66 |

- Gemiddelde fps: **84** (1% low: 45 fps)
- Frames boven het budget van 16,7 ms (60 fps): 2.5%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4205 MiB**, mediaan 3299 MiB
