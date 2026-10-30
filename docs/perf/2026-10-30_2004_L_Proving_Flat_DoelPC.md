# Prestatiemeting 2026-10-30 — L_Proving_Flat · DoelPC

- Kaart: `C:/Program Files/Git/Game/Exoworld/Maps/Debug/L_Proving_Flat` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 596.49) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 14.09 | 13.83 | 15.74 | 16.83 | 65.24 |
| GPU | 12.95 | 12.69 | 14.32 | 15.32 | 15.92 |
| Game thread (CPU) | 2.56 | 2.50 | 3.18 | 3.60 | 13.47 |
| Render thread (CPU) | 14.08 | 13.82 | 15.71 | 16.83 | 64.95 |
| RHI thread (CPU) | 2.03 | 1.99 | 2.31 | 2.55 | 29.45 |

- Gemiddelde fps: **71** (1% low: 59 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.3%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4565 MiB**, mediaan 4540 MiB

## Conclusie (baseline M0)
- Op de lege vlakte haalt de doel-pc **~71 fps** bij 1440p met TSR Quality (67%): ruim boven 60, maar met maar
  **~3 ms speelruimte** (GPU 12,7 ms van het budget van 16,7 ms).
- De GPU is de beperking. De CPU heeft veel ruimte (game thread 2,5 ms). De render-thread-tijd loopt gelijk
  op met de frametijd, omdat hij op de GPU wacht (present); dat is geen eigen CPU-bottleneck.
- Die 12,7 ms is vooral vaste kost: Lumen, VSM, volumetrische wolken, hoogtemist en TSR draaien ook op een
  lege kaart. Echte content (gebouwen, vegetatie, personages) komt daar bovenop.
- VRAM: ~4,5 GB in gebruik voor de hele GPU, waarvan ~1,8 GB al door Windows/andere programma's
  (gemeten met de editor dicht, vóór de start) → het spel zelf ~2,7 GB van de 8 GB.
- Gevolg voor later: GPU-budget bewaken per feature. Eerste kandidaten om te winnen als het krap wordt:
  volumetrische wolken (kwaliteit/resolutie), Lumen-instellingen per profiel, en DLSS in plaats van TSR
  (zodra de plugin er is).

Opnieuw meten: `Tools/Scripts/Run-PerfBaseline.ps1` (editor dicht, muis en toetsenbord niet aanraken).
