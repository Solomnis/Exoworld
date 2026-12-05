# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.34 | 10.19 | 11.57 | 12.45 | 106.29 |
| GPU | 8.09 | 8.10 | 8.29 | 8.91 | 9.91 |
| Game thread (CPU) | 5.85 | 5.63 | 7.01 | 8.25 | 105.98 |
| Render thread (CPU) | 10.28 | 10.18 | 11.54 | 12.38 | 13.41 |
| RHI thread (CPU) | 2.96 | 2.92 | 3.41 | 3.60 | 4.04 |

- Gemiddelde fps: **97** (1% low: 80 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.1%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4359 MiB**, mediaan 4010 MiB
