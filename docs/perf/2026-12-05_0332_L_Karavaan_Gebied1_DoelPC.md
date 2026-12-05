# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 12.11 | 11.41 | 13.77 | 19.38 | 308.35 |
| GPU | 9.49 | 9.53 | 10.03 | 10.43 | 11.88 |
| Game thread (CPU) | 7.01 | 7.00 | 8.67 | 14.10 | 271.60 |
| Render thread (CPU) | 5.42 | 9.20 | 11.75 | 13.97 | 22.49 |
| RHI thread (CPU) | 1.58 | 2.46 | 3.49 | 3.83 | 5.07 |

- Gemiddelde fps: **83** (1% low: 52 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.6%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4738 MiB**, mediaan 1481 MiB
