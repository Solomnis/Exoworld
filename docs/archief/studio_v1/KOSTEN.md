# KOSTEN — verbruik van het abonnement

**Hoofdgetal: verbruik per gehaald punt** (punt = rubricpunt of testeis dat een 2 werd). Verzin niets: onbekend = onbekend.

## Hoe meten
- **Tokens:** `python Tools/Scripts/verbruik.py [--van JJJJ-MM-DD]` telt per dag uit de lokale logs
  (`~/.claude/projects/**/*.jsonl`, subagents inbegrepen). Per order: de dagen/sessies van die order; werkten er
  meerdere orders op één dag, dan staat "gedeeld" en het daggetal.
- **Weekpercentage:** de statusregel (`Tools/Scripts/statusregel.py`, aangezet 2026-12-08 in
  `.claude/settings.local.json`) logt `rate_limits.seven_day.used_percentage` naar `~/.claude/ew_verbruik_log.csv`
  (alleen bij een Pro/Max-abonnement, na het eerste antwoord, en alleen als Claude in de projectmap start). Lezen:
  `verbruik.py --week`. Zonder log: de klant vult het in via `/usage`.
- **Grenzen:** 80 % van de week = alleen de actieve order. 95 % = opslaan, committen, stoppen. Usage credits uit;
  alles wat geld kost: eerst vragen.

## Zuinig werken
- Sterk model voor REGISSEUR en moeilijke BOUW; goedkoper model (sonnet/haiku) voor logboek, zoeken, simpele scripts.
- Eerst CONTROLE, dan pas REGISSEUR (geen dure beoordeling van kapot werk).
- **Een keuring kost nu 2-3 regisseurs** (sterk model; derde alleen bij verschil, en dan alleen over die punten;
  2026-12-08). Reken dat mee bij het verbruik per gehaald punt.
- Eén overzichtsbeeld per versie; losse foto's alleen als dat nodig is.

## Per order
| Order | Versies | Sessies | Tokens (uitvoer / cache-lees) | Punten op 2 | Per gehaald punt | Week-% |
|---|---|---|---|---|---|---|
| 001 Muren v19 | 6 (v19a-f) | 1 (2026-12-08, gedeeld met kerk-hint 4, gereedschap en studio) | gedeeld, dag: 356 k / 89,8 M | 2 (uit v18; v19 nog niet gekeurd) | onbekend | onbekend |
| 002 HQ01 | - | - | - | - | - | - |

## Per dag (uit `verbruik.py`, 2026-12-08)
| Dag | Berichten | Uitvoer | Cache-schrijf | Cache-lees |
|---|---|---|---|---|
| 2026-12-07 | 696 | 532 k | 1,9 M | 129 M |
| 2026-12-08 (tot de studio-opdracht) | 455 | 356 k | 1,0 M | 89,8 M |
