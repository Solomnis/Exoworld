"""NPC's: BP_EW_NPC (kind van BP_ThirdPersonCharacter, AI-gestuurd, met UEWDailyRoutineComponent) en plaatsing op een kaart.

BP_EW_NPC erft alles van de speler (GASP-animatie, klimmen, uiterlijk-component), maar wordt door een AIController
bestuurd; AEWCharacter zet dan de interactie en de camera-rig uit. Het dagritme komt per geplaatste NPC uit NPCS.
De navmesh wordt alleen rond NPC's gebouwd (navigation invokers, DefaultEngine.ini); dit script zet een grote
NavMeshBoundsVolume op de kaart (altijd geladen).

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_npcs.py --map proving --quit"
  --map proving | hattem   welke kaart (standaard proving = L_Proving_Flat, testopstelling)
Logregels: [EW] npc-setup: ...
"""
import json
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
NPC_DIR = "/Game/Exoworld/Shared/Characters/NPC"
NPC_BP = f"{NPC_DIR}/BP_EW_NPC"
PARENT_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
MAPS = {"proving": "/Game/Exoworld/Maps/Debug/L_Proving_Flat", "hattem": "/Game/Exoworld/Maps/Era1500/L_Hattem_1535",
        "karavaan": "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"}
LABEL = "EWNPC_"
PROPS = "/Game/Exoworld/Era1500/Props"
# Meubels bij de NPC-stops (gevuld door hattem_npcs): ("bank" | "aambeeld", x, y, z, yaw) in cm / graden (Unreal).
FURNITURE = []
# Warmtebronnen buiten (2026-11-26, uit het gedachtenlogboek "koud | buiten, geen vuur"): ("voetstoof" | "vuurkorf",
# x, y, z, yaw) in cm (Unreal); tag EW_Warmte, UEWFeelingsComponent warmt NPC's binnen 2,5 m op.
WARMTE = []


def warm_spot(kind, pos, toward, side, at, back=0.0):
    """Warmtebron `side` m links van de lijn pos -> toward (RD) en `back` m erachter, op de grond."""
    import math
    dx, dy = toward[0] - pos[0], toward[1] - pos[1]
    n = math.hypot(dx, dy) or 1.0
    q = (pos[0] - dy / n * side - dx / n * back, pos[1] + dx / n * side - dy / n * back)
    x, y, z = at(*q)
    WARMTE.append((kind, x, y, z - 100.0, math.degrees(math.atan2(-dy, dx))))
# Activiteit -> animatie (lus) op de plek; uit de animatiepakketten (compatibel skelet, zie setup_motion_matching.py).
# Werken/Slapen/Thuis: nog geen passende animatie -> gewoon staan.
ACTIVITY_ANIMS = {
    "Kerk": "/Game/CombatMagicAnims/Animations/AS_ChantingPrayer",
    # was AS_DrinkingWineFromGlass: dat is een zittende animatie (NPC zat in de lucht, gezien op de testkaart 2026-11-12)
    "Drinken": "/Game/Exoworld/Shared/Animations/Motifect/AS_MF_drink_from_cup",      # staand, drinkt met links
    # eten (2026-11-26, behoeftes met voorwerpen stap 1): broodje in de linkerhand, dezelfde hand-naar-de-mond-beweging;
    # later een eigen bijt-animatie (Kimodo)
    # 2026-11-26: eigen eetlus (Kimodo eten_00: 3 happen in 8 s, hand tot ~20 cm van het hoofd; vuist kimodo_grip.py)
    "Eten": "/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_eten_00L",
    "Markt": "/Game/TavernAnims/Animations/AS_TalkAtTheBar3",          # staand praten met handgebaren
    # poortwachter: rechtop met de hellebaard rechtop in de rechterhand (eigen animatie, make_guard_anim.py, 2026-11-13)
    "Wacht": "/Game/Exoworld/Shared/Animations/Werk/AS_EW_Wacht_Hellebaard",
}
# Werken in de herberg: tap-animaties (staand, handen op tapkasthoogte); per NPC een andere (TavernAnims, 2026-11-12;
# gemeten met setup_anim_packs.py: heup 94-95 cm = staand). De zittende TavernAnims (AtTheTable, PlayingCards) wachten
# op een tafel voor de bank.
# Markt: per NPC een ander praatgebaar (om de beurt uit deze lijst). AS_MF_* = Motifect, omgezet naar ons skelet met
# setup_motifect_retarget.py (2026-11-12).
MF = "/Game/Exoworld/Shared/Animations/Motifect"
MARKT_ANIMS = [
    f"{MF}/AS_MF_talk_animate_hands_Anim",
    "/Game/TavernAnims/Animations/AS_TalkAtTheBar3",
    f"{MF}/AS_MF_explain_wide_gesture",
    f"{MF}/AS_MF_arms_crossed_defiant",
    f"{MF}/AS_MF_laugh_body",
]
VEGEN_ANIM = f"{MF}/AS_MF_sweep_floor"
SLAAP_ANIM = "/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_slapen_lus_00L"
SLAAP_TERUG, SLAAP_OP = 0.0, 64.0   # cm: de bedstee in (achteruit) en op de matras (2026-11-26, in beeld bijstellen)   # liggen in de bedstee (Kimodo, 2026-11-25)
# Open ruimtes (roadmap "NPC-routines open ruimtes", 2026-11-20): werk met wat er is (geen echte zaag-, schiet- of
# wied-animaties): bukken = wieden/voeren/stenen pakken, vegen met een schop = mortel mengen/mest scheppen, de
# smidsslag op de zaagbok = timmeren; schieten ontbreekt (kruisboog/handboog), de schutters wijzen en kijken.
BUKKEN_ANIM = f"{MF}/AS_MF_pick_up_object_floor"
TAFEL_ANIM = f"{MF}/AS_MF_pick_up_object_table"
KIJKEN_ANIMS = [f"{MF}/AS_MF_point_at_opponent", f"{MF}/AS_MF_arms_crossed_defiant"]
JUICHEN_ANIMS = [f"{MF}/AS_MF_clap_enthusiastic", f"{MF}/AS_MF_cheer_arms_raised"]
PRAAT_ANIMS = [f"{MF}/AS_MF_talk_animate_hands_Anim", f"{MF}/AS_MF_nod_yes", f"{MF}/AS_MF_laugh_body"]
# weekdagen (bit 0 = zondag): FEWRoutineStop.Days
ZONDAG, WERKDAG = 1, 0b1111110
# Smid slaat met de hamer op het aambeeld: eigen animatie (make_smith_anim.py, 2026-11-13). Hij moet op SMID_AFSTAND
# van het midden van het aambeeld staan (zelfde getal als STA_AFSTAND in make_smith_anim.py), ernaar gekeerd.
SMID_ANIM = "/Game/Exoworld/Shared/Animations/Werk/AS_EW_Smid_Hameren"
# werklus van de smid (2026-11-27, feedback 2026-11-26 (38) "hij is nooit klaar en doet alleen slaan"): naast hameren
# ook blaasbalg trekken, vuur oprakelen, het ijzer afkoelen in de bak en het werkstuk wegleggen (Kimodo, varianten
# gekozen op Saved/Kimodo/smid_*_alle.jpg); hameren (de hoofdlus) hoort bij de keuze, wissel ~elke 16 s.
SMID_ALTS = ["/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_smid_blaasbalg_00",
             "/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_smid_vuur_00",
             "/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_smid_afkoelen_02",
             "/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_smid_wegleggen_00"]
# rekwisiet per SMID_ALTS-lus: blaasbalg niets, vuur de pook, afkoelen de tang, wegleggen niets (hameren: de hamer)
SMID_ALT_PROPS = [None, "SM_Prop_Pook", "SM_Prop_Smidstang", None]
# Eigen animaties uit Kimodo (tekst -> beweging, Tools/Animation + setup_kimodo_retarget.py; roadmap "Eigen animaties maken")
KIMODO = "/Game/Exoworld/Shared/Animations/Kimodo"
ZAAG_ANIM = f"{KIMODO}/AS_KM_zagen_02L"
SCHOFFEL_ANIM = f"{KIMODO}/AS_KM_schoffelen_02L"   # handen het vaakst op vaste afstand (55 +- 6 cm), 0,6 Hz
MORTEL_ANIM = f"{KIMODO}/AS_KM_mortel_02L"        # 00 werkte op heuphoogte (rechtop); 02 buigt naar de lage kalkbak (handen tot 59 cm)
SMID_AFSTAND = 50.0
# Rekwisiet in de hand per activiteit: (model, hand, tweede hand of None[, verschuiving (x, y, z) cm]). Verschuiving in
# het assenstelsel van het model (Z = steel/duimkant, X = van de handpalm af). Zie UEWHeldPropComponent.
HELD = {
    "Vegen": ("SM_Prop_Bezem", "hand_l", "hand_r"),          # onderste hand links, steel naar de rechterhand
    "Smeden": ("SM_Prop_Smidshamer", "hand_r", None),
    # handzaag (props_1535.py SM_Prop_Handzaag: greep langs +Z, blad naar -Y = richting de knokkels), 2026-11-23
    "Zagen": ("SM_Prop_Handzaag", "hand_r", None),
    # schoffel: zelfde opbouw als de schop (oorsprong bij het blad, steel langs +Z), onderste hand ~65 cm boven het blad
    "Schoffelen": ("SM_Prop_Schoffel", "hand_l", "hand_r", (0.0, 0.0, -65.0)),
    # schop met de veeg-animatie: onderste hand 75 cm boven de snede (oorsprong = onderkant blad, steel langs +Z)
    "Scheppen": ("SM_Prop_Schop", "hand_l", "hand_r", (0.0, 0.0, -75.0)),
    # hellebaard: de voet van de steel moet op de grond staan; de greep zit in AS_EW_Wacht_Hellebaard op de hoogte uit
    # Saved/anim_wacht.txt, de steel in props_1535.py is HELLEBAARD_ONDER lang onder de greep -> verschil hier (cm, +Z = omhoog)
    "Wacht": ("SM_Prop_Hellebaard", "hand_r", None, (0.0, 0.0, -23.0)),   # greep 117,5 cm, steel 108 cm; op het lichaam ~13 cm lager (grondopnames)
    # AS_MF_drink_from_cup brengt de linkerhand naar de mond; de kroes 4,5 cm naar de pinkkant, zodat de rand (niet de
    # buik) bij de lippen komt (opname 2026-11-13: de kroes zat midden in het gezicht)
    "Drinken": ("SM_Prop_Kroes", "hand_l", None, (0.0, 0.0, -4.5)),
    # broodje (props_1535.py SM_Prop_Broodje, oorsprong midden) in de linkerhand, iets naar de pinkkant zoals de kroes
    "Eten": ("SM_Prop_Broodje", "hand_l", None, (0.0, 0.0, -3.0)),
}
# Zittend drinken op de bank (TavernAnims, gemeten met measure_seated_anims.py -> Saved/anim_zitten.txt): het bekken zit
# 33,5-34,4 cm achter de voeten, in de gewone zit-loop (AS_Sit_01) 16,7 cm -> zoveel verder naar voren. Drinkt rechts.
ZIT_DRINKEN = [
    ("/Game/TavernAnims/Animations/AS_CheersAndDrink", 16.8, "hand_r"),
    ("/Game/TavernAnims/Animations/AS_CheersAndDrink2", 17.7, "hand_r"),
]
# NPC -> gespreksprofiel in Config/EWGesprekken.json (UEWTalkComponent op AEWCharacter; Dijkpoort vervolg c3)
TALK_PROFILES = {"Poortwachter_Dijkpoort": "Poortwachter_Dijkpoort", "Tolgaarder": "Tolgaarder_Dijkpoort"}
# 2026-11-27 (feedback 2026-11-26 (40) "ik kan niet praten met de NPC's"): elke NPC met een profiel van zijn eigen naam
# in EWGesprekken.json (3-4 zinnen per rol) praat ook (E).
_GESPREKKEN = json.loads((Path(__file__).resolve().parents[2] / "Config/EWGesprekken.json").read_text(encoding="utf-8"))
for _n in _GESPREKKEN.get("profiles", {}):
    TALK_PROFILES.setdefault(_n, _n)
# Persoonlijkheden van NPC's (gevoelens): Config/EWGevoelensZinnen.json "persoonlijkheid", op naam (speaker_name hieronder).
VEGEN_UUR = 9.0         # de dienstmeid veegt van 9 tot 11 uur de stoep voor de herberg (nog zonder bezem in de hand)
TAVERN_WORK = {
    "Waard": "/Game/TavernAnims/Animations/AS_Bartender2",
    "Dienstmeid": "/Game/TavernAnims/Animations/AS_Bartender",
}
# Niet gebruiken: AS_AS_BenchConversation3 en (waarschijnlijk) AS_Eats zijn zittend -> NPC "zit" in de lucht (2026-11-06).
# Zitten bij eten/praten komt met Smart Objects (bank/stoel) of eigen staande animaties.
eal = unreal.EditorAssetLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary

# Per kaart: (naam, uiterlijk (naam in de Appearance-lijst of -1), [(uur, x, y, z, activiteit), ...]) in cm.
TESTBOER_LOOK = "Mannequin" if "--mannequin" in ARGS else "Taro"     # --mannequin: zonder MetaHuman (vergelijken)
NPCS = {
    "proving": [
        # met rekwisieten in de hand (hamer, kroes, bezem): hier is van dichtbij te zien of de greep klopt
        ("Testboer", TESTBOER_LOOK, [(6.0, 1500 - SMID_AFSTAND, 1500, 100, "Werken", [],
                               {"held": HELD["Smeden"], "anim": SMID_ANIM, "look": (1500, 1500, 70)}),
                              (12.0, -1500, 1500, 100, "Drinken", [],
                               {"held": HELD["Drinken"], "seat": True, "seated": ZIT_DRINKEN[0]}),
                              (13.0, 1500, -1500, 100, "Werken"), (19.0, -1500, -1500, 100, "Slapen")]),
        ("Testwacht", "Taro", [(0.0, -1150, -1000, 100, "Wacht", [], {"held": HELD["Wacht"]})]),
        ("Testvrouw", "Ada", [(7.0, -1500, -1500, 100, "Vegen", [], {"anim": VEGEN_ANIM, "held": HELD["Vegen"]}),
                              (11.0, 1500, 1500, 100, "Kerk"),
                              # eetlus van dichtbij bekijken (2026-11-26, AS_KM_eten_00L met broodje)
                              (12.0, 0, -800, 100, "Eten", [], {"held": HELD["Eten"]}),
                              (15.0, -1500, 1500, 100, "Thuis")]),
    ],
}


def karavaan_npcs():
    """Karavaanland, gebied 1 (roadmap 2.6, 2026-12-02): eerst Yadgar, de waterverdeler (KARAVAANLAND_BEWONERS.md §3).
    Posities uit karavaan_gebied1 (zelfde model als het land); z = maaiveld in cm. Uiterlijk voorlopig Taro ❓ (eigen
    kleding en gezicht volgen met de andere NPC's, V7)."""
    import math
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Terrain"))
    from karavaan_gebied1 import DORP, DORP_YAW, DORP_Z, HUT_C, RES_C, ROUTES, SERAI_C, SERAI_Z, SIZE, WATER_Z, height

    def at(x, y, z=None):
        return ((x - SIZE / 2) * 100.0, -(y - SIZE / 2) * 100.0, (height(x, y) if z is None else z) * 100.0 + 100.0)

    hut_in = at(HUT_C[0] + 0.4, HUT_C[1] + 0.6, WATER_Z)          # binnen in de hut (deur west)
    hut_deur = at(HUT_C[0] - 2.6, HUT_C[1], WATER_Z)              # voor de deur
    res_deur = at(RES_C[0] - 5.4, RES_C[1], WATER_Z)              # voor de ingang van het reservoir
    res_kijk = (res_deur[0] + 600.0, res_deur[1], res_deur[2] - 200.0)
    goot = [p for name, pp, _ in ROUTES if "water" in name for p in pp][1]
    ux, uy = goot[0] - (RES_C[0] + 4.9), goot[1] - RES_C[1]
    d = math.hypot(ux, uy)
    langs = at(RES_C[0] + 4.9 + ux / d * 14.0 + uy / d * 1.2, RES_C[1] + uy / d * 14.0 - ux / d * 1.2)
    # Jalals huis: DORP[0] (onderste rij, type B), deur Blender (-0,9, -2,25); 0,8 m ervoor
    from karavaan_gebied1 import local_to_area
    jalal_thuis = at(*local_to_area(DORP[0][0], DORP[0][1], DORP_YAW[0], -0.9, -2.25 - 0.8), DORP_Z[0])
    langs_kijk = at(RES_C[0] + 4.9 + ux / d * 14.0, RES_C[1] + uy / d * 14.0)
    return [
        ("Yadgar", "Yadgar", [(0.0, *hut_in, "Slapen"),   # eigen kleding (bewoners v03, 2026-12-03)
                            (5.5, *res_deur, "Werken", [], {"look": res_kijk}),        # de stand van het water meten
                            (8.0, *langs, "Werken", [], {"look": langs_kijk, "anim": BUKKEN_ANIM}),  # goot nalopen
                            (11.5, *hut_deur, "Eten", [], {"held": HELD["Eten"]}),
                            (13.0, *res_deur, "Werken", [], {"look": res_kijk}),
                            (17.0, *hut_deur, "Thuis"),
                            (21.0, *hut_in, "Slapen")]),
        # Jalal, pachter (BEWONERS §6): akkers onder het dorp (310-370 x 235-285), arm huis onderaan het dorp (blok
        # Dorp_Huis0 op 300,300; voor de zuidkant). Woensdag (bit 3) klagen bij Yadgar aan het reservoir: om 15.15 weg (140 m klimmen), rond 16 uur daar.
        ("Jalal", "Jalal", [(0.0, *jalal_thuis, "Slapen"),
                           (5.5, *at(330.0, 262.0), "Werken", [], {"anim": BUKKEN_ANIM, "look": at(330.0, 263.0, height(330.0, 263.0) - 0.6)}),
                           (9.0, *at(348.0, 270.0), "Werken", [], {"anim": BUKKEN_ANIM, "look": at(348.0, 271.0, height(348.0, 271.0) - 0.6)}),
                           (12.0, *at(318.0, 250.0), "Eten", [], {"held": HELD["Eten"]}),
                           (13.0, *at(356.0, 256.0), "Werken", [], {"anim": BUKKEN_ANIM, "look": at(356.0, 257.0, height(356.0, 257.0) - 0.6)}),
                           (15.25, *at(RES_C[0] - 6.4, RES_C[1] - 1.6, WATER_Z), "Markt", [],
                            {"look": (res_deur[0], res_deur[1], res_deur[2] + 60.0), "days": 8}),
                           (17.5, *jalal_thuis, "Thuis"),
                           (21.0, *jalal_thuis, "Slapen")]),
    ] + serai_npcs(at, SERAI_C, SERAI_Z)


def serai_npcs(at, c, z):
    """De Drie Lantaarns (2026-12-02, KARAVAANLAND_BEWONERS.md): poort midden zuid (c.y - 20), hof ~25 x 25 m, kamers
    langs noord, oost en west (open kant naar de hof), waterbak in het midden. Slapen voor de eigen kamer (nog geen
    bedden). Geen weefgetouw en stal: Golnar en Hovsep werken voorlopig met wat er is ❓."""
    cx, cy = c

    def p(dx, dy):
        return at(cx + dx, cy + dy, z)

    def kijk(dx, dy, h=1.2):
        x, y, zz = at(cx + dx, cy + dy, z)
        return (x, y, zz + (h - 1.0) * 100.0)

    noord = lambda k: p(-13.2 + 4.4 * k, 12.5)                  # voor kamer N k
    oost = lambda k: p(12.5, -11.0 + 4.4 * k)
    west = lambda k: p(-12.5, -11.0 + 4.4 * k)
    poort_in = (0.0, -16.5)
    eten = {"held": HELD["Eten"]}
    return [
        ("Mahrokh", "Mahrokh", [(0.0, *noord(3), "Slapen"),   # eigen uiterlijk (tien versies, 2026-12-03)
                            # 's ochtends brood verkopen aan reizigers bij de poort (winkel: Config/EWWinkels.json, 2026-12-03)
                            (6.0, *p(-1.5, -15.5), "Verkopen", [], {"look": kijk(*poort_in), "anim": ACTIVITY_ANIMS["Markt"]}),
                            (12.0, *p(0.0, -4.0), "Eten", [], eten),
                            (13.0, *p(-1.5, -15.5), "Verkopen", [], {"look": kijk(*poort_in), "anim": ACTIVITY_ANIMS["Markt"]}),
                            (20.0, *noord(3), "Thuis"), (22.0, *noord(3), "Slapen")]),
        ("Hovsep", "Hovsep", [(0.0, *west(0), "Slapen"),
                            (5.0, *p(-10.5, 6.0), "Werken", [], {"anim": BUKKEN_ANIM, "look": kijk(-12.5, 6.0, 0.4)}),
                            (12.0, *p(-4.0, 0.0), "Eten", [], eten),
                            (13.0, *p(-10.5, 6.0), "Werken", [], {"anim": BUKKEN_ANIM, "look": kijk(-12.5, 6.0, 0.4)}),
                            (21.0, *west(0), "Slapen")]),
        ("Kamran", "Kamran", [(0.0, *west(1), "Slapen"),
                            (5.5, *p(-5.0, -8.0), "Vegen", [], {"anim": VEGEN_ANIM, "held": HELD["Vegen"]}),
                            (9.0, *p(-10.5, 8.5), "Werken", [], {"anim": BUKKEN_ANIM, "look": kijk(-12.5, 8.5, 0.4)}),
                            (12.5, *p(4.0, 0.0), "Eten", [], eten),
                            (13.5, *p(5.0, 6.0), "Vegen", [], {"anim": VEGEN_ANIM, "held": HELD["Vegen"]}),
                            (20.0, *west(1), "Slapen")]),
        ("Golnar", "Golnar", [(0.0, *oost(2), "Slapen"),   # eigen kleding (bewoners v02, 2026-12-03)
                           # weven aan het grondweefgetouw in de hof (SM_K_Weefgetouw op cx+10,2; 2026-12-03)
                           (7.0, *p(11.6, -6.6), "Werken", [], {"look": kijk(10.6, -6.6, 0.3), "anim": BUKKEN_ANIM}),
                           (12.0, *p(0.0, 4.0), "Eten", [], eten),
                           (13.0, *p(11.6, -6.6), "Werken", [], {"look": kijk(10.6, -6.6, 0.3), "anim": BUKKEN_ANIM}),
                           (19.0, *oost(2), "Thuis"), (21.0, *oost(2), "Slapen")]),
        ("Salim", "Salim", [(0.0, *noord(5), "Slapen"),
                           (6.0, *p(3.0, -3.0), "Drinken", [], {"held": HELD["Drinken"]}),
                           (8.0, *p(-2.0, -12.0), "Markt", [], {"look": kijk(2.0, -12.0, 1.6)}),
                           (12.0, *p(-3.0, 3.0), "Eten", [], eten),
                           (14.0, *p(-2.0, -12.0), "Markt", [], {"look": kijk(2.0, -12.0, 1.6)}),
                           (21.0, *noord(5), "Slapen")]),
        ("Ahmed", "Ahmed", [(0.0, *noord(1), "Slapen"),
                           (8.0, *p(2.0, -12.0), "Markt", [], {"look": kijk(-2.0, -12.0, 1.6)}),
                           (12.0, *p(3.0, 3.0), "Eten", [], eten),
                           (14.0, *p(2.0, -12.0), "Markt", [], {"look": kijk(-2.0, -12.0, 1.6)}),
                           (21.0, *noord(1), "Slapen")]),
    ]


def hattem_npcs():
    """Dagritmes voor Hattem uit blockout.json (RD -> Unreal, z uit de hoogtekaart). Plekken: smidse, herberg, Markt
    (gemiddelde van de kramen), kerk (midden van de rechthoek), een boerderij en huizen rond de Markt als 'thuis'."""
    import json
    import math
    import struct
    from pathlib import Path
    terrain = Path(__file__).resolve().parents[2] / "Art/Terrain/Hattem_1535"
    WARMTE.clear()
    meta = json.loads((terrain / "heightmap.json").read_text(encoding="utf-8"))
    raw = (terrain / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()
    b = json.loads((terrain / "blockout.json").read_text(encoding="utf-8"))

    def ground(x, y):
        col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
        row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
        v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
        return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0

    def at(x, y):
        return ((x - 201330.0) * 100.0, (498760.0 - y) * 100.0, ground(x, y) * 100.0 + 100.0)

    kramen = [p["pos"] for p in b["props"] if "Marktkraam" in p.get("model", "")]
    # 2026-11-20: vaste open plek midden op de Markt (ten zuiden van de put, buiten kramen en kleden; setup_hattem_market.py).
    # Het gemiddelde van de kramen min 6 m viel sinds de Markt voller is (7a, 19 kramen) precies op Kraam_C van de zuidrij:
    # de smid (eerste NPC, verschijnt op dat punt) stond bovenop de kraam en vond nooit een pad.
    markt = (201383.5, 498764.0) if len(kramen) else (201380.0, 498770.0)
    role = {h["role"]: h["center"] for h in b["houses"] if h.get("role")}
    rect = b["church"]["rect"]
    # rect = [midden x, midden y, lengte, breedte, hoek van de as]; stop: 4 m buiten de zuidgevel (zuidportaal)
    side = math.radians(rect[4] + 90.0)
    off = rect[3] / 2 + 4.0
    kerk = (rect[0] + off * math.cos(side), rect[1] + off * math.sin(side))
    if ground(*kerk) < -50:   # buiten de kaart? andere kant
        kerk = (rect[0] - off * math.cos(side), rect[1] - off * math.sin(side))
    homes = sorted((h for h in b["houses"] if not h.get("role")), key=lambda h: math.dist(h["center"], markt))
    farm = b["farms"][0]["pos"]
    farm2 = b["farms"][1]["pos"] if len(b["farms"]) > 1 else farm
    gates = {g["name"]: g["pos"] for g in b["gates"]}

    def inside(pos, d=7.0):
        """Punt d meter binnen de poort/toren (richting de Markt): daar staat de wacht, niet in de doorgang."""
        k = d / max(math.dist(pos, markt), 1.0)
        return (pos[0] + (markt[0] - pos[0]) * k, pos[1] + (markt[1] - pos[1]) * k)

    def home(i):
        return homes[min(i, len(homes) - 1)]["center"]
    # De boerderij-positie is het midden van het gebouw: daar zat de boerin opgesloten (test 2026-11-12). Stop en
    # startplek op het erf, 16 m naar de stad toe.
    erf, erf2 = inside(farm, 16.0), inside(farm2, 16.0)
    dijk, hoen, water = inside(gates["Dijkpoort"]), inside(gates["Hoenwaardsche poort"]), inside(gates["Waterpoort"], 12.0)
    molen = inside(next(t["pos"] for t in b["towers"] if t["name"] == "Molentoren"), 14.0)     # perdemolen bij de Molentoren

    def post(gate_name, d=5.0, side=2.2):
        """Wachtpost: d m binnen de poort en `side` m opzij van de weg; de wacht kijkt naar de poortopening."""
        g = gates[gate_name]
        c = inside(g, d)
        ux, uy = (c[0] - g[0]) / d, (c[1] - g[1]) / d
        return (c[0] - uy * side, c[1] + ux * side)
    wacht_dijk, wacht_hoen = post("Dijkpoort"), post("Hoenwaardsche poort")
    # Dijkpoort vervolg c3 (2026-11-16): de wacht staat in het hof van de voorpoort en kijkt naar de voorpoortboog; de
    # tolgaarder staat achter zijn tafel (dijkpoort_voorpoort.py -> dijkpoort_hof.json, stelsel van de Dijkpoort)
    hof_path = terrain / "dijkpoort_hof.json"
    hof = json.loads(hof_path.read_text(encoding="utf-8")) if hof_path.exists() else None
    dg = next(g for g in b["gates"] if g["name"] == "Dijkpoort")

    def dijk_local(lx, ly):
        a = math.radians(dg["yaw_deg"])
        return (dg["pos"][0] + lx * math.cos(a) - ly * math.sin(a), dg["pos"][1] + lx * math.sin(a) + ly * math.cos(a))
    tol_spot = dijk_local(*hof["tol_spot"]) if hof else inside(gates["Dijkpoort"], 3.0)
    if hof:
        wacht_dijk = dijk_local(*hof["wacht_spot"])
    look_at = {}
    if hof:
        look_at[("Poortwachter_Dijkpoort", "Wacht")] = at(*dijk_local(*hof["wacht_look"]))
        look_at[("Tolgaarder", "Tol")] = at(*dijk_local(*hof["tol_look"]))
    guard_gate = {"Poortwachter_Dijkpoort": "Dijkpoort", "Poortwachter_Hoenwaard": "Hoenwaardsche poort"}
    # vuurkorf 1,4 m achter de wacht (hij kijkt naar de poort, de korf staat aan de stadskant) ❓ 1535; v1 stond 1,6 m
    # links ervan en verdween in de muur van het poortgebouw (opname 2026-11-26)
    warm_spot("vuurkorf", wacht_dijk, dijk_local(*hof["wacht_look"]) if hof else gates["Dijkpoort"], 0.0, at, back=1.4)
    warm_spot("vuurkorf", wacht_hoen, gates["Hoenwaardsche poort"], 0.0, at, back=1.4)
    pastorie = min((h for h in b["houses"] if not h.get("role")), key=lambda h: math.dist(h["center"], kerk))["center"]

    def stops(*items):
        """(uur, plek RD, activiteit[, extra]) -> (uur, x, y, z, activiteit[, extra]); extra: days/anim/look/held."""
        return [(hour, *at(*pos), act, *rest) for hour, pos, act, *rest in items]

    street = at(*markt)   # verschijnen op straat (de Markt), niet in een huis (dan duwt de botsing ze op het dak)
    plan = [
        ("Smid", "Taro", stops((5.5, homes[3]["center"], "Thuis"), (7.0, role["smidse"], "Werken"), (12.0, role["herberg"], "Eten"),
                               (13.0, role["smidse"], "Werken"), (18.5, role["herberg"], "Drinken"), (21.0, homes[3]["center"], "Slapen"))),
        # Marktvrouw: sinds 2026-11-23 kramer achter de fruitkraam (market_people, market_layout.VENDORS)
        ("Boer", "Taro", stops((5.0, erf, "Werken"), (6.5, markt, "Markt"), (11.0, erf, "Werken"), (19.0, role["herberg"], "Drinken"),
                               (21.0, erf, "Slapen"))),
        ("Koster", "Ada", stops((6.0, kerk, "Kerk"), (10.0, markt, "Markt"), (11.0, kerk, "Kerk"), (19.0, homes[14]["center"], "Slapen"))),
        # --- archetypes (roadmap fase 3, 2026-11-12): er zijn nog maar twee uiterlijken (Taro, Ada) en geen kleding van
        # 1535; de rollen verschillen dus alleen in hun dagritme. Kinderen ontbreken (geen kinderlichaam).
        ("Waard", "Taro", stops((5.5, role["herberg"], "Werken"), (9.5, markt, "Markt"), (10.5, role["herberg"], "Werken"),
                                (23.0, role["herberg"], "Slapen"))),
        ("Pastoor", "Taro", stops((5.5, kerk, "Kerk"), (8.5, pastorie, "Thuis"), (11.0, markt, "Markt"), (12.0, pastorie, "Eten"),
                                  (15.0, kerk, "Kerk"), (17.0, dijk, "Wandelen"), (18.0, kerk, "Kerk"), (20.0, pastorie, "Slapen"))),
        ("Koopman", "Taro", stops((6.5, home(1), "Thuis"), (8.0, markt, "Markt"), (12.0, role["herberg"], "Eten"),
                                  (13.5, water, "Werken"), (16.5, markt, "Markt"), (19.0, role["herberg"], "Drinken"),
                                  (21.5, home(1), "Slapen"))),
        ("Molenaar", "Taro", stops((5.5, home(22), "Thuis"), (6.5, molen, "Werken"), (12.0, home(22), "Eten"), (13.0, molen, "Werken"),
                                   (18.0, markt, "Markt"), (19.0, role["herberg"], "Drinken"), (21.0, home(22), "Slapen"))),
        # wachters blijven tot 22 uur: de poort (AEWGate) sluit om 21.30 alleen als de wacht erbij staat
        ("Poortwachter_Dijkpoort", "Taro", stops((5.0, wacht_dijk, "Wacht"), (12.0, role["herberg"], "Eten"), (12.75, wacht_dijk, "Wacht"),
                                                 (22.0, home(30), "Slapen"))),
        ("Poortwachter_Hoenwaard", "Taro", stops((5.0, wacht_hoen, "Wacht"), (13.0, home(36), "Eten"), (13.75, wacht_hoen, "Wacht"),
                                                 (22.0, home(36), "Slapen"))),
        # tolgaarder (wechgelt ✅ Hoefer 1460-1487): achter de tafel in het hof van de voorpoort, tot de poort dichtgaat
        ("Tolgaarder", "Taro", stops((6.0, tol_spot, "Tol"), (12.0, role["herberg"], "Eten"), (12.75, tol_spot, "Tol"),
                                     (21.5, home(40), "Slapen"))),
        ("Boerin", "Ada", stops((5.0, erf2, "Werken"), (7.5, markt, "Markt"), (11.5, erf2, "Eten"), (13.0, erf2, "Werken"),
                                (17.5, kerk, "Kerk"), (18.5, erf2, "Thuis"), (21.0, erf2, "Slapen"))),
        ("Smidsknecht", "Taro", stops((6.0, home(12), "Thuis"), (6.75, role["smidse"], "Werken"), (12.0, home(12), "Eten"),
                                      (13.0, role["smidse"], "Werken"), (17.5, water, "Werken"), (19.0, role["herberg"], "Drinken"),
                                      (22.0, home(12), "Slapen"))),
        ("Dienstmeid", "Ada", stops((5.5, role["herberg"], "Werken"), (8.0, markt, "Markt"), (9.0, role["herberg"], "Werken"),
                                    (11.0, role["herberg"], "Werken"), (16.0, kerk, "Kerk"), (17.0, role["herberg"], "Werken"), (22.5, home(5), "Slapen"))),
    ]
    extra_plan, extra_stops = open_space_npcs(b, at, ground, stops, kerk, markt, gates, post)
    plan += extra_plan
    for i, (n, l, st) in enumerate(plan):
        if n in extra_stops:
            plan[i] = (n, l, st + stops(extra_stops[n]))
    spawn = {"Boer": at(*erf), "Boerin": at(*erf2), "Poortwachter_Dijkpoort": at(*wacht_dijk), "Poortwachter_Hoenwaard": at(*wacht_hoen)}
    spawn.update(market_people(plan, stops, at, ground, home, kerk, water, role["herberg"], markt))

    # Tussenpunten voor wie buiten de stad woont (boer, boerin): de brug voor de Dorppoort en een punt net binnen de poort.
    # De padzoeker ziet alleen de navmesh rond de NPC en vindt de brug over de gracht niet vanzelf (test 2026-11-12:
    # sinds het water onbegaanbaar is liepen ze langs de gracht naar het zuiden en kwamen de stad niet in).
    dorp_in = at(*inside(gates["Dorppoort"], 10.0))
    dorp_out = at(201330.0 - 225.0, 498760.0 + 40.0)               # westelijk brughoofd, Unreal (-22500, -4000)
    rural = {"Boer", "Boerin"}
    gehucht_plan = gehucht_npcs(b, at, ground, stops, kerk, dorp_in, dorp_out)
    for n_, l_, st_, sp_ in gehucht_plan:
        plan.append((n_, l_, st_))
        spawn[n_] = sp_

    # Meubels: twee banken tegen de voorgevel van de herberg (links en rechts van de deur) en een aambeeld voor de smidse.
    houses = {h["role"]: h for h in b["houses"] if h.get("role")}

    def front(h, out, lat):
        """Punt (RD) vóór de voorgevel: out m naar buiten, lat m opzij; plus de richting naar buiten (graden RD)."""
        ang = h["yaw_deg"] + (180.0 if h.get("front", 1) < 0 else 0.0)
        a = math.radians(ang)
        cx, cy = h["center"]
        d = h["length"] / 2 + out
        return (cx + d * math.cos(a) - lat * math.sin(a), cy + d * math.sin(a) + lat * math.cos(a)), ang

    def floor(pos):
        x, y, z = at(*pos)
        return x, y, z - 100.0                                    # at() geeft 1 m boven de grond (spawnhoogte)

    FURNITURE.clear()
    herberg = houses["herberg"]
    # 2026-11-20 (stap 7b): de banken staan aan weerszijden van de tafel die hattem_houses.py dress() voor de herberg zet
    # (huizen_deco.json, model-x = naar buiten, y = lat). Eerst stonden ze op +-(W/2 - 1,3): één pal voor de deur.
    seats = [(0.75, -(herberg["width"] / 2 - 1.3), 0.0), (0.75, herberg["width"] / 2 - 1.3, 0.0)]
    deco_file = terrain / "huizen_deco.json"
    if deco_file.exists():
        deco = json.loads(deco_file.read_text(encoding="utf-8")).get(f"SM_Huis_{herberg['id'][-6:]}", [])
        tafel = next((q for q in deco if q["m"].endswith("SM_Markt_Schragentafel")), None)
        if tafel:
            tx, ty = tafel["t"][0] - herberg["length"] / 2, tafel["t"][1]
            seats = [(tx - 0.66, ty, 0.0), (tx + 0.70, ty, 180.0)]   # buitenste bank omgedraaid: gezicht naar de tafel
    for out, lat, flip in seats:
        pos, ang = front(herberg, out, lat)
        FURNITURE.append(("bank", *floor(pos), -ang + flip))      # +X van de bank (zitrichting) wijst van de gevel af
    smidse = houses["smidse"]
    # 2026-11-20: aambeeld aan de -Y-kant. Aan +Y staat de hoefstal (hattem_houses.py smithy_ground: x xf+1,6..xf+4,0,
    # y W/2-0,7..W/2+0,3); in het spel viel het aambeeld daar half onder de stalbalken. Het aambeeld telt niet mee voor
    # de navmesh (zie FURNITURE hieronder): anders lag de werkplek (50 cm ervan) in het navmesh-gat en stopte de smid
    # 1,6-1,8 m ervoor.
    ANVIL_LAT = -(smidse["width"] / 2 - 1.2)
    anvil_rd, ang = front(smidse, 2.2, ANVIL_LAT)
    anvil = floor(anvil_rd)
    FURNITURE.append(("aambeeld", *anvil, -ang + 90.0))
    # werkplekken: de smid staat aan de straatkant van het aambeeld, de knecht opzij; beiden kijken ernaar
    smid_spot = at(*front(smidse, 2.2 + SMID_AFSTAND / 100.0, ANVIL_LAT)[0])
    knecht_spot = at(*front(smidse, 2.2, ANVIL_LAT + 1.1)[0])     # naast het aambeeld, naar het midden van de gevel
    look = (anvil[0], anvil[1], anvil[2] + 70.0)
    smidse_xy, herberg_xy = at(*role["smidse"])[:2], at(*role["herberg"])[:2]
    work = {"Smid": smid_spot, "Smidsknecht": knecht_spot}
    veeg_spot = at(*front(herberg, 2.4, 0.0)[0])                   # voor de deur, voorbij de banken
    # 2026-11-20: eten/drinken bij de herberg ging naar het midden van het huis (binnen); de padzoeker koos dan het
    # dichtstbijzijnde punt in de zijsteeg en daar bleven NPC's staan. Nu een punt 0,9 m voor de buitenste bank.
    drink_spot = at(*front(herberg, max(q[0] for q in seats) + 0.9, seats[0][1])[0])
    # Bewonersregister (roadmap "Huizen toewijzen en inrichten", 2026-11-25; Tools/Terrain/build_hattem_bewoners.py): wie
    # woont waar naar beroep (smid in de smidse, meid bij de waard, ...). Alle stops op de oude thuisplek (de plek van de
    # laatste Slapen-stop: Thuis, Eten thuis, Slapen) gaan naar het toegewezen huis.
    bew_file = terrain / "bewoners.json"
    if bew_file.exists():
        bewoners = json.loads(bew_file.read_text(encoding="utf-8")).get("bewoners", {})
        door_points = {}
        for a in actors_ss.get_all_level_actors():
            lab = a.get_actor_label()
            if isinstance(a, unreal.NavLinkProxy) and lab.startswith("HuisDeco_") and lab.endswith("_NavLink"):
                links = a.get_editor_property("point_links")
                if links:
                    hid = lab.split("_")[1]
                    door_points.setdefault(hid, a.get_actor_location() + links[0].get_editor_property("right"))
        log(f"bewoners: {len(door_points)} voordeuren met NavLink gevonden")
        moved = 0
        for i, (n, l, st) in enumerate(plan):
            info = bewoners.get(n)
            sleeps = [s_ for s_ in st if s_[4] == "Slapen"]
            if not info or not sleeps:
                continue
            ox, oy = sleeps[-1][1], sleeps[-1][2]
            nx, ny, nz = at(*info["huis_center"])
            # 2026-11-25: het huismidden projecteerde soms op een afgesloten binnenplaats naast het huis (koster, 006430:
            # "bank niet bereikt", 5 m van de bedstee). Nu het binnenpunt van de NavLink van de eigen voordeur
            # (setup_hattem_deco.py): het pad gaat zo altijd door de deur.
            door_in = door_points.get(info["huis"][-6:])
            if door_in:
                nx, ny, nz = door_in.x, door_in.y, door_in.z + 90.0
            else:
                # 2026-12-02: huis zonder binnenkant (geen NavLink, bv. de smidse 006379): het midden ligt in een dichte
                # mesh. De padzoeker nam dan het dichtstbijzijnde punt, en dat lag binnen bij de buren (006375): smid en
                # knecht stonden daar 12-46 keer per zondag vast. Nu 1 m voor het midden van de voorgevel.
                own = [h for h in b["houses"] if h.get("id") == info["huis"]]
                if len(own) == 1:
                    nx, ny, nz = at(*front(own[0], 1.0, 0.0)[0])
                    log(f"bewoners: {n} woont in {info['huis'][-6:]} zonder binnenkant: thuisplek voor de gevel")
            new_st = []
            for s_ in st:
                if abs(s_[1] - ox) < 1.0 and abs(s_[2] - oy) < 1.0:
                    s_ = (s_[0], nx, ny, nz, *s_[4:])
                    # slapen in de eigen bedstee (huizen van binnen, 2026-11-25); niet in smidse/herberg (geen bedstee)
                    if s_[4] == "Slapen" and info.get("beroep") not in ("smid", "smidsknecht", "waard", "dienstmeid"):
                        ext = dict(s_[5]) if len(s_) > 5 and isinstance(s_[5], dict) else {}
                        ext.update({"seat": True, "seat_tag": f"Bed_{info['huis'][-6:]}", "seated": (SLAAP_ANIM, SLAAP_TERUG, "hand_l", SLAAP_OP)})
                        s_ = (*s_[:5], ext)
                new_st.append(s_)
            plan[i] = (n, l, new_st)
            moved += 1
        log(f"bewoners: {moved} NPC's wonen nu in hun toegewezen huis (bewoners.json)")
    order = [n for n, _, _ in plan]

    def finish(name, st):
        """Per stop: (uur, x, y, z, activiteit, tussenpunten, opties). Opties: seat (zitten op een bank), look (kijkpunt)."""
        out = []
        for hour, x, y, z, act, *ext in st:
            via, opts = [], {}
            if name in rural:
                outside = math.dist((x, y), street[:2]) > 25000.0
                via = [dorp_in, dorp_out] if outside else [dorp_out, dorp_in]
            if (x, y) == herberg_xy and act in ("Eten", "Drinken"):
                opts["seat"] = True
                if act == "Drinken":
                    opts["seated"] = ZIT_DRINKEN[order.index(name) % len(ZIT_DRINKEN)]
                x, y, z = drink_spot
            if (x, y) == herberg_xy and act == "Werken" and name in TAVERN_WORK:
                opts["anim"] = TAVERN_WORK[name]
            if name == "Dienstmeid" and (x, y) == herberg_xy and hour == VEGEN_UUR:
                x, y, z = veeg_spot
                act = "Vegen"
                opts["anim"] = VEGEN_ANIM
            if (name, act) in look_at:
                opts["look"] = look_at[(name, act)]
            elif act == "Wacht" and name in guard_gate:
                gx, gy, gz = at(*gates[guard_gate[name]])
                opts["look"] = (gx, gy, gz)
            if act == "Tol":
                opts["anim"] = MARKT_ANIMS[3]          # armen over elkaar; praten komt via UEWTalkComponent
            if act == "Markt":
                opts["anim"] = MARKT_ANIMS[order.index(name) % len(MARKT_ANIMS)]
            if (x, y) == smidse_xy and act == "Werken" and name in work:
                x, y, z = work[name]
                opts["look"] = look
            if act == "Werken" and name == "Smid" and "look" in opts:
                opts["held"] = HELD["Smeden"]
                opts["anim"] = SMID_ANIM
                opts["alt"] = SMID_ALTS
                opts["alt_s"] = 16.0
                opts["alt_props"] = SMID_ALT_PROPS
            elif act in HELD:
                opts["held"] = HELD[act]
            if ext:
                opts.update(ext[0])
            if "via" in opts:                                     # gehuchten: eigen tussenpunten (Dorppoort)
                via = list(opts.pop("via"))
            out.append((hour, x, y, z, act, via, opts))
        return out
    return [(n, l, finish(n, st), spawn.get(n, street)) for n, l, st in plan]


def open_space_npcs(b, at, ground, stops, kerk, markt, gates, post):
    """Roadmap "NPC-routines open ruimtes" (OPEN_RUIMTES_1535.md par. 1-3, NPC_GROEPSGEDRAG.md L2/L4): metselaar en
    timmerman op de stadswerf, de wachter van de Waterpoort ("up ende toe" [21]), een tuinvrouw en een varkenshoeder in
    de stadshof, een buurvrouw; praatplek bij de putwip achter de huizen bij het varkenshof; zondag na de kerk (12.30, ~350 m lopen: om ~13 uur bij de doelen) schieten de
    metselaar en de timmerman op de doelen, met de smidsknecht en de koopman als toeschouwers (stop alleen op zondag).
    Plekken van de rekwisieten: LAYOUT in setup_hattem_erven.py en erven.json (RD-meters).
    Geeft (plan, extra stops per bestaande NPC)."""
    import math

    def toward(p, q, d):
        """Punt d m van p in de richting van q."""
        L = max(math.dist(p, q), 1e-6)
        return (p[0] + (q[0] - p[0]) * d / L, p[1] + (q[1] - p[1]) * d / L)

    def look(p, h):
        """Kijkpunt (Unreal) op h m boven het maaiveld bij p."""
        x, y, _ = at(*p)
        return (x, y, ground(*p) * 100.0 + h * 100.0)

    def near_home(p, skip=0):
        hs = sorted((h for h in b["houses"] if not h.get("role")), key=lambda h: math.dist(h["center"], p))
        return hs[skip]["center"]

    def local(origin, yaw, lx, ly):
        """Lokaal punt van een model (erf_1535.py: lokaal X/Y, yaw in graden RD) naar RD."""
        a = math.radians(yaw)
        return (origin[0] + lx * math.cos(a) - ly * math.sin(a), origin[1] + lx * math.sin(a) + ly * math.cos(a))

    def ring(c, r, *angles):
        return [(c[0] + r * math.cos(math.radians(t)), c[1] + r * math.sin(math.radians(t))) for t in angles]

    def praat(i, other):
        return {"anim": PRAAT_ANIMS[i % len(PRAAT_ANIMS)], "look": look(other, 1.6)}

    # --- stadswerf (LAYOUT["werf"] in setup_hattem_erven.py) ---
    werf_c = (201490.0, 498696.0)
    mortel, steen, zaagbok = (201493.4, 498693.6), (201495.8, 498687.6), (201487.6, 498696.2)
    balken, kraan = (201481.0, 498692.2), (201503.4, 498703.2)
    pauze_a, pauze_b, pauze_c = (201485.0, 498694.2), (201486.2, 498693.4), (201485.4, 498692.9)   # tussen tonnen en kar
    steen = (201494.6, 498689.4)                                   # de derde stapel, het dichtst bij de werf
    steen_spot = toward(steen, werf_c, 1.6)                       # stapel 1,2 x 0,9 m
    # 2026-11-23 (verfijnronde): eerst 1,0 m van het midden in de richting van de werf: hij schepte naast de bak (de beweging
    # reikt ~60 cm). Mortelbak 1,6 x 0,8 m langs lokaal X (yaw 38): nu aan de lange kant (lokaal +Y = werfkant), 0,75 m van
    # het midden, zodat het blad in de bak komt.
    metsel_spot = local(mortel, 38.0, 0.0, 0.75)
    # zaagbok: 3,2 m lang langs lokaal X (yaw 26,6), 0,76 m breed -> de timmerman staat opzij (lokaal -Y, naar de werf)
    timmer_spot = local(zaagbok, 26.6, 0.0, -SMID_AFSTAND / 100.0)
    balk_spot = local(balken, 14.0, 0.0, 1.35)                     # balkstapel 4,6 x 1,6 m: opzij, niet aan de kop
    kraan_spot = toward(kraan, werf_c, 1.6)
    w = {"days": WERKDAG}
    # --- stadshof: moestuin (hekje aan de oostzijde), putwip, boomgaardbank, varkenshof ---
    # 2026-11-23: 1,3 m verder naar binnen (0,6 m binnen de heg stond ze in het hekje); schoffelt naar het eerste bed toe
    bed_spot, bed = (201462.6, 498657.0), (201460.6, 498657.0)
    # putwip (erf_1535.py putwip()): oorsprong = de wippaal, de put zelf ligt op lokaal x = -2,6 m (rand 0,77 m)
    hofput = local((201467.9, 498659.2), 95.0, -2.6, 0.0)
    hofput_spot = ring(hofput, 1.25, 0.0)[0]
    fruit_spot, fruitmand = (201479.2, 498673.2), (201478.4, 498672.4)
    kot, mest, varkens_c = (201443.2, 498634.6), (201448.6, 498632.2), (201444.0, 498636.0)
    # varkenskot (yaw 8): ren lokaal x -0,5..3,5, y -1,5..1,5, hek aan +X -> voeren bij het hek, buiten de ren
    kot_spot, kot_in = local(kot, 8.0, 4.1, 0.6), local(kot, 8.0, 2.8, 0.6)
    mest_spot, hoed_spot = toward(mest, varkens_c, 1.3), local(kot, 8.0, 4.9, 1.9)
    # --- praatplek: putwip achter de huizen bij het varkenshof (erven.json) ---
    putwip = local((201433.496, 498643.928), 229.91, -2.6, 0.0)       # de put (niet de wippaal)
    kring = ring(putwip, 1.35, 30.0, 110.0, 180.0)                   # weg van de wippaal (ZW) en het huis (O)
    # --- doelen (blockout open_spaces Doelen_Dorppoort): baan 0 = oude schutters (kruisboog), baan 1 = jonge ---
    doelen = next(o for o in b["open_spaces"] if o["type"] == "doelen")
    (a0, b0), (a1, b1) = [(tuple(p), tuple(q)) for p, q in doelen["lanes"]]
    L0 = math.dist(a0, b0)
    ux, uy = (b0[0] - a0[0]) / L0, (b0[1] - a0[1]) / L0
    vx, vy = -uy, ux

    def baan(u, v):
        return (a0[0] + ux * u + vx * v, a0[1] + uy * u + vy * v)
    schutter0 = (a0[0] - ux * 0.6 - vx * 0.8, a0[1] - uy * 0.6 - vy * 0.8)
    schutter1 = (a1[0] - ux * 0.6 - vx * 0.8, a1[1] - uy * 0.6 - vy * 0.8)
    kijk0, kijk1 = baan(-2.2, 3.4), baan(-2.4, 5.2)
    doel_mid = ((b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2)
    z = {"days": ZONDAG}
    wacht_water = post("Waterpoort", 4.0, 1.6)
    warm_spot("vuurkorf", wacht_water, gates["Waterpoort"], 0.0, at, back=1.4)
    home_m, home_t, home_w = near_home(werf_c, 0), near_home(werf_c, 1), near_home(werf_c, 2)
    home_tv, home_vh, home_bv = near_home(bed_spot, 0), near_home(kot, 1), near_home(putwip, 0)
    metselen = {**w, "anim": MORTEL_ANIM, "held": HELD["Scheppen"], "look": look(mortel, 0.3)}
    stenen = {**w, "anim": BUKKEN_ANIM, "look": look(steen, 0.4)}
    # 2026-11-23: echte zaagbeweging (Kimodo) met een handzaag; was de smidsslag met een hamer
    timmeren = {**w, "anim": ZAAG_ANIM, "held": HELD["Zagen"], "look": look(zaagbok, 0.7)}
    wacht = {"held": HELD["Wacht"], "look": look(gates["Waterpoort"], 1.6)}
    kraan_kijk = {"anim": KIJKEN_ANIMS[1], "look": look(kraan, 2.0), "accept": 150.0}   # de plek zelf ligt in de kraan
    wieden = {"anim": SCHOFFEL_ANIM, "held": HELD["Schoffelen"], "look": look(bed, 0.1)}
    voeren = {"anim": BUKKEN_ANIM, "look": look(kot_in, 0.4)}
    hoeden = {"anim": KIJKEN_ANIMS[1], "look": look(varkens_c, 0.5)}
    plan = [
        ("Metselaar", "Taro", stops(
            (5.5, home_m, "Thuis", w), (6.5, metsel_spot, "Metselen", metselen), (9.0, steen_spot, "Stenen", stenen),
            (12.0, pauze_a, "Drinken", w), (12.75, metsel_spot, "Metselen", metselen), (15.0, steen_spot, "Stenen", stenen),
            (18.0, home_m, "Slapen", w),
            (8.0, kerk, "Kerk", z),
            (12.5, schutter0, "Schieten", {**z, "anim": KIJKEN_ANIMS[0], "look": look(b0, 1.2)}),
            (17.5, home_m, "Slapen", z))),
        ("Timmerman", "Taro", stops(
            (5.5, home_t, "Thuis", w), (6.5, timmer_spot, "Timmeren", timmeren),
            (10.0, balk_spot, "Balken", {**w, "anim": BUKKEN_ANIM, "look": look(balken, 0.3)}),
            (11.0, timmer_spot, "Timmeren", timmeren), (12.0, pauze_b, "Pauze", {**w, **praat(0, pauze_a)}),
            (12.75, timmer_spot, "Timmeren", timmeren), (18.0, home_t, "Slapen", w),
            (8.0, kerk, "Kerk", z),
            (12.5, schutter1, "Schieten", {**z, "anim": KIJKEN_ANIMS[1], "look": look(b1, 1.2)}),
            (17.5, home_t, "Slapen", z))),
        # de poort gaat om 6.00 open en om 21.30 dicht, alleen als hij erbij staat (setup_hattem_gates.py GUARDED)
        ("Poortwachter_Waterpoort", "Taro", stops(
            (5.0, wacht_water, "Wacht", wacht), (6.5, kraan_spot, "Kraan", kraan_kijk),
            (12.0, pauze_c, "Pauze", praat(1, pauze_b)), (13.0, kraan_spot, "Kraan", kraan_kijk),
            (17.0, wacht_water, "Wacht", wacht), (22.0, home_w, "Slapen"))),
        ("Tuinvrouw", "Ada", stops(
            (5.5, home_tv, "Thuis"), (7.0, bed_spot, "Wieden", wieden),
            (9.5, hofput_spot, "Water", {"anim": TAFEL_ANIM, "look": look(hofput, 0.8)}),
            (10.0, kring[0], "Praten", praat(0, putwip)), (11.0, bed_spot, "Wieden", wieden), (12.0, home_tv, "Eten"),
            (13.5, fruit_spot, "Fruit", {"anim": TAFEL_ANIM, "look": look(fruitmand, 0.4)}),
            (16.0, kring[0], "Praten", praat(2, putwip)), (17.0, kerk, "Kerk"), (18.0, home_tv, "Slapen"))),
        ("Varkenshoeder", "Taro", stops(
            (5.5, home_vh, "Thuis"), (6.5, kot_spot, "Voeren", voeren), (7.5, hoed_spot, "Hoeden", hoeden),
            (10.0, kring[2], "Praten", praat(1, putwip)), (10.75, hoed_spot, "Hoeden", hoeden), (12.0, home_vh, "Eten"),
            (13.0, mest_spot, "Mest", {"anim": VEGEN_ANIM, "held": HELD["Scheppen"], "look": look(mest, 0.3)}),
            (15.0, hoed_spot, "Hoeden", hoeden), (17.5, kot_spot, "Voeren", voeren), (18.5, home_vh, "Slapen"))),
        ("Buurvrouw", "Ada", stops(
            (5.5, home_bv, "Thuis"), (7.0, kring[1], "Water", {"anim": TAFEL_ANIM, "look": look(putwip, 0.8)}),
            (7.5, home_bv, "Thuis"), (10.0, kring[1], "Praten", praat(2, putwip)), (11.0, markt, "Markt"),
            (12.0, home_bv, "Eten"), (16.0, kring[1], "Praten", praat(0, putwip)), (17.0, kerk, "Kerk"),
            (18.0, home_bv, "Slapen"))),
    ]
    # kasteelvolk (2026-11-28, feedback 2026-11-26 (28) "niemand woont/werkt er" en (29) "ik mis ridders"): een wacht met
    # hellebaard binnen de kasteelpoort, de drost (bestuurder namens de hertog van Gelre) en een krijgsknecht die tussen
    # kasteel, kasteelbrug, markt en Dijkpoort loopt. Ridders in harnas wachten op het kledingpakket (fase 3); slapen
    # doen ze in een huis vlakbij (het kasteel heeft nog geen binnenkant). Kasteel: blockout.json castle, lokaal +X = poort.
    kc = b["castle"]["center"]
    kyaw = b["castle"]["yaw_deg"]
    k_wacht = local(kc, kyaw, 10.5, 1.2)                        # binnen de poortdoorgang, naast de as
    k_poort_buiten = local(kc, kyaw, 34.0, 0.0)                 # oever voor de kasteelbrug
    k_plein = local(kc, kyaw, 0.0, -2.0)
    k_drost = local(kc, kyaw, -2.0, -4.5)
    home_kw, home_dr, home_kk = near_home(kc, 0), near_home(kc, 1), near_home(kc, 2)
    kwacht = {"held": HELD["Wacht"], "look": look(k_poort_buiten, 1.6)}
    role_herberg = next(h["center"] for h in b["houses"] if h.get("role") == "herberg")
    dijk_binnen = toward(gates["Dijkpoort"], markt, 14.0)
    plan += [
        ("Poortwachter_Kasteel", "Taro", stops(
            (5.5, k_wacht, "Wacht", kwacht), (12.0, home_kw, "Eten"), (12.75, k_wacht, "Wacht", kwacht),
            (21.5, home_kw, "Slapen"))),
        ("Drost", "Taro", stops(
            (6.0, home_dr, "Thuis"), (8.0, k_drost, "Praten", praat(0, k_plein)), (10.0, markt, "Markt"),
            (11.0, k_drost, "Praten", praat(1, k_wacht)), (12.0, home_dr, "Eten"), (14.0, k_drost, "Praten", praat(2, k_plein)),
            (17.0, kerk, "Kerk"), (18.0, home_dr, "Slapen"))),
        ("Knecht_Hertog", "Taro", stops(
            (5.5, home_kk, "Thuis"), (7.0, k_plein, "Praten", praat(0, k_wacht)), (8.0, k_poort_buiten, "Kijken",
            {"anim": KIJKEN_ANIMS[0], "look": look(k_wacht, 1.6)}), (9.5, markt, "Markt"), (11.0, k_plein, "Praten",
            praat(1, k_drost)), (12.0, home_kk, "Eten"), (13.0, dijk_binnen, "Kijken",
            {"anim": KIJKEN_ANIMS[1], "look": look(markt, 1.6)}), (15.0, k_poort_buiten, "Kijken",
            {"anim": KIJKEN_ANIMS[0], "look": look(k_wacht, 1.6)}), (17.0, k_plein, "Praten", praat(2, k_wacht)),
            (19.0, role_herberg, "Drinken"), (21.0, home_kk, "Slapen"))),
    ]
    extra = {"Smidsknecht": (12.5, kijk0, "Kijken", {**z, "anim": JUICHEN_ANIMS[0], "look": look(doel_mid, 1.0)}),
             "Koopman": (12.5, kijk1, "Kijken", {**z, "anim": JUICHEN_ANIMS[1], "look": look(doel_mid, 1.0)})}
    return plan, extra


# Bewoners van de gehuchten (roadmap "Meer huizen en gehuchten", stap d, 2026-11-23). Erven: blockout.json "farms" met
# "gehucht" (Tools/Terrain/build_hattem_gehuchten.py), erfstukken in "props". Ze blijven op en rond hun eigen erf; wie
# dicht bij de stad woont (Het Dorp, Zandkamp) gaat op zondag via de Dorppoort naar de kerk. Tag EWGehucht (A/B-meting).
# (gehucht, naam, uiterlijk, soort, welk erf van dat gehucht: index in volgorde van plaatsing)
GEHUCHT_BEWONERS = [("Zandkamp", "Zandkamp_Boer", "Taro", "erf", 0), ("Zandkamp", "Zandkamp_Boerin", "Ada", "tuin", 0),
                    ("Het Dorp", "Dorp_Keuterboer", "Taro", "erf", 1), ("Gaedsberg", "Gaedsberg_Boerin", "Ada", "tuin", 0),
                    ("Duister", "Duister_Boer", "Taro", "erf", 0), ("Dijkpoort-buiten", "Veerman", "Taro", "erf", 0)]
GEHUCHT_KERK = {"Zandkamp", "Het Dorp"}
GEHUCHT_NAMEN = {g[1] for g in GEHUCHT_BEWONERS}


def gehucht_npcs(b, at, ground, stops, kerk, dorp_in, dorp_out):
    """Plan voor de bewoners van de gehuchten; via-punten (Dorppoort) zitten in de opties ("via")."""
    import math
    from_rd = {}
    w, z = {"days": WERKDAG}, {"days": ZONDAG}

    def local(f, lx, ly):
        a = math.radians(f["yaw_deg"])
        return (f["pos"][0] + lx * math.cos(a) - ly * math.sin(a), f["pos"][1] + lx * math.sin(a) + ly * math.cos(a))

    def look(p, h):
        x, y, _ = at(*p)
        return (x, y, ground(*p) * 100.0 + h * 100.0)

    def toward(p, q, d):
        L = max(math.dist(p, q), 1e-6)
        return (p[0] + (q[0] - p[0]) * d / L, p[1] + (q[1] - p[1]) * d / L)

    sizes = {"A": (20.0, 10.0), "B": (18.0, 9.0), "C": (24.0, 11.0), "D": (13.0, 7.5), "E": (10.5, 6.8)}
    plan = []
    for geh, name, app, kind, idx in GEHUCHT_BEWONERS:
        farms = [f for f in b["farms"] if f.get("gehucht") == geh]
        if len(farms) <= idx:
            continue
        f = farms[idx]
        L, W = sizes[f["model"][-1]]
        props = [q for q in b["props"] if q.get("gehucht") == geh and math.dist(q["pos"], f["pos"]) < 30.0]

        def nearest(model, fallback):
            c = [q["pos"] for q in props if q["model"].startswith(model)]
            return min(c, key=lambda q: math.dist(q, f["pos"])) if c else fallback
        thuis = local(f, L / 2 - 2.1, W / 2 + 1.4)                  # zijdeur aan de woonkant
        deel = local(f, -L / 2 - 3.0, 0.0)
        mest = nearest("SM_Erf_Mesthoop", local(f, -L / 2 - 2.0, -W / 2 - 3.0))   # A/B/C: mestvaalt in het model
        put = nearest("SM_Erf_Putwip", local(f, L / 2 + 5.0, 0.0))
        bed = nearest("SM_Erf_Bed_", local(f, L / 2 + 8.0, 0.0))
        hout = nearest("SM_Erf_Houtstapel", local(f, 0.0, W / 2 + 0.6))
        mest_spot, put_spot, hout_spot = toward(mest, f["pos"], 1.6), toward(put, f["pos"], 1.3), toward(hout, f["pos"], 1.2)
        bed_spot = toward(bed, f["pos"], 1.1)
        scheppen = {**w, "anim": MORTEL_ANIM, "held": HELD["Scheppen"], "look": look(mest, 0.3)}
        wieden = {**w, "anim": SCHOFFEL_ANIM, "held": HELD["Schoffelen"], "look": look(bed, 0.1)}
        water = {**w, "anim": TAFEL_ANIM, "look": look(put, 0.8)}
        hout_o = {**w, "anim": BUKKEN_ANIM, "look": look(hout, 0.4)}
        deel_o = {**w, "anim": KIJKEN_ANIMS[1], "look": look(local(f, -L / 2 - 12.0, 0.0), 1.5)}
        if kind == "erf":
            st = [(5.0, thuis, "Thuis", w), (6.0, deel, "Deel", deel_o), (7.0, mest_spot, "Mest", scheppen),
                  (9.5, hout_spot, "Hout", hout_o), (10.5, put_spot, "Water", water), (11.0, mest_spot, "Mest", scheppen),
                  (12.0, thuis, "Eten", w), (13.0, deel, "Deel", deel_o), (15.0, mest_spot, "Mest", scheppen),
                  (17.0, hout_spot, "Hout", hout_o), (19.0, thuis, "Slapen", w)]
        else:
            st = [(5.5, thuis, "Thuis", w), (7.0, put_spot, "Water", water), (7.5, bed_spot, "Wieden", wieden),
                  (10.0, hout_spot, "Hout", hout_o), (10.5, bed_spot, "Wieden", wieden), (12.0, thuis, "Eten", w),
                  (13.5, put_spot, "Water", water), (14.0, bed_spot, "Wieden", wieden), (17.0, thuis, "Slapen", w)]
        if geh in GEHUCHT_KERK:                                     # zondag: kerk in de stad, via de Dorppoort
            st += [(5.5, thuis, "Thuis", z), (7.5, kerk, "Kerk", {**z, "via": [dorp_out, dorp_in]}),
                   (11.0, thuis, "Thuis", {**z, "via": [dorp_in, dorp_out]}), (17.0, thuis, "Slapen", z)]
        else:
            st += [(5.5, thuis, "Thuis", z), (10.0, put_spot, "Water", {**z, "anim": TAFEL_ANIM, "look": look(put, 0.8)}),
                   (10.5, thuis, "Thuis", z), (18.0, thuis, "Slapen", z)]
        k = sum(1 for e in plan if e[4] == f["pos"])               # tweede bewoner van hetzelfde erf: 1,5 m opzij
        plan.append((name, app, stops(*st), at(*toward(thuis, deel, 1.5 * k)), f["pos"]))
    plan = [e[:4] for e in plan]
    return plan


# Markt (roadmap "Markt mooier", 2026-11-23): kramers kijken het gangpad in, kopers bekijken waren (oppakken van de
# tafel), wijzen, knikken of praten.
# 2026-11-27 (feedback 35 "kramers blijven handgebaren maken terwijl ze niets zeggen"): wachten bij de kraam = rustig
# (armen over elkaar, waren schikken op de tafel); praatgebaren alleen bij een klant/praatje (EWFeelingsComponent MaybeServe
# / MaybeChat -> ChatGesture)
VERKOPEN_ANIMS = [f"{MF}/AS_MF_arms_crossed_defiant", f"{MF}/AS_MF_put_down_object_table", f"{MF}/AS_MF_pick_up_object_table"]
KOPEN_ANIMS = [TAFEL_ANIM, f"{MF}/AS_MF_talk_animate_hands_Anim", f"{MF}/AS_MF_nod_yes", f"{MF}/AS_MF_point_at_opponent"]
MARKT_EXTRA = set()  # namen van de NPC's die 'Markt mooier' toevoegde (gevuld door market_people)
MARKT_SLUIT = 17.0      # de kramers gaan naar huis; later op de dag blijft een marktbezoek op de open plek midden op de Markt


def _days(stop):
    """Weekdagmasker van een stop (uur, x, y, z, act[, opties]); 0 = elke dag."""
    return stop[5].get("days", 0) if len(stop) > 5 and isinstance(stop[5], dict) else 0


def market_people(plan, stops, at, ground, home, kerk, water, herberg, markt):
    """Kramers achter hun kraam, extra marktgangers, en elk marktbezoek ('Markt' vóór MARKT_SLUIT) verdeeld over de
    kramen: om de 25-50 minuten een andere koperplek, nooit twee kopers tegelijk op dezelfde plek. Kramen en plekken:
    Tools/Unreal/market_layout.py. Past `plan` aan (de Marktvrouw wordt kramer) en geeft {naam: spawnplek}."""
    import sys
    import zlib
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import market_layout as ml

    def look(p, h):
        x, y, _ = at(*p)
        return (x, y, ground(*p) * 100.0 + h * 100.0)

    def rnd(*key):
        """Vaste 'toevalswaarde' 0..1 (Python hash() verschilt per run)."""
        return (zlib.crc32("/".join(map(str, key)).encode()) % 10007) / 10007.0

    w, z = {"days": WERKDAG}, {"days": ZONDAG}
    spawn = {}
    vendor_stalls = set()
    new = []
    for k, (name, lk, spot, aisle, si) in enumerate(ml.vendor_spots()):
        vendor_stalls.add(si)
        thuis = home(8) if name == "Marktvrouw" else home(2 + 2 * k)
        verkopen = {**w, "anim": VERKOPEN_ANIMS[k % len(VERKOPEN_ANIMS)], "look": look(aisle, 1.5),
                    "alt": VERKOPEN_ANIMS, "alt_s": 25.0}
        new.append((name, lk, stops((5.5, thuis, "Thuis"), (6.75, spot, "Verkopen", verkopen), (MARKT_SLUIT, thuis, "Slapen"),
                                    (8.0, kerk, "Kerk", z), (11.0, thuis, "Thuis", z))))
        spawn[name] = at(*spot)
        warm_spot("voetstoof", spot, aisle, 0.5, at)                # voetstoof naast de kramer
    n_vendors = len(new)
    # marktgangers: op werkdagen naar de Markt, zondag naar de kerk
    new += [
        ("Huisvrouw", "Ada", stops((5.5, home(3), "Thuis"), (7.5, markt, "Markt", w), (10.0, home(3), "Thuis"),
                                   (14.0, markt, "Markt", w), (15.5, home(3), "Thuis"), (17.0, kerk, "Kerk"),
                                   (18.0, home(3), "Slapen"), (8.0, kerk, "Kerk", z), (11.0, home(3), "Thuis", z))),
        ("Knecht", "Taro", stops((6.0, home(5), "Thuis"), (8.5, markt, "Markt", w), (10.0, water, "Werken"),
                                 (13.0, markt, "Markt", w), (14.5, water, "Werken"), (19.0, herberg, "Drinken"),
                                 (21.5, home(5), "Slapen"), (8.0, kerk, "Kerk", z), (11.0, home(5), "Thuis", z))),
        ("Weduwe", "Ada", stops((7.0, home(7), "Thuis"), (9.0, markt, "Markt", w), (12.0, home(7), "Eten"),
                                (14.5, markt, "Markt", w), (16.5, kerk, "Kerk"), (18.0, home(7), "Slapen"),
                                (8.0, kerk, "Kerk", z), (11.0, home(7), "Thuis", z))),
    ]
    slots = ml.customer_slots()
    for i, entry in enumerate(new[n_vendors:]):
        spawn[entry[0]] = at(*slots[(7 + 11 * i) % len(slots)][0])
    plan[:] = [p for p in plan if p[0] != "Marktvrouw"] + new
    MARKT_EXTRA.clear()
    MARKT_EXTRA.update(e[0] for e in new if e[0] != "Marktvrouw")

    # marktbezoeken over de kramen verdelen (op volgorde van de lijst: wie eerst komt, kiest eerst)
    busy = {}                                                     # slotindex -> [(van, tot)]

    def free(j, t0, t1):
        return all(t1 <= a or t0 >= b for a, b in busy.get(j, []))

    hops = 0
    for pi, (name, lk, st) in enumerate(plan):
        out = []
        for s in st:
            hour, x, y, zz, act, *ext = s
            if act != "Markt" or hour >= MARKT_SLUIT:
                out.append(s)
                continue
            days = _days(s)
            # koopstops alleen op werkdagen (verfijnpunt 2026-11-23: boer, koopman e.a. gingen op zondag "kopen" bij lege
            # kramen); een marktbezoek dat ook op zondag geldt, blijft op zondag het oude bezoek aan de open plek
            alle = days or 0b1111111
            kdays = alle & WERKDAG
            base = ext[0] if ext else {}
            if alle & ZONDAG:
                out.append((hour, x, y, zz, "Markt", {**base, "days": ZONDAG}))
            if not kdays:
                continue
            ext = [{**base, "days": kdays}]
            later = [q[0] for q in st if q[0] > hour and (not days or not _days(q) or _days(q) & days)]
            end = min(min(later) if later else hour + 1.0, MARKT_SLUIT)
            t, k, prev = hour, 0, None
            while t < end - 0.2:
                t1 = min(t + 0.42 + 0.4 * rnd(name, hour, k, "duur"), end)
                if end - t1 < 0.25:                               # geen snipper aan het eind
                    t1 = end
                order = sorted(range(len(slots)), key=lambda j: (slots[j][2] not in vendor_stalls and
                                                                  rnd(name, hour, k, "v") < 0.75, rnd(name, hour, k, j)))
                pick = next((j for j in order if slots[j][2] != prev and free(j, t, t1)), None)
                if pick is None:
                    out.append((t, x, y, zz, "Markt", *ext))
                else:
                    busy.setdefault(pick, []).append((t, t1))
                    pos, tafel, prev = slots[pick]
                    opts = {**(ext[0] if ext else {}), "anim": KOPEN_ANIMS[int(rnd(name, hour, k, "a") * len(KOPEN_ANIMS))],
                            "look": look(tafel, 0.9)}
                    out.append((round(t, 3), *at(*pos), "Kopen", opts))
                    hops += 1
                t, k = t1, k + 1
        plan[pi] = (name, lk, out)
    log(f"Markt: {n_vendors} kramers, {len(new) - n_vendors} marktgangers, {hops} koopstops in de dagritmes "
        f"({len(slots)} koperplekken bij {len({s[2] for s in slots})} kramen)")
    return spawn


def log(msg):
    unreal.log_warning(f"[EW] npc-setup: {msg}")


def arg(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        return ARGS[i + 1] if i + 1 < len(ARGS) else default
    return default


def ensure_npc_bp():
    if eal.does_asset_exist(NPC_BP):
        bp = eal.load_asset(NPC_BP)
    else:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", eal.load_asset(PARENT_BP).generated_class())
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_EW_NPC", NPC_DIR, unreal.Blueprint, f)
        log("BP_EW_NPC aangemaakt")
    names = [str(sdl.get_variable_name(sdl.get_data(h))) for h in sds.k2_gather_subobject_data_for_blueprint(bp)]
    if "Routine" not in names:
        root = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.EWDailyRoutineComponent,
                                                                      blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text("Routine"))
        log("Routine-component toegevoegd")
    if "Feelings" not in names and hasattr(unreal, "EWFeelingsComponent"):    # gevoelens (fase 3, 2026-11-25)
        root = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.EWFeelingsComponent,
                                                                      blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text("Feelings"))
        log("Feelings-component toegevoegd")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
    cdo.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.DISABLED)
    cdo.set_editor_property("ai_controller_class", unreal.AIController)
    bp.modify()
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    return bp


def main():
    key = arg("--map", "proving")
    bp = ensure_npc_bp()
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    levels.load_level(MAPS[key])

    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in old:
        actors_ss.destroy_actor(a)

    vol = actors_ss.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 0))
    vol.set_actor_label(f"{LABEL}NavBounds")
    vol.set_actor_scale3d(unreal.Vector(1500, 1500, 50))          # basisbrush 200 cm -> 3 x 3 km, 100 m hoog
    if key == "hattem":
        vol.set_actor_location(unreal.Vector(0, 0, 500), False, False)
    if key == "karavaan":                                         # land 0-111 m hoog: volume 0-140 m
        vol.set_actor_location(unreal.Vector(0, 0, 7000), False, False)
        vol.set_actor_scale3d(unreal.Vector(300, 300, 70))
    vol.set_folder_path("NPC")
    try:
        vol.set_editor_property("is_spatially_loaded", False)     # World Partition: altijd geladen
    except Exception as e:  # noqa: BLE001
        log(f"is_spatially_loaded niet te zetten: {e}")

    names = None
    n = 0
    plan = hattem_npcs() if key == "hattem" else karavaan_npcs() if key == "karavaan" else NPCS.get(key, [])
    if key == "proving":
        FURNITURE[:] = [("aambeeld", 1500.0, 1500.0, 0.0, 0.0),    # aambeeld voor de Testboer (hameren van dichtbij)
                        ("bank", -1500.0, 1650.0, 0.0, -90.0)]     # bank bij zijn drinkplek (zittend drinken)
    for entry in plan:
        name, look, stops = entry[:3]
        x, y, z = entry[3] if len(entry) > 3 else (stops[0][1], stops[0][2], stops[0][3])
        if name not in MARKT_EXTRA and name not in GEHUCHT_NAMEN and name != "Marktvrouw":   # eigen plek
            x += (n % 4) * 150.0   # niet allemaal op dezelfde plek
            y += (n // 4) * 150.0
        npc = actors_ss.spawn_actor_from_class(bp.generated_class(), unreal.Vector(x, y, z + 100))
        npc.set_actor_label(f"{LABEL}{name}")
        npc.set_folder_path("NPC")
        if name in MARKT_EXTRA:                                   # ew.NPCHideTag EWMarktExtra: A/B-meting van de kosten
            npc.set_editor_property("tags", [unreal.Name("EWMarktExtra")])
        elif name in GEHUCHT_NAMEN:                               # ew.NPCHideTag EWGehucht
            npc.set_editor_property("tags", [unreal.Name("EWGehucht")])
        try:                                                      # World Partition: NPC's altijd geladen, anders
            npc.set_editor_property("is_spatially_loaded", False)  # verdwijnen ze als hun cel uitlaadt (boer-test 7-11)
        except Exception as e:  # noqa: BLE001
            log(f"is_spatially_loaded niet te zetten op {name}: {e}")
        app = npc.get_editor_property("appearance")
        if names is None:
            names = [str(a.get_editor_property("name")) for a in app.get_editor_property("appearances")]
        app.set_editor_property("default_appearance", names.index(look) if look in names else -1)
        talk = npc.get_component_by_class(unreal.EWTalkComponent) if hasattr(unreal, "EWTalkComponent") else None
        if talk and name in TALK_PROFILES:                        # praten (Config/EWGesprekken.json, 2026-11-16)
            talk.set_editor_property("talk_profile", TALK_PROFILES[name])
        feel = npc.get_component_by_class(unreal.EWFeelingsComponent) if hasattr(unreal, "EWFeelingsComponent") else None
        if feel:                                                  # naam boven zijn zinnetjes (stap 4)
            feel.set_editor_property("speaker_name", unreal.Text(name.replace("_", " ")))
        routine = npc.get_component_by_class(unreal.EWDailyRoutineComponent)
        rs = []
        for hour, sx, sy, sz, act, *rest in stops:
            s = unreal.EWRoutineStop()
            s.set_editor_property("start_hour", hour)
            s.set_editor_property("location", unreal.Vector(sx, sy, sz))
            if rest and rest[0]:
                s.set_editor_property("via", [unreal.Vector(*q) for q in rest[0]])
            opts = rest[1] if len(rest) > 1 else {}
            if opts.get("seat"):
                s.set_editor_property("use_seat", True)
            if opts.get("seat_tag"):
                s.set_editor_property("seat_tag", opts["seat_tag"])
            if opts.get("seated"):
                sa_path, shift, sock, *rest = opts["seated"]
                sa = unreal.load_asset(sa_path)
                if sa:
                    s.set_editor_property("seated_animation", sa)
                    s.set_editor_property("seated_forward_shift", shift)
                    s.set_editor_property("seated_prop_socket", sock)
                    s.set_editor_property("seated_up_shift", rest[0] if rest else 0.0)
                else:
                    log(f"zittende animatie niet gevonden: {sa_path}")
            if opts.get("look"):
                s.set_editor_property("look_at", unreal.Vector(*opts["look"]))
                # werkplek/praatplek: dichtbij aankomen. Met de standaard 120 cm (+ capsulestraal, MoveTo stopt bij
                # overlap) stonden alle NPC's ~1,5 m voor hun plek; de smid sloeg 1,6 m naast het aambeeld (2026-11-20).
                s.set_editor_property("accept_radius", opts.get("accept", 20.0))
            if opts.get("held"):
                mesh_name, hand, other = opts["held"][:3]
                shift = opts["held"][3] if len(opts["held"]) > 3 else None
                prop = unreal.load_asset(f"{PROPS}/{mesh_name}")
                if prop:
                    s.set_editor_property("prop_mesh", prop)
                    s.set_editor_property("prop_socket", hand)
                    if other:
                        s.set_editor_property("prop_aim_socket", other)
                    if shift:
                        s.set_editor_property("prop_offset", unreal.Transform(location=unreal.Vector(*shift)))
                else:
                    log(f"{mesh_name} niet gevonden (eerst import_assets.py --filter SM_Prop_)")
            if opts.get("days"):
                s.set_editor_property("days", opts["days"])
            s.set_editor_property("activity", act)
            anim_path = opts.get("anim") or ACTIVITY_ANIMS.get(act)
            if anim_path:
                # direct laden: does_asset_exist geeft bij het opstarten (asset registry nog bezig) soms False
                anim = unreal.load_asset(anim_path)
                if anim:
                    s.set_editor_property("animation", anim)
                else:
                    log(f"animatie voor {act} niet gevonden: {anim_path}")
            if opts.get("alt"):
                # afwisselen (verfijnronde 4, 2026-11-24): extra lussen naast 'anim', ongeveer elke 'alt_s' seconden
                alts = [a for a in (unreal.load_asset(pth) for pth in opts["alt"] if pth != anim_path) if a]
                s.set_editor_property("alt_animations", alts)
                s.set_editor_property("alt_seconds", float(opts.get("alt_s", 30.0)))
            if opts.get("alt_props"):
                # rekwisiet per extra lus (2026-11-27, smid: pook/tang); None = niets in de hand
                s.set_editor_property("alt_props", [unreal.load_asset(f"{PROPS}/{m}") if m else None for m in opts["alt_props"]])
            rs.append(s)
        routine.set_editor_property("stops", rs)
        n += 1
    nf = 0
    if FURNITURE:
        bank, anvil = unreal.load_asset(f"{PROPS}/SM_Prop_Bank"), unreal.load_asset(f"{PROPS}/SM_Prop_Aambeeld")
        for i, (kind, x, y, z, yaw) in enumerate(FURNITURE):
            rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
            if kind == "bank":
                a = actors_ss.spawn_actor_from_class(unreal.EWSeat, unreal.Vector(x, y, z), rot)
                if bank:
                    a.set_editor_property("bench_mesh", bank)
                else:
                    log("SM_Prop_Bank niet gevonden: bank van blokken (eerst import_assets.py --filter SM_Prop_)")
            else:
                if not anvil:
                    log("SM_Prop_Aambeeld niet gevonden (eerst import_assets.py --filter SM_Prop_)")
                    continue
                a = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), rot)
                a.static_mesh_component.set_static_mesh(anvil)
                # geen gat in de navmesh: de smid moet op 50 cm van het midden kunnen staan (2026-11-20)
                a.static_mesh_component.set_editor_property("can_ever_affect_navigation", False)
                # niet op het blok kunnen stappen (2026-11-27, "de smid vliegt": hij liep er tegenaan en stapte erop)
                a.static_mesh_component.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO)
            a.set_actor_label(f"{LABEL}{kind.capitalize()}_{i}")
            a.set_folder_path("NPC/Meubels")
            nf += 1
    nw = 0
    for i, (kind, x, y, z, yaw) in enumerate(WARMTE):
        mesh = unreal.load_asset(f"{PROPS}/SM_Prop_{kind.capitalize()}")
        if not mesh:
            log(f"SM_Prop_{kind.capitalize()} niet gevonden (eerst import_assets.py --filter SM_Prop_)")
            continue
        a = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        a.static_mesh_component.set_static_mesh(mesh)
        a.static_mesh_component.set_editor_property("can_ever_affect_navigation", False)
        a.set_editor_property("tags", [unreal.Name("EW_Warmte")])
        a.set_actor_label(f"{LABEL}Warmte_{kind}_{i}")
        a.set_folder_path("NPC/Warmte")
        if kind == "vuurkorf":                                   # vuurlicht net boven de korf (zoals setup_hattem_lights.py)
            fl = actors_ss.spawn_actor_from_class(unreal.EWFireLight, unreal.Vector(x, y, z + 110.0))
            light = fl.get_editor_property("light")
            for prop, val in (("base_intensity", 12.0), ("flicker_amount", 0.25), ("jitter_cm", 3.0),
                              ("attenuation_radius", 900.0), ("cast_shadows", False),
                              ("light_color", unreal.Color(r=255, g=142, b=40, a=255))):
                light.set_editor_property(prop, val)
            fl.set_actor_label(f"{LABEL}Warmte_vuurlicht_{i}")
            fl.set_folder_path("NPC/Warmte")
        nw += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("LET OP: draai nu setup_church_inside.py, setup_outer_bridge_via.py en setup_church_mass.py (kerkplekken, brug, zondagsmis)")
    log(f"{key}: {nf} meubels (banken, aambeeld), {nw} warmtebronnen (vuurkorf, voetstoof)")
    log(f"{key}: {n} NPC's geplaatst, navmesh-volume gezet, {len(old)} oude verwijderd (uiterlijken: {names})")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"fout: {e}")
    raise
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
