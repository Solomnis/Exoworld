# Prestatiemeting 2026-12-07 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.01 | 10.91 | 11.94 | 12.82 | 47.67 |
| GPU | 9.72 | 9.64 | 10.31 | 10.85 | 13.29 |
| Game thread (CPU) | 5.57 | 5.47 | 6.52 | 7.41 | 47.15 |
| Render thread (CPU) | 10.99 | 10.90 | 11.91 | 12.74 | 13.97 |
| RHI thread (CPU) | 3.11 | 3.04 | 3.74 | 4.26 | 4.70 |

- Gemiddelde fps: **91** (1% low: 78 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4197 MiB**, mediaan 4003 MiB
