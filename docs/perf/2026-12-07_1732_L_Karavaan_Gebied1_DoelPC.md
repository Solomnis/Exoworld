# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.98 | 10.89 | 11.90 | 12.69 | 48.92 |
| GPU | 9.70 | 9.68 | 9.95 | 10.53 | 12.22 |
| Game thread (CPU) | 5.82 | 5.70 | 6.75 | 7.43 | 48.28 |
| Render thread (CPU) | 10.96 | 10.88 | 11.88 | 12.57 | 14.12 |
| RHI thread (CPU) | 3.30 | 3.20 | 4.06 | 4.34 | 4.63 |

- Gemiddelde fps: **91** (1% low: 79 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4284 MiB**, mediaan 4027 MiB
