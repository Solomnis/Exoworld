# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.10 | 10.96 | 12.11 | 12.98 | 101.57 |
| GPU | 9.89 | 9.75 | 10.95 | 11.46 | 12.89 |
| Game thread (CPU) | 5.44 | 5.30 | 6.43 | 7.67 | 100.44 |
| Render thread (CPU) | 11.05 | 10.95 | 12.10 | 12.98 | 14.67 |
| RHI thread (CPU) | 2.89 | 2.83 | 3.40 | 3.91 | 4.49 |

- Gemiddelde fps: **90** (1% low: 77 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5025 MiB**, mediaan 4677 MiB
