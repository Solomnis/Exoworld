# NPC's maken zelf zinnen — onderzoek taalmodel (2026-11-26)

Doel (DECISIONS 2026-11-25): NPC's zeggen zinnen die een taalmodel maakt uit persoonlijkheid, gevoelens, activiteit,
plek, tijd en wereldfeiten, in plaats van de vaste zinnen in `Config/EWGevoelensZinnen.json`.

## Randvoorwaarden van deze pc
- RTX 2070 Super met 8 GB VRAM; het spel gebruikt die al grotendeels (markt: GPU 17 ms, 52 fps). Een taalmodel op de
  GPU naast het spel kost VRAM en GPU-tijd → liever **op de CPU** of buiten speeltijd.
- Zinnen hoeven niet direct: een NPC zegt iets als de speler langsloopt (bark). Ze kunnen **vooraf** of **op de
  achtergrond** gemaakt worden en in een cache klaarstaan. Alleen een echt gesprek met de speler wil < ~1-2 s.

## Opties
| Optie | Voor | Tegen |
|---|---|---|
| Lokaal, llama.cpp (GGUF, CPU/Vulkan), klein model 1-4B gekwantiseerd | offline, gratis, privé, geen account | Nederlands van kleine modellen wisselend; CPU-tijd |
| Lokaal via een UE-plugin (Fab: Runtime Local LLM, Local Multimodal LLM (UE 5.8, Apache 2.0), GenAI Llama, MagiLLM) | ingebouwd, streaming | aankoop/afhankelijkheid; zelfde modelkeuze |
| Cloud-API (bv. Claude Haiku) | beste taal en 1535-stijl | online nodig, kosten per zin, privacy, account |

Kandidaat-modellen voor Nederlands (zelf testen met eigen prompts, er is geen betrouwbare vergelijking voor 1-3B):
- **Fietje** (2,7B, op Phi-2, 28 mld Nederlandse tokens) — specifiek Nederlands.
- **Qwen3** kleine varianten (1,7B / 4B) — sterk meertalig volgens enkele bronnen (niet onafhankelijk bevestigd).
- **MiniLingua** (~1B, Europese talen) — klein genoeg voor de CPU naast het spel.
- Bevinding uit het Fietje-artikel: recente kleine meertalige modellen verslaan vaak oudere Nederlandse modellen.

## Aanbeveling
1. **Proef zonder plugin:** `llama-server` (llama.cpp) als los proces op de CPU, het spel vraagt via HTTP op
   localhost. Geen aankoop, makkelijk te wisselen van model. Valt de server weg, dan de vaste zinnen (zoals nu).
2. **Eerst offline beoordelen:** een script laat 2-3 modellen per persoonlijkheid x gevoel (kwadrant/need) 10 zinnen
   maken in 1535-stijl; ik beoordeel kritisch (taal, toon, geen anachronismen, kort). Beste model kiezen.
3. **Dan cache in het spel:** de NPC vraagt op de achtergrond een paar zinnen voor zijn huidige toestand aan en zegt
   ze later; nooit wachten. Pas daarna echte gesprekken (speler, NPC-NPC).
4. **Cloud** alleen als optie voor wie online speelt; niet standaard (beslissing gebruiker: kosten/online).

## Wat het model krijgt (prompt)
Naam, beroep, stand, persoonlijkheid (MoodBase, Über-Ich), stemming/energie, laagste need, activiteit, plek, uur,
weer, recente gebeurtenissen/wereldfeiten, en vaste stijlregels: Nederlands met een 1535-tintje (geen modern jargon),
1 korte zin, geen namen verzinnen, niets over de speler weten wat hij niet zag.

## Proef 1 en 2 (2026-11-26, `Tools/AI/npc_zinnen_test.py`, uitkomst in `Saved/NPCZinnen/`)
CPU (i7-9700K, 6 threads), 6 NPC-gevallen (smid, marktvrouw, koster, weduwe, boer, poortwachter).

| Model | Tijd per zin | Oordeel |
|---|---|---|
| Fietje 2,7B (Q4) | 2,2 s | **Onbruikbaar:** herhaalt de opdracht ("Oudere weduwe, eenzaam, ... Thuis bij de haard."), nieuwerwets ("gestrest", "koffie", "kassa"), onzin ("Mijn leven is geweldig."). |
| Qwen3 1,7B (Q8) | 2,1 s | Taalfouten ("Ik hamer ik aan de aambeeld"), somt tijd/weer op. v2: plakt "Gij ziet ..., ge?" voor elke zin. |
| Qwen3 4B (Q4) | 2,5 s | Beste losse zinnen ("De wind fluit door de kier in de deur, en ik weet dat de nacht nog lang is.", "Gij ziet de wind snijden, doch het vuur houdt me warm."), maar valt uit de rol ("Helaas, ik ben niet de koster"), en verzint onzin ("Ik maak de kroon, gij zoon van een smid"). |

v2 = voorbeeldzinnen uit `EWGevoelensZinnen.json` in de opdracht + filter (lengte, opdracht-echo, nieuwerwetse
woorden): het filter houdt 16-18 van 30, maar wat overblijft is vaak nog vreemd of zinloos. De voorbeelden maken de
modellen eentonig (elke zin met "gij").

**Conclusie:** 1,7-4B op de CPU is snel genoeg (2-3 s, voor een achtergrond-cache ruim), maar het Nederlands en de
logica zijn te zwak om zonder controle in het spel te zetten: ongeveer 1 op 4 zinnen is echt goed. Volgende stappen
(keuze gebruiker):
1. **Groter lokaal model** (Qwen3 8B of 14B, Q4, 5-9 GB) op de CPU: ~5-10 s per zin, kan voor een cache op de
   achtergrond of buiten speeltijd. Eerst dezelfde proef.
2. **Zinnenbank vooraf** maken met een groot model (lokaal of cloud) per beroep x gevoel x behoefte x weer/uur,
   gecontroleerd en in een JSON; het spel kiest daaruit (geen taalmodel tijdens het spelen). Echt "zelf zinnen maken"
   is het dan niet, wel veel meer variatie dan nu.
3. **Cloud** (bv. Claude Haiku) voor wie online speelt: beste kwaliteit, kost per zin.

## Keuze en uitvoering: zinnenbank (2026-11-26)
Keuze gebruiker: "qwen3 4b, laat ze vooraf meerdere zinnen zeggen, filter de beste eruit en laat deze zeggen".
- `Tools/AI/npc_zinnenbank.py`: Qwen3 4B (CPU, temperatuur 0,8, zonder "thinking") maakt per beroep (28 + algemeen)
  x gevoel (11 sleutels van GetLineKey) 12 kandidaten; filter (lengte, opdracht-echo, nieuwerwetse woorden, dubbelen)
  en een eigen cijfer van het model -> beste 8 in `Saved/NPCZinnen/bank_kandidaten.json` (~1,7 uur voor alles).
- Het eigen cijfer van het model is te mild (een 9 voor "Het zit mee, het zit mee" als boze zin). Daarom kiest Claude met
  de hand (`Tools/AI/zinnenbank_keur.py`: alleen letterlijke kandidaten, geen eigen tekst): **388 zinnen** van ~2500
  kandidaten in `Config/EWZinnenBank.json` (ongeveer 1 op 6 bruikbaar).
- "Thinking" proef: 5-20x trager, soms leeg, niet beter.
- In het spel (`UEWFeelingsComponent::PickLine`): eigen beroep (heel woord uit de naam) 70 %, anders algemeen + vaste
  zinnen; nooit twee keer achter elkaar dezelfde. PIE-test Hattem met `ew.NPCBark`: werkt.

## Bronnen
- Fietje: https://arxiv.org/html/2412.15450v1
- MiniLingua: https://arxiv.org/html/2512.13298v1
- Multilingual local LLMs: https://www.promptquorum.com/local-llms/multilingual-local-llms
- Runtime Local LLM (UE): https://forums.unrealengine.com/t/runtime-local-llm-llama-cpp/2718296
- Local Multimodal LLM (UE 5.8): https://forums.unrealengine.com/t/volley-studios-local-multimodal-llm/2746330
- GenAI Llama: https://forums.unrealengine.com/t/muddy-terrain-games-genai-llama-local-llm-model-in-game-runtime-gpt-oss-llama-cpp-hugging-face/2718525
