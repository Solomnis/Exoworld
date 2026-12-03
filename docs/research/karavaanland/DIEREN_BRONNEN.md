# Dieren voor karavaanland: waar halen we ze vandaan? (onderzoek 2026-12-03, voor V14)

**Nodig (roadmap 2.8):** kameel, ezel of muildier, paard (voor de rovers, zie KARAVAANLAND_ROVERS.md), met skelet en
loop-, sta- en eetanimaties. Er zitten nog geen dieren in het project.

## Gevonden (alleen zoekresultaten; prijs en licentie per pakket nog op de pagina zelf nakijken ⚠️)
| Wat | Waar | Opmerking |
|---|---|---|
| Realistische kameel, PBR, 21 animaties, met AI-opzet | [Fab-pagina](https://www.fab.com/listings/840d905c-3236-4a03-a95b-5b5dd615b814) | prijs niet gezien |
| Realistische ezel (William Eduardo Aleixo), 2K | [Fab-pagina](https://www.fab.com/listings/b9d8adcf-525b-4cae-8d84-6741793ea464), [forum](https://forums.unrealengine.com/t/william-eduardo-aleixo-realistic-animated-donkey-3d-model/2525113) | prijs niet gezien |
| Low-poly paard, ~21 animaties (Ursa.Animation), UE 5.3 | [Marketplace](https://www.unrealengine.com/marketplace/en-US/product/animated-horse-3d-low-poly) | oude Marketplace, nu via Fab/Vault |
| Horse Starter Kit | [Marketplace](https://www.unrealengine.com/marketplace/ja/product/horse-starter-kit) | prijs niet gezien |
| "Quirky Series" (cartoon) met kameel en ezel | [Fab](https://www.fab.com/listings/6b3bb5d4-5057-4e77-bcc9-eaf455171959) | **cartoonstijl: past niet** bij onze realistische look |
| Kameel / ezel elders (CGTrader, UE-klaar) | [kameel](https://www.cgtrader.com/3d-models/animal/mammal/bactriancamel-ue-character-asset), [ezel](https://www.cgtrader.com/3d-models/animal/mammal/donkey-summer-ue-character-asset) | andere winkel, betaald |

## Licentie (Fab)
- Fab kent **CC-BY** (gratis, met naamsvermelding) en **Standard** (gratis of te koop) [1].
- Volgens een medewerker van Epic op het forum mag je Standard-pakketten **commercieel** gebruiken; er zijn twee tiers:
  Personal en Professional (Professional boven $100.000 omzet per jaar) [2][3]. Niet toegestaan: het pakket los
  doorverkopen [2]. De samenvatting van Fab is niet bindend; de volledige EULA wel [1].
- Oude gratis Marketplace-pakketten kunnen nog de oude licentie hebben; daarover is geen duidelijk antwoord gevonden [2].

## Advies
1. Jij logt zelf in op Fab, zoekt per dier met filter **prijs: gratis** en kiest; ik kijk daarna de licentie en de
   animaties na en lees het pakket in (`Saved/`-vrij, alleen wat we gebruiken).
2. Lukt dat niet: één betaald kameel- en ezelpakket (na jouw akkoord over de prijs).
3. Zelf maken in Blender alleen als noodoplossing (animaties zijn veel werk).

## Bronnen
1. Epic, Licenses and pricing in Fab: https://dev.epicgames.com/documentation/en-us/fab/licenses-and-pricing-in-fab
2. Forum, Fab license terms / Standard License: https://forums.unrealengine.com/t/fab-license-terms-standard-license/2094243 ;
   https://forums.unrealengine.com/t/all-free-assets-including-ue-ones-are-now-standard-license-on-fab-meaning-no-commercial-use/2080626
3. Forum, commercial licenses: https://forums.unrealengine.com/t/commercial-licenses/2693485

## Update 2026-12-03 (na V14/V15)
- **Paard:** model van de gebruiker (geen licentie bekend -> werkmodel, zie DECISIONS V15). Omgebouwd: spelskelet,
  vachten, haarkaarten, animaties (`Tools/Blender/animals/`, `Tools/Unreal/import_paard.py`).
- **Kameel en ezel, gratis met vrije licentie (CC0/CC-BY) zonder account:** niet gevonden. Wat er is, is betaald
  (bijv. [Bactrische kameel, TurboSquid, $8](https://www.turbosquid.com/3d-models/bactrian-camel-rigged-and-animated-3d-animal-male-female-and-juvenile-2652336),
  [low-poly kameel, CGTrader, $4,99](https://www.cgtrader.com/3d-models/animal/other/camel-3d-model-rigged-and-textured-low-poly))
  of gratis maar zonder echte vrije licentie / zonder skelet ([ezel CGTrader](https://www.cgtrader.com/free-3d-models/animals/mammal/3d-donkey-model),
  [ezel RenderHub](https://www.renderhub.com/polygonal-miniatures/donkey)).
- **Plan:** de **ezel** maken van ons paard (lange oren, groter hoofd, kortere benen, schoft ~1,15 m, dunne staart,
  korte rechtopstaande manen, grijsbruine vacht met lichte snuit); zelfde skelet en animaties. De **kameel** is te
  anders van bouw: eigen model nodig (later; evt. een betaald pakket na akkoord over de prijs).

