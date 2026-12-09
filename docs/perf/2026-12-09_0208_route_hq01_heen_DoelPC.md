# Prestatiemeting 2026-12-09 — L_Hattem_1535 (route HQ01) · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535 (route HQ01)` · profiel **DoelPC** · 2560x1440 in een venster · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 7980 gemeten (eerste 0 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 26.61 | 22.91 | 43.60 | 54.04 | 894.73 |
| GPU | 20.82 | 20.65 | 24.44 | 26.01 | 29.47 |
| Game thread (CPU) | 10.07 | 8.26 | 17.50 | 24.83 | 331.08 |
| Render thread (CPU) | 26.02 | 22.82 | 43.09 | 50.60 | 413.13 |
| RHI thread (CPU) | 4.64 | 3.92 | 7.03 | 18.66 | 78.36 |

- Gemiddelde fps: **38** (1% low: 19 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.0%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)

## Per 10 s langs de route (heen: stoep -> veerpad -> poort -> markt)
| t (s) | fps | p95 ms | RT ms | GPU ms | waar |
|---:|---:|---:|---:|---:|---|
| 0-60 | 22-30 | 47-53 | 33-35 | 22-23 | stoep en eerste deel veerpad (rivier in beeld) |
| 60-160 | 35-45 | 27-48 | 22-28 | 20-22 | veerpad naar de Dijkpoort |
| 160-180 | 48 | 27 | 19-21 | 17-19 | in de stad, straten |
| 180-210 | 35-39 | 39-42 | 23-29 | 19-20 | markt |

Conclusie: gemiddeld 38 fps, maar **1% low 19 fps** en de eerste minuut 22-30 fps; daar is de **render thread** de
rem (RT 35 ms bij GPU 23 ms: te veel draw calls / zichtbare objecten), niet de GPU. T10 (>= 30 fps op de route) is
dus nog **niet** gehaald.
