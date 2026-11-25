# Animatiebronnen: waar halen we realistische beweging vandaan? (2026-11-25)

Roadmap fase 3 "Non-verbaal gedrag en veel animatie-varianten (realistisch)", stap 1. Aanleiding: de gebruiker vindt de
zelf gemaakte animaties (Kimodo: zagen, schoffelen, mortel) "totaal niet realistisch". Onderzoek met zoekopdrachten op
internet; **prijzen en licenties zijn niet op de productpagina's zelf gecontroleerd** — vóór een aankoop de Fab-pagina en
de licentie lezen. ❓ = niet bevestigd.

## Conclusie in het kort

1. **Echte motion capture (mocap) is de basis**, geen AI-tekst-naar-beweging. Kimodo alleen nog voor snelle proeven.
2. **Kant-en-klare mocap-pakketten op Fab** voor de UE5-mannequin (ons skelet; MetaHumans volgen via retarget) dekken
   het meeste: dagelijks leven, boerenwerk, smid, zitten/eten, praten/idles.
3. **Wat er niet is** (1535-specifiek: mortel scheppen, zagen op een zaagbok, spinnen, bidden met paternoster ...):
   **zelf opnemen met video-naar-mocap** (gebruiker met een telefoon) en opschonen.
4. **Variatie zoals AAA**: per toestand een basis-idle + meerdere langere "tweede idles" en kleine fidgets op een timer,
   additieve lagen (ademen, houding, stemming), nooit twee keer hetzelfde achter elkaar.
5. **Handen**: een vingerkromming per vinger (0 = open, 1 = vuist) in onze eigen lichaamslaag (UEWAnimInstance), plus een
   paar handhoudingen (greep steel, greep kroes, ontspannen). Lost de open hand om de fakkel op.

## Bronnen per soort

### A. Gratis en al in gebruik
- **Game Animation Sample Project (GASP)** van Epic: 500+ animaties (motion matching), mag commercieel gebruikt worden
  in Unreal-projecten [1]. Al de basis van ons lopen/rennen/hurken (cijfer 8 in groep A).
- **Sample Animation Pack (Fab)**: 24 mocap-animaties UE5-mannequin, gratis, ook commercieel [2] ❓ inhoud nakijken.

### B. Betaalde mocap-pakketten (Fab, UE5-mannequin) — kandidaten om te kopen
| Pakket | Wat | Waarvoor bij ons |
|---|---|---|
| **MC Village Life Animation Pack** | 310+ animaties middeleeuwse NPC's: zeis, schoffel, hooivork, hout hakken, dieren voeren, huishoudelijk werk; root motion [3] | boeren, tuinvrouw, knecht, meid (vervangt Kimodo schoffelen) |
| **MC Blacksmith Animation Pack** | 40+ mocap van een smid aan aambeeld, vuur en slijpsteen [4] | smid en smidsknecht |
| Blacksmith NPC Mocap Animations | 37 animaties, in place + root motion [5] | alternatief voor de smid |
| **MetaHuman Cinema: Motion Library (Xsens)** | 562 animaties: Xsens 156, zitten 114, eten/drinken (dining) 83, ... ; voor NPC's en open werelden; UE 5.7/5.8 [6] | zitten, eten aan tafel, herberg, praten, idles; daarnaast facial- en handposes ❓ |
| Xsens idle/conversational pack | 103 animaties idles en reacties in gesprekken [6] | stemming in stilstaan en praten |
| ActorCore (Reallusion) "Leisure Life", "At Home" | 1200+ dagelijks-leven-animaties in 34 pakketten; huishoudelijk 48+48 [7] | thuis, eten, slapen; **licentie voor games onduidelijk** (oudere bron: aparte licentie voor games nodig) |

### C. Zelf opnemen (video -> mocap) voor wat er niet is
- **Move AI**: beste kwaliteit bij meerdere camera's; Move One met één iPhone ❓ prijs [8].
- **Rokoko Vision 3.0** (juli 2026): gratis met één camera, betaalde laag voor meer [8].
- **DeepMotion**: goedkoopste (gratis proef, vanaf ~$9/maand), minder nauwkeurig [8].
Werkwijze: gebruiker speelt de handeling na (met een bezemsteel als schop/zaag), 2-3 varianten, opschonen in Unreal
(Control Rig, voetcontacten) en lus maken met `Tools/Animation/make_loop.py`.

### D. Niet bruikbaar / later
- **Bandai Namco Research Motion Dataset** (3000 bewegingen, gratis): **niet voor commercieel gebruik** (CC BY-NC) [9].
- **NVIDIA MotionBricks**: neuraal model, 350.000 bewegingen, UE5-demo; er is een Fab-brug voor UE 5.8 (losse Studio-app)
  [10]. Interessant voor veel NPC-variatie/overgangen, maar nog onderzoek: later proberen (stond al in de roadmap).

## Variatie en non-verbaal gedrag (hoe AAA het doet)
- Naughty Dog (Uncharted): onafhankelijke **lagen** (ademen, gezicht) gemengd tot de eindhouding; tientallen varianten per
  soort reactie [11]. Additieve lagen geven meer variatie met weinig geheugen [12].
- Idles: een basis-idle plus langere tweede idles en fidgets op een timer, additief over de basis [13]
  (leveranciersblog, algemene praktijk).
- Voor ons: per gevoelskwadrant en per behoefte een set (bv. moe: gapen, nek wrijven, rekken, leunen; honger: buik
  vasthouden, rondkijken; blij: armen los, neuriën-houding; boos: armen over elkaar, voet tikken), gekozen met gewicht
  uit de gevoelens, nooit dezelfde twee keer na elkaar (zoals AltAnimations). De lichaamslaag van UEWAnimInstance
  (vooroverhangen, ademen) voor de houding per stemming.

## Handen (grip)
- Gangbaar: een paar **additieve handhoudingen** in de AnimBP, of **per vinger een kromming 0..1** die tussen open en
  vuist mengt (zacht ingeblend) [14]. Wij: kromming per vinger in `FEWAnimInstanceProxy` (zoals de hand-IK), per voorwerp
  een greep (fakkel/steel, kroes, hamer); eventueel handposes uit het Xsens-pakket als doelhouding.

## Advies volgorde
1. **Nu, zonder aankoop:** vingerkromming in de lichaamslaag (fakkel, en meteen voor NPC-rekwisieten).
2. **Beslissing gebruiker:** wil je pakketten kopen? Voorstel: MC Village Life + MC Blacksmith + Xsens/MetaHuman motion
   library (samen naar schatting enkele honderden euro's ❓). Alternatief: alleen zelf opnemen (gratis, meer werk).
3. Daarna: Kimodo-lussen vervangen, per werk-activiteit een mocap-lus, idle-sets per stemming.

## Bronnen
1. https://www.unrealengine.com/blog/game-animation-sample
2. https://www.fab.com/listings/8de31c5d-93bc-4bd4-9606-ca789ce91b99
3. https://www.fab.com/listings/409592b5-f8f8-4be0-b921-e6e9f3cc63dd
4. https://www.fab.com/listings/636e6fef-d725-4fdb-bdd6-2c4f9864e2eb
5. https://docs.unrealengine.com/marketplace/ja/product/blacksmith-npc-mocap-animations
6. https://www.fab.com/listings/d0ba8f4f-b2a7-4ad9-8eb0-b375ddd71462
7. https://discussions.reallusion.com/t/populate-every-scene-faster-with-premium-senior-characters-leisure-life-motions/18066 ;
   https://discussions.reallusion.com/t/she-at-home-and-he-at-home-actorcore-motion-packs-now-available/14363 ;
   https://www.cgchannel.com/?p=121885
8. https://www.rokoko.com/insights/introducing-rokoko-vision-3-0 ; https://wavespeed.ai/blog/3d-model-access/deepmotion-alternatives/ ;
   https://www.itechguides.com/best/ai-motion-capture-software/
9. https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md ;
   https://automaton-media.com/en/news/20220430-12213/
10. https://nvlabs.github.io/motionbricks/ ; https://www.fab.com/listings/043bade0-9bcd-4d0f-9e9f-56ead9e14d57
11. https://www2.slideshare.net/naughty_dog/creating-a-character-in-uncharted-drakes-fortune
12. https://gamesradar.com/deceptively-complex-art-doing-nothing-standing-around
13. https://mocaponline.com/blogs/mocap-news/idle-animation-design-guide
14. https://forums.unrealengine.com/t/best-practice-to-implement-and-animate-hands/107264 ;
    https://forums.unrealengine.com/t/vr-how-to-form-hands-around-an-object-the-player-is-holding/451603
