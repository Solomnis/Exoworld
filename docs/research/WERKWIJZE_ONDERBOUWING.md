# Onderbouwing van de werkwijze (2026-12-08)

Waarom de werkwijze-opdracht van 2026-12-08 (en de aanvulling) zo is. Per onderdeel: wat, waarom, en de bron. Waar geen
onderzoek achter zit maar een richtlijn of eigen inschatting, staat dat erbij. Bronnen: literatuurlijst onderaan
(door de klant aangeleverd; samenvattingen in eigen woorden, niet nagemeten in dit project).

## Onderdelen

| Onderdeel | Wat | Waarom | Bron | Soort |
|---|---|---|---|---|
| Twee regisseurs, derde bij verschil | Per keuring twee verse, onafhankelijke keurders; bij verschil op een punt beslist een derde | Eén LLM-keurder geeft bij hetzelfde werk wisselende scores (lage consistentie met zichzelf); meerdere oordelen en een meerderheid dempen die ruis | Haldar & Hockenmaier 2025 (preprint); Zheng e.a. 2023 | onderzoek |
| Beter / gelijk / slechter tegen de vorige versie | Naast de absolute score een vergelijking per punt, foto's naast elkaar | LLM-keurders zijn bruikbaar bij vergelijken van twee antwoorden naast elkaar (paarsgewijs), maar hebben bekende vertekeningen (o.a. volgorde, lengte); een vergelijking laat echte vooruitgang los van scoreruis zien | Zheng e.a. 2023 | onderzoek |
| Stopregel na 3 keurrondes | Na 3 rondes zonder "af" beslist de maker; geen "beter" in 2 vergelijkingen = af | Voorkomt eindeloos doorwerken op ruis van de keurder; game-postmortems noemen planning en scope vaak als wat misging | Washburn e.a. 2016 (achtergrond) | **eigen inschatting** (het getal 3 en de +2 rondes) |
| Munten en winkel weg | Geen beloningssysteem meer voor de maker | Beloningen of dreigementen in de prompt hebben geen meetbaar effect op de prestaties van taalmodellen | Meincke e.a. 2025 | onderzoek |
| Minder context bij het opstarten | Logboek archiveren, Verfijnen apart, alleen de bovenste log-entry, ROADMAP_DETAILS alleen met grep | Taalmodellen gebruiken informatie midden in een lange context slechter dan aan het begin of eind; minder en relevantere context helpt | Liu e.a. 2024 | onderzoek |
| CLAUDE.md onder 150 regels | Grens voor het opstartbestand | Volgt uit hetzelfde principe (korte, relevante context), maar het getal zelf | Liu e.a. 2024 (principe) | **richtlijn** (het getal 150) |
| MCP-servers beperken, Notion niet | Alleen gebruikte Unreal-toolsets aan; geen Notion-MCP | Tool-beschrijvingen staan elke beurt in de context en kosten tokens; zelfde principe als hierboven | Liu e.a. 2024 (principe); eigen meting in `studio/KOSTEN.md` | onderzoek + meting |
| Check-Werkwijze.ps1 | Eén actieve order, CLAUDE.md < 150, geen kapotte links, back-up < 7 dagen | Documentatie raakt verouderd en inconsistent (o.a. kapotte links, tegenstrijdige of verouderde tekst); automatisch controleren vangt dat | Aghajani e.a. 2019 | onderzoek |
| Pre-push-hook met tests | Run-Tests + Check-Werkwijze vóór elke push; rood = geen push | Continue integratie hangt samen met meer productiviteit zonder kwaliteitsverlies en vangt fouten eerder | Vasilescu e.a. 2015; Hilton e.a. 2016 | onderzoek |
| Start-Sessie.ps1 | Korte opstartsamenvatting (≤ 25 regels) | Minder en gerichtere context (zie hierboven); automatiseren in plaats van handmatig lezen | Liu e.a. 2024; Hilton e.a. 2016 | onderzoek (principe) |
| Build-Week.ps1 | Wekelijks een speelbare build | Regelmatig opleveren en vroeg speelbaar maken; postmortems noemen te laat speelbaar en scope als probleem | Hilton e.a. 2016; Washburn e.a. 2016 | onderzoek (principe) |
| Eerst speelbaar (002 voor 001) | HQ01 speelbaar vóór verder beeldwerk | Postmortems: vroeg prototypen/itereren gaat vaak goed, te veel tegelijk en scope vaak mis | Washburn e.a. 2016 | onderzoek (achtergrond); keuze van de klant |
| Regisseur ijken | Twee verse regisseurs keuren licht v13 opnieuw; gelijkheid per punt meten | Eerst meten hoe consistent onze eigen keuring is, voordat we er op sturen | Haldar & Hockenmaier 2025; Zheng e.a. 2023 | onderzoek + meting (`docs/moodboards/licht/IJKING.md`) |
| Afdelingen samenvoegen (11 -> 6) | VOORBEREIDING, BOUW, TEST, REGISSEUR, OPLEVERING, KOSTEN | Multi-agent-systemen falen vaak door slecht gespecificeerde rollen, misverstanden tussen agents en zwakke controle; minder overdrachten = minder kans daarop | Cemri e.a. 2025 | onderzoek (principe) |
| Precies 6 afdelingen | Het aantal | Geen onderzoek geeft een getal | — | **eigen inschatting** |

## Wat geen onderzoek is
- **150 regels** voor CLAUDE.md: richtlijn (korte context helpt, het getal is gekozen).
- **6 afdelingen:** eigen inschatting (minder overdrachten helpt, het getal is gekozen).
- **3 keurrondes** (en hooguit 2 extra): eigen inschatting.
- Ook: back-up < 7 dagen, 25 regels voor Start-Sessie, 8 bewaarde back-ups: praktische keuzes.

## Literatuur
- Aghajani e.a. (2019). Software documentation issues unveiled. ICSE 2019, 1199–1210. doi:10.1109/ICSE.2019.00122
- Cemri e.a. (2025). Why do multi-agent LLM systems fail? NeurIPS 2025. arXiv:2503.13657
- Haldar & Hockenmaier (2025). Rating roulette: Self-inconsistency in LLM-as-a-judge frameworks. arXiv:2510.27106 (preprint)
- Hilton e.a. (2016). Usage, costs, and benefits of continuous integration in open-source projects. ASE 2016, 426–437. doi:10.1145/2970276.2970358
- Liu e.a. (2024). Lost in the middle: How language models use long contexts. TACL 12, 157–173. doi:10.1162/tacl_a_00638
- Meincke, Mollick, Mollick & Shapiro (2025). Prompting Science Report 3: I'll pay you or I'll kill you — but will you care? arXiv:2508.00614
- Vasilescu e.a. (2015). Quality and productivity outcomes relating to continuous integration in GitHub. ESEC/FSE 2015, 805–816.
- Washburn e.a. (2016). "What went right and what went wrong": An analysis of 155 postmortems from game development. ICSE 2016 SEIP, 280–289.
- Zheng e.a. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. NeurIPS 2023.
