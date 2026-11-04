# Prestatiemeting 2026-11-04 — L_Hattem_1535 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Hattem_1535` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 601 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 596.49) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 21.34 | 21.25 | 22.53 | 23.26 | 39.47 |
| GPU | 19.68 | 19.35 | 20.74 | 21.32 | 21.93 |
| Game thread (CPU) | 3.97 | 3.93 | 4.38 | 4.62 | 6.78 |
| Render thread (CPU) | 21.32 | 21.21 | 22.52 | 23.22 | 39.37 |
| RHI thread (CPU) | 2.45 | 2.42 | 2.67 | 2.88 | 5.22 |

- Gemiddelde fps: **47** (1% low: 43 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.7%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5903 MiB**, mediaan 5057 MiB

## Notitie
Camera `BugItGo 22000 -36200 323 -15 45 0` (IJsseloever, veel water in beeld), 12:00. Water (Single Layer Water, eigen vlakken) is goedkoop: 19,7 ms GPU tegen 22,6 ms in het weiland.
