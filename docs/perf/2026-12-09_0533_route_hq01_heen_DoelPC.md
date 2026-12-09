# Prestatiemeting 2026-12-09 — L_Hattem_1535 (route HQ01) · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535 (route HQ01)` · profiel **DoelPC** · 2560x1440 in een venster · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 8335 gemeten (eerste 0 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 25.50 | 23.11 | 37.15 | 47.01 | 2334.28 |
| GPU | 21.03 | 21.00 | 24.02 | 25.52 | 37.74 |
| Game thread (CPU) | 7.21 | 5.60 | 12.11 | 19.87 | 2335.87 |
| Render thread (CPU) | 24.95 | 23.09 | 36.43 | 45.58 | 2331.80 |
| RHI thread (CPU) | 3.75 | 3.37 | 4.82 | 10.75 | 149.45 |

- Gemiddelde fps: **39** (1% low: 21 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.5%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)

## Per 10 s
| t (s) | fps | p99 ms | GT | RT | draws | waar |
|---:|---:|---:|---:|---:|---:|---|
| 0-20 | 24-37 | 130-160 (max 2,3 s) | 6-17 | 27-40 | 250 | net geladen (opwarmen) |
| 20-160 | 39-44 | 27-45 | 5-8 | 23-24 | 240-450 | veerpad -> poort |
| 170-210 | 30-35 | 48-184 (pieken 0,5-0,9 s) | 10-12 | 27-30 | 580-800 | poort, straat, markt (stad stroomt binnen) |

Looptest 13/13 gehaald (doorlopend, 777 m, 2,9 min). Vergeleken met 0208 (build 12-08): stoep 22-30 -> 39-44 fps.
Over: haperingen als de stadscellen binnenstromen bij de poort, en de render thread in de stad (700-800 draw calls).
