# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 13.33 | 11.45 | 14.30 | 34.50 | 709.10 |
| GPU | 8.43 | 8.48 | 8.82 | 9.37 | 12.63 |
| Game thread (CPU) | 9.90 | 7.59 | 13.11 | 19.65 | 663.47 |
| Render thread (CPU) | 2.10 | 0.00 | 9.27 | 14.27 | 32.04 |
| RHI thread (CPU) | 0.77 | 0.16 | 2.96 | 3.64 | 6.72 |

- Gemiddelde fps: **75** (1% low: 29 fps)
- Frames boven het budget van 16,7 ms (60 fps): 2.2%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4400 MiB**, mediaan 1430 MiB
