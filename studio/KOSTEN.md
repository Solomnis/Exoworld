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
- Eerst TEST, dan pas REGISSEUR (geen dure beoordeling van kapot werk).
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

## Context van MCP-servers (gemeten 2026-12-08, zonder `/context`)
De klant draait `/context` niet zelf; daarom gemeten aan de bron: tekens van de tool-beschrijvingen / 4 ≈ tokens.
| Server | Wat staat er elke beurt in de context | ~tokens | Bron van het getal |
|---|---|---|---|
| **Unreal MCP** (`.mcp.json`, alleen als Claude in de projectmap start) | 3 algemene tools (`list_toolsets`, `describe_toolset`, `call_tool`) | **~330** | `tools/list` gemeten |
| Unreal MCP, per `list_toolsets`-aanroep (alleen als hij gebruikt wordt) | lijst van alle toolsets met uitleg | **~3.750 -> ~1.360** (57 -> 22 toolsets, **-64 %**) | gemeten voor/na het uitzetten van AllToolsets |
| Notion (claude.ai-koppeling van het account) | ~75 toolnamen (uitgesteld, schema pas bij gebruik) + serverinstructie | ~1.000 (schatting) | geteld in de toollijst van deze sessie; niet gemeten met `/context` |
| Overige claude.ai-koppelingen (artifacts, Google Drive/Docs/Sheets/Slides, Claude Docs, Atlassian) | ~75 toolnamen + instructies; Claude Docs ook 3 volledige schema's | ~2.000-2.500 (schatting) | idem |
Les: bij de Unreal MCP zit de winst niet in de vaste context (die is al klein door de 3 algemene tools), maar in elke
`list_toolsets`-aanroep en in minder kans op verkeerde tools (Fab-kopen). De Fab-toolset blijft zichtbaar (komt van de
Fab-plugin, niet van AllToolsets); regel blijft: nooit gebruiken.

## IJking regisseur (2026-12-08, `docs/moodboards/licht/IJKING.md`)
Twee verse regisseurs op licht v13: **gelijk op 9 van 11 punten (82 %)**; verschil op L8 (1/2) en L10 (1/0). Kosten:
~70 k + ~74 k tokens = ~144 k per keuring van 2 (derde bij verschil komt erbij).

