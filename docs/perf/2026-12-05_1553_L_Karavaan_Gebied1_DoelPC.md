# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.83 | 10.73 | 11.63 | 12.25 | 109.53 |
| GPU | 9.66 | 9.64 | 9.90 | 10.48 | 12.75 |
| Game thread (CPU) | 5.46 | 5.32 | 6.37 | 7.49 | 109.37 |
| Render thread (CPU) | 10.78 | 10.72 | 11.60 | 12.21 | 13.38 |
| RHI thread (CPU) | 2.99 | 2.91 | 3.68 | 4.09 | 4.41 |

- Gemiddelde fps: **92** (1% low: 82 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5032 MiB**, mediaan 4775 MiB
