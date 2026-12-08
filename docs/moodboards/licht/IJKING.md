# IJking regisseur — licht v13 opnieuw gekeurd (2026-12-08)

Waarom: één LLM-keurder geeft bij hetzelfde werk wisselende scores (Haldar & Hockenmaier 2025; zie
`docs/research/WERKWIJZE_ONDERBOUWING.md`). Voordat we op de nieuwe keuring sturen, meten we hoe gelijk twee verse
regisseurs scoren.

**Opzet:** twee verse subagenten (A en B), onafhankelijk, zelfde input: `.claude/agents/ew-regisseur.md`,
`werkwijze/WERKWIJZE.md`, `MOODBOARD.md` + referentiebeelden (`Saved/Moodboards/licht/`), `v13.jpg`,
`v13_metingen.txt`, `v13_streepproef.jpg`, en v12 (`v12.jpg`, `v12_metingen.txt`) voor de vergelijking. Niet: README,
OORDEEL-bestanden of git. Ter vergelijking: het oude oordeel van één regisseur (`OORDEEL_v13.md`, 2026-12-07).

## Uitslag
| Punt | A | B | Gelijk? | Vergelijking v12 (A / B) | Oud oordeel v13 (1 regisseur) |
|---|:-:|:-:|:-:|---|:-:|
| L1 | 2 | 2 | ja | gelijk / gelijk | 2 |
| L2 | 2 | 2 | ja | gelijk / gelijk | 2 |
| L3 | 2 | 2 | ja | beter / beter | 2 |
| L4a | 2 | 2 | ja | gelijk / gelijk | 2 |
| L4 | 2 | 2 | ja | beter / beter (klein) | 2 |
| L5 | 1 | 1 | ja | beter / beter | 1 |
| L6 | 2 | 2 | ja | gelijk / gelijk | 2 |
| L7 | 2 | 2 | ja | gelijk / gelijk | 2 |
| L8 | 1 | 2 | **nee** | gelijk / gelijk | 1 |
| L9 | 2 | 2 | ja | gelijk / gelijk | 2 |
| L10 | 1 | 0 | **nee** | geen / gelijk (geen data) | 2 |

**Gelijk op 9 van 11 punten (82 %).** Vergelijking met v12: gelijk op 11 van 11 waar beide iets zeiden (L10: A "geen
vergelijking", B "gelijk, geen data"). Beide: **niet af**.

## Wat het zegt
- **L8 (bergvoet/nevel):** A keurt op de foto (stofgordijn met verticale strepen, cam 11/12) en geeft een 1; B volgt de
  getallen (alle binnen de grens) en geeft een 2. De rubric laat dit punt open: getal of beeld. Precies het soort punt
  waarvoor de derde regisseur bestaat; voor de rubric een kandidaat om scherper te maken (vraag aan de klant).
- **L10 (prestatie):** beide zagen geen meting (A 1, B 0); het oude oordeel gaf een 2 op 9,66 ms. De meting stond niet in
  de meegegeven bestanden. **Les:** de input van een keuring moet alle metingen bevatten (ook perf), anders meet je het
  pakket en niet het werk.
- Beide noemen dezelfde randwaarden (L3 0,55, L4 1,00, L4a 0,38, L9 0,30) en dezelfde zwakte in het moodboard (geen
  verzadigingsgrens voor laat licht). B zag ook een zwarte lucht in het middelste paneel van de streepproef (nakijken).
- Bij een echte keuring zou nu een derde verse regisseur alleen over L8 en L10 beslissen. Voor deze ijking niet gedaan
  (opdracht: 2 regisseurs).

**Verbruik:** A 70 k tokens, B 74 k tokens (subagenten, 14-15 tool-aanroepen, ~1,5 min elk).
