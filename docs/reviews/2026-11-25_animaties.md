# Animaties herzien — stap 1: inventaris (2026-11-25)

Roadmap fase 3 "Animaties herzien (groot project)". Stap 1 = inventaris: welke animaties er zijn, waar ze vandaan komen en
waar ze gebruikt worden, met de problemen die al bekend zijn. Stap 2 (opnames beeld voor beeld + metingen) en stap 3
(cijfer en prioriteit) volgen per groep; stap 5 = de gebruiker beoordeelt per groep.

Bronnen: `Content/` (lokaal, niet in git), `Tools/Unreal/setup_npcs.py` (dagritme-animaties), C++ (`Source/ExoworldGameplay`),
ROADMAP (open punten), SESSION_LOG. Skelet: overal de UEFN-mannequin (GASP); MetaHumans volgen hem via retarget/leader pose.

## Overzicht per groep

| # | Groep | Bron (pakket) | Waar gebruikt | Bekende problemen / niet getest |
|---|---|---|---|---|
| A | **Lopen, rennen, sprinten, hurken, springen, stilstaan** (speler en NPC) | GASP motion matching: `Characters/UEFN_Mannequin/Animations/{Walk 206, Run 208, Crouch 205, Sprint 35, Jump 59, Idle 20, AimOffset 17}` + databases Dense/Sparse/Extreme_Sparse | AnimBP van BP_ThirdPersonCharacter en BP_EW_NPC (`AEWCharacter`); NPC-tempo `ew.NPCWalkScale` 0,7 (+-7 % per NPC, +-8 % gevoel) | NPC's trippelen onder ~120 cm/s; hurken, trap en hellingen nooit beoordeeld (STATUS); voeten op de vlakke collision van de 3D-keien (ROADMAP M 2026-11-24); NPC-LOD-overgang op 12 m (romp/voeten) |
| B | **Traversal** (over iets heen, op iets klimmen) | GASP `Animations/Traversal/{Hurdle 20, Mantle 12, Climb 12}` | `UEWTraversalComponent` (montages Stand/Walk/Run) | — |
| C | **Klimmen aan een rand** (hangen, opzij, omhoog) | FreeAnimationLibrary `LedgeClimb/anim_LedgeClimbing_Left/Right`, `anim_LedgeClimb_ClimbUp` | `UEWClimbComponent` (HangIdle, ShimmyLeft/Right, ClimbUp) | getest 2026-10-31 (geen clippen); ander pakket dan GASP: stijl/overgang nakijken |
| D | **Ladder** | FreeAnimationLibrary `Ladder/anim_Ladder_Up` | `UEWLadderComponent` (W/S, Shift sneller, over de rand) | één lus voor op én neer |
| E | **Zwemmen** | FreeAnimationLibrary `Swim/anim_SwimIdle`, `anim_Swim_Surface_Fwd` | `AEWCharacter` (SwimIdle/SwimForward) | alleen idle + vooruit (geen draaien, in/uit het water) |
| F | **Interacties speler** | oppakken: GASP `Crouch/M_Neutral_Transition_Stand_to_Crouch` + `..._Crouch_to_Stand`; knoppen: FreeAnimationLibrary `anim_PressButton_L`, `anim_PushButton_R`, `anim_Touch_R`; zitten: FreeAnimationLibrary `Chair/AS_Sit_01..04`; duwen: eigen (twee handpalmen) | `AEWPickup`, `UEWInteractableComponent` (Animation/FollowUp), `UEWSitComponent` (SitDown/Seated/StandUp), `AEWPushable`, `AEWDoor` | getest door de gebruiker 2026-10-31; deur openen heeft nog geen eigen animatie (Motifect `push_open_door`/`knock_on_door` liggen klaar) |
| G | **Werk NPC's** | eigen: `Werk/AS_EW_Smid_Hameren`, `AS_EW_Wacht_Hellebaard`; Kimodo (AI-tekst-naar-beweging): `Kimodo/AS_KM_{zagen,schoffelen,mortel}_02L` (naadloze lussen via `make_loop.py`); Motifect `AS_MF_sweep_floor`, `pick_up_object_floor/table` | dagritme (`setup_npcs.py`: SMID_ANIM, ZAAG/SCHOFFEL/MORTEL_ANIM, VEGEN_ANIM, BUKKEN/TAFEL_ANIM) met rekwisiet in de hand (`UEWHeldPropComponent`) | zagen: tempo te rustig, geen plank, linkerhand leeg; mortel: schept naast de bak; timmerman 46 cm van zijn plek; in single-node-modus geen voet-IK (ROADMAP L) |
| H | **Sociaal, markt, herberg, kerk** | Motifect (`Shared/Animations/Motifect`, 26 gekopieerd): talk_animate_hands, explain_wide_gesture, arms_crossed_defiant, laugh_body, nod_yes, point_at_opponent, clap_enthusiastic, cheer_arms_raised, drink_from_cup; TavernAnims: TalkAtTheBar3, CheersAndDrink 1-3, Bartender 1-2; FreeAnimationsPack2: BenchConversation3, GraspLying; CombatMagicAnims: ChantingPrayer; zittend drinken: ZIT_DRINKEN | kramers/kopers (MARKT_, VERKOPEN_, KOPEN_ANIMS, AltAnimations ~25 s), praten (PRAAT_ANIMS), doelen (JUICHEN/KIJKEN_ANIMS), herberg (staand/zittend drinken), kerk (bidden) | "armen over elkaar" midden in een praatje (wissel is willekeurig, ROADMAP L); kopers reageren nog niet op een kramer; geen stemming in houding (gevoelens) |
| I | **Gezicht** | MetaHuman-poses (`MetaHumans/Common/*/Poses`, 44+44) | niets (gezicht staat stil) | lip-sync/gezichtsanimatie staat in fase 6 |
| J | **Liggen klaar, niet gebruikt** | Motifect: bow_greeting, bow_deep_respect, shake_hands, knock_on_door, push_open_door, stretch_morning, eat_with_fork, carry_box_two_hands, shrug, shake_head_no, hold_up_wait, sit_idle_slouched/upright, put_down_object_table; Fab Motifect Daily Life (34) en Emotes/Social (27) niet allemaal gekopieerd; TavernAnims (38), CombatMagicAnims (35, magie!), GameAnimsPack, FreeAnimationSet (21), FreeAnimationsPack2 (12), FreeAnimationLibrary UnarmedProne (12) | — | kandidaten: groeten (buigen), eten aan tafel, dragen, deur, magie (fase 4), stemming (sit_idle_slouched = somber) |

Tellingen = aantal .uasset-bestanden in die map (incl. montages/databases), niet het aantal bruikbare bewegingen.

## Stemming in houding (koppeling met "Gevoelens voor NPC's")

Nu nog niets: alleen het wandeltempo volgt energy/stemming (+-8 %). Mogelijke bronnen per kwadrant:
- **boos_moe / grumpy-flat:** Motifect `sit_idle_slouched`; GASP heeft geen "moe lopen" -> eigen variant (Kimodo "tired walk"
  als idle/overlay) of een additieve houding (schouders omlaag, hoofd iets voorover) via Control Rig.
- **blij_wakker:** `stretch_morning`, `laugh_body`, `nod_yes` vaker in de wissel; sneller tempo bestaat al.
- **boos_wakker:** `arms_crossed_defiant`, `point_at_opponent`, `shake_head_no`.
- Aanpak die het minst kost: een **additieve houdingslaag** (bovenlichaam) per kwadrant in de AnimBP, gewicht uit de
  gevoelens; werkt over motion matching en werklussen heen. Uit te zoeken in stap 4.

## Voorstel volgorde voor stap 2-3 (opnames en metingen)

1. **A Lopen/stilstaan NPC + speler** (het meest in beeld): `ew.NPCGait`, `slomo 0.25`, voetglijden en trippelen meten,
   trap/helling/hurken eindelijk beoordelen.
2. **G Werk** (de bekende punten zagen/mortel) en **H Markt/herberg** (wissels, drinken, praten).
3. **F Interacties** en **D/E Ladder/Zwemmen**.
4. **B/C Traversal/klimmen**.
5. Stemming in houding (na 1-2, omdat het daarop bouwt).

Per groep: opnames (`ew.Cam`, `HighResShot`/`shot showui`), metingen, een cijfer 1-10 en prioriteit, en dan pas oplossen
(Kimodo-keten, Control Rig/IK, ander pakket, MotionBricks). De gebruiker beoordeelt per groep (stap 5).

## Groep A — lopen en stilstaan: metingen (stap 2-3, 2026-11-25)

Hattem 7.30 uur (bijna alle NPC's lopen naar hun werk), `ew.TestWalk 3500 1500 0 9 walk` + `ew.NPCGait speler 7`, en
`ew.NPCGait` (dichtstbijzijnde lopende NPC) met en zonder NPC-LOD.

| Wie | snelheid | stappen/s | paslengte | standvoet glijdt | opmerking |
|---|---|---|---|---|---|
| Speler, wandelen | 200 cm/s | 1,99 | 100 cm | 26 cm/s | strak, 0x stilgevallen |
| NPC (detail 2, LOD aan) | 142 cm/s | 1,62 | 88 cm | 20 cm/s | geen trippelen |
| NPC (detail 0, LOD uit) | 139 cm/s | 1,75 | 80 cm | 16-18 cm/s | idem, twee metingen gelijk |
| NPC bijna stil, 8 m, detail 3 | 6 cm/s | - | - | (184) | pose 88 % bevroren: buiten beeld, LOD-gedrag, niet zichtbaar |

- Rennen speler: in Hattem liep de testlijn tegen iets aan (1x stilgevallen, onbruikbaar); op L_Proving_Flat bleef de
  speler boven de niet-geladen grond hangen (z 10092). Niet opnieuw gemeten; rennen is 2026-10-30 door de gebruiker goedgekeurd.
- Trap en hellingen (testgeometrie L_Proving_Flat, 15/35/50 graden) en hurken op hellingen: 2026-10-30 door de gebruiker
  getest ("perfect", "trap werkt nu perfect"); STATUS zei ten onrechte "nog niet".
- Gevonden voor de stemming in houding: `UEWAnimInstance` (FEWAnimInstanceProxy) heeft al een lichaamslaag op
  spine_02..head (kijken, ademhaling, **vooroverhangen bij vermoeidheid = 1 - stamina**). Die kan voor NPC's uit de
  gevoelens gevoed worden (energy/mood) i.p.v. een nieuwe additieve laag.

| Onderdeel | cijfer | prioriteit | wat nog |
|---|---|---|---|
| Wandelen speler | 8 | - | - |
| Wandelen NPC | 8 | L | verschil 30 Hz/15 Hz-LOD op afstand (bekend ROADMAP-punt) |
| Rennen/sprinten speler | 7 (oordeel gebruiker 10-30) | L | opnieuw meten op een open testlijn |
| Trap, hellingen, hurken | 8 (oordeel gebruiker) | - | NPC's op trappen nog niet bekeken (lopen er zelden) |
| Stilstaan (idle) | 6 | M | iedereen dezelfde GASP-idle; geen stemming, geen gewichtsverplaatsing per persoon -> zie houding/stemming |

## Groep G en H (werk, markt) — eerste opnames (2026-11-25)

Hattem 9.30 uur, na ~3 minuten lopen; per NPC `ew.CamNPC <naam>` (nieuw: camera schuin voor de NPC, speler ernaast) en
twee `HighResShot`s 1,5 s na elkaar. Contactblad `docs/lookdev/animaties_werk_g.jpg`.

| NPC (activiteit om 10 uur) | wat te zien is | cijfer | prioriteit |
|---|---|---|---|
| Smid (Werken) | hamert op het aambeeld, hamer in de hand, houding past | 7 | - |
| Timmerman (Timmeren) | staat stil achter de zaagbok, handen leeg, beide beelden gelijk: "Timmeren" heeft geen werklus | 4 | H |
| Metselaar (Stenen) | praatgebaar en bukken zonder steen of gereedschap; geen werkbeweging bij "Stenen" | 4 | H |
| Tuinvrouw (Wieden) | zwaait de schoffel als een schop op heuphoogte, blad niet bij de grond: lus van "schoffelen" past niet bij "Wieden" of de greep zit verkeerd | 4 | H |
| Dienstmeid (Werken) | camera stond in een gevel (fout in ew.CamNPC, nu met lijncontrole); opnieuw | - | - |
| Marktvrouw (Verkopen) | voor de kraam, arm tegen de paal; stijf maar passend | 6 | M |
| Iedereen | moderne kleding (hoodie, spijkerbroek) van de MetaHumans | - | (roadmap "Kledingpakket 1500") |

Conclusie: de dagritmes hebben meer werk-activiteiten (Timmeren, Stenen, Wieden, Mest, Hout, Balken, Kraan, Voeren ...)
dan er werklussen zijn; wie geen lus heeft, staat stil of gebruikt een lus die niet past. Grootste winst: per activiteit
een passende lus (Kimodo-keten, zoals zagen/mortel/schoffelen) en de koppeling activiteit -> lus nalopen in setup_npcs.py.
Nog te doen voor H: herberg (staand/zittend drinken) 's avonds, kopers bij de kramen, dienstmeid opnieuw.

### Groep H vervolg (markt, herberg)

Contactblad `docs/lookdev/animaties_markt_h.jpg` (ew.CamNPC nu met vrij zicht: tot 8 hoeken, andere NPC's tellen niet).

| NPC | wat te zien is | cijfer | prioriteit |
|---|---|---|---|
| Huisvrouw (koper, Markt 9.30) | staat met de armen over elkaar midden op de Markt: passief, geen kijken/wijzen/tillen bij een kraam | 5 | M |
| Marktvrouw (Verkopen) | wijst, daarna ontspannen: levendig genoeg | 6 | - |
| Dienstmeid, Weduwe | niet in beeld op hun plek (binnen? verborgen?); uitzoeken met ew.NPCInfo | - | M |
| Knecht (Drinken, 19.30, herberg) | **binnen in de herberg is het 's avonds pikzwart** (alleen een raam): geen binnenlicht | - | H (zie de belichtingskeuze in STATUS) |

Nog niet bekeken: zittend drinken (overdag), bidden in de kerk, kopers bij een kraam (tafel-pakken).
