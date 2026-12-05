# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.73 | 10.59 | 11.85 | 12.55 | 119.93 |
| GPU | 8.89 | 8.89 | 9.03 | 9.08 | 9.20 |
| Game thread (CPU) | 5.74 | 5.63 | 6.43 | 7.46 | 119.78 |
| Render thread (CPU) | 10.68 | 10.57 | 11.84 | 12.51 | 13.44 |
| RHI thread (CPU) | 3.03 | 3.08 | 3.46 | 3.64 | 4.07 |

- Gemiddelde fps: **93** (1% low: 80 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4957 MiB**, mediaan 4754 MiB
