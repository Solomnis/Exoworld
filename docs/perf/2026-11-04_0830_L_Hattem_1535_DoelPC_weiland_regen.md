# Prestatiemeting 2026-11-04 — L_Hattem_1535 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 601 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 596.49) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 25.01 | 24.83 | 26.59 | 27.37 | 40.44 |
| GPU | 23.42 | 23.17 | 24.98 | 25.24 | 26.76 |
| Game thread (CPU) | 4.07 | 4.02 | 4.49 | 4.94 | 7.24 |
| Render thread (CPU) | 25.00 | 24.81 | 26.59 | 27.35 | 40.22 |
| RHI thread (CPU) | 2.46 | 2.43 | 2.71 | 3.10 | 5.34 |

- Gemiddelde fps: **40** (1% low: 37 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.7%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5200 MiB**, mediaan 4812 MiB

## Notitie (2026-11-04)
Camera vast: `BugItGo -46000 0 727 -6 -129.8 0`, 12:00, `ew.Wet 1`. Droog 22,6 ms GPU / 41 fps, regen 23,4 ms / 40 fps: de regenkoker kost ~0,8 ms.
De meting van 2026-11-02 (50 fps) had geen vastgelegde camera en is dus niet direct vergelijkbaar. Bij de tweede run waarschuwde het script dat er nog een editor draaide.
Vergelijk voortaan met deze camera.
