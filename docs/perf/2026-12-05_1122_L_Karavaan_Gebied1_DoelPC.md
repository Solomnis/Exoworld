# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.83 | 10.75 | 11.52 | 12.08 | 108.80 |
| GPU | 9.69 | 9.67 | 9.98 | 10.50 | 11.10 |
| Game thread (CPU) | 5.41 | 5.26 | 6.25 | 7.23 | 107.51 |
| Render thread (CPU) | 10.79 | 10.74 | 11.50 | 12.04 | 13.61 |
| RHI thread (CPU) | 2.94 | 2.88 | 3.49 | 3.88 | 4.48 |

- Gemiddelde fps: **92** (1% low: 83 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4336 MiB**, mediaan 4123 MiB
