# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.40 | 10.27 | 11.49 | 12.10 | 113.08 |
| GPU | 7.86 | 7.85 | 8.05 | 8.66 | 10.21 |
| Game thread (CPU) | 5.98 | 5.83 | 7.24 | 8.45 | 113.28 |
| Render thread (CPU) | 10.35 | 10.27 | 11.48 | 12.10 | 12.97 |
| RHI thread (CPU) | 3.07 | 3.03 | 3.49 | 3.72 | 4.56 |

- Gemiddelde fps: **96** (1% low: 83 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4314 MiB**, mediaan 4018 MiB
