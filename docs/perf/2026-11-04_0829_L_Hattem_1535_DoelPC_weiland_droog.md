# Prestatiemeting 2026-11-04 — L_Hattem_1535 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 601 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 596.49) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 24.31 | 24.20 | 25.43 | 25.95 | 26.42 |
| GPU | 22.63 | 22.45 | 23.74 | 23.94 | 24.79 |
| Game thread (CPU) | 4.04 | 4.00 | 4.43 | 4.78 | 5.28 |
| Render thread (CPU) | 24.29 | 24.18 | 25.43 | 25.92 | 26.45 |
| RHI thread (CPU) | 2.33 | 2.31 | 2.55 | 2.68 | 2.80 |

- Gemiddelde fps: **41** (1% low: 39 fps)
- Frames boven het budget van 16,7 ms (60 fps): 100.0%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5039 MiB**, mediaan 4745 MiB

## Notitie (2026-11-04)
Camera vast: `BugItGo -46000 0 727 -6 -129.8 0`, 12:00, `ew.Wet 1`. Droog 22,6 ms GPU / 41 fps, regen 23,4 ms / 40 fps: de regenkoker kost ~0,8 ms.
De meting van 2026-11-02 (50 fps) had geen vastgelegde camera en is dus niet direct vergelijkbaar. Bij de tweede run waarschuwde het script dat er nog een editor draaide.
Vergelijk voortaan met deze camera.
