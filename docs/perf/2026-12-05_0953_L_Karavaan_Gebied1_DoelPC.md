# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.86 | 10.72 | 11.75 | 12.54 | 105.43 |
| GPU | 9.69 | 9.63 | 10.29 | 10.91 | 12.37 |
| Game thread (CPU) | 5.44 | 5.29 | 6.38 | 7.51 | 104.65 |
| Render thread (CPU) | 10.81 | 10.71 | 11.74 | 12.44 | 14.57 |
| RHI thread (CPU) | 3.18 | 3.06 | 4.00 | 4.30 | 4.63 |

- Gemiddelde fps: **92** (1% low: 80 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4381 MiB**, mediaan 3835 MiB
