# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 13.96 | 12.00 | 14.20 | 30.14 | 724.12 |
| GPU | 9.18 | 9.24 | 9.53 | 10.03 | 15.60 |
| Game thread (CPU) | 10.08 | 7.72 | 13.31 | 18.24 | 676.10 |
| Render thread (CPU) | 2.13 | 0.00 | 9.43 | 13.82 | 34.12 |
| RHI thread (CPU) | 0.77 | 0.15 | 2.97 | 4.10 | 6.64 |

- Gemiddelde fps: **72** (1% low: 33 fps)
- Frames boven het budget van 16,7 ms (60 fps): 2.5%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4790 MiB**, mediaan 1607 MiB
