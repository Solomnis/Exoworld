# Sessielogboek

Nieuwste bovenaan. Per sessie: wat er gedaan is, wat er geleerd is en waar we gebleven zijn.

---

## 2026-10-30 — Sessie 1 (deel 3): Exoworld
- Titel **Exoworld**. Hoofdpersoon **Jeremy** (man, 23, reiziger uit de omgeving van Zwolle).
  Magie werkt ook in 2026; NPC's reageren per tijdperk anders. Dat is uitgewerkt als
  **Getuigensysteem** (`UEWWitnessSubsystem`) in WORLD.md en ROADMAP.
- Alles hernoemd: map `E:\Projects\Tijdbreuk` → `E:\Projects\Exoworld`, het .uproject, de module
  `Exoworld` en het C++-voorvoegsel `TB` → `EW`. De git-geschiedenis is intact.
- Les: `[IO.File]`-aanroepen in PowerShell gebruiken de proces-cwd (de enginemap), niet
  `Set-Location`. Gebruik altijd absolute paden.
- Het build-cachebestand `Unreal/Intermediate` is gewist (oude namen); bij de eerste build wordt
  het opnieuw aangemaakt.

## 2026-10-30 — Sessie 1 (deel 2)
- Keuzes van de gebruiker: Zwolle + Hattem, de Reiziger, derde persoon, fantasy-gevecht,
  realistisch 1535 met magie. `WORLD.md` geschreven (IJssel als grens Habsburg/Gelre,
  wederdopers 1535, ankergebouwen Sassenpoort/Peperbus/Dijkpoort).
- C++-project opgezet. De eerste build faalde: de editor was open (Live Coding). Er was weinig
  vrij RAM (2,2 GB), dus de build draait met maar 1 taak tegelijk.
- `gh repo create` geblokkeerd door de permissiecontrole; de gebruiker voert dit zelf uit.
- DLSS-plugin zit niet in de engine; die moet van NVIDIA komen. Tot die tijd TSR.

## 2026-10-30 — Sessie 1 (deel 1): start
- Systeem geïnventariseerd: UE 5.8.4, Blender 5.2, VS 2022, git 2.56 + LFS, gh (Solomnis).
  Hardware: i7-9700K, RTX 2070 SUPER 8 GB, 16 GB RAM. D: is vol, dus het project staat op E:.
- Repo aangemaakt (toen nog `E:\Projects\Tijdbreuk`), met context-systeem en een uitgebreide
  roadmap.
