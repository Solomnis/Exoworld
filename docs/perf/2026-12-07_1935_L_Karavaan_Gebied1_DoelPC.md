# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.88 | 10.81 | 11.64 | 12.45 | 52.78 |
| GPU | 9.67 | 9.65 | 9.90 | 10.49 | 12.02 |
| Game thread (CPU) | 5.57 | 5.46 | 6.43 | 7.34 | 52.02 |
| Render thread (CPU) | 10.86 | 10.80 | 11.62 | 12.37 | 13.63 |
| RHI thread (CPU) | 3.07 | 3.01 | 3.70 | 4.17 | 4.83 |

- Gemiddelde fps: **92** (1% low: 80 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4228 MiB**, mediaan 4023 MiB
