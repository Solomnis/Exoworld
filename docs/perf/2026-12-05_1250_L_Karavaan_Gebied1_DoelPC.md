# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.96 | 10.86 | 11.79 | 12.53 | 104.87 |
| GPU | 9.79 | 9.73 | 10.41 | 10.98 | 13.26 |
| Game thread (CPU) | 5.45 | 5.32 | 6.28 | 7.35 | 103.60 |
| Render thread (CPU) | 10.91 | 10.86 | 11.78 | 12.45 | 13.90 |
| RHI thread (CPU) | 2.97 | 2.92 | 3.45 | 4.00 | 4.44 |

- Gemiddelde fps: **91** (1% low: 80 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5088 MiB**, mediaan 4675 MiB
