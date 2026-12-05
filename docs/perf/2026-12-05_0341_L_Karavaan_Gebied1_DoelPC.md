# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 17.15 | 16.68 | 18.08 | 21.71 | 325.51 |
| GPU | 15.51 | 15.51 | 16.47 | 17.24 | 19.97 |
| Game thread (CPU) | 6.94 | 6.57 | 8.42 | 15.15 | 288.34 |
| Render thread (CPU) | 5.51 | 0.00 | 17.37 | 18.68 | 34.17 |
| RHI thread (CPU) | 1.15 | 0.15 | 3.48 | 4.03 | 12.05 |

- Gemiddelde fps: **58** (1% low: 46 fps)
- Frames boven het budget van 16,7 ms (60 fps): 51.2%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4779 MiB**, mediaan 1398 MiB
