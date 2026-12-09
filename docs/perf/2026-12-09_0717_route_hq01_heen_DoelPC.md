# Prestatiemeting 2026-12-09 — L_Hattem_1535 (route HQ01) · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535 (route HQ01)` · profiel **DoelPC** · 2560x1440 in een venster · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 8743 gemeten (eerste 0 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 24.31 | 22.78 | 36.96 | 44.82 | 400.49 |
| GPU | 20.79 | 20.75 | 23.62 | 25.03 | 28.98 |
| Game thread (CPU) | 6.63 | 5.68 | 11.44 | 18.85 | 266.29 |
| Render thread (CPU) | 24.22 | 22.75 | 36.82 | 44.73 | 399.63 |
| RHI thread (CPU) | 3.78 | 3.46 | 4.72 | 5.87 | 397.23 |

- Gemiddelde fps: **41** (1% low: 22 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.7%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)

2e rit, zelfde build (PSO-cache nu ook met de stad): 4 frames > 100 ms (max 0,4 s). Wat blijft (1% low 22): de stad zelf, render thread 27-32 ms bij 700-800 draw calls.
