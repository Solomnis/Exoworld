# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 18.07 | 16.20 | 18.08 | 39.04 | 700.70 |
| GPU | 15.19 | 15.07 | 16.65 | 17.24 | 22.69 |
| Game thread (CPU) | 8.57 | 4.93 | 13.96 | 23.98 | 665.48 |
| Render thread (CPU) | 16.23 | 16.17 | 17.77 | 19.38 | 53.71 |
| RHI thread (CPU) | 3.09 | 3.04 | 3.76 | 4.49 | 7.35 |

- Gemiddelde fps: **55** (1% low: 26 fps)
- Frames boven het budget van 16,7 ms (60 fps): 26.4%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4768 MiB**, mediaan 1587 MiB
