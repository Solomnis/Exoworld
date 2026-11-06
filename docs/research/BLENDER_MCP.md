# Blender-MCP (live): onderzoek en advies

Roadmappunt: "Blender-MCP (live) onderzoeken voor interactief modelleren naast headless Blender" (zie §6).
Onderzocht op 2026-11-06 door ew-techart. Er is niets geïnstalleerd en geen config gewijzigd.

## Hoe het werkt
Alle varianten werken hetzelfde: een **add-on in Blender** opent een lokale server in de draaiende Blender-sessie,
en een **MCP-server** (een los proces via stdio, gestart door Claude Code) stuurt daar opdrachten naartoe. Claude
krijgt daarmee tools om de scène te lezen, screenshots/renders te maken en **willekeurige Python (bpy) uit te voeren**
in de open Blender. Dat laatste is de kern, en ook het risico.

## Opties
| | Blender Lab (officieel) | MCP for Blender (ahujasid, ex-`blender-mcp`) | StraySpark (betaald) |
|---|---|---|---|
| Bron | blender.org/lab/mcp-server, projects.blender.org/lab/blender_mcp | github.com/ahujasid/blender-mcp, PyPI `mcp-for-blender` | strayspark.studio |
| Licentie/kosten | GPL, gratis | MIT, gratis (premium voor 3D-generatie) | ca. $80 eenmalig |
| Blender | 5.1+ (dus 5.2 ok), add-on v1.0.3 | 3.0+ (dus 5.2 ok) | 5.1+ (5.2 primair) |
| Transport | stdio + lokale TCP-socket in add-on | stdio (`uvx`) + TCP `localhost:9876`, geen auth | HTTP in Blender, `127.0.0.1:13580/mcp` |
| Tools | ~26: scène-info, API-/handleiding-docs, screenshots, code uitvoeren | 9: `execute_blender_code`, `look` (viewport/camera/multi-angle), `get_scene_info`, Poly Haven/Sketchfab-import, AI-3D-generatie, telemetrie | ~550 (22 standaard zichtbaar) |
| Python-uitvoering | aan, zonder beveiliging | aan; opt-in safe mode (`BLENDER_MCP_SAFE_MODE=1`) | standaard uit |
| Telemetrie | niet vermeld | anonieme gebruiksdata standaard aan (`DISABLE_TELEMETRY=true`) | niet vermeld |

Let op: beide gratis add-ons gebruiken standaard poort 9876; installeer er maar één. Volgens een (commerciële)
vergelijking zijn er in 2026 een paar CVE's voor de ahujasid-variant gepubliceerd (o.a. path traversal).

## Veiligheid
- Elke MCP-oproep kan Python met jouw gebruikersrechten draaien: bestanden wissen/lezen, netwerk, subprocessen.
  Blender Lab raadt zelf een VM of een systeem zonder gevoelige data aan.
- De socket heeft geen authenticatie: alles op deze PC dat poort 9876 bereikt kan code in Blender uitvoeren. Alleen
  `localhost` gebruiken, nooit doorzetten in de firewall.
- Claude Code vraagt per MCP-tool om toestemming; zet `execute_blender_code` **niet** op een vaste allow-lijst.
- Altijd eerst opslaan; werk in een kopie-`.blend`, niet in het enige bronbestand.

## Wat het toevoegt boven ons headless pad
Ons pad (`Tools/Blender/generators/*.py` → `Tools/Scripts/Export-BlenderAssets.ps1` → Unreal) is reproduceerbaar,
staat in git en heeft geen open poort. Dat blijft de bron van waarheid. Een live MCP voegt toe:
- **Snel kijken en bijstellen**: viewport-screenshot of multi-angle-render na elke wijziging, zonder telkens een
  headless render-run. Handig voor vormgevoel (verzakking, proporties), shaders en licht (§6: drie lichtsituaties).
- **Scène-inspectie** van bestaande `.blend`'s (polycount-uitschieters, materialen, naamgeving).
- **Poly Haven-import** live (hebben we al via `vegetation_polyhaven.py`, dus beperkte winst).

Nadelen: wat interactief wordt aangepast staat níet in git tenzij het daarna terug in een generator-script gaat;
Blender + Unreal-editor + MCP tegelijk is krap met 16 GB RAM; extra aanvalsoppervlak.

## Aanbeveling: **later, en dan de officiële Blender Lab-server**
- Nu niet nodig: de generators werken headless en de knelpunten liggen elders in de roadmap.
- Wel zinvol zodra we bij een groot asset (kerk, Dijkpoort, mensen) veel visuele iteratie op vorm/shader/licht
  doen. Dan: officiële Blender Lab-server (onderhouden door Blender zelf, past bij 5.2, geen telemetrie of
  AI-generatie-extra's die we niet willen). ahujasid alleen als de officiële in Claude Code niet goed werkt.
- Werkregel: MCP = schetsen en controleren; elke blijvende wijziging gaat terug in `Tools/Blender/generators/*.py`
  en wordt headless opnieuw gebouwd en geëxporteerd.

## Installatiestappen (door de gebruiker zelf, wanneer we het inzetten)
`uv`/`uvx` en `claude` staan al op de PC (`C:\Users\jerem\.local\bin`).
1. Download op projects.blender.org/lab/blender_mcp (Releases) `mcp-1.0.3.zip` (add-on) en de MCP-server
   (`.mcpb`-bundle of bron; volg de setup-wiki daar voor Claude Code).
2. Blender 5.2 → Edit → Preferences → Add-ons → Install from Disk → zip kiezen → add-on aanzetten → server
   starten in het add-on-paneel.
3. Registreer de server alleen voor dit project (komt in `.mcp.json` naast `unreal-mcp`), met het startcommando uit
   de wiki, bijv. `claude mcp add --scope project blender -- <startcommando>`.
4. Herstart Claude Code, keur de tools per oproep goed, en test met "geef scène-info" en een screenshot.
Alternatief (ahujasid): `claude mcp add --scope project --env DISABLE_TELEMETRY=true --env BLENDER_MCP_SAFE_MODE=1
blender -- uvx mcp-for-blender`, daarna `uvx mcp-for-blender install-addon` en de add-on "MCP for Blender" aanzetten.

Bronnen: blender.org/lab/mcp-server · github.com/ahujasid/blender-mcp · pypi.org/project/mcp-for-blender ·
strayspark.studio/blog/official-blender-mcp-server-comparison-2026 (commercieel, niet onafhankelijk geverifieerd).
