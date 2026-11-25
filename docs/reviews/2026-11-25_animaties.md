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
