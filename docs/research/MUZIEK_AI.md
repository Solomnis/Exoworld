# Muziek voor Exoworld: richting en lokale AI-muziek (onderzoek 2026-12-02)

**Wens gebruiker (vragen/IDEEEN.md, 2026-12-02):** filmische muziek, geïnspireerd door Hans Zimmer (een orkest met
mensen van over de hele wereld, dus een multiculturele klank). Bij spannende scènes iets geïnspireerd door System of a
Down: rock met Midden-Oosterse klanken, "je krijgt zin om in actie te gaan". Onderzoek een lokale AI-muziekapp.

## 1. Inspiratie, geen kopie
- We maken **eigen** muziek in die richting. We noemen geen artiesten in de opdrachten aan het model en vragen nooit om
  een bestaand nummer, melodie of tekst "na te maken". Dat past bij de regel in `KRACHTEN_EN_REGIO.md` §3.
- We beschrijven de **klank** in gewone woorden. Voorbeelden ❓:
  - *Filmisch, wereldorkest:* brede strijkers, lage koperblazers, zware trommels, koor zonder tekst, plus duduk, ney (riet-
    fluit), santur, oud, kamancheh, lijsttrommel (daf). Langzaam opbouwen, één thema dat terugkomt.
  - *Actie:* zware vervormde gitaren en drums in een snel, oneven ritme (7/8, 9/8), afgewisseld met korte stille stukken
    met oud of duduk; toonladders met een overmatige secunde (zoals Phrygisch dominant). Geen zang, of alleen kreten zonder tekst.
- Dat sluit aan bij het spel: Armeense, Perzische en Koerdische instrumenten horen bij het karavaanland (Levon is Armeens,
  Hovsep ook). In Hadem: een kleiner, Europees orkest met dezelfde thema's.
- **Let op:** de exacte instrumenten per streek en jaar (1535) moeten nog nagekeken worden ❓ (bijv. de kamancheh en santur
  bestaan lang, maar de vorm van toen is anders).

## 2. Lokale modellen (stand eind 2026, nog zelf nakijken)
| Model | Licentie (volgens bronnen) | Op deze pc (RTX 2070 Super, 8 GB)? | Oordeel |
|---|---|---|---|
| **ACE-Step 1.5** (jan. 2026) | **MIT**; volgens de modelkaart mag de gemaakte muziek commercieel gebruikt worden; de makers zeggen dat het getraind is op rechtenvrij materiaal [2][3] | Modelkaart: laag "6-8 GB" met het 2B-turbomodel en een klein taalmodel van 0,6B [2] | **Beste kandidaat** om te proberen |
| **Stable Audio Open / 3.0** | Community License: commercieel tot US$ 1 miljoen omzet per jaar, daarboven een bedrijfslicentie [1] | Klein model past waarschijnlijk | Goed voor **geluiden en sfeer** (wind, markt), minder voor lange muziek |
| **YuE / YuE2** | v1 Apache 2.0; YuE2-gewichten standaard niet-commercieel, met een uitzondering voor makers [1] | Zwaar, liedjes met zang | Niet nodig (we willen geen zang) |
| **MusicGen** | Code MIT, **gewichten CC-BY-NC** (niet commercieel) [1] | Past | **Niet gebruiken** |

Bronnen [1] zijn vooral blogs die het met elkaar oneens zijn; **altijd zelf de LICENSE en de modelkaart lezen** vóór gebruik.

## 3. Voorstel ❓
1. ACE-Step 1.5 installeren in een eigen omgeving buiten OneDrive (zoals de stem: `C:/Users/<naam>/.ew-tools/`), het
   2B-turbomodel. Nooit tegelijk met Unreal (videogeheugen).
2. Drie proefstukken van ~1 minuut, zonder zang: (a) thema Hamani, filmisch met wereldinstrumenten; (b) actie in het
   karavaanland; (c) rustige nacht in Hadem. Gebruiker luistert en kiest de richting.
3. Daarna pas een muziekplan: thema's per personage en streek, hoe muziek mee verandert met spanning (stil → onrust →
   gevecht), en hoe we stukken in Unreal laten overvloeien.
4. Altijd vastleggen: model, versie, opdracht (prompt) en seed per stuk, zodat het opnieuw te maken is; en een korte
   controle of een stuk niet te veel op een bekend nummer lijkt.

## Bronnen
1. Overzichten (blogs, niet onafhankelijk): https://www.datacamp.com/blog/top-open-source-ai-audio-models ,
   https://boppy.me/blog/open-source-ai-music-model-licenses , https://rinzara.com/articles/best-ai-music-generators-2026
2. ACE-Step 1.5, modelkaart: https://huggingface.co/ACE-Step/acestep-v15-base/blob/main/README.md ; code:
   https://github.com/ACE-Step/ACE-Step-1.5 ; artikel: https://arxiv.org/abs/2602.00744
3. AMD over ACE-Step 1.5: https://www.amd.com/en/blogs/2026/commercial-grade-ai-music-generation-on-amd-ryzen-ai-and-radeon-ace-step-1-5.html

Alleen zoekresultaten gelezen (2026-12-02); de licentiebestanden zelf nog niet. Niets geïnstalleerd.
