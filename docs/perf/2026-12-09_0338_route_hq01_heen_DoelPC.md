# Prestatiemeting 2026-12-09 — L_Hattem_1535 (route HQ01) · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535 (route HQ01)` · profiel **DoelPC** · 2560x1440 in een venster · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 7736 gemeten (eerste 0 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 27.47 | 22.78 | 32.71 | 45.44 | 3993.14 |
| GPU | 21.02 | 20.98 | 24.02 | 25.87 | 41.16 |
| Game thread (CPU) | 7.15 | 5.46 | 10.60 | 19.41 | 3994.89 |
| Render thread (CPU) | 24.25 | 22.73 | 31.95 | 41.59 | 3991.75 |
| RHI thread (CPU) | 3.65 | 3.38 | 4.38 | 5.54 | 280.91 |

- Gemiddelde fps: **36** (1% low: 22 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.4%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)

## Per 10 s (vergelijk 2026-12-09_0208 in de build van 12-08)
| t (s) | fps oud | fps nu | waar |
|---:|---:|---:|---|
| 0-60 | 22-30 | 37-45 (eerste 10 s 24: net geladen) | stoep, veerpad |
| 60-160 | 35-45 | 40-44 | veerpad naar de poort |
| 170-210 | 35-48 | 21-27 + **hapering 4 s** | poort, straat, markt |

- Stoep opgelost (NPC's ver weg niet meer getekend): game thread 14,7 -> 5 ms.
- Nieuw: bij de poort `FlushAsyncLoading` (synchroon laden terwijl er asynchroon geladen wordt) = 4 s stilstand; in de
  stad 580-690 draw calls (was ~550) en 21-27 fps. Looptest: stuk 11 (net binnen de poort) VAST, stuk 12 half.
- T10 nog niet gehaald.
