# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.00 | 10.92 | 11.84 | 12.57 | 49.06 |
| GPU | 9.74 | 9.68 | 10.32 | 10.87 | 13.63 |
| Game thread (CPU) | 5.56 | 5.46 | 6.43 | 7.28 | 48.50 |
| Render thread (CPU) | 10.98 | 10.91 | 11.84 | 12.51 | 13.90 |
| RHI thread (CPU) | 3.06 | 2.99 | 3.66 | 4.16 | 5.07 |

- Gemiddelde fps: **91** (1% low: 80 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4220 MiB**, mediaan 4016 MiB
