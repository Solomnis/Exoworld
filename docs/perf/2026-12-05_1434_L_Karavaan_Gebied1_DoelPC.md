# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.82 | 10.73 | 11.59 | 12.26 | 104.14 |
| GPU | 9.64 | 9.61 | 9.93 | 10.44 | 12.22 |
| Game thread (CPU) | 5.45 | 5.32 | 6.33 | 7.27 | 103.45 |
| Render thread (CPU) | 10.77 | 10.72 | 11.56 | 12.26 | 13.85 |
| RHI thread (CPU) | 3.03 | 2.94 | 3.78 | 4.02 | 4.70 |

- Gemiddelde fps: **92** (1% low: 82 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5042 MiB**, mediaan 4778 MiB
