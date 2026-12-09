# Prestatiemeting 2026-12-09 — L_Hattem_1535 (route HQ01) · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535 (route HQ01)` · profiel **DoelPC** · 2560x1440 in een venster · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 8603 gemeten (eerste 0 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 24.70 | 22.50 | 36.24 | 44.76 | 3535.70 |
| GPU | 20.64 | 20.63 | 23.38 | 24.79 | 31.13 |
| Game thread (CPU) | 6.81 | 5.41 | 11.46 | 19.37 | 2514.50 |
| Render thread (CPU) | 24.29 | 22.46 | 35.72 | 43.53 | 3534.27 |
| RHI thread (CPU) | 3.80 | 3.49 | 4.75 | 5.81 | 382.53 |

- Gemiddelde fps: **40** (1% low: 22 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.4%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)

## Vergeleken met 0533 (zelfde route)
- Na de eerste 20 s: 1% low 23 fps, 10 frames > 100 ms (stad: pieken 0,3-0,45 s, was 0,5-0,9 s).
- FlushAsyncLoading tijdens het lopen: van 6 naar 2 (gebaren weg). Over: kanonnen op de muur (LoadObject in BeginPlay,
  rook niet in de build) -> volgende build.
- Stad: render thread 26-31 ms bij 580-790 draw calls -> 29-36 fps.
