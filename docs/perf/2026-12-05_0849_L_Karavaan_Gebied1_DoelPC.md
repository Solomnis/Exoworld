# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.37 | 10.39 | 12.11 | 17.13 | 667.53 |
| GPU | 8.68 | 8.66 | 8.92 | 9.42 | 10.52 |
| Game thread (CPU) | 6.47 | 5.50 | 6.72 | 14.39 | 617.68 |
| Render thread (CPU) | 10.55 | 10.30 | 12.00 | 15.73 | 25.12 |
| RHI thread (CPU) | 3.44 | 3.44 | 3.98 | 4.61 | 5.77 |

- Gemiddelde fps: **88** (1% low: 58 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.1%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4342 MiB**, mediaan 1401 MiB
