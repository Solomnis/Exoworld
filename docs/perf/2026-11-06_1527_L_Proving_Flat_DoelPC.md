# Prestatiemeting 2026-11-06 — L_Proving_Flat · DoelPC

- Kaart: `/Game/Exoworld/Maps/Debug/L_Proving_Flat` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 596.49) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 20.77 | 20.59 | 22.28 | 23.19 | 88.98 |
| GPU | 19.07 | 18.87 | 20.48 | 21.16 | 22.23 |
| Game thread (CPU) | 7.40 | 7.11 | 9.23 | 10.48 | 59.34 |
| Render thread (CPU) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| RHI thread (CPU) | 0.30 | 0.30 | 0.42 | 0.48 | 0.58 |

- Gemiddelde fps: **48** (1% low: 43 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.8%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5323 MiB**, mediaan 5169 MiB
