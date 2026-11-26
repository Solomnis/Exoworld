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

## Bronnen
- Fietje: https://arxiv.org/html/2412.15450v1
- MiniLingua: https://arxiv.org/html/2512.13298v1
- Multilingual local LLMs: https://www.promptquorum.com/local-llms/multilingual-local-llms
- Runtime Local LLM (UE): https://forums.unrealengine.com/t/runtime-local-llm-llama-cpp/2718296
- Local Multimodal LLM (UE 5.8): https://forums.unrealengine.com/t/volley-studios-local-multimodal-llm/2746330
- GenAI Llama: https://forums.unrealengine.com/t/muddy-terrain-games-genai-llama-local-llm-model-in-game-runtime-gpt-oss-llama-cpp-hugging-face/2718525
