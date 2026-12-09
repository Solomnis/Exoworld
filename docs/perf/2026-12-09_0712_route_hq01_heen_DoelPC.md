# Prestatiemeting 2026-12-09 — L_Hattem_1535 (route HQ01) · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535 (route HQ01)` · profiel **DoelPC** · 2560x1440 in een venster · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 8520 gemeten (eerste 0 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 24.94 | 22.29 | 36.43 | 46.83 | 2393.02 |
| GPU | 20.45 | 20.40 | 23.23 | 24.69 | 34.76 |
| Game thread (CPU) | 6.81 | 5.43 | 11.86 | 18.90 | 2243.30 |
| Render thread (CPU) | 23.88 | 22.27 | 35.77 | 44.51 | 2392.74 |
| RHI thread (CPU) | 3.60 | 3.30 | 4.63 | 5.75 | 57.98 |

- Gemiddelde fps: **40** (1% low: 21 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.3%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)

1e rit na opwarmen (opwarmen = 20 s bij de stoep): geen FlushAsyncLoading meer tijdens het lopen; wel 16 frames > 100 ms in de stad (tot 1,9 s) = eerste keer PSO's van de stad bouwen (zie 0717).
