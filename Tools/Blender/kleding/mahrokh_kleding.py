"""Kleding voor Mahrokh (tien versies, 2026-12-03). Bouwt op het MetaHuman-lichaam (f_med_nrw_body, uit
Tools/Unreal/mahrokh_basis.py) kleding die met hetzelfde skelet (metahuman_base_skel) meebeweegt.

  blender -b --factory-startup -P Tools/Blender/kleding/mahrokh_kleding.py [-- --wie golnar]

v02: mantel = (1) bovenstuk: een schil van het lichaam zelf (romp en armen tot de pols), 1,2 cm naar buiten, zodat de
huidgewichten al kloppen; (2) rok: ringen van de taille tot net boven de enkel, wijder naar onderen. Rokgewichten: vooral
het bekken, hoogstens 55 % de benen (anders splijt de rok bij het lopen in twee pijpen).
Uitvoer: Art/Export/Kleding/SK_Mahrokh_Mantel.fbx (getallen in cm, geen schaal; Unreal importeert met 1) en
Art/Blender/Kleding/Mahrokh.blend. Lichaam: voorkant -Y, links +X, A-houding.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[3]
BODY = REPO / "Art/Export/Kleding/f_med_nrw_body.fbx"
OUT = REPO / "Art/Export/Kleding"
# bewoners v02 (2026-12-03): zelfde gereedschap voor meer vrouwen op het Ada-lichaam; kies met -- --wie <naam>
PERSONEN = {
    # ronde 9: lint om de doek (#13, vierkante doek op de kruin met band), slot Borduur
    # ronde 10 (R5/R12, regisseur v11: "vrouwendoek leest als nonnenkap"): doek_open (geen kap), lint smaller (1,6 cm);
    # (R3) sjerp plat en smaller zoals de mannen (7,5 -> 6 cm, kleinere knoop); (R1/R13) romp_plat ook voor Mahrokh
    # ronde 13 (R5/R12, regisseur v14: "Europese muts"): vallend = doek als lap tot de nek, zonder band (#14)
    "mahrokh": dict(N="Mahrokh", vuil=0.35, vallend=dict(), doekband=dict(borduur=True, breed=0.009),
                    sjerp=dict(breed=0.060, lagen=2), knoop_maat=dict(slip=(0.24, 0.19), breed=(0.042, 0.036)),
                    plat=dict(k_min=0.10, k_borst=0.45, vrij=0.008, plooi=0.006, oksel=True, lijf=True, lijf_vrij=0.012,
                              rug=0.40, rug_vrij=0.006, rug_plooi=1.2), mantel=(0.10, 0.012, 0.010), linnen=(0.78, 0.75, 0.66), doek=None,
                    borduur=True, randen=True, knoop=True, sleutels=True, lijfje=None,
                    # ronde 8 (R13, regisseur v09: "ballonmouw"): mouw 44 -> 37 cm, taps naar 27 cm, vanaf 20 %
                    # (proef: mouw 37 cm in het patroon liet de mouw in de simulatie instorten, rek 466 %; nu ná de
                    # simulatie: bovenarm 85 %, pols 28/44)
                    pas=dict(mouw_pols=0.28, taps_van=0.15, taps_boven=0.85)),
    # Golnar (34, weefster): indigo jurk, oker lijfje, lichte hoofddoek, oker sjerp; geen borduursel of sleutels
    # bewoners v03: mannen op Taro's lichaam (zelfde skelet, langer); kleding in vrouwenmaat gebouwd en teruggerekend
    "yadgar": dict(N="Yadgar", basis="taro", mantel=(0.02, 0.03, 0.09), linnen=(0.70, 0.67, 0.60), doek=(0.80, 0.78, 0.72),
                   borduur=False, randen=False, knoop=True, sleutels=False, lijfje=None, hoofd="tulband",
                   # ronde 9 (R11: "vijf mannen dezelfde witte rol"): Yadgar middelmaat, zoals hij was
                   tulband=dict(slagen=6, hoogte=0.095, bol=0.012, kantel=0.020, kap_hoog=0.035, schuin=0.030, boll=0.001, lip=0.004, tuck=0.006), kap=(0.03, 0.04, 0.09),
                   vuil=0.6, schoen=dict(soort="schoen", top=0.15, leer=(0.03, 0.02, 0.015)),
                   pas=dict(overslag=dict(soort="kruis", diep=0.17)),
                   # ronde 10 (R1/R13/R3, regisseur v11: "romp opgeblazen, schouders blokkig; sjerp dikke witte rol"):
                   # romp_plat als Kamran (ronde 9), sjerp en knoop als Jalal
                   plat=dict(k_min=0.04, k_borst=0.25, vrij=0.006, plooi=0.008, oksel=True, lijf=True, lijf_vrij=0.010,
                             schouder=dict(k=0.10, straal=0.14, glad=8), rug=0.45, rug_plooi=2.2, rug_vrij=0.009,
                             rug_lijf=False, rug_glad=6, rug_drapeer=0.018,   # ronde 13 (R1/R13/R2)
                             taille=0.004),   # ronde 12 (R1/R13: rug breed, geen taille)
                   sjerp=dict(breed=0.062, lagen=2), knoop_maat=dict(slip=(0.24, 0.19), breed=(0.042, 0.036))),
    # ronde 11 (R1/R13, regisseur v12: "Golnar bolle romp en bovenarmen"): romp_plat en nauwe mouw zoals Mahrokh
    "golnar": dict(N="Golnar", vuil=0.45, vallend=dict(z_nek=(1.398, 1.360), plooi=0.010), doekband=dict(breed=0.011),
                   plat=dict(k_min=0.10, k_borst=0.40, vrij=0.007, plooi=0.006, oksel=True, lijf=True, lijf_vrij=0.011,
                             schouder=dict(k=0.15, straal=0.12, glad=8)),   # ronde 13 (R13: "bolle bovenarm")
                   pas=dict(mouw_pols=0.28, taps_van=0.12, taps_boven=0.76), lijfje_af=0.004, mantel=(0.025, 0.035, 0.11), linnen=(0.42, 0.26, 0.06), doek=(0.66, 0.60, 0.48),
                   borduur=False, randen=False, knoop=True, sleutels=False, lijfje=(0.40, 0.25, 0.05)),
    # ronde 3 (2026-12-04): de vijf andere mannen (Taro, --stof --patroon), keuzes uit docs/lookdev/bewoners_versies.
    # Nieuwe sleutels: zoom (onderkant rok, vrouwenmaat; standaard SKIRT_BOT = enkel), wijd (klokrok), gordel
    # ("sjerp" = slot Linnen, "riem" = slot Riem, "touw" = slot Touw), hoofd ("tulband"/"muts", slot Doek) met
    # tulband/muts = dict(...) maten, broek (kleur; wijde broek uit Taro's spijkerbroek, slot Broek: Taro's lichaam
    # heeft geen benen), streep (slot Streep), bont (slot Bont, mouwranden), stof (tuniek, zoals patroon.STOFFEN).
    # Ronde 4: schoen = dict(soort "laars"/"schoen", top (m, eigen maat), schuin, punt, leer) -> SK_<N>_Schoenen
    # (slots Leer en Zool) voor het onderdeel Feet in plaats van Taro's sneakers; muts soort "vilt" (vilten_muts).
    # Ronde 5: tulband = dict(...) maten van tulband_wikkel (slagen, hoogte, bol, kantel, kap_hoog, staart, ...),
    # kap (kleur kalotje, slot Kap), vuil (0..1, slijtage als vertexkleur), doekband (band om de hoofddoek, vrouwen).
    "hovsep": dict(N="Hovsep", vuil=0.8, basis="taro", mantel=(0.09, 0.048, 0.022), linnen=(0.70, 0.67, 0.60), doek=(0.035, 0.028, 0.024),
                   borduur=False, randen=False, knoop=False, sleutels=False, lijfje=None, hoofd="muts",
                   muts=dict(soort="arakhchi"), hemd=(0.30, 0.17, 0.08),     # ronde 7: arakhchi (#11), arkhalugh
                   rand=(0.32, 0.08, 0.05),                    # ronde 8: geborduurde band van de arakhchi (slot Rand)
                   pas=dict(overslag=dict(soort="open", diep=0.34, onder=0.015)),  # chukha voor open (#11)
                   plat=dict(k_min=0.05, k_borst=0.30, vrij=0.007, plooi=0.008, oksel=True, lijf=True, lijf_vrij=0.010,
                             schouder=None, rug_drapeer=0.0),   # ronde 9: "volle romp"; ronde 11: geen schouder_rond (hemd stak door)
                   gordel="riem", riem=(0.045, 0.024, 0.012),
                   zoom=0.27, wijd=1.5, broek=(0.055, 0.045, 0.035), broek_wijd=0.006,
                   schoen=dict(soort="laars", top=0.33, schuin=0.12, leer=(0.06, 0.035, 0.018))),
    # ronde 8 (R11/R12, moodboard #8/#10, regisseur v09: "Kamran leest Europees, lijkt op Hovsep"): drijver/knecht:
    # korte nauwe jas met overslag tot de knie (smalle rok, wijd 1,35 -> 1,12), smalle donkere broek eronder,
    # doekgordel, kleine tulband om een donker kalotje dat boven uitsteekt, zachte laarsjes; donker meekraprood
    # (Met #8: korte rode jas) i.p.v. beige (Hovsep: bruine open chukha, arakhchi)
    "kamran": dict(N="Kamran", vuil=0.9, stof_vlek=True, basis="taro", mantel=(0.20, 0.055, 0.035), linnen=(0.70, 0.67, 0.60), doek=(0.72, 0.68, 0.58),
                   borduur=False, randen=False, knoop=True, sleutels=False, lijfje=None, hoofd="tulband",
                   # ronde 9 (regisseur v10: "kalotje niet te zien"): klein en laag (4 slagen, 5,5 cm), kalotje
                   # 6 cm boven de rand, nauwelijks ingerold
                   tulband=dict(slagen=4, hoogte=0.066, bol=0.004, kantel=0.020, kap_hoog=0.052, breed=0.036,
                                laag=0.0055, plooi=0.0020, boll=0.001, onder=1.505, kap_rib=8, inrol=0.005, schuin=0.030,
                                lip=0.005, tuck=0.007, kruis_top=True),   # ronde 13 (R5): kruisende slagen ook boven
                   # ronde 9 (R1/R13, regisseur v10: "brede doos, oksel ruim"): romp strakker op het lijf, diepere
                   # trekplooien van de schouders naar de knoop
                   plat=dict(k_min=0.04, k_borst=0.25, vrij=0.006, plooi=0.008, oksel=True, lijf=True, lijf_vrij=0.010,
                             schouder=dict(k=0.10, straal=0.14, glad=8), rug=0.45, rug_plooi=2.2, rug_vrij=0.009,
                             rug_lijf=False, rug_glad=6, rug_drapeer=0.018,   # ronde 13 (R1/R13/R2)
                             taille=0.004),   # ronde 12 (R1/R13)
                   kap=(0.06, 0.045, 0.035), gordel="sjerp",
                   sjerp=dict(breed=0.065, lagen=2), knoop_maat=dict(slip=(0.24, 0.19), breed=(0.045, 0.038)),
                   pas=dict(overslag=dict(soort="kruis", diep=0.15)),
                   zoom=0.47, wijd=1.12, broek=(0.10, 0.085, 0.07), broek_wijd=0.010,
                   stof=dict(mass=0.25, tension=40.0, shear=20.0, bending=2.0, air=1.0),
                   schoen=dict(soort="laars", top=0.22, schuin=0.08, leer=(0.20, 0.13, 0.07))),
    "salim": dict(N="Salim", stof_vlek=True, basis="taro", mantel=(0.62, 0.57, 0.46), linnen=(0.22, 0.13, 0.06), doek=(0.80, 0.78, 0.72),
                  borduur=False, randen=False, knoop=True, sleutels=False, lijfje=None, hoofd="tulband",
                  # ronde 9 (R11): laag en breed (5 losse slagen, 7,8 cm), lange losse staart over de schouder
                  stofband=0.17,                     # ronde 12 (R9: reiziger, hoge stofband); ronde 13: 12 -> 17 cm
                  tulband=dict(slagen=5, hoogte=0.092, bol=0.008, kantel=0.018, onder=1.495, laag=0.0075, breed=0.052,
                               plooi=0.0022, staart=dict(lang=0.21, breed=0.075, hoek=0.35), schuin=0.034, boll=0.001,
                               lip=0.005, tuck=0.007, kruis_top=True),   # ronde 13 (R5: "platte schotel"): minder bol, hoger kap=(0.20, 0.11, 0.05), vuil=1.0,
                  streep=(0.30, 0.22, 0.13), schoen=dict(soort="schoen", top=0.15, leer=(0.10, 0.045, 0.02)),
                  pas=dict(overslag=dict(soort="kruis", diep=0.16))),
    "ahmed": dict(N="Ahmed", basis="taro", mantel=(0.05, 0.15, 0.025), linnen=(0.50, 0.32, 0.04), doek=(0.82, 0.80, 0.74),
                  borduur=False, randen=False, knoop=True, sleutels=False, lijfje=None, hoofd="tulband",
                  tulband=dict(slagen=8, hoogte=0.15, bol=0.014, kantel=0.022, laag=0.005, breed=0.060, kap_hoog=0.05,
                               kap_rib=12, kap_punt=0.008, schuin=0.032, boll=0.001, lip=0.005, tuck=0.008,
                               kruis_top=True),   # ronde 13 (R5: "gladde koker"): schuine kruisende slagen kap=(0.22, 0.02, 0.02), vuil=0.10, tuniek_tot=0.935,
                  # ronde 8: slot Bont = mouwband van contrasterende zijde (bontrand geschrapt, geen bron; regisseur v09)
                  bont=(0.36, 0.07, 0.05), bont_dik=0.0022,
                  schoen=dict(soort="laars", top=0.30, schuin=0.12, punt=0.022, leer=(0.42, 0.26, 0.05)),
                  sjerp=dict(breed=0.08, lagen=3), pas=dict(overslag=dict(soort="kruis", diep=0.18))),
    "jalal": dict(N="Jalal", stof_vlek=True, basis="taro", mantel=(0.13, 0.19, 0.30), linnen=(0.70, 0.67, 0.60), doek=(0.58, 0.57, 0.53),
                  borduur=False, randen=False, knoop=True, sleutels=False, lijfje=None, hoofd="tulband",
                  # ronde 7 (R5, "platte dikke kussenring"): meer en lossere slagen, sterker gekanteld, plooien,
                  # kalotje steekt boven uit (zoals de drijvers op #8/#10)
                  # ronde 9 (R11): klein en strak (5 slagen, 6,8 cm, dicht op het hoofd)
                  tulband=dict(slagen=5, hoogte=0.076, bol=0.002, kantel=0.014, kap_hoog=0.038, breed=0.036,
                               laag=0.0045, plooi=0.0015, boll=0.001, schuin=0.032, lip=0.005, tuck=0.007,
                               kruis_top=True),   # ronde 13 (R5)
                  kap=(0.40, 0.34, 0.24), vuil=0.9, gordel="sjerp",
                  plat=dict(k_min=0.04, k_borst=0.25, vrij=0.006, plooi=0.008, oksel=True, lijf=True, lijf_vrij=0.010,
                            schouder=dict(k=0.10, straal=0.14, glad=8), rug=0.45, rug_plooi=2.2, rug_vrij=0.009,
                            rug_lijf=False, rug_glad=6, rug_drapeer=0.018,   # ronde 13 (R1/R13/R2)
                            taille=0.004),   # ronde 12 (R1/R13)
                  sjerp=dict(breed=0.062, lagen=2), knoop_maat=dict(slip=(0.22, 0.17), breed=(0.042, 0.036)),
                  pas=dict(overslag=dict(soort="kruis", diep=0.15)),
                  zoom=0.45, wijd=1.35, broek=(0.58, 0.56, 0.50), broek_wijd=0.022,
                  schoen=dict(soort="schoen", top=0.15, leer=(0.07, 0.045, 0.025))),
}
_A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
WIE = _A[_A.index("--wie") + 1] if "--wie" in _A else "mahrokh"
# speeltest 2026-12-03 ("kleding als klei, niet als textiel"): rok met stofsimulatie laten vallen (-- --stof)
STOF = "--stof" in _A
STOF_WIJD = 1.8             # klokrok: zoom zoveel wijder dan de gewone rok, de zwaartekracht maakt er plooien van
P = PERSONEN[WIE]
N = P["N"]
BASIS = P.get("basis", "ada")
MAN_HOOFD = P.get("hoofd") in ("tulband", "muts")     # geen hoofddoek: hals en schouders van het bovenstuk blijven
GORDEL = P.get("gordel", "sjerp")
SCHOEN = P.get("schoen")                               # ronde 4: eigen schoenen/laarzen (onderdeel Feet)
GORDEL_MAT = {"sjerp": "Linnen", "riem": "Riem", "touw": "Touw"}[GORDEL]
BRONNEN = {"ada": ("f_med_nrw_body", "f_med_nrw_shirt", "f_med_nrw_slacks", "ada_face"),
           "taro": ("taro_body", "taro_top", "taro_bottom", "taro_face")}[BASIS]
# hoogte van Taro (z, m) <-> vrouwenmaat (Ada) langs de botten: voet, kuit, bekken, borst, hals, hoofd, kruin
_ANKERS = {"ada": [(0.0, 0.0), (0.072, 0.072), (0.438, 0.438), (0.871, 0.871), (1.226, 1.226), (1.33, 1.33),
                   (1.434, 1.434), (1.70, 1.70)],
           "taro": [(0.0, 0.0), (0.079, 0.072), (0.479, 0.438), (0.914, 0.871), (1.341, 1.226), (1.458, 1.33),
                    (1.558, 1.434), (1.85, 1.70)]}[BASIS]


def _lin(z, paren):
    for (a0, b0), (a1, b1) in zip(paren, paren[1:]):
        if z <= a1 or (a1, b1) == paren[-1]:
            return b0 + (z - a0) * (b1 - b0) / (a1 - a0)
    return z


def naar_vrouw(z):
    """Hoogte van het eigen lichaam -> vrouwenmaat (alle vaste maten in dit script zijn in Ada-maat)."""
    return _lin(z, _ANKERS)


def terug(z):
    return _lin(z, [(b, a) for a, b in _ANKERS])
BLEND = REPO / f"Art/Blender/Kleding/{N}{'_stof' if STOF else ''}.blend"
UV = "DiffuseUV"

SHELL_MIN_Z = 0.80          # onderkant bovenstuk (onder de taille, de rok valt eroverheen)
NECK_MAX_Z = 1.335          # halslijn (kraag van de blouse eraf)
OFFSET = 0.008              # schil naar buiten over de blouse (m)
SKIRT_TOP, SKIRT_BOT = 0.98, 0.07
BAND = (0.097, 0.204)       # v06: geborduurde band boven de zoom (hoogte in m, op ringgrenzen)
HAND_GROUPS = ("hand_", "thumb_", "index_", "middle_", "ring_", "pinky_")


def load_body():
    """Lichaam (volledig skelet) + blouse en broek van Ada (vorm van romp, armen en benen; het lichaam zelf is
    bijgesneden). Eén armature (die van het lichaam); de andere twee weg, de meshes eraan gehangen."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meshes = {}
    arm = None
    for naam in BRONNEN[:3]:
        voor = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(BODY.parent / f"{naam}.fbx"))
        nieuw = [o for o in bpy.data.objects if o not in voor]
        a = next(o for o in nieuw if o.type == "ARMATURE")
        m = next(o for o in nieuw if o.type == "MESH")
        for o in [o for o in nieuw if o.type == "EMPTY"]:     # schaal-leeg van de export (0,01): weg, wereldmaat houden
            for c in o.children:
                mw = c.matrix_world.copy()
                c.parent = None
                c.matrix_world = mw
            bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        for o in (a, m):
            for x in bpy.data.objects:
                x.select_set(False)
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if arm is None:
            arm = a
        else:
            # v09: blouse/broek hebben eigen botten die het lichaam niet heeft (bewegen in het spel niet mee: de mouw
            # rekte uit naar de schouder). Gewichten naar de dichtstbijzijnde voorouder die het lichaam wel heeft.
            bekend = set(arm.data.bones.keys())
            naar = {}
            for b in a.data.bones:
                if b.name in bekend:
                    continue
                q = b.parent
                while q is not None and q.name not in bekend:
                    q = q.parent
                naar[b.name] = q.name if q else "pelvis"
            for g in list(m.vertex_groups):
                if g.name in naar:
                    doel = m.vertex_groups.get(naar[g.name]) or m.vertex_groups.new(name=naar[g.name])
                    for v in m.data.vertices:
                        for vg in v.groups:
                            if vg.group == g.index and vg.weight > 0:
                                doel.add([v.index], vg.weight, "ADD")
                    m.vertex_groups.remove(g)
            if naar:
                print(f"BOTTEN: {naam}: {len(naar)} eigen botten omgezet, bv. {list(naar.items())[:4]}")
            bpy.data.objects.remove(a)
        m.parent = arm
        md = m.modifiers.get("Armature") or m.modifiers.new("Armature", "ARMATURE")
        md.object = arm
        meshes[naam] = m
    if BASIS != "ada":                                # vormen naar vrouwenmaat (zie naar_vrouw); armature blijft
        for m in meshes.values():
            for v in m.data.vertices:
                v.co.z = naar_vrouw(v.co.z)
    meshes = {k: meshes[b] for k, b in zip(("f_med_nrw_body", "f_med_nrw_shirt", "f_med_nrw_slacks"), BRONNEN[:3])}
    arm.name = "Armature"                             # Unreal slaat een knoop met deze naam over
    # echte root-bot (2026-12-03): Blender maakt van de FBX-knoop "root" het armature-object, niet een bot; zonder deze
    # bot werd het bekken de wortel en kregen alle botten in Unreal schaal 100 (kleding kromp tot een draadje).
    bpy.context.view_layer.objects.active = arm
    for x in bpy.data.objects:
        x.select_set(x == arm)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    root = eb.new("root")
    root.head, root.tail, root.roll = (0, 0, 0), (0, 0.1, 0), 0.0
    for b in eb:
        if b.parent is None and b.name != "root":
            b.parent = root
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm, meshes


def main_group(v, body):
    best, w = None, 0.0
    for g in v.groups:
        if g.weight > w:
            best, w = body.vertex_groups[g.group].name, g.weight
    return best or ""


def bovenstuk(arm, shirt, offset=None, weg_extra=None, naam="Mantel_Boven"):
    offset = OFFSET if offset is None else offset
    o = shirt.copy()
    o.data = shirt.data.copy()
    o.name = naam
    bpy.context.collection.objects.link(o)
    me = o.data
    weg = set()
    for v in me.vertices:
        if v.co.z < SHELL_MIN_Z or v.co.z > NECK_MAX_Z:     # zoom onder de taille, kraag van de blouse weg
            weg.add(v.index)
        elif not MAN_HOOFD and STOF and v.co.z > 1.22 and abs(v.co.x) < 0.30:   # stof: kap valt lager
            weg.add(v.index)
        elif not MAN_HOOFD and v.co.z > 1.29 and abs(v.co.x) < 0.22:   # v05: onder de hoofddoek
            weg.add(v.index)
        elif weg_extra and weg_extra(v, o):
            weg.add(v.index)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in weg], context="VERTS")
    # v03: knopen en zakken zijn losse eilandjes: weg; naden gladstrijken (randen houden hun vorm)
    bm.verts.ensure_lookup_table()
    gezien, eilanden = set(), []
    for v in bm.verts:
        if v.index in gezien:
            continue
        stapel, eiland = [v], []
        gezien.add(v.index)
        while stapel:
            w = stapel.pop()
            eiland.append(w)
            for e in w.link_edges:
                u = e.other_vert(w)
                if u.index not in gezien:
                    gezien.add(u.index)
                    stapel.append(u)
        eilanden.append(eiland)
    def klein(e):                                     # knoop: kleiner dan 5 cm (panden van de blouse zijn ook eilanden)
        lo = [min(v.co[i] for v in e) for i in range(3)]
        hi = [max(v.co[i] for v in e) for i in range(3)]
        return math.dist(lo, hi) < 0.05
    def boven_hals(e):                                # bewoners v03 (alleen Taro's hoodie): capuchon en koordjes,
        if BASIS == "ada":                            # en de dikke onderband (stak achter door de sjerp)
            return False
        return min(v.co.z for v in e) > 1.20 or max(v.co.z for v in e) < 0.96
    bmesh.ops.delete(bm, geom=[v for e in eilanden if klein(e) or boven_hals(e) for v in e], context="VERTS")
    if STOF and "--stof-boven" in _A:                 # losse panden aan elkaar naaien, anders vallen de mouwen eraf
        n0 = len(bm.verts)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004)
        print(f"NAAD: {n0 - len(bm.verts)} punten samengevoegd")
    binnen = [v for v in bm.verts if not v.is_boundary]
    for _ in range(30):
        bmesh.ops.smooth_vert(bm, verts=binnen, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset
    bm.to_mesh(me)
    bm.free()
    sol = o.modifiers.new("Dikte", "SOLIDIFY")
    sol.thickness = 0.004
    sol.offset = -1.0
    return o


def doorsnede(body, z, band=0.03, xmax=0.24):
    """Breedte en diepte van romp/benen op hoogte z (armen niet meegeteld); body = broek (of een lijst meshes)."""
    xs, ys = [], []
    for v in body.data.vertices:
        if abs(v.co.z - z) < band and abs(v.co.x) < xmax:
            xs.append(v.co.x)
            ys.append(v.co.y)
    if not xs:
        return 0.0, 0.0, 0.17, 0.12
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2


def rok(arm, body):
    zb = P.get("zoom", SKIRT_BOT)                    # ronde 3: korter (Hovsep halve kuit, Kamran en Jalal knie)
    wijd = P.get("wijd", STOF_WIJD)
    seg, rings = (120, int(round(70 * (SKIRT_TOP - zb) / (SKIRT_TOP - SKIRT_BOT)))) if STOF else (48, 34)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    grid = []
    hip = doorsnede(body, 0.86)
    for j in range(rings + 1):
        t = j / rings
        z = SKIRT_TOP + (zb + (0.05 if STOF else 0.0) - SKIRT_TOP) * t
        cx, cy, rx, ry = doorsnede(body, max(z, 0.55))
        if z < 0.86:                                  # onder de heup: rok valt recht en wordt wijder
            f = (0.86 - z) / (0.86 - zb)
            w = 1.0 + (wijd - 1.0) * f if STOF else 1.0
            kl = (0.86 - zb) / (0.86 - SKIRT_BOT)    # korte rok: minder uitlopend (1 bij enkellengte)
            rx = (max(rx, hip[2]) + 0.03 + 0.13 * f * kl) * w
            ry = (max(ry, hip[3]) + 0.03 + 0.11 * f * kl) * w
            cx, cy = hip[0], hip[1] - 0.01
        else:
            rx, ry = rx + 0.025, ry + 0.025
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            plooi = 0.0 if STOF else 0.012 * math.sin(a * 9) * t   # zachte plooien (bij stof: echte, uit de simulatie)
            row.append(bm.verts.new((cx + (rx + plooi) * math.cos(a), cy + (ry + plooi) * math.sin(a), z)))
        grid.append(row)
    bot = zb + (0.05 if STOF else 0.0)                # stof rekt iets uit: zoom 5 cm hoger beginnen
    zrow = [SKIRT_TOP + (bot - SKIRT_TOP) * j / rings for j in range(rings + 1)]
    band_vlakken, voor_vlakken = [], []
    for j in range(rings):
        for i in range(seg):
            k = (i + 1) % seg
            f = bm.faces.new([grid[j][i], grid[j][k], grid[j + 1][k], grid[j + 1][i]])
            zc = (zrow[j] + zrow[j + 1]) / 2
            if abs(math.degrees(2 * math.pi * (i + 0.5) / seg) - 270.0) < 7.6 and zc > BAND[1]:
                voor_vlakken.append(len(bm.faces) - 1)
            if BAND[0] <= zc <= BAND[1]:              # v06: geborduurde band: eigen materiaal, UV v = 0..1 over de band
                band_vlakken.append(len(bm.faces) - 1)
                f.material_index = 1
                for loop, (u, zz) in zip(f.loops, ((i, zrow[j]), (i + 1, zrow[j]), (i + 1, zrow[j + 1]), (i, zrow[j + 1]))):
                    loop[uv].uv = (u / seg, (zz - BAND[0]) / (BAND[1] - BAND[0]))
                continue
            for loop, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (u / seg * 2.0, 1.0 - v / rings * 2.0)
    bm.normal_update()
    for f in bm.faces:                                # normalen naar buiten, glad belicht
        f.smooth = True
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, c.y, 0))) < 0:
            f.normal_flip()
    bm.faces.index_update()
    me = bpy.data.meshes.new("Mantel_Rok")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Mantel_Rok", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    o["band_vlakken"] = band_vlakken                 # vóór de stofsimulatie vastgelegd (daarna verschuiven de hoogtes)
    o["voor_vlakken"] = voor_vlakken
    o["n_vlakken"] = len(me.polygons)                # dikte (solidify) zet daarna een tweede laag en randen erachter
    groups = {n: o.vertex_groups.new(name=n) for n in ("pelvis", "thigh_l", "thigh_r", "calf_l", "calf_r", "spine_01")}
    for v in me.vertices:
        z, x = v.co.z, v.co.x
        if z > 0.90:
            groups["spine_01"].add([v.index], min(1.0, (z - 0.90) / 0.08), "REPLACE")
            groups["pelvis"].add([v.index], 1.0 - min(1.0, (z - 0.90) / 0.08), "REPLACE")
            continue
        # v09 (looptest): onderaan volgt de rok de benen sterker (was max 55 %): het achterste been kwam bij een
        # grote stap met kuit en schoen achter de rok uit. Bovenaan blijft het bekken leidend (geen broekspijpen).
        leg = min(0.78, max(0.0, (0.88 - z) / 0.55))
        if zb > 0.30:                                 # ronde 6 (looptest): korte tuniek (knie) volgt de bovenbenen
            leg = min(0.92, max(0.0, (0.90 - z) / 0.25))   # bijna helemaal (bukken: dij kwam eruit)
        s = min(1.0, max(0.0, 0.5 + x / 0.12))          # 1 = links (+X)
        calf = min(0.65, max(0.0, (0.50 - z) / 0.35))
        groups["pelvis"].add([v.index], 1.0 - leg, "REPLACE")
        for side, sw in (("l", s), ("r", 1.0 - s)):
            if sw > 0.0:
                groups[f"thigh_{side}"].add([v.index], leg * sw * (1.0 - calf), "REPLACE")
                groups[f"calf_{side}"].add([v.index], leg * sw * calf, "REPLACE")
    sol = o.modifiers.new("Dikte", "SOLIDIFY")
    sol.thickness = 0.0025                            # ronde 12 (R3: "dikke rolranden aan de zoomhoeken"): 4 -> 2,5 mm
    return o


def zoom_fijn(o, hoogte=0.20, glad=3, seg=120):
    """Ronde 10 (R2/R9, regisseur v11: "trapjes/blokken op Hovseps zoom, lichtzigzag op Golnars zoom; op 1 m geen
    stof"): de gevallen rok heeft aan de zoom vakjes van ~2,5 cm breed (120 kolommen om een wijde zoom): plooien van
    één vakje gaven trapjes en een grove stofband. Na de simulatie: onderste `hoogte` Taubin-gestreken (zoomrand langs
    zichzelf), dan één keer onderverdeeld (vakjes ~1,2 cm, glad) en nog eens licht gestreken. Vlakgegevens van de rok
    (borduurband, voorband, kolom voor strepen) gaan mee via het oorspronkelijke vlaknummer."""
    me = o.data
    band, voor = set(o.get("band_vlakken", [])), set(o.get("voor_vlakken", []))
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.faces.layers.int.new("rok_i")
    for f in bm.faces:
        f[lay] = f.index
    zmin = min(v.co.z for v in bm.verts)
    zt = zmin + hoogte

    def strijk(keer, lam_=(0.5, -0.53)):
        # ronde 11: zachter uitlopend (was 60-100 % van de hoogte: zichtbare knik in de plooien op de grens)
        w = {v: 1.0 - _glad((v.co.z - zmin - 0.25 * hoogte) / (0.75 * hoogte)) for v in bm.verts if v.co.z < zt}
        for _ in range(keer):
            for lam in lam_:
                nieuw = {}
                for v, f in w.items():
                    nb = [e.other_vert(v).co for e in v.link_edges if (e.is_boundary or not v.is_boundary)]
                    if len(nb) >= 2:
                        nieuw[v] = v.co + (sum(nb, Vector()) / len(nb) - v.co) * lam * f
                for v, q in nieuw.items():
                    v.co = q
    n_vouw0 = _ontvouw(bm)                            # ronde 11: dichtgeklapte plooien eerst open
    strijk(glad)
    bm.normal_update()
    ribben = [e for e in bm.edges if e.verts[0].co.z < zt and e.verts[1].co.z < zt]
    # ronde 11 (regisseur v12: "zwart gat in Golnars zoom, donker blokje bij Mahrokh, lichtstrepen"): onderverdelen
    # zonder `smooth` (die tilde de nieuwe punten van het oude vlak: zichtbare lichtrand op de grens) en de
    # vijfhoeken op de grens (één gedeelde rib onderverdeeld) in driehoeken: geen niet-vlakke n-gons in de FBX
    bmesh.ops.subdivide_edges(bm, edges=ribben, cuts=1, use_grid_fill=True, smooth=0.0)
    ngon = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=ngon, quad_method="BEAUTY", ngon_method="BEAUTY")
    strijk(1)
    n_vouw = _ontvouw(bm)
    bm.faces.ensure_lookup_table()
    nb_, nv_, kol = [], [], []
    for f in bm.faces:
        i = f[lay]
        if i in band:
            nb_.append(f.index)
        if i in voor:
            nv_.append(f.index)
        kol.append(i % seg)
        f.smooth = True
    bm.faces.layers.int.remove(lay)
    n0 = len(me.polygons)
    bm.to_mesh(me)
    bm.free()
    o["band_vlakken"], o["voor_vlakken"], o["kolom"] = nb_, nv_, kol
    o["n_vlakken"] = len(me.polygons)
    print(f"ZOOM fijn: onderste {hoogte * 100:.0f} cm gestreken en onderverdeeld, vlakken {n0} -> {len(me.polygons)}, "
          f"{len(me.vertices)} punten, {len(ngon)} vijfhoeken -> driehoeken, knikvlakken over na strijken {n_vouw0}, na onderverdelen {n_vouw}")


def _ontvouw(bm, drempel=-0.2, ringen=2, ronden=8):
    """Ronde 11 (regisseur v12: "zwart gat in Golnars zoom"): waar de gevallen stof een plooi helemaal dichtklapt
    (buurvlakken met tegengestelde normaal, rib als vouwlijn) geeft de dikte (4 mm) een binnenstebuiten vouw: in het
    spel een zwarte spleet. Zulke plekken (+ `ringen` ringen buren) Laplace-strijken tot er geen meer zijn. Geeft het
    aantal knikvlakken (vóór de laatste ronde)."""
    def knikken():
        bm.normal_update()
        return {f for f in bm.faces for e in f.edges for g in e.link_faces
                if g is not f and f.normal.dot(g.normal) < drempel}
    k = knikken()
    n0 = len(k)
    for _ in range(ronden):
        if not k:
            break
        vs = {v for f in k for v in f.verts}
        for _r in range(ringen):
            vs |= {e.other_vert(v) for v in list(vs) for e in v.link_edges}
        vs = [v for v in vs if not v.is_boundary]     # zoomrand blijft (wordt apart langs zichzelf gestreken)
        bmesh.ops.smooth_vert(bm, verts=vs, factor=0.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bmesh.ops.smooth_vert(bm, verts=vs, factor=0.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        k = knikken()
    print(f"ONTVOUW: knikvlakken {n0} -> {len(k)}")
    return len(k)


def ring_mesh(naam, arm, rings, seg, straal, smooth=True):
    """Buis van ringen: rings = lijst z-waarden, straal(z, a) -> (x, y). Normalen naar buiten."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    grid = [[bm.verts.new((*straal(z, 2 * math.pi * i / seg), z)) for i in range(seg)] for z in rings]
    for j in range(len(rings) - 1):
        for i in range(seg):
            k = (i + 1) % seg
            f = bm.faces.new([grid[j][i], grid[j][k], grid[j + 1][k], grid[j + 1][i]])
            f.smooth = smooth
            for loop, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (u / seg * 2.0, 1.0 - v / len(rings))
    me = bpy.data.meshes.new(naam)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(naam, me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    return o


def sjerp(arm, body, boven=None, soort="sjerp", onder=None):
    """Witte sjerp om de taille (v03, conceptbeeld): dekt ook de overgang van bovenstuk naar rok. boven: bij Taro ook
    om het bovenstuk heen (zijn hoodie is bij de taille breder dan de broek en stak achter door de sjerp).
    Ronde 3: soort "riem" (leren riem, 3,75 cm) of "touw" (gedraaid touw, 1,6 cm, rond profiel)."""
    if soort == "riem":
        zs = [0.935 + 0.0125 * k for k in range(4)]
    elif soort == "touw":
        zs = [0.945 + 0.004 * k for k in range(5)]
    else:
        zs = [0.915 + 0.0125 * k for k in range(7)]    # v04: 7,5 cm breed (was 12,5)

    def straal(z, a):
        cx, cy, rx, ry = doorsnede(body, min(z, 0.95))
        if boven is not None:
            bx, by, brx, bry = doorsnede(boven, z, band=0.02)
            rx, ry = max(rx, brx - 0.01), max(ry, bry - 0.01)
        d = 0.029                                       # net over de rok (+0,025)
        if soort == "touw":                             # rond profiel + draaiing (strengen)
            t = (z - zs[0]) / (zs[-1] - zs[0])
            d += 0.006 * math.sin(math.pi * t) + 0.0015 * math.sin(a * 40 + t * 2 * math.pi)
        elif soort == "riem":
            d += 0.002
        return cx + (rx + d) * math.cos(a), cy + (ry + d) * math.sin(a)
    grond = None
    if soort != "sjerp" and (boven is not None or onder is not None):   # ronde 9: riem/touw óp de stof (was +3,1 cm)
        cx0, cy0, _, _ = doorsnede(body, 0.93)
        grond = _ondergrond([x for x in (boven, onder) if x is not None], cx0, cy0)
        oud_straal = straal

        def straal(z, a):
            r = grond(z, a)
            if r is None:
                return oud_straal(z, a)
            d = 0.004 if soort == "riem" else 0.006 + 0.003 * math.sin(math.pi * (z - zs[0]) / (zs[-1] - zs[0]))
            return cx0 + (r + d) * math.cos(a), cy0 + (r + d) * math.sin(a)
    if soort == "sjerp":                                # ronde 7 (R2/R3): gevouwen doek in lagen, geen buis/strook
        o = sjerp_gevouwen(arm, body, boven, onder=onder, **(P.get("sjerp") or {}))
    else:
        o = ring_mesh("Sjerp", arm, zs, 96 if soort == "touw" else 48, straal)
    g1, g2 = o.vertex_groups.new(name="pelvis"), o.vertex_groups.new(name="spine_01")
    for v in o.data.vertices:
        t = min(1.0, max(0.0, (v.co.z - 0.90) / 0.12))
        g1.add([v.index], 1.0 - t, "REPLACE")
        g2.add([v.index], t, "REPLACE")
    sol = o.modifiers.new("Dikte", "SOLIDIFY")
    # ronde 5 (volgcamera: Mahrokhs witte sjerp las als een dikke buis): 6 -> 2,5 mm, stof in plaats van een rol
    sol.thickness = 0.002 if soort == "sjerp" else 0.006   # ronde 9: 2,5 -> 2 mm (dunne stofrand)
    return o


def sjerp_onder(band, objs, ruimte=0.005):
    """Ronde 11 (regisseur v12: "donkere vlekken op de sjerpen lezen als gaten"): achter stak de mantel (rok-top en
    onderkant van de tuniek) op een paar plekken net door de onderste slag van de sjerp (al zo in v11/v12, ook in
    rust). Elk punt van `objs` dat binnen de hoogte van de band ligt en er van buiten doorheen steekt of er minder dan
    dikte + `ruimte` onder ligt, gaat langs de straal naar binnen (onder de band, onzichtbaar). Rusthouding,
    vrouwenmaat; de band zelf blijft waar hij is."""
    from mathutils.bvhtree import BVHTree
    dik = band.modifiers["Dikte"].thickness if band.modifiers.get("Dikte") else 0.002
    bvh = BVHTree.FromPolygons([v.co for v in band.data.vertices], [tuple(p.vertices) for p in band.data.polygons])
    zs = [v.co.z for v in band.data.vertices]
    z0, z1 = min(zs), max(zs)
    cx = sum(v.co.x for v in band.data.vertices) / len(zs)
    cy = sum(v.co.y for v in band.data.vertices) / len(zs)
    n_tot = 0
    for o in objs:
        n = 0
        for v in o.data.vertices:
            p = v.co
            if not (z0 - 0.026 < p.z < z1 + 0.002):
                continue
            d = Vector((p.x - cx, p.y - cy, 0.0))
            if d.length < 1e-4:
                continue
            d.normalize()
            # vanaf de as naar buiten: eerste raakpunt = binnenste slag van de band op deze richting; net onder de
            # (golvende) onderrand ook 0,8-2,4 cm hoger kijken: anders steken vlakken van daar schuin door de band
            hit = None
            for dz in (0.0, 0.008, 0.016, 0.024):
                hit, _, _, _ = bvh.ray_cast(Vector((cx, cy, p.z + dz)), d, 0.6)
                if hit is not None:
                    break
            if hit is None:
                continue
            rb = (hit - Vector((cx, cy, hit.z))).dot(d)
            r = (p - Vector((cx, cy, p.z))).dot(d)
            rmax = rb - dik - ruimte
            if rmax < r < rmax + 0.03:                 # alleen doorsteek (mouwen naast de taille: verder weg)
                v.co = p - d * (r - rmax)
                n += 1
        o.data.update()
        n_tot += n
        print(f"SJERP-ONDER {o.name}: {n} punten onder de band gelegd")
    return n_tot


def sjerp_na(mantel, mat_sjerp, z0, z1, ruimte=0.004):
    """Ronde 11: controle ná het samenvoegen (alle lagen hun dikte, vrouwenmaat): elk punt dat niet van de sjerp is
    (mantel, hemd, broek) en binnen z0..z1 tot 3 cm buiten de binnenkant van de sjerp ligt, gaat langs de straal tot
    `ruimte` onder de binnenste sjerplaag. (sjerp_onder alleen liet achter nog strookjes mantel door de band zien.)"""
    from mathutils.bvhtree import BVHTree
    me = mantel.data
    vs = [v.co.copy() for v in me.vertices]
    sj = [p for p in me.polygons if p.material_index == mat_sjerp]
    if not sj:
        return 0
    bvh = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in sj])
    van_sjerp = {i for p in sj for i in p.vertices}
    pts = [vs[i] for i in van_sjerp]
    cx, cy = sum(q.x for q in pts) / len(pts), sum(q.y for q in pts) / len(pts)
    n = 0
    for v in me.vertices:
        if v.index in van_sjerp or not (z0 - 0.026 < v.co.z < z1):
            continue
        p = v.co
        d = Vector((p.x - cx, p.y - cy, 0.0))
        if d.length < 1e-4:
            continue
        d.normalize()
        # kleinste straal van de sjerp binnen -1,5..+2,4 cm: de mantelvlakken zijn tot ~2,6 cm hoog en spannen anders
        # over een inham tussen twee slagen (Kamran achter: punten 5 mm onder de band, vlak er 4 mm doorheen)
        rs = []
        for dz in (-0.015, -0.01, -0.005, 0.0, 0.005, 0.01, 0.016, 0.024):
            hit, _, _, _ = bvh.ray_cast(Vector((cx, cy, p.z + dz)), d, 0.6)
            if hit is not None:
                rs.append((hit - Vector((cx, cy, hit.z))).dot(d))
        if not rs:
            continue
        rmax = min(rs) - ruimte
        r = (p - Vector((cx, cy, p.z))).dot(d)
        if rmax < r < rmax + 0.03:
            v.co = p - d * (r - rmax)
            n += 1
    me.update()
    print(f"SJERP-NA: {n} punten (mantel/hemd/broek) alsnog onder de sjerp")
    return n


KNOOP_HOEK = math.radians(-90 + 22)                    # knoop iets links van het midden (links = +X)


def _hoekafstand(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def _ondergrond(objs, cx, cy, n=96):
    """Ronde 9: straal van wat ónder de sjerp ligt (romp van de tuniek + rok) per hoek en per cm hoogte, zodat de
    sjerp óp de stof ligt in plaats van op een ellips van het lichaam (+2,7 cm: "dikke worst"). Geeft f(z, a)."""
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = o.matrix_world
        pts += [mw @ v.co for v in me.vertices if 0.80 < (mw @ v.co).z < 1.10]
        oe.to_mesh_clear()
    tau = 2 * math.pi
    tab = {}

    def rij(zk):
        if zk not in tab:
            r = [0.0] * n
            for p in pts:
                if abs(p.z - zk) < 0.009:
                    i = int(((math.atan2(p.y - cy, p.x - cx)) % tau) / tau * n) % n
                    r[i] = max(r[i], math.hypot(p.x - cx, p.y - cy))
            if max(r) == 0.0:
                tab[zk] = None
                return None
            for _ in range(n):                        # lege vakjes vullen met de buur
                if min(r) > 0.0:
                    break
                r = [x if x > 0.0 else max(r[i - 1], r[(i + 1) % n]) for i, x in enumerate(r)]
            r = [max(r[i - 1], x, r[(i + 1) % n]) for i, x in enumerate(r)]        # plooitoppen dragen de band
            for _ in range(3):
                r = [(r[i - 1] + 2 * x + r[(i + 1) % n]) / 4 for i, x in enumerate(r)]
            tab[zk] = r
        return tab[zk]

    def f(z, a):
        z = round(z, 2)
        r = rij(z) or rij(round(z - 0.01, 2)) or rij(round(z + 0.01, 2))
        if r is None:
            return None
        x = (a % tau) / tau * n
        i = int(x) % n
        t = x - int(x)
        return r[i] * (1 - t) + r[(i + 1) % n] * t
    return f


SJERP_KNOOP = {}                                      # ronde 9: straal/hoogte van de sjerp bij de knoop (voor de knoop)


def sjerp_gevouwen(arm, body, boven=None, breed=0.075, lagen=2, z0=0.913, diep=0.0015, seg=120, nt=12, onder=None,
                   laag=0.0022, vrij=0.003):
    """Ronde 7 (R2/R3, regisseur v08: "sjerpen dikke buizen / vlakke stroken"): sjerp van gevouwen doek. `lagen`
    wikkelslagen die schuin over elkaar liggen (elke slag `laag` verder naar buiten, iets hoger, breedte golft);
    dwars over de band 3 lengteplooien die rond het lijf verlopen en bij de knoop samenkomen (daar is de band
    samengetrokken, 35 % smaller, plooien dieper); randen naar binnen gerold (dunne stofrand met schaduw).
    Ronde 9 (R3, regisseur v10: "sjerpen dikke worsten"): de band ligt `vrij` (3 mm) óp de stof eronder (romp van
    de tuniek + rok, per hoek gemeten: `_ondergrond`) in plaats van 2,7 cm buiten een ellips van het lichaam; lagen
    2,2 mm (was 4,5), plooien 1,5 mm (was 3,2): plat gevouwen doek, max ~1 cm boven de stof."""
    bron = [x for x in (boven, onder) if x is not None]
    cx0, cy0, _, _ = doorsnede(body, 0.93)
    grond = _ondergrond(bron, cx0, cy0) if bron else None

    def basis(z, a):
        cx, cy, rx, ry = doorsnede(body, min(z, 0.95))
        if boven is not None:
            bx, by, brx, bry = doorsnede(boven, z, band=0.02)
            rx, ry = max(rx, brx - 0.01), max(ry, bry - 0.01)
        return cx, cy, rx, ry

    def straal(z, a, cache):
        """(x, y) van het midden + straal van de ondergrond (zonder `vrij`) op hoogte z, hoek a."""
        if grond is not None:
            r = grond(z, a)
            if r is not None:
                return cx0, cy0, r
        zk = round(z, 3)
        if zk not in cache:
            cache[zk] = basis(zk, 0)
        cx, cy, rx, ry = cache[zk]
        return cx, cy, math.hypot(rx * math.cos(a), ry * math.sin(a)) + 0.024
    cache = {}
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    for k in range(lagen):
        rijen = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            kn = math.exp(-(_hoekafstand(a, KNOOP_HOEK) / 0.55) ** 2)
            w = breed * (0.92 - 0.14 * k) * (1.0 - 0.35 * kn) * (1.0 + 0.05 * math.sin(3 * a + k))
            zc = z0 + breed * 0.5 + k * 0.011 - 0.005 + 0.007 * math.sin(a + 1.9 * k) * (1 - kn)
            fase = 1.3 * math.sin(2 * a + k) + 2.2 * kn
            rij = []
            for j in range(nt + 1):
                t = j / nt
                z = zc + (t - 0.5) * w
                cx, cy, r0 = straal(z, a, cache)
                plooi = diep * (1.0 + 0.8 * kn) * (0.5 + 0.5 * math.cos(2 * math.pi * 3 * t + fase)) * math.sin(math.pi * t) ** 0.6
                rand = 0.0018 * (max(0.0, 1 - t / 0.12) ** 2 + max(0.0, 1 - (1 - t) / 0.12) ** 2)
                d = vrij + k * laag + plooi - rand
                rij.append(Vector((cx + (r0 + d) * math.cos(a), cy + (r0 + d) * math.sin(a), z)))
            rijen.append(rij)
        vs = [[bm.verts.new(p) for p in rij] for rij in rijen]
        for i in range(seg):
            q = (i + 1) % seg
            for j in range(nt):
                f = bm.faces.new([vs[i][j], vs[q][j], vs[q][j + 1], vs[i][j + 1]])
                f.smooth = True
                for loop, (x, y) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    loop[uv].uv = (x / seg * 2.0, y / nt)
    bm.normal_update()
    c0 = Vector((0, 0, z0))
    if sum(f.normal.dot((f.calc_center_median() - c0) * Vector((1, 1, 0))) for f in bm.faces) < 0:
        for f in bm.faces:
            f.normal_flip()
    me = bpy.data.meshes.new("Sjerp")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Sjerp", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    cx, cy, r0 = straal(0.952, KNOOP_HOEK, cache)
    SJERP_KNOOP.update(cx=cx, cy=cy, r=r0 + vrij + (lagen - 1) * laag + diep)
    print(f"SJERP gevouwen (ronde 9: op de stof, {'gemeten' if grond else 'ellips'}): {lagen} lagen, breed {breed * 100:.1f} cm, {len(me.vertices)} punten")
    return o


def knoop_gevouwen(arm, body, rok, slip=(0.31, 0.25), breed=(0.05, 0.042)):
    """Ronde 7 (R2/R3): knoop van gevouwen doek (een band die om de sjerp geslagen is, bol en met plooien) en twee
    slippen die hangen en draaien: boven samengetrokken (3 cm), naar onder breder, 2 lengteplooien, draaiing tot
    ~70 graden, zoom licht onregelmatig; altijd voor de rok. Gewichten van de rok."""
    cx, cy, rx, ry = doorsnede(body, 0.95)
    a = KNOOP_HOEK
    uitw = Vector((math.cos(a), math.sin(a), 0.0))
    K = Vector((cx + (rx + 0.047) * math.cos(a), cy + (ry + 0.047) * math.sin(a), 0.952))   # vóór de sjerplagen
    kr = 0.019
    if SJERP_KNOOP:                                   # ronde 9: knoop plat óp de sjerp (was 4,7 cm buiten het lijf)
        kr = 0.010
        K = Vector((SJERP_KNOOP["cx"], SJERP_KNOOP["cy"], 0.952)) + uitw * (SJERP_KNOOP["r"] + kr * 0.55)
    op = Vector((0, 0, 1))
    zij = op.cross(uitw).normalized()
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)

    def vlak(rijen):
        vs = [[bm.verts.new(p) for p in rij] for rij in rijen]
        for j in range(len(vs) - 1):
            for i in range(len(vs[0]) - 1):
                f = bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
                f.smooth = True
                for loop, (x, y) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    loop[uv].uv = (x * 0.01, y * 0.01)
    # knoop: band (4,4 cm breed) om een horizontale as, van onder achter over de voorkant naar boven achter
    w = 0.044
    rijen = []
    for j in range(13):
        th = math.radians(-115 + 230 * j / 12)
        rij = []
        for i in range(9):
            x = (i / 8 - 0.5) * w * (1.0 - 0.25 * abs(math.sin(th)))
            r = kr * (0.75 + 0.25 * math.cos(math.pi * x / w)) + 0.0025 * kr / 0.019 * math.sin(2 * math.pi * 1.5 * i / 8 + th * 2)
            rij.append(K - uitw * kr * 0.63 + zij * x + (op * math.sin(th) * 1.15 * 0.019 / kr + uitw * math.cos(th)) * r)
        rijen.append(rij)
    vlak(rijen)
    # slippen
    for k, (L, b, rich) in enumerate(((slip[0], breed[0], -1), (slip[1], breed[1], 1))):
        rijen = []
        n = 20
        for j in range(n + 1):
            t = j / n
            z = K.z - 0.012 - L * t
            mid = K + zij * (rich * (0.010 + 0.03 * t) + 0.006 * math.sin(t * 6 + k)) - uitw * (0.006 + 0.012 * t) * kr / 0.019
            ww = b * (0.55 + 0.45 * min(1.0, t * 2.5))
            phi = rich * math.radians(70) * t ** 1.2 + 0.25 * math.sin(t * 4 + k)
            dw = zij * math.cos(phi) + uitw * math.sin(phi)
            nrm = uitw * math.cos(phi) - zij * math.sin(phi)
            rr = doorsnede(rok, max(z, 0.6), band=0.02)
            rij = []
            for i in range(7):
                x = (i / 6 - 0.5) * ww
                plooi = 0.004 * math.sin(math.pi * 2 * (i / 6) * 1.0 + 0.5 + t * 2) * (0.4 + 0.6 * (1 - t))
                p = Vector((mid.x, mid.y, z)) + dw * x + nrm * plooi
                if j == n:
                    p.z += 0.006 * math.sin(i * 1.7 + k)
                p.y = min(p.y, rr[1] - rr[3] - 0.007 + (0.0 if z > 0.88 else 0.0))   # altijd voor de rok
                rij.append(p)
            rijen.append(rij)
        vlak(rijen)
    bm.normal_update()
    me = bpy.data.meshes.new("Sjerpknoop")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Sjerpknoop", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    kopieer_gewichten(rok, o)
    return o


def gezicht_punten():
    """Punten van Ada's gezicht (hoofd, hals) in wereldmaat; de objecten gaan daarna weg."""
    voor = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(BODY.parent / f"{BRONNEN[3]}.fbx"))
    nieuw = [o for o in bpy.data.objects if o not in voor]
    bpy.context.view_layer.update()
    pts = []
    for o in nieuw:
        if o.type == "MESH":
            pts = [o.matrix_world @ v.co for v in o.data.vertices]
            for q in pts:
                q.z = naar_vrouw(q.z)
    for o in nieuw:
        bpy.data.objects.remove(o)
    return pts


def hoofddoek(arm, face, shirt):
    """Witte hoofddoek (v03): sluit om het hoofd (per hoogte en richting de verste punt van het gezicht, gladgestreken,
    + marge), ronde koepel boven de kruin, ovale gezichtsopening, valt over hals en schouders tot 1,29 m. Voor = -Y."""
    seg, dz = 64, 0.0075
    cx, cy = 0.0, -0.012
    zs = [1.29 + dz * k for k in range(41)]               # 1,29 .. 1,59
    kruin = [1.60, 1.612, 1.622, 1.630, 1.636, 1.640]     # koepel
    raw = [[0.0] * seg for _ in zs]
    for p in face:
        if p.z < 1.22:                                  # v05: ook het onderste stuk (tot 1,24 m) telt mee
            continue
        a = math.atan2(p.y - cy, p.x - cx) % (2 * math.pi)
        r = math.hypot(p.x - cx, p.y - cy)
        jj = min(len(zs) - 1, max(0, int(round((min(p.z, 1.59) - 1.29) / dz))))
        ii = int(round(a / (2 * math.pi) * seg)) % seg
        raw[jj][ii] = max(raw[jj][ii], r)
    sh = [v.co for v in shirt.data.vertices if v.co.z > 1.22 and abs(v.co.x) < 0.24]
    for jj, z in enumerate(zs):                           # hals/schouders: over de blouse heen
        if z < 1.40:
            for ii in range(seg):
                a = 2 * math.pi * ii / seg
                ring = [math.hypot(q.x - cx, q.y - cy) for q in sh if abs(q.z - z) < 0.02 and
                        abs((math.atan2(q.y - cy, q.x - cx) - a + math.pi) % (2 * math.pi) - math.pi) < 0.2]
                if ring:
                    raw[jj][ii] = max(raw[jj][ii], max(ring) + 0.03)   # v04: 3 cm (gaatje bij de schouder)
    r = [[x for x in row] for row in raw]
    for _ in range(14):                                   # gladstrijken (box 3x3), nooit binnen het hoofd
        n = [[0.0] * seg for _ in zs]
        for jj in range(len(zs)):
            for ii in range(seg):
                vals = [r[min(len(zs) - 1, max(0, jj + a))][(ii + b) % seg] for a in (-1, 0, 1) for b in (-1, 0, 1)]
                n[jj][ii] = max(sum(vals) / 9.0, raw[jj][ii])
        r = n
    marge = 0.018
    # v05: hals en schouders extra ruimte: het gezichtsmodel loopt door tot over de sleutelbeenderen en stak erdoor
    rij = [[x + marge + (0.022 * min(1.0, (1.42 - z) / 0.06) if z < 1.42 else 0.0) for x in row] for row, z in zip(r, zs)]
    if STOF:                                          # kap wijder: de stofsimulatie laat hem over de schouders vallen
        rij = [[x * (1.0 + 0.35 * max(0.0, (1.40 - z) / 0.11)) for x in row] for row, z in zip(rij, zs)]
    laatste = rij[-1]
    for k, z in enumerate(kruin):                         # koepel: kwartcirkel naar de top
        t = (z - 1.59) / (1.642 - 1.59)
        rij.append([x * math.sqrt(max(0.02, 1.0 - t * t)) for x in laatste])
    alle_z = zs + kruin

    def straal(z, a):
        jj = alle_z.index(z)
        ii = int(round(a / (2 * math.pi) * seg)) % seg
        return cx + rij[jj][ii] * math.cos(a), cy + rij[jj][ii] * math.sin(a)

    o = ring_mesh("Hoofddoek", arm, alle_z, seg, straal)
    # v04: zoom niet als een plank: voor en achter tot 6 cm langer dan opzij, en naar buiten vallend
    for v in o.data.vertices:
        if v.co.z < 1.345:
            t = (1.345 - v.co.z) / (1.345 - 1.29)
            a = math.atan2(v.co.y - cy, v.co.x - cx)
            lang = (1.0 - math.cos(2 * a)) / 2.0             # 1 = voor/achter, 0 = opzij
            v.co.z -= 0.06 * lang * t
            d = Vector((v.co.x - cx, v.co.y - cy, 0.0))
            if d.length > 1e-6:
                v.co += d.normalized() * 0.012 * t * lang
    bm = bmesh.new()
    bm.from_mesh(o.data)
    # v05: hele doek nog wat gladstrijken (een uitschieter in het raster gaf een vouw/gat opzij bij de schouder)
    for _ in range(4):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5,
                              use_axis_x=True, use_axis_y=True, use_axis_z=False)
    weg = []
    for f in bm.faces:                                    # ovale gezichtsopening
        c = f.calc_center_median()
        a = math.degrees(math.atan2(c.y - cy, c.x - cx))
        if ((a + 90) / 48) ** 2 + ((c.z - 1.505) / 0.088) ** 2 < 1.0:
            weg.append(f)
    bmesh.ops.delete(bm, geom=weg, context="FACES")
    # v05: randpunten van de opening precies op het ovaal (was rafelig): richting en hoogte op de ellips, straal houden
    for v in bm.verts:
        if not (v.is_boundary and 1.40 < v.co.z < 1.61):
            continue
        a = math.degrees(math.atan2(v.co.y - cy, v.co.x - cx))
        r = math.hypot(v.co.x - cx, v.co.y - cy)
        th = math.atan2((v.co.z - 1.505) / 0.088, (a + 90) / 48)
        a2, z2 = -90 + 48 * math.cos(th), 1.505 + 0.088 * math.sin(th)
        v.co.x, v.co.y, v.co.z = cx + r * math.cos(math.radians(a2)), cy + r * math.sin(math.radians(a2)), z2
    top = [v for v in bm.verts if v.co.z > 1.639]
    if top:
        bmesh.ops.contextual_create(bm, geom=top)
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x - cx, c.y - cy, (c.z - 1.50) * 0.5))) < 0:
            f.normal_flip()
        f.smooth = True
    bm.to_mesh(o.data)
    bm.free()
    doek_gewichten(o)
    sol = o.modifiers.new("Dikte", "SOLIDIFY")
    sol.thickness = 0.004
    return o


DOEKBAND_Z = (1.570, 1.492)   # ronde 10: band voor net boven de haarlijn (doekrand eronder), achter lager (was 1,594/1,525)
# ronde 12 (R5/R12): de schedel eindigt op ~1,59 m; met de doek op de schedel (doek_schedel) lag de band op 1,606 boven
# de kruin: nu voor op het voorhoofd bij de haarlijn, opzij boven het oor, achter onder het achterhoofd


def doekband(arm, doek, z_voor=DOEKBAND_Z[0], z_achter=DOEKBAND_Z[1], breed=0.026, seg=96, borduur=False):
    """Band (lint) om de hoofddoek (ronde 5, Golnar: "hoofddoek met band"): houdt de doek op de kruin vast en breekt
    de capuchonvorm. Ring schuin om het hoofd (voor hoog, boven de gezichtsopening; achter lager), per richting op de
    gevallen doek (per hoogte het eerste raakpunt van buiten + 2,8 mm), licht bol. Vrouwenmaat, gewicht head."""
    cx, cy = 0.0, -0.012
    tau = 2 * math.pi

    def zl(a):
        return z_voor + (z_achter - z_voor) * (1 + math.sin(a)) / 2
    # per richting en per hoogte binnen de band: straal van buiten naar binnen op de doek (eerste raakpunt)
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co for v in doek.data.vertices], [tuple(p.vertices) for p in doek.data.polygons])
    zs = [-0.5, -0.333, -0.167, 0.0, 0.167, 0.333, 0.5]
    rijen = []
    for t in zs:                                      # per hoogte: de band volgt de helling van de doek
        rij = []
        for i in range(seg):
            a = tau * i / seg
            d = Vector((math.cos(a), math.sin(a), 0.0))
            hit, _, _, dist = bvh.ray_cast(Vector((cx, cy, zl(a) + t * breed)) + d * 0.3, -d, 0.3)
            rij.append(0.3 - dist if hit is not None else 0.0)
        for _ in range(seg):                          # gaten vullen, dan glad (nooit binnen de doek)
            if all(rij):
                break
            rij = [x if x > 0 else max(rij[i - 1], rij[(i + 1) % seg]) for i, x in enumerate(rij)]
        for _ in range(3):
            rij = [max(x, (rij[i - 1] + x + rij[(i + 1) % seg]) / 3) for i, x in enumerate(rij)]
        rijen.append(rij)
    rij = [max(r[i] for r in rijen) for i in range(seg)]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    grid = [[bm.verts.new((cx + (rr[i] + 0.0028 + 0.0006 * (1 - 4 * t * t)) * math.cos(tau * i / seg),
                           cy + (rr[i] + 0.0028 + 0.0006 * (1 - 4 * t * t)) * math.sin(tau * i / seg),
                           zl(tau * i / seg) + t * breed)) for i in range(seg)] for t, rr in zip(zs, rijen)]
    for j in range(len(zs) - 1):
        for i in range(seg):
            q = (i + 1) % seg
            f = bm.faces.new([grid[j][i], grid[j][q], grid[j + 1][q], grid[j + 1][i]])
            f.smooth = True
            for loop, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (u / seg * 0.6, v / (len(zs) - 1)) if borduur else                     (u / seg * 0.6 / 0.9, v / (len(zs) - 1) * breed / 0.9)   # ronde 9: borduur = UV als M_EW_Borduur
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x - cx, c.y - cy, 0))) < 0:
            f.normal_flip()
    me = bpy.data.meshes.new("Doekband")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Doekband", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    o.vertex_groups.new(name="head").add([v.index for v in me.vertices], 1.0, "REPLACE")
    solid_toepassen(o, 0.0012)
    print(f"DOEKBAND: straal {min(rij):.3f}..{max(rij):.3f} m")
    return o


def cape_op_mantel(doek, mantel, ruimte=0.009, z_boven=1.43, z_onder=1.36):
    """Ronde 5 (volgcamera 2026-12-04: bij Mahrokh stak de rode mantel in het spel door de zoom van de hoofddoek bij
    schouders en rug). De cape had eigen gewichten (spine_05/sleutelbeen) en de mantel die van de blouse
    (schouders/bovenarm): in een andere houding liepen ze uit elkaar. Nu: onder `z_onder` precies de gewichten van het
    dichtstbijzijnde punt van de mantel, tot `z_boven` overvloeiend naar de doekgewichten (hals/hoofd); en elk
    capepunt minstens `ruimte` buiten de mantel (langs de normaal van de mantel). Vrouwenmaat."""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    mv = mantel.data.vertices
    kd = KDTree(len(mv))
    for v in mv:
        kd.insert(v.co, v.index)
    kd.balance()
    bvh = BVHTree.FromPolygons([v.co for v in mv], [tuple(p.vertices) for p in mantel.data.polygons])
    mnamen = {g.index: g.name for g in mantel.vertex_groups}
    dnamen = {g.index: g.name for g in doek.vertex_groups}
    nieuw, geduwd = [], 0
    for v in doek.data.vertices:
        if v.co.z >= z_boven:
            continue
        loc, nor, _, d = bvh.find_nearest(v.co)
        if loc is not None and d < 0.05:
            uit = Vector((loc.x, loc.y + 0.012, max(0.0, loc.z - 1.20) * 2.0))   # van de romp af (schouder: omhoog)
            if uit.dot(nor) < 0:                       # normaal van het dichtstbijzijnde vlak naar buiten richten
                nor = -nor
            h = (v.co - loc).dot(nor)
            if h < ruimte:
                v.co = v.co + nor * (ruimte - h)
                geduwd += 1
        t = _glad((v.co.z - z_onder) / (z_boven - z_onder))
        _, i, _ = kd.find(v.co)
        w = {}
        for g in mv[i].groups:
            w[mnamen[g.group]] = w.get(mnamen[g.group], 0.0) + g.weight * (1 - t)
        for g in v.groups:
            w[dnamen[g.group]] = w.get(dnamen[g.group], 0.0) + g.weight * t
        nieuw.append((v.index, w))
    for idx, w in nieuw:
        for g in doek.vertex_groups:
            g.remove([idx])
        som = sum(w.values()) or 1.0
        for n, x in w.items():
            if x > 1e-4:
                (doek.vertex_groups.get(n) or doek.vertex_groups.new(name=n)).add([idx], x / som, "REPLACE")
    print(f"CAPE: {len(nieuw)} punten met mantelgewichten, {geduwd} naar buiten geduwd ({ruimte * 1000:.0f} mm)")


def cape_snijden(doek, zij=0.11, rug=0.15, voor=0.07, glad=4):
    """Ronde 9 (R5/R12, #13: vierkante doek op de kruin): ná de simulatie de cape bijsnijden tot de vorm van een
    gevallen vierkante doek: achter lang (zij + rug), opzij kort (`zij`: niet breed over de schouders), voor de
    panden weer iets langer (zij + voor). Snijlijn in de patroonmaat (UV = patroon in m: rho = afstand tot de hals,
    psi = hoek, 0 = midden achter); daarna de nieuwe zoomrand langs zichzelf gestreken (geen trapjes)."""
    panelen = list(doek.get("panelen", []))
    if "paneel" not in doek.data.attributes or "cape" not in panelen:
        return
    ci = panelen.index("cape")
    me = doek.data
    uvl = me.uv_layers[UV].data
    pan = me.attributes["paneel"].data
    pv = {}
    for poly in me.polygons:
        if pan[poly.index].value == ci:
            for li in poly.loop_indices:
                pv[me.loops[li].vertex_index] = tuple(uvl[li].uv)
    if not pv:
        return
    rho = {i: math.hypot(u, v) for i, (u, v) in pv.items()}
    psi = {i: math.atan2(u, v) for i, (u, v) in pv.items()}
    ri, th2 = min(rho.values()), max(abs(x) for x in psi.values())

    def L(i):
        x = abs(psi[i]) / th2
        return zij + rug * math.exp(-(x / 0.33) ** 2) + voor * _glad((x - 0.62) / 0.3)
    weg = {i for i in pv if rho[i] - ri > L(i) + 0.004}
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    fw = [f for f in bm.faces if any(v.index in weg for v in f.verts)]
    bmesh.ops.delete(bm, geom=fw, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    rand = [v for v in bm.verts if v.is_boundary and v.co.z < 1.40]
    for _ in range(glad):                             # zoom langs zichzelf strijken (trapjes van de snijlijn weg)
        nieuw = {}
        for v in rand:
            b = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(b) == 2:
                nieuw[v] = v.co * 0.5 + (b[0] + b[1]) * 0.25
        for v, q in nieuw.items():
            v.co = q
    bm.to_mesh(me)
    bm.free()
    print(f"CAPE gesneden: {len(fw)} vlakken weg (opzij {zij * 100:.0f} cm, achter {(zij + rug) * 100:.0f} cm, "
          f"voor {(zij + voor) * 100:.0f} cm)")


def doek_open(doek, face, band=None, onder=0.004, oor=(96.0, 122.0), schouder=98.0, glad=6, k_zij=0.10,
              rug_z=(1.405, 1.445), k_top=0.95):   # ronde 12: tot de nek (was 1,32/1,40: schouderbladen)
    """Ronde 10 (R5/R12, #13; regisseur v11: "vrouwendoek leest als nonnenkap"): van de gesimuleerde kap blijft alleen
    een vierkante doek óp de kruin over. Snijlijn per richting (phi = hoek vanaf voor, om de as van het hoofd): tot
    `oor[0]` graden ligt de voorrand `onder` (1 cm) onder de band (die de doek vasthoudt: voorhoofd en haarlijn vrij,
    ook de slapen); van `oor[0]` tot `oor[1]` zakt de rand achter het oor langs naar de hals; onder de hals (cape)
    blijft alleen wat verder dan `schouder` graden van voor ligt (de doek valt over de achterkant van de schouders en
    de rug, geen kraag/voorpanden). Wangen, kin en hals vrij. Daarna de nieuwe rand langs zichzelf gestreken (dunne
    rand zonder trapjes) en losse snippers weg.
    Ronde 11 (R12, regisseur v12: "band + lap over de rug leest als keffiyeh met koord"; Met-folio's 1970.301.6/.12,
    ca. 1525: kleine witte doek op de kruin die tot de nek/schouders valt): de doek valt achter nog maar tot `rug_z[0]`
    (midden rug, bovenkant schouderbladen, ~10 cm onder de halsbasis) en opzij tot `rug_z[1]` (op de schouder), met
    een zachte punt in het midden (gevouwen vierkante doek); geen lap meer over de rug. De doek ligt dichter op de
    schedel: boven de band houdt hij 1 - `k_top` van de overmaat (was 0,4: hoge doos), opzij `k_zij` 0,10 (was 0,35)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    R = patroon.hoofdveld(face)
    b = dict(dict(z_voor=DOEKBAND_Z[0], z_achter=DOEKBAND_Z[1], breed=0.026), **(band or {}))
    b.pop("borduur", None)

    def z_band(a):                                    # zelfde helling als doekband (a: voor = -pi/2)
        return b["z_voor"] + (b["z_achter"] - b["z_voor"]) * (1 + math.sin(a)) / 2

    def zmin(phi):                                    # ronde 11: onderrand achter (punt) en opzij (op de schouder)
        t = min(1.0, max(0.0, (180.0 - phi) / (180.0 - schouder)))
        return rug_z[0] + (rug_z[1] - rug_z[0]) * t ** 1.4

    def houden(p):
        a = math.atan2(p.y - R.cy, p.x - R.cx)
        phi = math.degrees(abs((a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi))   # 0 voor, 180 achter
        if p.z < zmin(phi):
            return False
        if p.z < 1.42 and phi > schouder + 30.0 * _glad((p.z - 1.36) / 0.06):
            return True                               # cape: achterkant schouders en rug
        a0 = math.radians(min(phi, oor[0])) - math.pi / 2
        zc = z_band(a0) - b["breed"] / 2 - onder
        zc -= 0.35 * _glad((phi - oor[0]) / (oor[1] - oor[0]))
        return p.z > zc
    bm = bmesh.new()
    bm.from_mesh(doek.data)
    weg = {v for v in bm.verts if not houden(v.co)}
    fw = [f for f in bm.faces if sum(v in weg for v in f.verts) >= 2]
    bmesh.ops.delete(bm, geom=fw, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # losse snippers (eilanden < 40 vlakken) weg
    bm.faces.ensure_lookup_table()
    gezien, klein = set(), []
    for f0 in bm.faces:
        if f0 in gezien:
            continue
        stapel, eiland = [f0], []
        gezien.add(f0)
        while stapel:
            f = stapel.pop()
            eiland.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in gezien:
                        gezien.add(g)
                        stapel.append(g)
        if len(eiland) < 40:
            klein += eiland
    if klein:
        bmesh.ops.delete(bm, geom=klein, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    rand = [v for v in bm.verts if v.is_boundary]
    for _ in range(glad):                             # rand langs zichzelf strijken (snijlijn zonder trapjes)
        nieuw = {}
        for v in rand:
            nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                nieuw[v] = v.co * 0.5 + (nb[0] + nb[1]) * 0.25
        for v, q in nieuw.items():
            v.co = q
    # zijpanden achter de oren niet als tent van het hoofd af: wat verder dan hoofd + 8 mm uitsteekt (straal vanaf de
    # as; onder het oor valt de doek recht omlaag vanaf de breedte van het hoofd) houdt `k_zij` van die overmaat
    n_zij = 0
    for v in bm.verts:
        w = _glad((v.co.z - 1.37) / 0.05) * (1.0 - _glad((v.co.z - 1.57) / 0.04))
        if w <= 0.0:
            continue
        a = math.atan2(v.co.y - R.cy, v.co.x - R.cx)
        r = math.hypot(v.co.x - R.cx, v.co.y - R.cy)
        rt = R(min(max(v.co.z, 1.48), 1.56), a) + 0.008
        if r > rt:
            nieuw = rt + (r - rt) * (1.0 - w * (1.0 - k_zij))
            f = nieuw / r
            v.co.x, v.co.y = R.cx + (v.co.x - R.cx) * f, R.cy + (v.co.y - R.cy) * f
            n_zij += 1
    # boven de band: geen hoge doos/kam op het hoofd; de doek ligt op de kruin (overmaat x 0,4, top omlaag)
    for v in bm.verts:
        if v.co.z < 1.56:
            continue
        w = _glad((v.co.z - 1.56) / 0.03)
        a = math.atan2(v.co.y - R.cy, v.co.x - R.cx)
        r = math.hypot(v.co.x - R.cx, v.co.y - R.cy)
        rt = R(min(v.co.z, 1.64), a, kruin=1.645) + 0.008
        if r > rt:
            f = (rt + (r - rt) * (1.0 - k_top * w)) / r
            v.co.x, v.co.y = R.cx + (v.co.x - R.cx) * f, R.cy + (v.co.y - R.cy) * f
        if v.co.z > 1.652:
            v.co.z = 1.652 + (v.co.z - 1.652) * 0.4
    for _ in range(3):                                # licht nastrijken (geen knik bij de overgang)
        nieuw = {}
        for v in bm.verts:
            if v.co.z > 1.36 and not v.is_boundary:
                b_ = [e.other_vert(v).co for e in v.link_edges]
                nieuw[v] = v.co.lerp(sum(b_, Vector()) / len(b_), 0.4)
        for v, q in nieuw.items():
            v.co = q
    print(f"DOEK zij: {n_zij} punten naar het hoofd ({k_zij:.2f} van de overmaat)")
    # rand niet tegen de huid: minstens 4 mm buiten het hoofd (boven de hals)
    for v in rand:
        if v.co.z > 1.45:
            a = math.atan2(v.co.y - R.cy, v.co.x - R.cx)
            r = math.hypot(v.co.x - R.cx, v.co.y - R.cy)
            rmin = R(min(v.co.z, 1.56), a) + 0.004
            if r < rmin:
                k = rmin / max(r, 1e-6)
                v.co.x, v.co.y = R.cx + (v.co.x - R.cx) * k, R.cy + (v.co.y - R.cy) * k
    bm.to_mesh(doek.data)
    bm.free()
    print(f"DOEK open (#13): {len(fw)} vlakken weg (kap voor de oren, kin, voorpanden), {len(klein)} snippers, "
          f"rand {len(rand)} punten, {len(doek.data.vertices)} punten over")


def doek_schedel(doek, face, zc=1.50, gap=0.008, gap_nek=0.006, helling=0.40, relief=0.18, glad=4):
    """Ronde 12 (R5/R12, regisseur v13: "vrouwendoek van achter een hoge, rechte koker met platte top"; #14/#15: klein,
    rond op de kruin, valt zacht tot de nek). Het gezichtsmodel eindigt op ~1,59 m (schedeltop); de gevallen kap stond
    tot 1,655 m met rechte wanden (zijkant = breedte van het hoofd tot de hals). Nu ligt elk punt van de doek op de
    schedel + `gap` (haar eronder): boven `zc` (achterhoofd, breedste punt) langs een straal vanuit het midden van het
    hoofd (ronde koepel, geen platte top), eronder per richting een omhullende die vanaf het achterhoofd hoogstens
    `helling` (m per m) naar binnen gaat (de doek valt zacht naar de nek, niet de holte in) + `gap_nek` extra.
    Van de oude vorm blijft `relief` x de overmaat (max 6 mm) als zachte plooi; daarna licht gestreken en
    dichtgeklapte vouwen open (_ontvouw)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    R = patroon.hoofdveld(face)
    kruin = max(p.z for p in face) + 0.002
    cx, cy = R.cx, R.cy
    C = Vector((cx, cy, zc))

    def rh(z, a):
        return R(z, a, kruin=kruin)

    def bol(d):                                       # afstand van C tot de schedel langs richting d (bisectie)
        lo, hi = 0.0, 0.16
        for _ in range(22):
            m = (lo + hi) / 2
            q = C + d * m
            if q.z >= kruin or math.hypot(q.x - cx, q.y - cy) >= rh(q.z, math.atan2(q.y - cy, q.x - cx)):
                hi = m
            else:
                lo = m
        return hi

    env_c = {}

    def env(z, a):                                    # omhullende onder zc (zacht naar de nek)
        key = (round(z / 0.0025), round(a / 0.02))
        if key in env_c:
            return env_c[key]
        e, zz = rh(zc, a) + gap, zc
        while zz - 0.0025 >= z:
            zz -= 0.0025
            g = gap + gap_nek * _glad((zc - zz) / 0.08)
            e = max(rh(zz, a) + g, e - helling * 0.0025)
        env_c[key] = e
        return e

    def doel(p):
        if p.z >= zc:
            d = p - C
            if d.length < 1e-5:
                return p.copy(), Vector((0, 0, 1))
            d.normalize()
            return C + d * (bol(d) + gap), d
        a = math.atan2(p.y - cy, p.x - cx)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        return Vector((cx, cy, p.z)) + d * env(p.z, a), d

    bm = bmesh.new()
    bm.from_mesh(doek.data)
    som, n = 0.0, 0
    for v in bm.verts:
        q, d = doel(v.co)
        over = (v.co - q).dot(d)
        nieuw = q + d * min(0.006, max(0.0, over * relief))
        if v.is_boundary and v.co.z > zc:             # voorrand onder de band: plat op het haar (geen opstaande rand)
            nieuw = q - d * gap * 0.4
        som += (v.co - nieuw).length
        n += 1
        v.co = nieuw
    for _ in range(glad):                             # licht strijken, nooit dichter dan schedel + 0,7 x gap
        nieuw = {}
        for v in bm.verts:
            b = [e.other_vert(v).co for e in v.link_edges if (e.is_boundary or not v.is_boundary)]
            if len(b) >= 2:
                nieuw[v] = v.co.lerp(sum(b, Vector()) / len(b), 0.5)
        for v, q in nieuw.items():
            t, d = doel(q)
            diep = (q - (t - d * gap * 0.3)).dot(d)
            if diep < 0:
                q = q - d * diep
            v.co = q
    nv = _ontvouw(bm)
    bm.to_mesh(doek.data)
    bm.free()
    zs = [v.co.z for v in doek.data.vertices]
    print(f"DOEK schedel (#14): {n} punten gem. {som / max(n, 1) * 1000:.1f} mm verplaatst, schedeltop {kruin:.3f}, "
          f"doek z {min(zs):.3f}..{max(zs):.3f}, knikvlakken {nv}")


def doek_vallend(doek, face, zc=1.50, gap=0.011, gap_onder=0.018, helling=0.32, z_voor=1.578, z_slaap=1.540,
                 phi_slaap=80.0, phi_oor=(110.0, 132.0), z_nek=(1.455, 1.372), plooi=0.020, rimpel=0.0028,
                 zoom_golf=0.010, nphi=160, nrij=36):
    """Ronde 13 (R5/R12, regisseur v14: "vrouwendoek leest als Europese muts: strak rond kapje met band, geen vouwen,
    geen lokken"; #14/#15): de doek wordt opnieuw opgebouwd als één lap linnen die óp de kruin ligt en achter het oor
    langs tot de nek/bovenkant van de schouders valt. Per richting phi (0 voor, 180 achter) een meridiaan vanaf de
    kruin: boven `zc` over de schedel + `gap` (los, haar eronder), eronder valt de stof bijna recht (hoogstens
    `helling` m per m naar binnen, `gap_onder` extra onderaan): niet strak op de schedel of de nek. Rand: voor op
    `z_voor` (net achter de haarlijn: voorhaar zichtbaar), opzij tot `phi_slaap` zakkend naar `z_slaap` (boven het
    oor: vóór het oor vrij voor de lokken), tussen `phi_oor` steil omlaag achter het oor langs, achter tot `z_nek`
    (zij, midden; zachte punt in de nek). Plooien: waaier van zachte, onregelmatige plooien die groeien waar de stof
    van de schedel loskomt (`plooi` m), fijne rimpels erboven (`rimpel`), de zoom golft mee (`zoom_golf`, plooiruggen
    hangen lager). Voorrand iets omgeslagen (zoom). Geen band meer (#14: geen zichtbare band)."""
    from mathutils import noise
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    R = patroon.hoofdveld(face)
    kruin = max(p.z for p in face) + 0.002
    cx, cy = R.cx, R.cy
    C = Vector((cx, cy, zc))
    tau = 2 * math.pi

    def rh(z, a):
        return R(z, a, kruin=kruin)

    def bol(d):
        lo, hi = 0.0, 0.16
        for _ in range(22):
            m = (lo + hi) / 2
            q = C + d * m
            if q.z >= kruin or math.hypot(q.x - cx, q.y - cy) >= rh(q.z, math.atan2(q.y - cy, q.x - cx)):
                hi = m
            else:
                lo = m
        return hi

    def z_rand(phi):                                  # phi in graden, 0 voor .. 180 achter
        if phi <= phi_slaap:
            return z_voor + (z_slaap - z_voor) * _glad(phi / phi_slaap) ** 1.3
        if phi <= phi_oor[0]:
            return z_slaap
        if phi <= phi_oor[1]:
            return z_slaap + (z_nek[0] - z_slaap) * _glad((phi - phi_oor[0]) / (phi_oor[1] - phi_oor[0]))
        return z_nek[0] + (z_nek[1] - z_nek[0]) * math.sin(math.pi / 2 * (phi - phi_oor[1]) / (180.0 - phi_oor[1])) ** 0.8

    def meridiaan(a):
        """Punten (positie, buitenrichting) van de kruin omlaag, fijn (ca. 2,5 mm)."""
        pts = []
        for k in range(31):                           # koepel: 0..90 graden vanaf boven
            th = math.radians(90.0 * k / 30)
            d = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))
            g = gap * (1.0 + 0.25 * math.sin(th))
            pts.append((C + d * (bol(d) + g), d))
        h = Vector((math.cos(a), math.sin(a), 0.0))
        e = rh(zc, a) + gap * 1.25
        z = zc
        while z > 1.30:
            z -= 0.0025
            g = gap * 1.25 + (gap_onder - gap * 1.25) * _glad((zc - z) / 0.12)
            e = max(rh(z, a) + g, e - helling * 0.0025)
            uit = 0.22 * max(0.0, zc - 0.07 - z)      # onderaan waait de stof iets uit (geen koker)
            pts.append((Vector((cx, cy, z)) + h * (e + uit), h))
        s = [0.0]
        for i in range(1, len(pts)):
            s.append(s[-1] + (pts[i][0] - pts[i - 1][0]).length)
        return pts, s

    def langs(pts, s, x):                             # punt op booglengte x
        for i in range(1, len(s)):
            if s[i] >= x:
                t = (x - s[i - 1]) / max(1e-9, s[i] - s[i - 1])
                return pts[i - 1][0].lerp(pts[i][0], t), pts[i - 1][1].lerp(pts[i][1], t).normalized()
        return pts[-1][0], pts[-1][1]

    def plooi_f(a, x):                                # onregelmatige plooiruggen (0..1, scherpe ruggen, brede dalen)
        f = 0.55 * math.sin(9 * a + 0.8 * math.sin(3 * a + 0.4) + 6.0 * x) \
            + 0.30 * math.sin(15 * a + 1.3 + 0.9 * math.sin(2 * a)) \
            + 0.25 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, x * 8.0)))
        return max(0.0, 0.5 + 0.5 * f) ** 1.6

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    rijen = []
    for i in range(nphi):
        a = -math.pi / 2 + tau * i / nphi             # voor = -pi/2
        phi = abs(math.degrees(((a + math.pi / 2) + math.pi) % tau - math.pi))
        pts, s = meridiaan(a)
        ze = z_rand(phi)
        hang = _glad((phi - phi_oor[0]) / 20.0)       # deel dat achter het oor/in de nek hangt
        ze -= zoom_golf * hang * (plooi_f(a, 0.3) - 0.3)   # plooiruggen hangen lager: golvende zoom
        L = s[-1]
        for k in range(1, len(pts)):                  # booglengte waar de meridiaan de rand kruist (geïnterpoleerd)
            if pts[k][0].z <= ze:
                z0_, z1_ = pts[k - 1][0].z, pts[k][0].z
                L = s[k - 1] + (s[k] - s[k - 1]) * (z0_ - ze) / max(1e-9, z0_ - z1_)
                break
        rij = []
        for j in range(1, nrij + 1):
            t = j / nrij
            x = L * t
            p, d = langs(pts, s, x)
            los = _glad((zc + 0.03 - p.z) / 0.10)     # waar de stof van de schedel loskomt
            amp = rimpel + plooi * los * hang ** 0.5 + 0.35 * plooi * los * (1 - hang)
            p = p + d * (amp * (plooi_f(a, x) - 0.35))
            if j >= nrij - 1 and hang < 0.5:          # voorrand: omgeslagen zoom (iets dikker, ligt op)
                p = p + d * 0.0015
            rij.append(bm.verts.new(p))
        rijen.append((rij, L))
    top, _ = meridiaan(0.0)
    midden = bm.verts.new(top[0][0])
    for i in range(nphi):
        q = (i + 1) % nphi
        ra, La = rijen[i]
        rb, Lb = rijen[q]
        u0, u1 = i / nphi * 0.62 / 0.9, (i + 1) / nphi * 0.62 / 0.9
        f = bm.faces.new([midden, ra[0], rb[0]])
        for lp, c in zip(f.loops, ((0.31 / 0.9, 0.0), (u0, La / nrij / 0.9), (u1, Lb / nrij / 0.9))):
            lp[uv].uv = c
        f.smooth = True
        for j in range(nrij - 1):
            f = bm.faces.new([ra[j], ra[j + 1], rb[j + 1], rb[j]])
            f.smooth = True
            for lp, (uu, ll, jj) in zip(f.loops, ((u0, La, j), (u0, La, j + 1), (u1, Lb, j + 1), (u1, Lb, j))):
                lp[uv].uv = (uu, ll * (jj + 1) / nrij / 0.9)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median() - C) < 0:
            f.normal_flip()
    bm.normal_update()
    for g in list(doek.vertex_groups):
        doek.vertex_groups.remove(g)
    bm.to_mesh(doek.data)
    bm.free()
    zs = [v.co.z for v in doek.data.vertices]
    print(f"DOEK vallend (#14): {len(zs)} punten, z {min(zs):.3f}..{max(zs):.3f}, schedeltop {kruin:.3f}")


def cape_aanleggen(doek, mantel, vrij=0.012, k=0.35, z_hals=1.40):
    """Ronde 9 (R5/R12, regisseur v10: "stijve, brede Europese nonnenkap"): ná de simulatie de cape (panden van de
    doek onder de hals) tegen schouders en borst leggen: wat verder dan `vrij` van de mantel af staat houdt `k` van
    die overmaat (de doek valt zacht langs het lijf i.p.v. als een tent breed over de schouders). Overgang naar de
    kap 6 cm (de doek blijft op de kruin liggen); cape_op_mantel houdt daarna de afstand tot de mantel."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(mantel, dg)
    n, som = 0, 0.0
    for v in doek.data.vertices:
        w = 1.0 - _glad((v.co.z - (z_hals - 0.06)) / 0.06)
        if w <= 0.0:
            continue
        loc, nor, _, d = bvh.find_nearest(v.co, 0.25)
        if loc is None or d <= vrij:
            continue
        nieuw = vrij + (d - vrij) * (k + (1.0 - k) * (1.0 - w))
        v.co = loc + (v.co - loc).normalized() * nieuw
        som += d - nieuw
        n += 1
    doek.data.update()
    print(f"CAPE aangelegd: {n} punten, gem. {som / max(n, 1) * 1000:.1f} mm naar de mantel")


def cape_strijken(doek, keer=4):
    """Ronde 8 (R3, regisseur v09: Mahrokhs doek "verfrommeld"): Taubin-strijken van de cape (de panden), zonder de
    zoom en de vrije voorranden: kleine kreukels van één vakje weg, de grote vallende plooien blijven."""
    panelen = list(doek.get("panelen", []))
    if "paneel" not in doek.data.attributes or "cape" not in panelen or keer <= 0:
        return
    pan = doek.data.attributes["paneel"].data
    ids, kap = set(), set()
    for poly in doek.data.polygons:
        (ids if panelen[pan[poly.index].value] == "cape" else kap).update(poly.vertices)
    ids -= kap
    if not ids:
        return
    bm = bmesh.new()
    bm.from_mesh(doek.data)
    bm.verts.ensure_lookup_table()
    gebied = [v for v in bm.verts if v.index in ids and not v.is_boundary]
    for _ in range(keer):
        for lam in (0.5, -0.53):
            nieuw = {}
            for v in gebied:
                b = [e.other_vert(v).co for e in v.link_edges]
                nieuw[v] = v.co + (sum(b, Vector()) / len(b) - v.co) * lam
            for v, q in nieuw.items():
                v.co = q
    bm.to_mesh(doek.data)
    bm.free()
    print(f"CAPE gestreken: {len(gebied)} punten, {keer}x")


def kruin_glad(doek, face, z_van=1.555, ruim=0.009, keer=14):
    """Ronde 7 (R5; regisseur v08 "Golnars doek boven verfrommeld"): het voorste eind van de kruinnaad gaf een
    frommel/puntje boven het voorhoofd. Bovenkant van de kap (boven z_van, voorste helft) gladstrijken met een
    zachte overgang, daarna overal minstens `ruim` buiten het hoofd (koepel)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    R = patroon.hoofdveld(face)
    bm = bmesh.new()
    bm.from_mesh(doek.data)
    w = {}
    for v in bm.verts:
        if v.co.z > z_van and not v.is_boundary:
            f = min(1.0, (v.co.z - z_van) / 0.03) * min(1.0, max(0.0, (R.cy + 0.04 - v.co.y) / 0.06))
            if f > 0:
                w[v] = f
    for _ in range(keer):
        nieuw = {}
        for v, f in w.items():
            buren = [e.other_vert(v).co for e in v.link_edges]
            if buren:
                m = sum(buren, Vector()) / len(buren)
                nieuw[v] = v.co.lerp(m, 0.5 * f)
        for v, c in nieuw.items():
            v.co = c
    n = 0
    for v in w:
        a = math.atan2(v.co.y - R.cy, v.co.x - R.cx)
        r = math.hypot(v.co.x - R.cx, v.co.y - R.cy)
        rmin = R(v.co.z, a, kruin=1.645) + ruim
        if r < rmin:
            k = rmin / max(r, 1e-6)
            v.co.x, v.co.y = R.cx + (v.co.x - R.cx) * k, R.cy + (v.co.y - R.cy) * k
            n += 1
    bm.to_mesh(doek.data)
    bm.free()
    print(f"KRUIN glad: {len(w)} punten gestreken, {n} naar buiten")


def doek_gewichten(o):
    """Gewichten van de hoofddoek per hoogte (vrouwenmaat): head boven 1,47 m, dan neck_01, onderaan spine_05 en
    opzij de sleutelbeenderen."""
    gs = {n: o.vertex_groups.new(name=n) for n in ("head", "neck_01", "spine_05", "clavicle_l", "clavicle_r")}
    for v in o.data.vertices:
        z, x = v.co.z, v.co.x
        if z >= 1.47:
            gs["head"].add([v.index], 1.0, "REPLACE")
        elif z >= 1.39:
            t = (z - 1.39) / 0.08
            gs["head"].add([v.index], t, "REPLACE")
            gs["neck_01"].add([v.index], 1.0 - t, "REPLACE")
        else:
            t = max(0.0, (z - 1.29) / 0.10)
            side = min(1.0, abs(x) / 0.15) * 0.4
            gs["neck_01"].add([v.index], t * (1.0 - side), "REPLACE")
            gs["spine_05"].add([v.index], (1.0 - t) * (1.0 - side), "REPLACE")
            gs["clavicle_l" if x > 0 else "clavicle_r"].add([v.index], side, "REPLACE")


def kopieer_gewichten(src, dst):
    """Gewichten van het dichtstbijzijnde punt van src (v07: borduurranden volgen de mantel precies)."""
    from mathutils.kdtree import KDTree
    kd = KDTree(len(src.data.vertices))
    for v in src.data.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    namen = {g.index: g.name for g in src.vertex_groups}
    groepen = {}
    for v in dst.data.vertices:
        _, i, _ = kd.find(v.co)
        for g in src.data.vertices[i].groups:
            n = namen[g.group]
            if n not in groepen:
                groepen[n] = dst.vertex_groups.get(n) or dst.vertex_groups.new(name=n)
            groepen[n].add([v.index], g.weight, "REPLACE")


def mouwranden(arm, shell):
    """Borduurrand om elke mouw (v07), 6 cm breed, net boven het einde van de mouw; buis langs de onderarm."""
    uit = []
    mw = arm.matrix_world
    for side in ("l", "r"):
        A = mw @ arm.data.bones[f"lowerarm_{side}"].head_local
        B = mw @ arm.data.bones[f"hand_{side}"].head_local
        A.z, B.z = naar_vrouw(A.z), naar_vrouw(B.z)
        d = (B - A).normalized()
        L = (B - A).length
        pts = []
        for v in shell.data.vertices:
            q = v.co - A
            t = q.dot(d)
            r = (q - d * t).length
            if 0.4 * L < t < 1.3 * L and r < 0.09:
                pts.append((t, r, q - d * t))
        if not pts:
            continue
        t_end = max(t for t, _, _ in pts)
        e1 = d.cross(Vector((0, 0, 1))).normalized()
        e2 = d.cross(e1).normalized()
        seg = 32
        ts = [t_end - 0.065 + 0.012 * k for k in range(6)]
        straal = []
        for tt in ts:
            rr = [0.0] * seg
            for t, r, perp in pts:
                if abs(t - tt) < 0.012:
                    a = math.atan2(perp.dot(e2), perp.dot(e1)) % (2 * math.pi)
                    i = int(round(a / (2 * math.pi) * seg)) % seg
                    rr[i] = max(rr[i], r)
            m = max(rr) if max(rr) > 0 else 0.04
            straal.append([max(x, m * 0.85) + 0.005 for x in rr])
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new(UV)
        grid = [[bm.verts.new(A + d * tt + (e1 * math.cos(2 * math.pi * i / seg) + e2 * math.sin(2 * math.pi * i / seg))
                              * straal[j][i]) for i in range(seg)] for j, tt in enumerate(ts)]
        for j in range(len(ts) - 1):
            for i in range(seg):
                k = (i + 1) % seg
                f = bm.faces.new([grid[j][i], grid[j][k], grid[j + 1][k], grid[j + 1][i]])
                f.smooth = True
                for loop, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    loop[uv].uv = (u / seg * 0.25, v / (len(ts) - 1))     # omtrek ~0,25 m -> zelfde motiefmaat
        bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median() - A
            if f.normal.dot(c - d * c.dot(d)) < 0:
                f.normal_flip()
        me = bpy.data.meshes.new(f"Mouwrand_{side}")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f"Mouwrand_{side}", me)
        bpy.context.collection.objects.link(o)
        o.parent = arm
        kopieer_gewichten(shell, o)
        uit.append(o)
    return uit


def voorband(arm, shell):
    """Borduurband langs de voorkant van het bovenstuk (v07), 6 cm breed, van onder de hoofddoek tot onder de sjerp."""
    zs = [1.30 - 0.0125 * k for k in range(29)]          # 1,30 .. 0,95
    xs = [-0.03 + 0.015 * k for k in range(5)]
    front = {}
    for v in shell.data.vertices:
        for j, z in enumerate(zs):
            if abs(v.co.z - z) < 0.01:
                for i, x in enumerate(xs):
                    if abs(v.co.x - x) < 0.012:
                        front[(j, i)] = min(front.get((j, i), 1.0), v.co.y)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    grid = []
    for j, z in enumerate(zs):
        rij = []
        for i, x in enumerate(xs):
            y = front.get((j, i), front.get((j, 2), -0.12)) - 0.005
            rij.append(bm.verts.new((x, y, z)))
        grid.append(rij)
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            f = bm.faces.new([grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]])
            f.smooth = True
            for loop, (jj, ii) in zip(f.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))):
                loop[uv].uv = ((1.30 - zs[jj]) / 2.3 * 2.0, ii / (len(xs) - 1))   # langs de band = u
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    me = bpy.data.meshes.new("Voorband")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Voorband", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    kopieer_gewichten(shell, o)
    return o


def knoop_en_slippen(arm, body, rok, touw=False):
    """v08: knoop vooraan links in de sjerp met twee slippen die tot 0,62 m afhangen (gewichten van de rok).
    Ronde 3, touw=True: kleine knoop (1,4 cm) met twee dunne touweinden."""
    cx, cy, rx, ry = doorsnede(body, 0.95)
    a = math.radians(-90 + 22)                          # iets links van het midden (links = +X)
    kx, ky = cx + (rx + 0.036) * math.cos(a), cy + (ry + 0.036) * math.sin(a)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.016 if touw else 0.028)
    bmesh.ops.scale(bm, vec=(1.0, 0.6, 0.8), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(kx, ky - 0.006, 0.955), verts=bm.verts)
    for f in bm.faces:
        f.smooth = True
    # slippen: band van 5,5 / 4,5 cm breed, licht golvend, van de knoop naar beneden en iets naar buiten
    for off, breed, lang in (((-0.008, 0.013, 0.22), (0.009, 0.012, 0.17)) if touw else
                             ((-0.018, 0.055, 0.33), (0.022, 0.045, 0.27))):
        rijen = []
        n = 14
        for j in range(n + 1):
            t = j / n
            z = 0.945 - lang * t
            x = kx + off + 0.02 * t + 0.006 * math.sin(t * 7 + off * 50)
            rr = doorsnede(rok, max(z, 0.6), band=0.02)
            y = min(ky - 0.004, rr[1] - rr[3] - 0.008)  # altijd voor de rok
            rijen.append([bm.verts.new((x - breed / 2, y, z)), bm.verts.new((x + breed / 2, y - 0.002, z))])
        for j in range(n):
            f = bm.faces.new([rijen[j][0], rijen[j][1], rijen[j + 1][1], rijen[j + 1][0]])
            f.smooth = True
            for loop, (u, v) in zip(f.loops, ((0, j), (1, j), (1, j + 1), (0, j + 1))):
                loop[uv].uv = (u, v / n)
    bm.normal_update()
    me = bpy.data.meshes.new("Sjerpknoop")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Sjerpknoop", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    kopieer_gewichten(rok, o)
    return o


def _rijen_mesh(naam, rijen, gesloten=False, arm=None, buiten=None):
    """Mesh van rijen punten (elke rij even lang); gesloten = rij is een ring. buiten: punt binnenin (normalen weg
    daarvan) of None. UV: (index langs de rij, rij) * 1 cm."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    vs = [[bm.verts.new(p) for p in rij] for rij in rijen]
    n = len(rijen[0])
    for j in range(len(rijen) - 1):
        for i in range(n if gesloten else n - 1):
            k = (i + 1) % n
            f = bm.faces.new([vs[j][i], vs[j][k], vs[j + 1][k], vs[j + 1][i]])
            f.smooth = True
            for loop, (x, y) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (x * 0.01, y * 0.01)
    bm.normal_update()
    if buiten is not None and bm.faces:
        som = sum(f.normal.dot(f.calc_center_median() - buiten) for f in bm.faces)
        if som < 0:
            for f in bm.faces:
                f.normal_flip()
    me = bpy.data.meshes.new(naam)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(naam, me)
    bpy.context.collection.objects.link(o)
    if arm:
        o.parent = arm
    return o


def hemd(arm, botser, tuniek, vorm, assen, mouw_eind, z_v, uit=0.003, lijf=None, boord=(0.040, 0.012)):
    """Ronde 7 (R4, moodboard #1/#8): zichtbare hemdlaag onder de mantel: staande boord om de hals, een bef die de
    V van de overslag vult (tot z_v - 4 cm, onder de mantel) en manchetten die 3-4 cm onder de mouw uitkomen.
    Vormen via stralen vanuit de as op het botslichaam (romp/hals/arm), `uit` erbuiten. Vrouwenmaat.
    Ronde 12 (R3, regisseur v13: "hemdkraag dik blok"): de boord is `boord[0]` hoog (was 6,5 cm) en reikt `boord[1]`
    boven de achterhals van de mantel; met `lijf` ligt het bovenste deel 3 mm om de hals zelf (niet om het ruime
    botslichaam), onderaan loopt hij uit naar het botslichaam (blijft onder de mantel): een dunne staande band."""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(botser, bpy.context.evaluated_depsgraph_get())
    bvh_l = BVHTree.FromObject(lijf, bpy.context.evaluated_depsgraph_get()) if lijf is not None else None
    achter = [v.co for v in tuniek.data.vertices if abs(v.co.x) < 0.025 and v.co.y > 0]
    z_hals = max(q.z for q in achter)                 # achterhals van de mantel
    delen = []

    def raak(o_, d):
        loc, _, _, _ = bvh.ray_cast(o_, d, 0.4)
        return loc
    # boord: ring om de hals
    seg = 48
    rijen = []
    for j in range(6):
        z = z_hals + boord[1] - boord[0] + boord[0] * j / 5
        cy = 0.025 * min(1.0, max(0.0, (z - 1.28) / 0.22))
        o_ = Vector((0.0, cy, z))
        rij = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            d = Vector((math.cos(a), math.sin(a), 0.0))
            q = raak(o_, d)
            q = (q if q else o_ + d * 0.06) + d * (uit - 0.0012 + 0.002 * j / 5)   # onderrand onder de bef
            if bvh_l is not None:                     # ronde 12: bovenkant om de hals (dun), onderaan naar de botser
                ql, _, _, _ = bvh_l.ray_cast(o_, d, 0.4)
                if ql is not None:
                    ql = ql + d * 0.003
                    w = _glad((z - (z_hals - 0.012)) / 0.016)
                    if (ql - o_).dot(d) < (q - o_).dot(d):
                        q = q.lerp(ql, w)
            rij.append(q)
        rijen.append(rij)
    delen.append(_rijen_mesh("Boord", rijen, gesloten=True, buiten=Vector((0, 0.01, z_hals))))
    # bef: voorkant van de romp, van onder de V tot onder de boord
    rijen = []
    z0, z1 = z_v - 0.04, z_hals - 0.006              # tot in de boord (open V: geen naad zichtbaar)
    nz = max(2, int((z1 - z0) / 0.012))
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        o_ = Vector((0.0, -0.005 if z < 1.28 else 0.025 * min(1.0, (z - 1.28) / 0.22), z))
        rij = []
        for i in range(21):
            a = -math.pi / 2 + (i / 20 - 0.5) * 1.5
            d = Vector((math.cos(a), math.sin(a), 0.0))
            q = raak(o_, d)
            rij.append((q if q else o_ + d * 0.12) + d * uit)
        rijen.append(rij)
    delen.append(_rijen_mesh("Bef", rijen, buiten=Vector((0, 0.0, (z0 + z1) / 2))))
    # manchetten
    for sx, as_ in assen.items():
        rijen = []
        # ronde 13 (R3, regisseur v14: "manchetten dikke witte buizen"): korter (2,2 cm onder de mouw uit, was 4),
        # buiten de mouw naar de pols zelf (lichaam + 3 mm i.p.v. het ruime botslichaam) met zachte plooitjes, de
        # rand iets naar binnen omgeslagen: een dunne hemdsmouw i.p.v. een buis
        s1 = min(mouw_eind + 0.022, as_.s[-1] + 0.01)
        for j in range(7):
            s_ = mouw_eind - 0.035 + (s1 - mouw_eind + 0.035) * j / 6
            t, boven, voor = as_.stelsel(s_)
            o_ = as_.punt(s_)
            rij = []
            fl = max(0.0, (s_ - mouw_eind) / 0.022)
            for i in range(32):
                ph = 2 * math.pi * i / 32
                d = boven * math.cos(ph) + voor * math.sin(ph)
                q = raak(o_, d)
                q = (q if q else o_ + d * 0.035) + d * (uit + 0.001)
                if bvh_l is not None and fl > 0.0:
                    ql, _, _, _ = bvh_l.ray_cast(o_, d, 0.2)
                    if ql is not None:
                        ql = ql + d * (0.003 + 0.0012 * (0.5 + 0.5 * math.sin(7 * ph + 1.3 * j)))
                        if (ql - o_).dot(d) < (q - o_).dot(d):
                            q = q.lerp(ql, _glad(fl * 1.6))
                if j == 6:                            # omgeslagen rand
                    q = q - d * 0.0012
                rij.append(q)
            rijen.append(rij)
        m_ = _rijen_mesh(f"Manchet_{sx}", rijen, gesloten=True)
        bm = bmesh.new()                              # normalen weg van de as
        bm.from_mesh(m_.data)
        bm.normal_update()
        c = as_.punt(mouw_eind)
        if sum(f.normal.dot(f.calc_center_median() - c) for f in bm.faces) < 0:
            for f in bm.faces:
                f.normal_flip()
        bm.to_mesh(m_.data)
        bm.free()
        delen.append(m_)
    for x in bpy.data.objects:
        x.select_set(x in delen)
    bpy.context.view_layer.objects.active = delen[0]
    bpy.ops.object.join()
    h = delen[0]
    h.name = "Hemd"
    h.parent = arm
    kopieer_gewichten(vorm, h)
    print(f"HEMD: {len(h.data.vertices)} punten, achterhals {z_hals:.3f} m, V tot {z_v:.3f} m")
    return h


def hemd_onder(hemd_o, mantel, diep=0.0048, bereik=0.025):
    """Ronde 13 (R13, regisseur v14: "witte puntjes op de schoudernaad achter"): het hemd stak bij de schoudernaden
    door de mantel. Elk hemdpunt dat naast (niet voorbij de rand van) de mantel ligt, gaat tot `diep` onder het
    mantelvlak (mantel 3 mm dik naar binnen + hemd 1,5 mm + marge). Zichtbare delen (boord boven de hals, bef in de
    V, manchet voorbij de mouw) liggen voorbij een rand en blijven."""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co for v in mantel.data.vertices], [tuple(p.vertices) for p in mantel.data.polygons])
    tel = [p.normal.dot(Vector((p.center.x, p.center.y + 0.01, 0.0))) > 0 for p in mantel.data.polygons
           if abs(p.center.x) < 0.12 and 1.0 < p.center.z < 1.25]
    teken = 1.0 if sum(tel) >= len(tel) / 2 else -1.0  # normalen van de mantel naar buiten?
    n = 0
    for v in hemd_o.data.vertices:
        loc, nor, _, d = bvh.find_nearest(v.co, bereik)
        if loc is None:
            continue
        nor = nor * teken
        h = (v.co - loc).dot(nor)
        if abs(h) < 0.7 * d:                          # voorbij een rand van de mantel (zichtbaar deel)
            continue
        if h > -diep:
            v.co = v.co + nor * (-diep - h)
            n += 1
    hemd_o.data.update()
    print(f"HEMD onder de mantel: {n} punten (tot {diep * 1000:.1f} mm onder het mantelvlak), normalen {teken:+.0f} "
          f"({sum(tel)}/{len(tel)} naar buiten)")


def mouw_taps(o, assen, botser, maat, vrij=0.007):
    """Ronde 7 (R13): mouw taps naar de pols ná de simulatie (taps in het patroon of als krimp in de simulatie liet
    de mouwen instorten): punten van de onderste 60 % van de mouw naar de armas trekken, aan de pols tot
    mouw_pols/mouw_omtrek van hun afstand, maar nooit dichter dan `vrij` bij het botslichaam (straal vanaf de as)."""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(botser, bpy.context.evaluated_depsgraph_get())
    panelen = list(o.get("panelen", []))
    pan = o.data.attributes["paneel"].data
    uvl = o.data.uv_layers[0].data
    Ls, k_pols = maat["mouw_lengte"], maat["mouw_pols"] / maat["mouw_omtrek"]
    vv = {}
    for poly in o.data.polygons:
        naam = panelen[pan[poly.index].value]
        if naam.startswith("mouw"):
            sx = 1 if naam.endswith("_l") else -1
            for li in poly.loop_indices:
                vv[o.data.loops[li].vertex_index] = (sx, uvl[li].uv[1])
    n = 0
    for vi, (sx, v) in vv.items():
        t0 = maat.get("taps_van", 0.40)              # ronde 8 (Mahrokh): eerder beginnen en ook boven
        kb = maat.get("taps_boven", 1.0)             # nauwer (bovenarm), vanaf de schoudernaad overvloeiend
        t = min(1.0, max(0.0, (v - t0 * Ls) / ((0.90 - t0) * Ls)))
        f = (1.0 + (kb - 1.0) * min(1.0, max(0.0, v / max(t0 * Ls, 1e-3)))) if v < t0 * Ls else kb + (k_pols - kb) * t
        if f >= 0.999:
            continue
        as_ = assen[sx]
        p = o.data.vertices[vi].co
        s_ = min(range(len(as_.p)), key=lambda i: (as_.p[i] - p).length)
        c = as_.p[s_]
        r = p - c
        r -= as_.richting(as_.s[s_]) * r.dot(as_.richting(as_.s[s_]))
        if r.length < 1e-5:
            continue
        d = r.normalized()
        loc, _, _, _ = bvh.ray_cast(c, d, 0.3)
        r_min = ((loc - c).dot(d) if loc else 0.03) + vrij
        nieuw = max(r.length * f, min(r.length, r_min))
        o.data.vertices[vi].co = p + d * (nieuw - r.length)
        n += 1
    print(f"MOUW taps: {n} punten naar de arm (pols {k_pols:.2f} van de mouwwijdte)")


def romp_plat(o, botser, vrij=0.010, k_min=0.15, zones=(0.86, 0.90, 1.05, 1.20, 1.30), k_borst=0.6,
              plooi=0.0045, glad=6, oksel=False, lijf=None, lijf_vrij=0.014, rug=1.0, rug_plooi=0.7, rug_vrij=None,
              taille=None, rug_lijf=True, rug_glad=0, rug_drapeer=0.0):
    """Ronde 8 (R1/R2/R13, regisseur v09: "romp bloest boven de sjerp, bulten op de borst"): ná de simulatie de
    romp (voor- en achterpand, geen mouwen) boven de sjerp plat op het lichaam leggen, zoals mouw_taps de mouwen.
    Per punt: straal vanaf de romp-as tot het botslichaam (r_b); wat verder uitsteekt dan r_b + `vrij` houdt alleen
    k(z) van zijn overmaat: onder zones[0] 1 (blijft), van zones[1] tot zones[2] `k_min` (net boven de sjerp plat),
    naar zones[3] `k_borst`, bij zones[4] weer 1 (schouders). Dan Taubin-strijken van dat gebied (weg met de bulten
    en hoekige vlakjes) en zachte trekplooien (`plooi` m) als waaier van de schouders naar de knoop van de sjerp
    (voor) en naar het midden van de rug (achter): smalle ruggen, brede dalen, uitlopend bij sjerp en schouder.
    Ronde 11 (regisseur v12: "ruggen Yadgar/Jalal breed en blokvormig, ruggen glad"): achter (achter de as) geldt
    k x `rug` en `rug_vrij` (i.p.v. `vrij`), tot de schouderbladen (zones[4]); rugplooien
    `rug_plooi` x `plooi` (was vast 0,7).
    Ronde 12 (regisseur v13: "geen taille boven de sjerp"): met `taille` (m) geldt opzij (zijnaad, |richting x| > 0,5)
    tussen zones[1] en zones[2] + 4 cm lichaam + `taille` i.p.v. `lijf_vrij` (zacht uitlopend naar boven).
    Ronde 13 (regisseur v14: "Kamrans rug als huid op spieren", "alle mannen rugplooien zoals Hovsep"): met
    `rug_lijf` False volgt de rug het lichaam niet (dat gaf schouderbladen en ruggengraat), `rug_glad` extra
    strijkrondes op de rug tot boven de schouderbladen, en `rug_drapeer` (m) vervangt de waaier achter (die las als
    spieren) door gedrapeerde plooien: onregelmatige, licht schuine plooien die bij de sjerp ontstaan (stof die in de
    sjerp is samengetrokken) en naar de schouderbladen uitlopen, plus enkele schuine trekplooien van de schouderbladen
    naar de zij."""
    from mathutils import noise
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(botser, bpy.context.evaluated_depsgraph_get())
    # ronde 9 (Kamran/Hovsep "brede doos"): het botslichaam komt uit Taro's ruime hoodie (opzij breed); met `lijf`
    # (het lichaam zelf) geldt ook: niet verder dan lichaam + `lijf_vrij`
    bvh_l = BVHTree.FromObject(lijf, bpy.context.evaluated_depsgraph_get()) if lijf is not None else None
    panelen = list(o.get("panelen", []))
    pan = o.data.attributes["paneel"].data
    mouw = set()
    romp = set()
    for poly in o.data.polygons:
        naam = panelen[pan[poly.index].value]
        # ronde 9 (oksel=True, Kamran/Hovsep "oksel ruim"): de okselwig (gusset) gaat mee met de romp
        (mouw if naam.startswith(("mouw",) if oksel else ("mouw", "gusset")) else romp).update(poly.vertices)
    romp -= mouw
    bv = [v.co for v in botser.data.vertices]
    as_y = {}                                         # midden (y) van het botslichaam per cm hoogte

    def cy(z):
        k = round(z, 2)
        if k not in as_y:
            b = [q.y for q in bv if abs(q.z - k) < 0.008 and abs(q.x) < 0.12]
            as_y[k] = (min(b) + max(b)) / 2 if b else -0.01
        return as_y[k]
    z0, z1, z2, z3, z4 = zones

    def k_van(z):
        if z < z0 or z > z4:
            return 1.0
        if z < z1:
            return 1.0 + (k_min - 1.0) * _glad((z - z0) / (z1 - z0))
        if z < z2:
            return k_min
        if z < z3:
            return k_min + (k_borst - k_min) * _glad((z - z2) / (z3 - z2))
        return k_borst + (1.0 - k_borst) * _glad((z - z3) / (z4 - z3))
    vs = o.data.vertices
    n, som, n_l = 0, 0.0, 0
    for vi in romp:
        p = vs[vi].co
        achter = p.y > cy(p.z)
        k = k_van(p.z)
        if achter and rug < 1.0 and z1 < p.z < z4:   # ronde 11: rug smaller (tot de schouderbladen; erboven
            if p.z > z3:                              # stak het hemd dan door de hals)
                k = min(k, k_borst * rug + (1.0 - k_borst * rug) * _glad((p.z - z3) / (z4 - z3)))
            else:
                k *= rug
        if k >= 0.999:
            continue
        c = Vector((0.0, cy(p.z), p.z))
        d = Vector((p.x - c.x, p.y - c.y, 0.0))
        r = d.length
        if r < 1e-4:
            continue
        d /= r
        loc, _, _, _ = bvh.ray_cast(c, d, 0.5)
        if loc is None:
            continue
        rb = (loc - c).dot(d) + (rug_vrij if achter and rug_vrij is not None else vrij)
        if bvh_l is not None and not (achter and not rug_lijf):
            lv = lijf_vrij
            if taille is not None:                    # ronde 12: taille opzij
                lv += (taille - lijf_vrij) * _glad((abs(d.x) - 0.5) / 0.3) * (1.0 - _glad((p.z - z2 - 0.04) / 0.10))
            loc2, _, _, _ = bvh_l.ray_cast(c, d, 0.5)
            if loc2 is not None and (loc2 - c).dot(d) + lv < rb:
                rb = (loc2 - c).dot(d) + lv
                n_l += 1
        if r > rb:
            nieuw = rb + (r - rb) * k
            vs[vi].co = p + d * (nieuw - r)
            som += r - nieuw
            n += 1
    # Taubin-strijken alleen in het platgelegde gebied (randen van het gebied en losse randen blijven)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    gebied = [v for v in bm.verts if v.index in romp and z1 - 0.02 < v.co.z < z3 and not v.is_boundary]
    for it in range(glad):
        for lam in (0.5, -0.53):
            nieuw = {}
            for v in gebied:
                buren = [e.other_vert(v).co for e in v.link_edges]
                if buren:
                    m_ = sum(buren, Vector()) / len(buren)
                    nieuw[v] = v.co + (m_ - v.co) * lam
            for v, q in nieuw.items():
                v.co = q
    if rug_glad:                                      # ronde 13: rug glad tot boven de schouderbladen
        rug_g = [v for v in bm.verts if v.index in romp and z1 < v.co.z < z4 + 0.03 and not v.is_boundary
                 and v.co.y > cy(v.co.z)]
        for it in range(rug_glad):
            for lam in (0.5, -0.53):
                nieuw = {}
                for v in rug_g:
                    w = _glad((v.co.z - z1) / 0.04) * (1.0 - _glad((v.co.z - z4) / 0.03))
                    buren = [e.other_vert(v).co for e in v.link_edges]
                    if buren:
                        nieuw[v] = v.co + (sum(buren, Vector()) / len(buren) - v.co) * lam * w
                for v, q in nieuw.items():
                    v.co = q
    bm.to_mesh(o.data)
    bm.free()
    # trekplooien: waaier vanaf het knooppunt (voor) / midden rug (achter) op de sjerp naar de schouders
    kx = 0.15 * math.cos(KNOOP_HOEK)
    np_ = 0
    for vi in romp:
        p = vs[vi].co
        if not (z1 - 0.02 < p.z < z4):
            continue
        voor = p.y < cy(p.z)
        if not voor and rug_drapeer:                  # ronde 13: gedrapeerde rugplooien i.p.v. de waaier
            c = Vector((0.0, cy(p.z), p.z))
            d = Vector((p.x, p.y - c.y, 0.0))
            if d.length < 1e-4:
                continue
            h = p.z - z1                              # hoogte boven de sjerp
            xs = p.x * (1.0 - 0.9 * h)                # plooien lopen naar boven iets naar het midden
            ph = 2 * math.pi * xs / 0.055 + 2.2 * noise.noise(Vector((p.x * 9.0, 0.3, 1.7))) + 1.5 * h
            f1 = max(0.0, 0.5 + 0.5 * math.cos(ph)) ** 2
            a1 = rug_drapeer * (1.0 - _glad((h - 0.04) / 0.16)) * (0.6 + 0.4 * noise.noise(Vector((p.x * 6.0, 2.1, 0.4))))
            sx = 1.0 if p.x > 0 else -1.0             # schuine trekplooien schouderblad -> zij (onder de oksel)
            u = abs(p.x) * 0.8 + (p.z - 1.18) * 0.6
            f2 = max(0.0, 0.5 + 0.5 * math.cos(2 * math.pi * u / 0.06 + sx * 0.7)) ** 2
            a2 = 0.6 * rug_drapeer * _glad((abs(p.x) - 0.04) / 0.05) * _glad((p.z - (z1 + 0.10)) / 0.06)                 * (1.0 - _glad((p.z - 1.24) / 0.05))
            vs[vi].co = p + d.normalized() * (a1 * (f1 - 0.3) + a2 * (f2 - 0.3))
            np_ += 1
            continue
        K = Vector((kx if voor else 0.0, 0.0, 0.95))
        dx, dz = p.x - K.x, p.z - K.z
        rho = math.hypot(dx, dz)
        th = math.atan2(dx, dz)                       # 0 = recht omhoog, +-0,45 = naar de schouders
        if abs(th) > 1.1:
            continue
        a = plooi * _glad((rho - 0.04) / 0.08) * (1.0 - _glad((rho - 0.24) / 0.10)) * (1.0 - _glad((abs(th) - 0.7) / 0.4))
        if not voor:
            a *= rug_plooi
        f = 0.5 + 0.5 * math.cos(2 * math.pi * th / 0.36 + (0.0 if voor else 1.0))
        c = Vector((0.0, cy(p.z), p.z))
        d = Vector((p.x, p.y - c.y, 0.0))
        if d.length < 1e-4:
            continue
        vs[vi].co = p + d.normalized() * a * (f * f - 0.3)
        np_ += 1
    o.data.update()
    print(f"ROMP plat: {n} punten naar het lijf (gem. {som / max(n, 1) * 1000:.1f} mm; {n_l} begrensd door het lichaam), {len(gebied)} gestreken, "
          f"{np_} met trekplooien ({plooi * 1000:.1f} mm)")


def schouder_rond(o, botser, schouders, k=0.35, vrij=0.008, straal=0.10, glad=5):
    """Ronde 10 (R13, regisseur v11: "Yadgar schouders blokkig"): de T-snit geeft een hoek waar de schouderlijn in
    de mouw overgaat. Rond elk schoudergewricht (mouw én romp): wat verder dan botslichaam + `vrij` uitsteekt
    (straal vanuit het gewricht) houdt `k` van die overmaat, aflopend tot `straal` + 6 cm en naar onder (oksel blijft);
    daarna Taubin-gestreken."""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(botser, bpy.context.evaluated_depsgraph_get())
    vs = o.data.vertices
    gewicht = {}
    n, som = 0, 0.0
    for v in vs:
        p = v.co
        for S in schouders:
            dvec = p - S
            r = dvec.length
            w = (1.0 - _glad((r - straal) / 0.06)) * _glad((p.z - (S.z - 0.05)) / 0.05)
            if w <= 0.0 or r < 1e-4:
                continue
            d = dvec / r
            loc, _, _, _ = bvh.ray_cast(S, d, 0.4)
            if loc is None:
                continue
            rb = (loc - S).dot(d) + vrij
            if r > rb:
                nieuw = rb + (r - rb) * (1.0 - w * (1.0 - k))
                v.co = S + d * nieuw
                som += r - nieuw
                n += 1
            gewicht[v.index] = max(gewicht.get(v.index, 0.0), w)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    gebied = [(bm.verts[i], w) for i, w in gewicht.items() if not bm.verts[i].is_boundary]
    for _ in range(glad):
        for lam in (0.5, -0.53):
            nieuw = {}
            for v, w in gebied:
                b = [e.other_vert(v).co for e in v.link_edges]
                nieuw[v] = v.co + (sum(b, Vector()) / len(b) - v.co) * lam * w
            for v, q in nieuw.items():
                v.co = q
    bm.to_mesh(o.data)
    bm.free()
    print(f"SCHOUDER rond: {n} punten (gem. {som / max(n, 1) * 1000:.1f} mm), {len(gebied)} gestreken")


def strik(arm, pos, nor, bron, lang=(0.075, 0.06)):
    """Ronde 7 (R4): strik waarmee de overslag aan de zijkant vastzit: knoopje + twee korte linten. Gewichten van
    `bron` (de mantel)."""
    nor = nor.normalized()
    zij = Vector((0, 0, 1)).cross(nor).normalized()
    neer = nor.cross(zij).normalized()
    if neer.z > 0:
        neer = -neer
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.008)
    bmesh.ops.scale(bm, vec=(1.0, 0.7, 0.8), verts=r["verts"])
    bmesh.ops.translate(bm, vec=pos + nor * 0.004, verts=r["verts"])
    for k, (L, hoek) in enumerate(zip(lang, (-0.35, 0.3))):
        rijen = []
        for j in range(9):
            t = j / 8
            c = pos + nor * (0.004 - 0.002 * t) + neer * (L * t) + zij * (hoek * L * t + 0.004 * math.sin(t * 5 + k))
            w = 0.006 + 0.002 * t
            dw = zij * math.cos(0.8 * t * (1 if k else -1)) + nor * math.sin(0.8 * t * (1 if k else -1)) * 0.5
            rijen.append([bm.verts.new(c - dw * w), bm.verts.new(c + dw * w)])
        for j in range(8):
            f = bm.faces.new([rijen[j][0], rijen[j][1], rijen[j + 1][1], rijen[j + 1][0]])
            for loop, (x, y) in zip(f.loops, ((0, j), (1, j), (1, j + 1), (0, j + 1))):
                loop[uv].uv = (x * 0.01, y * 0.01)
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    me = bpy.data.meshes.new("Strik")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Strik", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    kopieer_gewichten(bron, o)
    return o


def sleutelbos(arm, body, rok):
    """v08: ijzeren sleutelbos aan de rechterheup (ring + 4 sleutels in een waaier); Mahrokh heeft de sleutels
    van de serai (KARAVAANLAND_BEWONERS.md). Gewichten van de rok."""
    cx, cy, rx, ry = doorsnede(body, 0.93)
    a = math.radians(180 + 20)                          # rechts (-X), iets naar voren
    hx, hy = cx + (rx + 0.04) * math.cos(a), cy + (ry + 0.04) * math.sin(a)
    bm = bmesh.new()
    bm.loops.layers.uv.new(UV)
    ring = bmesh.ops.create_circle(bm, cap_ends=False, segments=16, radius=0.022)
    # ring: dun buisje via een kleine torus is duur; vier korte cilindertjes langs de cirkel volstaan op afstand
    bmesh.ops.delete(bm, geom=ring["verts"], context="VERTS")
    for k in range(10):
        t = 2 * math.pi * k / 10
        c = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.0028, radius2=0.0028, depth=0.016)
        bmesh.ops.rotate(bm, verts=c["verts"], cent=(0, 0, 0),
                         matrix=__import__("mathutils").Matrix.Rotation(t + math.pi / 2, 3, "Y") @
                         __import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "X"))
        bmesh.ops.translate(bm, verts=c["verts"], vec=(hx + 0.022 * math.cos(t), hy, 0.905 + 0.022 * math.sin(t)))
    for k, hoek in enumerate((-22, -8, 6, 20)):
        h = math.radians(hoek)
        lang = 0.085 + 0.012 * (k % 2)
        top = Vector((hx + 0.022 * math.sin(h), hy, 0.905 - 0.022 * math.cos(h)))
        dirv = Vector((math.sin(h), 0, -math.cos(h)))
        c = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0035, radius2=0.0035, depth=lang)
        bmesh.ops.rotate(bm, verts=c["verts"], cent=(0, 0, 0), matrix=dirv.to_track_quat("Z", "Y").to_matrix())
        bmesh.ops.translate(bm, verts=c["verts"], vec=top + dirv * (0.012 + lang / 2))
        bit = bmesh.ops.create_cube(bm, size=1.0)       # baard van de sleutel
        bmesh.ops.scale(bm, vec=(0.012, 0.004, 0.018), verts=bit["verts"])
        bmesh.ops.rotate(bm, verts=bit["verts"], cent=(0, 0, 0), matrix=dirv.to_track_quat("Z", "Y").to_matrix())
        bmesh.ops.translate(bm, verts=bit["verts"], vec=top + dirv * (0.012 + lang - 0.012) + Vector((0.008, 0, 0)))
        oog = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.009)   # oog/greep
        bmesh.ops.scale(bm, vec=(1.0, 0.35, 1.0), verts=oog["verts"])
        bmesh.ops.translate(bm, verts=oog["verts"], vec=top + dirv * 0.009)
    bm.normal_update()
    me = bpy.data.meshes.new("Sleutelbos")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Sleutelbos", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    kopieer_gewichten(rok, o)
    return o


def tulband_wikkel(arm, face, slagen=6, hoogte=0.11, breed=0.062, onder=1.50, opzij=0.012, achter=0.016,
                   kantel=0.016, bol=0.008, laag=0.0055, boll=0.0028, plooi=0.0012, ruimte=0.011, kap_hoog=0.026,
                   kap_rib=0, kap_punt=0.0, inrol=0.013, staart=None, seg=200, dwars=15, groef=0.0040, kruis=1.5,
                   schuin=0.0, lip=0.0025, tuck=0.004, kruis_top=False):
    """Tulband met echte wikkelslagen (ronde 5, R5; vervangt `tulband` van v03, die in het spel een gebreide muts
    leek: ringen met rollen in de straal, zonder slagen of stofranden). Eén lange doek (lint) die `slagen` keer om een kalotje (muts) gewonden is, als spiraal: elke slag
    `laag` verder naar buiten (ligt óp de vorige) en hoger, zodat de onderrand van elke slag als dunne stofrand over
    de vorige valt. Per slag kantelt de doek (`kantel`, richting wisselt per slag: diagonalen die elkaar voor kruisen).
    Dwars over de band: lichte bolling (`boll`) en lengteplooien (`plooi`, verlopen langs de band), breedte golft.
    Begin achter (onder de volgende slag), einde voor-rechts ingestopt (smal, duikt onder de vorige slag).
    De bovenste slag rolt aan de bovenrand naar binnen (`inrol`); daar zit het kalotje (slot Kap, `kap_hoog` boven de
    rand, `kap_rib` naden/ribben, `kap_punt` knopje). `staart`: dict(lang, breed, hoek) = los afhangend einde achter.
    Ronde 11 (R5, regisseur v12: "tulbanden lezen op 2,6 m als gladde witte rollen"): elke slag krijgt een rond
    profiel met naar binnen gerolde randen (`groef` m: tussen twee slagen een schaduwgroef van enkele mm; dwars 15
    punten i.p.v. 9) en kantelt `kruis` x sterker (schuine banden die elkaar voor duidelijk kruisen).
    Ronde 12 (R5, regisseur v13: "Kamran, Jalal, Salim, Yadgar nog gladde rollen, ook van achter"): met `schuin` (m)
    kantelt elke slag om en om naar links/rechts (z + schuin x cos(a), teken wisselt per slag; de wissel valt achter,
    waar cos(a) = 0): opeenvolgende slagen kruisen elkaar voor én achter als een X, opzij liggen ze uit elkaar. Profiel
    als dakpannen i.p.v. ronde rollen: geen groef, de onderrand staat `lip` naar buiten (dunne stofrand met schaduw),
    de bovenhelft gaat `tuck` naar binnen onder de volgende slag.
    Ronde 13 (R5, regisseur v14: "Kamran/Jalal glad, Salim platte schotel, Ahmed gladde koker"): met `kruis_top`
    kantelen ook de bovenste slagen volop (de omhullende viel bij 4-5 slagen al na anderhalve slag terug: alleen
    één slag kruiste) en rolt de bovenste slag minder over de rand.
    Vorm van het hoofd uit patroon.hoofdveld (vrouwenmaat). Onderrand: voor `onder`, opzij `opzij` hoger (boven de
    oren), achter `achter` lager. Gewicht head; vlakattribuut "kap" (1 = kalotje)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    R = patroon.hoofdveld(face)
    cx, cy = R.cx, R.cy
    hoofdtop = max(p.z for p in face)
    tau = 2 * math.pi

    def z_onder(a):                                   # a: voor = -pi/2, links (+x) = 0, achter = +pi/2
        return onder + opzij * math.cos(a) ** 2 - achter * (1 + math.sin(a)) / 2

    def r_basis(z, a):                                # hoofd + ruimte (kalotje, haar); oren niet meegeteld
        return R(min(max(z, 1.515), 1.545), a) + ruimte

    stijg = (hoogte - breed) / max(1, slagen - 1) if slagen > 1 else 0.0   # per slag omhoog
    kantel *= kruis
    a_eind = -math.pi / 2 - 0.55                     # voor-rechts
    phi0 = math.pi / 2                                # achter
    phi1 = phi0 + tau * (slagen - 1) + ((a_eind - phi0) % tau)
    L = phi1 - phi0

    def punt(phi, s, zonder_eind=False):
        """Punt van de band: phi langs de doek (radialen om het hoofd), s dwars (-1 onder .. 1 boven)."""
        a = phi % tau
        t = (phi - phi0) / L
        n_slag = (phi - phi0) / tau
        env = max(0.0, min(1.0, n_slag / 0.8, (slagen - 0.5 - n_slag) / 2.0))
        rol = min(1.0, max(0.0, (n_slag - (slagen - 2.0)) / 0.8))   # bovenste slag rolt over de rand naar binnen
        if kruis_top:                                 # ronde 13: ook de bovenste slagen kantelen
            env = max(0.0, min(1.0, n_slag / 0.5, (slagen - 0.15 - n_slag) / 0.6))
            rol *= 0.6
        richting = -math.pi / 2 + 0.95 * math.cos(phi / 2 + 0.3)
        tilt = (schuin * env * math.cos(a) * (1 if int(math.floor(n_slag)) % 2 == 0 else -1)) if schuin else             kantel * env * math.cos(a - richting)
        zc = z_onder(a) + breed / 2 + stijg * min(n_slag, slagen - 1) + tilt             + rol * 0.45 * breed
        w = breed / 2 * (1 + 0.10 * math.sin(1.3 * phi + 0.5) + 0.05 * math.sin(3.1 * phi))
        # begin en einde smal (ingestopt)
        beg = min(1.0, (phi - phi0) / 0.6)
        eind = 1.0 if zonder_eind else min(1.0, (phi1 - phi) / 0.7)
        smal = (0.35 + 0.65 * beg ** 0.7) * (0.30 + 0.70 * eind ** 0.6)
        z = zc + s * w * smal
        # bovenste slag: bovenrand rolt naar binnen over de kruin
        su = max(0.0, (s + 0.3) / 1.3)
        z -= rol * 0.75 * w * su * su
        ztop = z_onder(a) + hoogte + 0.004            # bovenrand zacht begrensd: geen punten boven de kruin
        z = ztop - 0.006 * math.log1p(math.exp((ztop - z) / 0.006)) if z > ztop - 0.03 else z
        if schuin:                                    # ronde 12: zachte bodem (niet over de oren)
            zb_ = z_onder(a) - 0.003
            z = zb_ + 0.005 * math.log1p(math.exp((z - zb_) / 0.005)) if z < zb_ + 0.03 else z
        hz = (z - z_onder(a)) / max(0.03, hoogte)
        dr = laag * n_slag + bol * math.sin(math.pi * min(1.0, max(0.0, hz)))
        dr += boll * (1 - s * s) + plooi * (1 - s * s) ** 0.5 * math.sin(math.pi * (1.7 * s + 0.6 * math.sin(0.8 * phi + 1.1)))
        dr -= rol * inrol * su ** 1.5
        if schuin:                                    # ronde 12: dakpan: onderrand naar buiten, bovenhelft eronder
            dr += lip * (1.0 - _glad((s + 1.0) / 0.3)) - tuck * _glad((s - 0.1) / 0.9) * (1.0 - 0.7 * rol)
        else:
            dr -= groef * max(0.0, (abs(s) - 0.5) / 0.5) ** 2 * (1.0 - 0.6 * rol)   # ronde 11: randen naar binnen (groef)
        dr -= laag * 1.3 * (1.0 - eind) ** 1.5 + laag * 0.8 * (1.0 - beg) ** 1.5   # einde duikt onder de vorige slag
        r = r_basis(z, a) + dr
        return Vector((cx + r * math.cos(a), cy + r * math.sin(a), z))

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    kap_l = bm.faces.layers.int.new("kap")
    n = int(seg * L / tau)
    ss = [-1 + 2 * j / (dwars - 1) for j in range(dwars)]
    grid = [[bm.verts.new(punt(phi0 + L * i / n, s)) for s in ss] for i in range(n + 1)]
    for i in range(n):
        for j in range(dwars - 1):
            f = bm.faces.new([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]])
            f.smooth = True
            for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (ii / n * L * 0.30 / 0.9, jj / (dwars - 1) * breed / 0.9)

    # kalotje: rand = bovenrand van de bovenste slag (zonder ingestopt einde) - 2 mm, daaronder naar binnen, erboven
    # een koepel van kap_hoog (ribben: naden van de muts)
    ks = 64
    rand = []
    for i in range(ks):
        a = tau * i / ks
        phi = phi1 - tau + ((a - (phi1 - tau)) % tau)
        p = punt(phi, 1.0, zonder_eind=True)
        q = punt(phi, 0.6, zonder_eind=True)
        r = min(math.hypot(p.x - cx, p.y - cy), math.hypot(q.x - cx, q.y - cy)) - 0.003
        rand.append((r, p.z - 0.004))
    ringen = []
    for f_ in (1.0, 0.5):                             # onder de rand naar binnen (verstopt onder de slagen)
        rij = []
        for i, (r, zr) in enumerate(rand):
            z = zr - 0.035 * f_
            rin = R(min(max(z, 1.515), 1.545), tau * i / ks) + ruimte * 0.5
            rij.append((rin + (r - rin) * (1 - f_), z))
        ringen.append(rij)
    ringen.append(list(rand))
    nk = 10
    zmid = sum(z for _, z in rand) / ks
    for k in range(1, nk + 1):
        u = k / nk
        rij = []
        for i, (r, zr) in enumerate(rand):
            a = tau * i / ks
            rib = 1.0 + (0.07 * abs(math.cos(kap_rib / 2 * a)) ** 4 - 0.02 if kap_rib else 0.0) * math.sin(math.pi * min(1, u * 1.1))
            rr = r * (1.0 - 0.10 * math.sin(min(1.0, u * 3) * math.pi / 2)) * math.cos(u * math.pi / 2) ** 0.8 * rib   # binnen de rol
            zz = zr + (zmid + kap_hoog - zr) * math.sin(u * math.pi / 2) ** 1.1
            rij.append((max(rr, 0.002), zz))
        ringen.append(rij)
    kgrid = [[bm.verts.new((cx + r * math.cos(tau * i / ks), cy + r * math.sin(tau * i / ks), z))
              for i, (r, z) in enumerate(rij)] for rij in ringen]
    top = bm.verts.new((cx, cy, zmid + kap_hoog + kap_punt + 0.001))
    for j in range(len(kgrid)):
        for i in range(ks):
            q = (i + 1) % ks
            vs = [kgrid[j][i], kgrid[j][q], kgrid[j + 1][q], kgrid[j + 1][i]] if j < len(kgrid) - 1 else \
                [kgrid[j][i], kgrid[j][q], top]
            f = bm.faces.new(vs)
            f.smooth = True
            f[kap_l] = 1
            for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (ii / ks * 0.6 / 0.9, jj * 0.01 / 0.9)
    if kap_punt:                                      # knopje op de top
        kn = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=kap_punt * 0.6)
        bmesh.ops.translate(bm, vec=(cx, cy, zmid + kap_hoog + kap_punt * 0.6), verts=kn["verts"])
        for f in {f for v in kn["verts"] for f in v.link_faces}:
            f[kap_l] = 1
            f.smooth = True

    if staart:                                        # los afhangend einde achter (reisdoek, tegen stof en zon)
        a0 = math.pi / 2 + staart.get("hoek", 0.55)
        lang, sb = staart.get("lang", 0.20), staart.get("breed", 0.075)
        z0 = z_onder(a0) + 0.03
        nr, nd = 16, 7
        srij = []
        for k in range(nr + 1):
            t = k / nr
            z = z0 - lang * t
            b = sb * (0.45 + 0.65 * t)                # bovenaan samengetrokken onder de slag
            rij = []
            for j in range(nd):
                s = -1 + 2 * j / (nd - 1)
                a = a0 + s * b / 0.11 * 0.5
                rr = max(R(z, a), R(min(z + 0.03, 1.56), a)) + ruimte + laag * 1.5 + 0.004 + 0.03 * t * t \
                    + 0.006 * math.sin(math.pi * (2.2 * s + 1.5 * t + 0.4 * math.sin(5 * t))) * (0.3 + t)
                rij.append(bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), z)))
            srij.append(rij)
        for k in range(nr):
            for j in range(nd - 1):
                f = bm.faces.new([srij[k][j], srij[k][j + 1], srij[k + 1][j + 1], srij[k + 1][j]])
                f.smooth = True
                for loop, (ii, jj) in zip(f.loops, ((k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j))):
                    loop[uv].uv = (jj / (nd - 1) * sb / 0.9, ii / nr * lang / 0.9)
    # normalen naar buiten (van de as van het hoofd af)
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x - cx, c.y - cy, (c.z - 1.52) * 0.6))) < 0:
            f.normal_flip()
    me = bpy.data.meshes.new("Tulband")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Tulband", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    o.vertex_groups.new(name="head").add([v.index for v in o.data.vertices], 1.0, "REPLACE")
    o.modifiers.new("Dikte", "SOLIDIFY").thickness = 0.0022
    zs = [v.co.z for v in me.vertices]
    print(f"TULBAND (wikkel): {slagen} slagen, hoofd tot {hoofdtop:.3f} m, {len(zs)} punten, z {min(zs):.3f}..{max(zs):.3f}")
    return o


def vilten_muts(arm, face, z0=1.497, kantel=0.007, top=1.607, bol=0.011, rol=0.013, scheef=(0.004, 0.007),
                seg=64):
    """Zachte vilten muts (ronde 4, Hovsep; de muts van ronde 3 leek een helm: rechte wanden, platte top, overal even
    ver van het hoofd). Nu als profiel dat om het hoofd draait (patroon.hoofdveld): onderaan een opgerolde rand
    (`rol` dik) die óp het hoofd ligt (4 mm), daarboven een kruin die `bol` buiten het hoofd valt en laag en rond
    afloopt naar `top`. Achter `kantel` lager dan voor; zacht en ongelijk: de top hangt `scheef` (x, y) opzij en naar
    achter, lage golven in de straal. Vrouwenmaat, gewicht head."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    R = patroon.hoofdveld(face)
    hoofdtop = max(p.z for p in face)
    print(f"VILTEN MUTS: hoofd tot {hoofdtop:.3f} m, rand {z0:.3f} (achter -{kantel * 100:.1f} cm), top {top:.3f} m")
    zk = 1.555                                         # vanaf hier rondt de kruin af (koepel van de muts zelf)
    k = rol / 0.016
    # profiel van de rol (dz boven de rand, extra straal buiten het hoofd): begint binnen, omlaag, buiten weer op
    rol_p = [(0.022, 0.002), (0.012, 0.002), (0.004, 0.004), (0.000, 0.004 + 0.006 * k), (0.003, 0.004 + 0.012 * k),
             (0.011, 0.004 + 0.016 * k), (0.020, 0.004 + 0.014 * k), (0.026, 0.004 + 0.009 * k)]

    def rand_z(a):                                    # voor (a = -pi/2) hoogst, achter laagst
        return z0 - kantel * (0.5 + 0.5 * math.sin(a))

    def golf(a, t):                                    # zachte ongelijkheid van vilt (lage golven, groter naar boven)
        return (0.0022 * math.sin(3 * a + 0.7) + 0.0016 * math.cos(2 * a - 0.4)) * (0.3 + 0.7 * t)

    def rol_punt(a, dz, ex):
        r = R(rand_z(a) + dz, a) + ex + golf(a, 0.0)
        return Vector((R.cx + r * math.cos(a), R.cy + r * math.sin(a), rand_z(a) + dz))

    def kruin_punt(a, u):                              # u 0 = net boven de rol, 1 = top
        zr = rand_z(a) + 0.030
        z = zr + (top - zr) * u
        rk = R(z, a, kruin=top)                        # vorm van het hoofd, koepel naar de top van de muts
        e = bol * (0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.2 + u * 1.1))) + golf(a, u)   # bolt óver de rand
        r = rk + e * rk / R(min(z, zk), a, kruin=top)  # vilt valt overal even ruim, aan de top naar nul
        return Vector((R.cx + scheef[0] * u * u + r * math.cos(a), R.cy + scheef[1] * u * u + r * math.sin(a), z))

    hoeken = [2 * math.pi * i / seg for i in range(seg)]
    ringen = [[rol_punt(a, dz, ex) for a in hoeken] for dz, ex in rol_p]
    nk = 14
    for j in range(1, nk + 1):
        u = 1.0 - (1.0 - j / nk) ** 1.3                # dichter bij de top
        ringen.append([kruin_punt(a, min(u, 0.985)) for a in hoeken])
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    grid = [[bm.verts.new(p) for p in ring] for ring in ringen]
    lengte = [0.0]
    for j in range(1, len(ringen)):
        lengte.append(lengte[-1] + (ringen[j][0] - ringen[j - 1][0]).length)
    midden = bm.verts.new(sum(ringen[-1], Vector()) / seg + Vector((0, 0, 0.0015)))
    for j in range(len(ringen)):
        for i in range(seg):
            q = (i + 1) % seg
            if j < len(ringen) - 1:
                vs, uvs = [grid[j][i], grid[j][q], grid[j + 1][q], grid[j + 1][i]], \
                    [(i, lengte[j]), (i + 1, lengte[j]), (i + 1, lengte[j + 1]), (i, lengte[j + 1])]
            else:                                      # top: waaier naar één punt (geen n-hoek)
                vs, uvs = [grid[j][i], grid[j][q], midden], [(i, lengte[j]), (i + 1, lengte[j]), (i + 0.5, lengte[j] + 0.01)]
            f = bm.faces.new(vs)
            f.smooth = True
            for loop, (uu, vv) in zip(f.loops, uvs):
                loop[uv].uv = (uu / seg * 2.0, vv / 0.275)
    bm.normal_update()
    c0 = Vector((R.cx, R.cy, 0.0))
    ref = [f for f in bm.faces if len(f.verts) == 4 and abs(f.calc_center_median().z - 1.545) < 0.01]
    if sum(f.normal.dot((f.calc_center_median() - c0) * Vector((1, 1, 0))) for f in ref) < 0:
        for f in bm.faces:
            f.normal_flip()
    me = bpy.data.meshes.new("Muts")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Muts", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    o.vertex_groups.new(name="head").add([v.index for v in o.data.vertices], 1.0, "REPLACE")
    o.modifiers.new("Dikte", "SOLIDIFY").thickness = 0.004
    zs = [v.co.z for v in o.data.vertices]
    print(f"VILTEN MUTS: {len(zs)} punten, z {min(zs):.3f}..{max(zs):.3f} m")
    return o


def arakhchi(arm, face, hoog=0.042, boven=0.005, ruim=0.005, kantel=0.016, ribben=18, seg=216, rand=0.013,
             diep=0.0026, rand_uit=0.0016):
    """Ronde 7 (R5/R12, moodboard #11; regisseur v08: Hovseps muts "oogt modern"): Armeense arakhchi, een kalotje met
    een lage, bijna rechte wand (`hoog`) die om de kruin sluit en een platte bovenkant `boven` boven het hoofd, met een
    klein afgeronde bovenrand. Achter `kantel` lager. Vrouwenmaat, gewicht head.
    Ronde 8 (regisseur v09: "kale beige muts"): doorgestikt als echte quilting: `ribben` gevulde banen tussen diepe
    stiksels (`diep`, bol tussen de groeven, scherp in de groef), die over de platte top als waaier naar een
    stiksteek-ring in het midden doorlopen; onderaan een geborduurde band van `rand` m (iets dikker, `rand_uit`) met
    een groef erboven: vlakattribuut "rand" (eigen slot Rand, UV: u langs de band in m, v 0..1 dwars)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    R = patroon.hoofdveld(face)
    hoofdtop = max(p.z for p in face)
    top = hoofdtop + boven
    hoeken = [2 * math.pi * i / seg for i in range(seg)]

    def rand_z(a):
        return top - hoog - kantel * (0.5 + 0.5 * math.sin(a))     # a = +pi/2 achter

    wand = {a: R(rand_z(a) + 0.012, a) + ruim for a in hoeken}

    def bol(a):
        """0 in de groef (stiksel), 1 midden in de baan; scherp in de groef, rond in de baan."""
        return abs(math.sin(ribben * a / 2)) ** 0.55

    def r_wand(a, u, z, quilt=1.0):
        r = wand[a] * (1.0 - 0.15 * u * u + 0.02 * math.sin(math.pi * u))   # zacht, iets bol
        r += quilt * diep * (bol(a) - 0.7)
        return max(r, R(min(z, hoofdtop - 0.002), a, kruin=hoofdtop) + 0.003 if z < hoofdtop else 0.0)

    ur = rand / max(hoog, 1e-3)                        # u van de bovenkant van de band
    us = [0.0, 0.35 * ur, 0.7 * ur, ur, ur + 0.03, ur + 0.07]       # band, groef erboven
    us += [ur + 0.07 + (1 - ur - 0.07) * k / 8 for k in range(1, 9)]
    ringen, j_rand = [], 0
    for j, u in enumerate(us):
        rij = []
        for a in hoeken:
            z = rand_z(a) + (top - 0.006 - rand_z(a)) * u
            if u <= ur + 1e-6:                         # band: glad, iets dikker, onderrand licht omgeslagen
                r = r_wand(a, u, z, 0.0) + rand_uit + (0.0008 if j == 0 else 0.0)
            elif u < ur + 0.05:                        # stiksel-groef boven de band
                r = r_wand(a, u, z, 0.0) - 0.0012
            else:
                q = min(1.0, (u - ur - 0.05) / 0.08)
                r = r_wand(a, u, z, q)
            rij.append(Vector((R.cx + r * math.cos(a), R.cy + r * math.sin(a), z)))
        ringen.append(rij)
        if u <= ur + 1e-6:
            j_rand = j
    for dz, k in ((0.003, 0.985), (0.0052, 0.96), (0.0063, 0.93), (0.0068, 0.90)):   # afgeronde bovenrand
        ringen.append([Vector((R.cx + r_wand(a, 1, top) * k * math.cos(a), R.cy + r_wand(a, 1, top) * k * math.sin(a),
                               top - 0.006 + dz)) for a in hoeken])
    for k in (0.80, 0.68, 0.56, 0.44, 0.32, 0.24, 0.20, 0.16, 0.10):   # platte top: banen als waaier, ring-stiksel
        q = 0.0 if abs(k - 0.20) < 1e-6 else min(1.0, (k - 0.20) / 0.25) if k > 0.2 else 0.3
        dz = -0.0012 if abs(k - 0.20) < 1e-6 else 0.0
        ringen.append([Vector((R.cx + (r_wand(a, 1, top, 0.0) * 0.90 * k + q * diep * 0.8 * (bol(a) - 0.7)) * math.cos(a),
                               R.cy + (r_wand(a, 1, top, 0.0) * 0.90 * k + q * diep * 0.8 * (bol(a) - 0.7)) * math.sin(a),
                               top + 0.0068 + 0.002 * (1 - k) + dz + q * 0.0012 * (bol(a) - 0.5)))
                       for a in hoeken])
    o = _rijen_mesh("Muts", ringen, gesloten=True, arm=arm)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    mid = bm.verts.new((R.cx, R.cy, top + 0.0068 + 0.0022))
    rand_v = [v for v in bm.verts if abs(v.co.z - ringen[-1][0].z) < 1e-6 and v is not mid]
    rand_v.sort(key=lambda v: math.atan2(v.co.y - R.cy, v.co.x - R.cx))
    for i in range(len(rand_v)):
        f = bm.faces.new([rand_v[i], rand_v[(i + 1) % len(rand_v)], mid])
        f.smooth = True
    bm.normal_update()
    c0 = Vector((R.cx, R.cy, top - hoog))
    if sum(f.normal.dot(f.calc_center_median() - c0) for f in bm.faces) < 0:
        for f in bm.faces:
            f.normal_flip()
    bm.to_mesh(o.data)
    bm.free()
    me = o.data
    ra = me.attributes.new("rand", "INT", "FACE")
    uvl = me.uv_layers[UV].data
    omtrek = 2 * math.pi * sum(wand.values()) / len(wand)
    nb = 0
    for poly in me.polygons:                          # rij j = index // seg (zie _rijen_mesh)
        j = poly.index // seg
        if poly.index < seg * (len(ringen) - 1) and j < j_rand:
            ra.data[poly.index].value = 1
            nb += 1
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                jj, ii = divmod(vi, seg)
                if ii == 0 and any(me.loops[l2].vertex_index % seg == seg - 1 for l2 in poly.loop_indices):
                    ii = seg                          # naad van de ring: u doorlopen
                uvl[li].uv = (ii / seg * omtrek, jj / max(j_rand, 1))
    o.vertex_groups.new(name="head").add([v.index for v in o.data.vertices], 1.0, "REPLACE")
    o.modifiers.new("Dikte", "SOLIDIFY").thickness = 0.003
    print(f"ARAKHCHI: hoofd tot {hoofdtop:.3f} m, rand {rand_z(-math.pi / 2):.3f}..{rand_z(math.pi / 2):.3f}, top {top:.3f}, "
          f"{ribben} gestikte banen ({diep * 1000:.1f} mm), band {rand * 100:.1f} cm ({nb} vlakken, slot Rand)")
    return o


def muts(arm, face, z0=1.52, top=1.66, dik=0.010, soort=None, **vilt):
    """Ronde vilten muts (ronde 3, Hovsep en Kamran): vorm van het hoofd (patroon.hoofdveld, koepel tot `top`) + `dik`,
    van z0 (voorhoofd) tot de top; onderaan een omgeslagen rand van 3 mm. Vrouwenmaat, gewicht head.
    Ronde 4: soort="vilt" = zachte vilten muts met opgerolde rand (vilten_muts, alleen de maten in `vilt`)."""
    if soort == "vilt":                               # z0 en top gelden ook voor de vilten muts (dik niet)
        return vilten_muts(arm, face, z0=z0, top=top, **vilt)
    if soort == "arakhchi":
        return arakhchi(arm, face, **vilt)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    R = patroon.hoofdveld(face)
    hoofdtop = max(p.z for p in face)
    print(f"MUTS: hoofd tot {hoofdtop:.3f} m, muts {z0:.3f}..{top:.3f} m, dikte {dik * 100:.1f} cm")
    zs = []
    z = z0
    while z < top - 0.006:
        zs.append(z)
        z += 0.0075 if z < top - 0.04 else 0.004
    rand = lambda z: 0.003 * max(0.0, 1.0 - (z - z0) / 0.012)

    def straal(z, a):
        r = R(z, a, kruin=top) + dik + rand(z)
        return R.cx + r * math.cos(a), R.cy + r * math.sin(a)
    o = ring_mesh("Muts", arm, zs, 48, straal)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.contextual_create(bm, geom=[v for v in bm.verts if v.co.z > zs[-1] - 0.001])
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x - R.cx, c.y - R.cy, (c.z - 1.55) * 0.5))) < 0:
            f.normal_flip()
        f.smooth = True
    bm.to_mesh(o.data)
    bm.free()
    o.vertex_groups.new(name="head").add([v.index for v in o.data.vertices], 1.0, "REPLACE")
    o.modifiers.new("Dikte", "SOLIDIFY").thickness = 0.004
    return o


def broek(arm, slacks, wijd=0.02, in_schoen=None):
    """Wijde broek (ronde 3): Taro's lichaam heeft geen benen (bijgesneden onder de spijkerbroek) en de spijkerbroek
    gaat in het spel weg (Legs = hoofddeksel). Kopie van de spijkerbroek (gewichten kloppen al): taille eraf (onder
    de tuniek), zakjes en lusjes weg, gladgestreken, naar buiten: 1 cm + `wijd` bollend onder de knie, bij de enkel
    weer smal (ingehaald). Vrouwenmaat."""
    o = slacks.copy()
    o.data = slacks.data.copy()
    o.name = "Broek"
    bpy.context.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.95], context="VERTS")
    n0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)   # naden van de spijkerbroek zijn gesplitst (gaven kieren)
    print(f"BROEK: {n0 - len(bm.verts)} naadpunten samengevoegd")
    bm.verts.ensure_lookup_table()
    gezien, klein = set(), []
    for v in bm.verts:                                # losse eilandjes (zakken, lusjes, knoop) weg
        if v.index in gezien:
            continue
        stapel, eiland = [v], []
        gezien.add(v.index)
        while stapel:
            w = stapel.pop()
            eiland.append(w)
            for e in w.link_edges:
                u = e.other_vert(w)
                if u.index not in gezien:
                    gezien.add(u.index)
                    stapel.append(u)
        if len(eiland) < 0.05 * len(bm.verts):
            klein += eiland
    bmesh.ops.delete(bm, geom=klein, context="VERTS")
    binnen = [v for v in bm.verts if not v.is_boundary]
    for _ in range(20):
        bmesh.ops.smooth_vert(bm, verts=binnen, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:
        z = v.co.z
        bol = min(1.0, max(0.0, (0.46 - z) / 0.14)) * min(1.0, max(0.0, (z - 0.09) / 0.10))
        af = 0.010 + wijd * bol
        if in_schoen:                                 # ronde 4: in de laars/schoen gestopt (3 mm), 4 cm overgang
            t = min(1.0, max(0.0, (z - in_schoen) / 0.04))
            af = 0.003 + (af - 0.003) * t
        v.co += Vector((v.normal.x, v.normal.y, 0.0)) * af
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = arm
    o.modifiers.clear()
    o.modifiers.new("Dikte", "SOLIDIFY").thickness = 0.003
    print(f"BROEK: {len(o.data.vertices)} punten, {len(klein)} punten van eilandjes weg")
    return o


def broek_onder_rok(broek, rok, marge=0.010, overgang=0.06, onder=0.02):
    """Ronde 6 (looptest in het spel: bij een grote stap en bij bukken staken de lichte broekspijpen door de voorkant
    van Jalals tuniek, en bij Hovsep door de jas). De broek volgde de bovenbenen (spijkerbroekgewichten), de rok vooral
    het bekken. Nu: broekpunten boven de zoom van de rok (per richting de laagste rokpunt) krijgen de gewichten van het
    dichtstbijzijnde rokpunt, over `overgang` onder de zoom overvloeiend naar de eigen gewichten; en ze liggen overal
    minstens `marge` binnen de rok (per hoogte en richting om het midden van de heupen). Vrouwenmaat.
    Proef 1 (overgang 10 cm ónder de zoom): bij Jalal ligt de zoom op kniehoogte, dus kregen scheenpunten de
    dijgewichten van de rok: bij bukken (knie 75 graden) een knik in de broek net onder de zoom. Nu loopt de overgang
    van `onder` onder de zoom tot `overgang - onder` erboven: wat onder de zoom zichtbaar is volgt het eigen been."""
    from mathutils.kdtree import KDTree
    rv = rok.data.vertices
    kd = KDTree(len(rv))
    for v in rv:
        kd.insert(v.co, v.index)
    kd.balance()
    cx = sum(v.co.x for v in rv) / len(rv)
    cy = sum(v.co.y for v in rv) / len(rv)
    nb, dz = 72, 0.02
    zoom = [9.0] * nb                                 # laagste rokpunt per richting
    straal = {}                                       # (richting, hoogtevak) -> kleinste straal van de rok
    for v in rv:
        a = math.atan2(v.co.y - cy, v.co.x - cx) % (2 * math.pi)
        i = int(a / (2 * math.pi) * nb) % nb
        zoom[i] = min(zoom[i], v.co.z)
        k = (i, int(v.co.z / dz))
        r = math.hypot(v.co.x - cx, v.co.y - cy)
        straal[k] = min(straal.get(k, 9.0), r)
    rnamen = {g.index: g.name for g in rok.vertex_groups}
    bnamen = {g.index: g.name for g in broek.vertex_groups}
    nieuw, binnen = [], 0
    for v in broek.data.vertices:
        a = math.atan2(v.co.y - cy, v.co.x - cx) % (2 * math.pi)
        i = int(a / (2 * math.pi) * nb) % nb
        zh = min(zoom[(i + d) % nb] for d in (-1, 0, 1))
        if v.co.z < zh - onder:
            continue
        rr = min((straal.get(((i + d) % nb, int(v.co.z / dz) + e), 9.0) for d in (-1, 0, 1) for e in (-1, 0, 1)))
        r = math.hypot(v.co.x - cx, v.co.y - cy)
        if v.co.z > zh + 0.01 and rr < 9.0 and r > rr - marge:   # buiten (of te dicht bij) de rok: naar binnen
            f = max(0.0, rr - marge) / r
            v.co.x, v.co.y = cx + (v.co.x - cx) * f, cy + (v.co.y - cy) * f
            binnen += 1
        t = _glad((v.co.z - (zh - onder)) / overgang)            # 1 = ruim boven de zoom: rokgewichten
        _, j, _ = kd.find(v.co)
        w = {}
        for g in rv[j].groups:
            w[rnamen[g.group]] = w.get(rnamen[g.group], 0.0) + g.weight * t
        for g in v.groups:
            w[bnamen[g.group]] = w.get(bnamen[g.group], 0.0) + g.weight * (1 - t)
        nieuw.append((v.index, w))
    for idx, w in nieuw:
        for g in broek.vertex_groups:
            g.remove([idx])
        som = sum(w.values()) or 1.0
        for n, x in sorted(w.items(), key=lambda q: -q[1])[:4]:
            if x > 1e-4:
                (broek.vertex_groups.get(n) or broek.vertex_groups.new(name=n)).add([idx], x / som, "REPLACE")
    print(f"BROEK onder rok: {len(nieuw)} punten met rokgewichten, {binnen} naar binnen ({marge * 1000:.0f} mm), "
          f"zoom {min(zoom):.2f}..{max(z for z in zoom if z < 9):.2f} m")


def gewichten_strijken(o, keer=4, f=0.5):
    """Gewichten van alle groepen naar het gemiddelde van de buren (keer x factor f); vertex_group_smooth werkt
    alleen in weight paint."""
    me = o.data
    buren = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        buren[a].append(b)
        buren[b].append(a)
    w = [{gg.group: gg.weight for gg in v.groups} for v in me.vertices]
    for _ in range(keer):
        nw = []
        for i, d in enumerate(w):
            if not buren[i]:
                nw.append(d)
                continue
            som = {}
            for j in buren[i]:
                for gi, x in w[j].items():
                    som[gi] = som.get(gi, 0.0) + x / len(buren[i])
            nw.append({gi: (1 - f) * d.get(gi, 0.0) + f * som.get(gi, 0.0) for gi in set(d) | set(som)})
        w = nw
    for gg in o.vertex_groups:
        gg.remove(list(range(len(me.vertices))))
    for i, d in enumerate(w):
        for gi, x in d.items():
            if x > 1e-4:
                o.vertex_groups[gi].add([i], x, "REPLACE")


ZOOL_Z = -0.018              # onderkant schoen (eigen maat): Taro's sneakers staan op -0,02
ZOOL_H = 0.005               # ronde 13 (R6, regisseur v14: "lichte dikke zoolrand = sneakerzool"): dunne leren zool
                             # (was 8 mm), donker en zonder stofrand
# leest van de linkervoet (eigen maat, Taro; uit de sneaker gemeten en per kant ~6 mm smaller):
# (y, midden x, halve breedte, bovenkant z, onderkant z), van de hiel naar de tenen (voor = -y)
LEEST = [(0.078, 0.136, 0.012, 0.060, 0.000), (0.070, 0.136, 0.028, 0.075, -0.02), (0.055, 0.136, 0.035, 0.085, -0.03),
         (0.030, 0.137, 0.037, 0.090, -0.03), (0.000, 0.140, 0.038, 0.090, -0.03), (-0.040, 0.146, 0.043, 0.088, -0.03),
         (-0.080, 0.152, 0.048, 0.068, -0.03), (-0.120, 0.156, 0.051, 0.050, -0.03), (-0.160, 0.158, 0.046, 0.038, -0.03),
         (-0.185, 0.158, 0.036, 0.031, -0.025), (-0.200, 0.158, 0.024, 0.025, -0.015), (-0.208, 0.158, 0.010, 0.018, -0.005)]


def _gesloten(bm, ringen):
    """Gesloten buis van ringen (lijsten Vector, zelfde aantal) in bm; uiteinden dicht met een waaier."""
    n = len(ringen[0])
    grid = [[bm.verts.new(p) for p in r] for r in ringen]
    for j in range(len(ringen) - 1):
        for i in range(n):
            bm.faces.new([grid[j][i], grid[j][(i + 1) % n], grid[j + 1][(i + 1) % n], grid[j + 1][i]])
    for r, keer in ((grid[0], True), (grid[-1], False)):
        m = bm.verts.new(sum((v.co for v in r), Vector()) / n)
        for i in range(n):
            vs = [r[i], r[(i + 1) % n], m]
            bm.faces.new(vs[::-1] if keer else vs)


def _veld(punten, zs, seg=48, glad=6):
    """Straal per hoogte en richting om het eigen midden (zoals patroon.hoofdveld), nooit binnen de punten:
    geeft [(cx, cy, [r per hoek])] voor elke z in zs."""
    uit = []
    for z in zs:
        sl = [p for p in punten if abs(p.z - z) < 0.008]
        cx = (min(p.x for p in sl) + max(p.x for p in sl)) / 2
        cy = (min(p.y for p in sl) + max(p.y for p in sl)) / 2
        r = [0.0] * seg
        for p in sl:
            i = int(round((math.atan2(p.y - cy, p.x - cx) % (2 * math.pi)) / (2 * math.pi) * seg)) % seg
            r[i] = max(r[i], math.hypot(p.x - cx, p.y - cy))
        for _ in range(seg):
            if all(r):
                break
            r = [x if x > 0 else max(r[i - 1], r[(i + 1) % seg]) for i, x in enumerate(r)]
        uit.append([cx, cy, r])
    raw = [u[2][:] for u in uit]
    for _ in range(glad):                             # glad, maar nooit binnen (max met de ruwe straal)
        nw = []
        for j in range(len(zs)):
            nw.append([max(sum(uit[min(len(zs) - 1, max(0, j + a))][2][(i + b) % seg] for a in (-1, 0, 1)
                               for b in (-1, 0, 1)) / 9.0, raw[j][i]) for i in range(seg)])
        for u, r in zip(uit, nw):
            u[2] = r
    for _ in range(3):                                # midden ook glad langs het been
        for k in (0, 1):
            c = [u[k] for u in uit]
            for j in range(1, len(uit) - 1):
                uit[j][k] = (c[j - 1] + c[j] + c[j + 1]) / 3
    return uit


def schoenen(arm, lijf, ref, been_mesh, soort="schoen", top=0.15, schuin=0.0, punt=0.0, marge=0.005,
             leer=(0.045, 0.026, 0.016), zool=(0.02, 0.015, 0.012)):
    """Schoenen of laarzen (ronde 4) in eigen maat, voor het onderdeel Feet (in plaats van Taro's sneakers).
    Vorm: leest (LEEST, ringen van hiel naar teen) + schacht (ringen langs het been: per hoogte en richting de
    enkelstomp van het lichaam en `ref` (broek of spijkerbroek, lijst (punt, normaal)) + `marge`), samen voxel-remesh
    (vereniging) -> strijken -> controle dat stomp en broek binnen blijven -> zool plat op ZOOL_Z ->
    bovenkant recht afgesneden op `top` (`schuin`: voor zoveel hoger per m naar voren). Gespiegeld naar rechts.
    `punt`: tenen zoveel langer en iets omhoog (Perzisch). Laars: zachte, ongelijke plooien boven de enkel.
    Gewichten: voet -> foot/ball, been -> dichtstbijzijnde punt van `been_mesh` (spijkerbroek)."""
    from mathutils.kdtree import KDTree
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    bm = bmesh.new()
    leest = list(LEEST)
    if punt:                                          # tenen langer, puntiger en iets omhoog
        leest = [r if r[0] > -0.15 else (r[0] - punt * (-0.15 - r[0]) / 0.058, r[1], r[2] * (1 - 0.15 * (-0.15 - r[0]) / 0.058),
                                         r[3] + punt * 0.5 * (-0.15 - r[0]) / 0.058, r[4] + punt * 0.4 * (-0.15 - r[0]) / 0.058)
                 for r in leest]
    nh = 32
    ringen = []
    for y, cx, w, zt, zb in leest:
        zc, h = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for i in range(nh):
            t = 2 * math.pi * i / nh
            st = math.sin(t)
            ring.append(Vector((cx + w * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), y,
                                zc + h * math.copysign(abs(st) ** 0.6, st))))
        ringen.append(ring)
    _gesloten(bm, ringen)
    # schacht: van 3 cm tot boven de snede
    pts = [p for p, _ in lijf if p.x > 0.03 and p.z < 0.13] + [p for p, _ in ref if p.x > 0.03 and p.z < top + 0.06]
    zs = [0.045 + 0.01 * k for k in range(int((top + 0.04 - 0.045) / 0.01) + 1)]
    veld = _veld(pts, zs)
    seg = 48
    ringen = []
    for z, (cx, cy, r) in zip(zs, veld):
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = r[i] + marge
            if soort == "laars":
                rr += 0.005 * max(0.0, (z - 0.20) / max(0.05, top - 0.20))    # schacht wijkt iets naar boven
                if 0.11 < z < top - 0.04:                                    # zachte plooien, ongelijk
                    f = 0.5 + 0.5 * math.sin(2 * math.pi * (z - 0.11) / 0.042 + 2.2 * math.sin(a + 0.5)
                                             + 0.8 * math.sin(2 * a + 1.3))
                    rr += 0.0035 * f * f * math.sin(math.pi * (z - 0.11) / (top - 0.15))
            ring.append(Vector((cx + rr * math.cos(a), cy + rr * math.sin(a), z)))
        ringen.append(ring)
    _gesloten(bm, ringen)
    me = bpy.data.meshes.new("Schoenen")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Schoenen", me)
    bpy.context.collection.objects.link(o)
    rm = o.modifiers.new("Remesh", "REMESH")
    rm.mode, rm.voxel_size = "VOXEL", 0.0045
    for x in bpy.data.objects:
        x.select_set(False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="Remesh")
    bm = bmesh.new()                                   # naad enkel/leest zacht maken (onderaan, zacht aflopend)
    bm.from_mesh(o.data)
    for k in range(8):
        onder = [v for v in bm.verts if v.co.z < 0.16 - 0.006 * k]
        bmesh.ops.smooth_vert(bm, verts=onder, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(o.data)
    bm.free()
    patroon.strijk(o, iteraties=6)
    o.data.update()
    dec = o.modifiers.new("Minder", "DECIMATE")       # voxel-net is te fijn: ~3500 punten per schoen
    dec.ratio = min(1.0, (3500.0 if soort == "laars" else 2500.0) / len(o.data.vertices))
    bpy.ops.object.modifier_apply(modifier="Minder")
    # controle: steekt de enkelstomp of de broek door de schoen? (de bovenrand van de stomp, 13,5 cm, telt niet: die
    # zit binnen de schacht; naar buiten duwen langs de normalen van de broek gaf richels en kuiltjes, de schacht
    # heeft al `marge` en is na het strijken nooit doorgestoken)
    refs = [(p, n) for p, n in lijf if p.x > 0 and p.z < 0.125] + [(p, n) for p, n in ref if p.x > 0 and p.z < top + 0.03]
    uit, diep = 0, 0.0
    for p, _ in refs:
        if p.z < top - 0.005:
            ok, q, nn, _ = o.closest_point_on_mesh(p)
            if ok and (p - q).dot(nn) > 0:
                uit += 1
                diep = max(diep, (p - q).length)
    print(f"SCHOENEN: {uit} van {len(refs)} punten van stomp/broek buiten de schoen (max {diep * 1000:.1f} mm)")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for v in bm.verts:
        v.co.z = max(v.co.z, ZOOL_Z)                  # zool plat
    # rechts = spiegelbeeld
    rechts = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
    rv = [g for g in rechts if isinstance(g, bmesh.types.BMVert)]
    for v in rv:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=[g for g in rechts if isinstance(g, bmesh.types.BMFace)])
    yc = 0.0
    nrm = Vector((0.0, schuin, 1.0)).normalized()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, yc, top),
                           plane_no=nrm, clear_outer=True)
    # snijrand netjes: piepkleine stukjes van de snede samenvoegen, de strook eronder strijken (anders kartelig)
    rand = [v for v in bm.verts if v.is_boundary]
    bmesh.ops.remove_doubles(bm, verts=rand, dist=0.003)
    p0 = Vector((0, yc, top))
    for _ in range(4):
        strook = [v for v in bm.verts if v.is_valid and (v.co - p0).dot(nrm) > -0.02]
        bmesh.ops.smooth_vert(bm, verts=strook, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        for v in bm.verts:                             # rand blijft precies op het snijvlak
            if v.is_boundary:
                v.co -= nrm * (v.co - p0).dot(nrm)
    # zoolrand als rechte lijn (anders kartelt de grens tussen Leer en Zool over de driehoeken)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                           plane_co=(0, 0, ZOOL_Z + ZOOL_H), plane_no=(0, 0, 1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(o.data)
    bm.free()
    # UV: hoek om het been (u) en hoogte/lengte (v), in meters (weefselschaal zoals de kleding)
    uvl = o.data.uv_layers.new(name=UV)
    for lp in o.data.loops:
        co = o.data.vertices[lp.vertex_index].co
        a = math.atan2(co.y, abs(co.x) - 0.14)
        uvl.data[lp.index].uv = (a * 0.06 / 0.55 * 2.0, (co.z - co.y * 0.5) / 0.275)
    # materialen: Leer (0) en Zool (1)
    o.data.materials.append(mat(f"MI_{N}_Leer", leer))
    o.data.materials.append(mat(f"MI_{N}_Zool", zool))
    for poly in o.data.polygons:
        poly.material_index = 1 if poly.center.z < ZOOL_Z + ZOOL_H else 0
    # gewichten: voet (foot, naar de tenen ball), boven de enkel (8,5-16 cm) overvloeiend naar de spijkerbroek
    kd = KDTree(len(been_mesh.data.vertices))
    for v in been_mesh.data.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    namen = {gg.index: gg.name for gg in been_mesh.vertex_groups}
    gs = {}

    def g(nm):
        if nm not in gs:
            gs[nm] = o.vertex_groups.get(nm) or o.vertex_groups.new(name=nm)
        return gs[nm]
    for v in o.data.vertices:
        k = "l" if v.co.x > 0 else "r"
        t = min(1.0, max(0.0, (v.co.z - 0.085) / 0.075))
        t = t * t * (3 - 2 * t)
        bal = min(1.0, max(0.0, (-0.085 - v.co.y) / 0.05))
        bal = bal * bal * (3 - 2 * bal)
        if t < 1.0:
            g(f"foot_{k}").add([v.index], (1.0 - t) * (1.0 - bal), "REPLACE")
            if bal > 0:
                g(f"ball_{k}").add([v.index], (1.0 - t) * bal, "REPLACE")
        if t > 0.0:
            _, i, _ = kd.find(v.co)
            for gg in been_mesh.data.vertices[i].groups:
                if gg.weight > 0:
                    g(namen[gg.group]).add([v.index], gg.weight * t, "ADD")
    gewichten_strijken(o, 4)
    for x in bpy.data.objects:
        x.select_set(False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    o.select_set(False)
    sol = o.modifiers.new("Dikte", "SOLIDIFY")         # leer met dikte (rand van de schacht)
    sol.thickness, sol.use_even_offset, sol.use_quality_normals = 0.0025, True, True
    sol.rim_vertex_group = "Rand"
    o.vertex_groups.new(name="Rand")
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="Dikte")
    o.select_set(False)
    gi = o.vertex_groups["Rand"].index
    rand = {v.index for v in o.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)}
    for poly in o.data.polygons:                       # smalle rand vlak (glad gaf vlekken bij de snede)
        if all(i in rand for i in poly.vertices):
            poly.use_smooth = False
    o.vertex_groups.remove(o.vertex_groups["Rand"])
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    zs = [v.co.z for v in o.data.vertices]
    print(f"SCHOENEN ({soort}): {len(zs)} punten, z {min(zs):.3f}..{max(zs):.3f} m, groepen {sorted(gs)}")
    return o


def benen_hulp(arm, body, extra=0.005):
    """Botslichaam voor de stof (proef 2): de broek als botser duwde de rok omhoog tot de taille (normalen/losse
    stukken). Een gladde gesloten buis om beide benen (per hoogte de doorsnede + 5 mm) doet het wel."""
    zs = [0.04 + 0.03 * k for k in range(31)]         # 0,04 .. 0,94
    straal = lambda z, a: (lambda c: (c[0] + (c[2] + extra) * math.cos(a), c[1] + (c[3] + extra) * math.sin(a)))(
        doorsnede(body, max(z, 0.1)))
    o = ring_mesh("BenenHulp", arm, zs, 32, straal)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for zz in (zs[0], zs[-1]):
        rand = [v for v in bm.verts if abs(v.co.z - zz) < 1e-4]
        bmesh.ops.contextual_create(bm, geom=rand)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.hide_render = True
    return o


def romp_hulp(arm, shirt, extra=()):
    """Botslichaam voor de hoofddoek (stof): gladde gesloten buis om romp en schouders (1,05-1,40 m), doorsnede van de
    blouse (armen niet) + 1 cm, bovenaan dicht (schoudervlak)."""
    zs = [1.05 + 0.025 * k for k in range(15)]        # 1,05 .. 1,40
    def straal(z, a):
        cx, cy, rx, ry = doorsnede(shirt, z, band=0.02, xmax=0.24 if z < 1.22 else 0.30)   # schouders mee
        # het gezichtsmodel loopt tot over de sleutelbeenderen en stak door de gevallen kap: ook die vorm meenemen
        for p in extra:
            if abs(p.z - z) < 0.02:
                rx = max(rx, abs(p.x - cx))
                ry = max(ry, abs(p.y - cy))
        return cx + (rx + 0.012) * math.cos(a), cy + (ry + 0.012) * math.sin(a)
    o = ring_mesh("RompHulp", arm, zs, 32, straal)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for zz in (zs[0], zs[-1]):
        bmesh.ops.contextual_create(bm, geom=[v for v in bm.verts if abs(v.co.z - zz) < 1e-4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.hide_render = True
    return o


def weg_van(o, punten, afstand):
    """Na de stof: punten van o die dichter dan `afstand` bij een van `punten` liggen, recht naar buiten duwen (weg van
    het dichtstbijzijnde punt), zodat niets erdoor steekt (gezichtsmodel bij de schouders)."""
    from mathutils.kdtree import KDTree
    if not punten:
        return
    kd = KDTree(len(punten))
    for i, q in enumerate(punten):
        kd.insert(q, i)
    kd.balance()
    n = 0
    for v in o.data.vertices:
        if v.co.z > 1.43:
            continue
        q, _, d = kd.find(v.co)
        if d < afstand:
            r = v.co - q
            if r.length < 1e-6:
                continue
            v.co = q + r.normalized() * afstand
            n += 1
    print(f"WEG_VAN: {o.name}: {n} punten naar buiten")


def arm_hulp(arm, shell):
    """Botslichaam per arm (stof, bovenstuk): gladde buis schouder -> elleboog -> pols, straal = mediaan afstand van de
    mouwpunten tot de as - 5 mm (net binnen de stof)."""
    uit = []
    mw = arm.matrix_world
    for side in ("l", "r"):
        ketting = [mw @ arm.data.bones[f"{b}_{side}"].head_local for b in ("upperarm", "lowerarm", "hand")]
        for q in ketting:
            q.z = naar_vrouw(q.z)
        bm = bmesh.new()
        for A, B in zip(ketting, ketting[1:]):
            d = (B - A).normalized()
            L = (B - A).length
            rr = sorted((v.co - A - d * (v.co - A).dot(d)).length for v in shell.data.vertices
                        if 0.0 < (v.co - A).dot(d) < L and (v.co - A - d * (v.co - A).dot(d)).length < 0.12)
            r = (rr[len(rr) // 2] if rr else 0.045) - 0.005
            c = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r * 0.92, depth=L + 0.04)
            bmesh.ops.transform(bm, verts=c["verts"], matrix=d.to_track_quat("Z", "Y").to_matrix().to_4x4(),
                                space=__import__("mathutils").Matrix.Identity(4))
            bmesh.ops.translate(bm, verts=c["verts"], vec=(A + B) / 2)
        me = bpy.data.meshes.new(f"ArmHulp_{side}")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f"ArmHulp_{side}", me)
        bpy.context.collection.objects.link(o)
        o.hide_render = True
        uit.append(o)
    return uit


def tuniek(arm, shirt):
    """Bovenstuk als genaaide T-tuniek (2026-12-03, na de mislukte proef met de blouse): voor- en achterpand als
    regelmatig net (1,2 cm) in de vorm van romp + mouwen langs de armen (A-houding), elk 2,5 cm voor/achter de vorm
    van de blouse of de arm. Naden (losse randen) verbinden voor en achter langs schouders, mouwen en zijkanten; de
    stofsimulatie trekt ze dicht (sewing springs) en laat het geheel vallen. Halsgat, zoom en mouwopeningen blijven open."""
    from mathutils.kdtree import KDTree
    mw = arm.matrix_world
    armen = {}
    for side, sx in (("l", 1), ("r", -1)):
        S = mw @ arm.data.bones[f"upperarm_{side}"].head_local
        W = mw @ arm.data.bones[f"hand_{side}"].head_local
        S.z, W.z = naar_vrouw(S.z), naar_vrouw(W.z)
        armen[sx] = (S, W)
    pts = [v.co.copy() for v in shirt.data.vertices if v.co.z > 0.78]
    kd = KDTree(len(pts))
    for i, q in enumerate(pts):
        kd.insert(q, i)
    kd.balance()
    st = 0.012
    xs = [-0.46 + st * i for i in range(int(0.92 / st) + 1)]
    zs = [0.80 + st * j for j in range(int(0.56 / st) + 1)]

    def binnen(x, z):
        """In de T-vorm: romp (|x| < 0,19, tot de schouderlijn) of een mouw langs de arm (8,5 cm om de as)."""
        sx = 1 if x >= 0 else -1
        S, W = armen[sx]
        schouder = 1.31 - 0.25 * max(0.0, abs(x) - 0.07)          # schouderlijn loopt naar buiten iets af
        if abs(x) < 0.19 and z < schouder and not (abs(x) < 0.075 and z > 1.27):   # halsgat
            return True
        d = (W - S).normalized()
        q = Vector((x, 0, z)) - Vector((S.x, 0, S.z))
        t = q.x * d.x + q.z * d.z
        L = math.hypot(W.x - S.x, W.z - S.z)
        afst = abs(q.x * d.z - q.z * d.x)
        return -0.06 < t < L - 0.02 and afst < 0.085

    def plaats(x, z, kant):
        """Diepte (y) van een punt van het pand: net voor (kant -1) of achter (+1) de blouse of de arm."""
        sx = 1 if x >= 0 else -1
        S, W = armen[sx]
        _, i, d = kd.find(Vector((x, 0.0, z)))
        if abs(x) < 0.2 and d < 0.1:
            near = [pts[j] for (_, j, _) in kd.find_range(Vector((x, pts[i].y, z)), 0.03)]
            ys = [q.y for q in near] or [pts[i].y]
            return (min(ys) - 0.025) if kant < 0 else (max(ys) + 0.025)
        ay = S.y + (W.y - S.y) * min(1.0, max(0.0, (abs(x) - abs(S.x)) / max(1e-3, abs(W.x - S.x))))
        return ay + kant * 0.075

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new(UV)
    grids = {}
    for kant in (-1, 1):
        g = {}
        for j, z in enumerate(zs):
            for i, x in enumerate(xs):
                if binnen(x, z):
                    g[(i, j)] = bm.verts.new((x, plaats(x, z, kant), z))
        for (i, j), v in g.items():
            if (i + 1, j) in g and (i + 1, j + 1) in g and (i, j + 1) in g:
                quad = [v, g[(i + 1, j)], g[(i + 1, j + 1)], g[(i, j + 1)]]
                f = bm.faces.new(quad if kant < 0 else quad[::-1])
                f.smooth = True
                for loop, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)) if kant < 0
                                        else ((i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j))):
                    loop[uv].uv = (a * st / 0.9 + (0.0 if kant < 0 else 1.0), b * st / 0.9)
        grids[kant] = g
    # naden: rand-punten die voor en achter allebei bestaan, behalve halsgat, zoom (onderste rij) en mouwopening
    bm.verts.ensure_lookup_table()
    naden = 0
    for key, vf in grids[-1].items():
        vb = grids[1].get(key)
        if vb is None:
            continue
        i, j = key
        rand = any((i + di, j + dj) not in grids[-1] for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if not rand or j == 0:
            continue
        x, z = xs[i], zs[j]
        if abs(x) < 0.09 and z > 1.25:                     # halsgat open
            continue
        sx = 1 if x >= 0 else -1
        S, W = armen[sx]
        L = math.hypot(W.x - S.x, W.z - S.z)
        d = Vector((W.x - S.x, 0, W.z - S.z)).normalized()
        t = (x - S.x) * d.x + (z - S.z) * d.z
        if t > L - 0.045:                                  # mouwopening bij de pols open
            continue
        bm.edges.new((vf, vb))
        naden += 1
    los = [v for v in bm.verts if not v.link_faces]   # losse punten zonder vlak vallen eindeloos door
    bmesh.ops.delete(bm, geom=los, context="VERTS")
    bm.normal_update()
    me = bpy.data.meshes.new("Tuniek")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Tuniek", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    kopieer_gewichten(shirt, o)
    print(f"TUNIEK: {len(me.vertices)} punten, {naden} naden")
    return o


def laat_vallen(o, botsers, frames=120, vast_boven=None, zelf=False, naaien=False):
    """Stofsimulatie (Blender cloth, gratis): o hangt aan de bovenste 6 cm (vast), de rest valt onder de zwaartekracht
    langs de botsers (benen, heupen). Daarna de vorm van het laatste beeld vastzetten. Gewichten blijven per punt."""
    vast = o.vertex_groups.new(name="Vast")
    top = max(v.co.z for v in o.data.vertices)
    grens = top - 0.06 if vast_boven is None else vast_boven
    vast.add([v.index for v in o.data.vertices if v.co.z > grens], 1.0, "REPLACE")
    for b in botsers:
        if not b.modifiers.get("Botsing"):
            c = b.modifiers.new("Botsing", "COLLISION")
            b.collision.thickness_outer = 0.012
            b.collision.cloth_friction = 5.0
    m = o.modifiers.new("Stof", "CLOTH")
    o.modifiers.move(len(o.modifiers) - 1, 0)         # stof eerst, dan pas de dikte
    cs = m.settings
    cs.quality = 12
    cs.mass = 0.3                                    # wol, iets zwaarder
    # proef 1 (12/12/6): de rok rekte en kroop op tot de knie; stijver in het vlak, soepel in het buigen
    cs.tension_stiffness, cs.compression_stiffness, cs.shear_stiffness = 60.0, 60.0, 30.0
    cs.bending_stiffness = 0.4
    cs.air_damping = 1.5
    cs.vertex_group_mass = "Vast"
    if naaien:                                       # naden (losse randen) dichttrekken
        cs.use_sewing_springs = True
        cs.sewing_force_max = 8.0
        cs.shrink_min = 0.0
    m.collision_settings.distance_min = 0.006
    m.collision_settings.use_self_collision = zelf    # rok: uit (gaf kreukels bij zachte stof); kap: aan (anders gaten)
    m.collision_settings.self_distance_min = 0.004
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f in (2, 10, 30, 60, 90, frames):
            dg = bpy.context.evaluated_depsgraph_get()
            ev = o.evaluated_get(dg).data
            zs = [v.co.z for v in ev.vertices]
            print(f"STOF beeld {f}: z {min(zs):.2f}..{max(zs):.2f}, {len(zs)} punten")
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects:
        x.select_set(x == o)
    bpy.ops.object.modifier_apply(modifier="Stof")
    sc.frame_set(1)
    print(f"STOF: {o.name} {frames} beelden gevallen")


def bont_rand(o, dik=0.011):
    """Bontrand (ronde 3, Ahmed): de mouwband van het patroon (vlakattribuut borduur, mouwstukken) naar buiten
    bollen (rol van `dik`, randpunten van de band half), vlakattribuut "bont" = 1 voor het materiaal."""
    panelen = list(o.get("panelen", []))
    pan = o.data.attributes["paneel"].data
    bor = o.data.attributes["borduur"].data
    bo = o.data.attributes.get("bont") or o.data.attributes.new("bont", "INT", "FACE")
    tel = {}
    for poly in o.data.polygons:
        ja = bool(bor[poly.index].value) and panelen[pan[poly.index].value].startswith("mouw")
        bo.data[poly.index].value = int(ja)
        for vi in poly.vertices:
            a, b = tel.get(vi, (0, 0))
            tel[vi] = (a + ja, b + 1)
    o.data.update()
    nor = [v.normal.copy() for v in o.data.vertices]
    n = 0
    for vi, (a, b) in tel.items():
        if a:
            o.data.vertices[vi].co += nor[vi] * dik * (a / b) ** 0.5
            n += 1
    print(f"BONT: {sum(x.value for x in bo.data)} vlakken, {n} punten opgebold ({dik * 100:.1f} cm)")


def strepen(boven, onder, m, periode=0.066, breed=0.022, elke=5):
    """Strepen (ronde 3, Salim): vlakken in banen langs de draadrichting krijgen het slot Streep. Bovenstuk: UV =
    patroonmaat (m), baan als het midden van het vlak in de eerste `breed` van elke `periode` valt (één kolom van het
    net); borduurvlakken (mouwrand, voorband) blijven effen. Rok: elke `elke`e kolom van de 120 (wijder naar de zoom)."""
    for o in (boven, onder):
        o.data.materials.append(m)
    k = len(boven.data.materials) - 1
    uvl = boven.data.uv_layers.active
    bor = boven.data.attributes.get("borduur")
    nb = 0
    for poly in boven.data.polygons:
        if bor and bor.data[poly.index].value:
            continue
        u = sum(uvl.data[li].uv[0] for li in poly.loop_indices) / poly.loop_total
        if (u + 10.0) % periode < breed:
            poly.material_index = k
            nb += 1
    nv, seg = onder.get("n_vlakken", 0), 120
    kol = list(onder.get("kolom", []))                # ronde 10: na zoom_fijn kolom per vlak
    nr = 0
    ko = len(onder.data.materials) - 1
    for poly in onder.data.polygons:
        i = poly.index if poly.index < nv else poly.index - nv if poly.index < 2 * nv else -1
        if i >= 0 and ((kol[i] if kol else i % seg) % elke) == 0:
            poly.material_index = ko
            nr += 1
    print(f"STREPEN: bovenstuk {nb} vlakken, rok {nr} vlakken")


def materiaal(objs, naam, rgb):
    m = bpy.data.materials.get(naam) or bpy.data.materials.new(naam)
    m.diffuse_color = (*rgb, 1.0)
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(m)


def export(arm, sets):
    """sets = {fbx-naam: [objecten]}. Alles eenmaal naar centimeters (2026-12-03): met meters + schaal kreeg de root
    in Unreal schaal 100 en kromp de kleding (leader pose kopieert de botten van het lichaam). Getallen in cm, het
    armature-object op 0,01 (de exporter zet x100 op de Armature-knoop: samen schaal 1); Unreal importeert met 1."""
    alle = [o for objs in sets.values() for o in objs]
    for o in alle:
        m = o.modifiers.get("Armature") or o.modifiers.new("Armature", "ARMATURE")
        m.object = arm
    arm.scale = (100.0, 100.0, 100.0)
    bpy.context.view_layer.update()
    for o in [arm] + alle:
        for x in bpy.data.objects:
            x.select_set(False)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    arm.scale = (0.01, 0.01, 0.01)
    bpy.context.view_layer.update()
    for naam, objs in sets.items():
        for x in bpy.data.objects:
            x.select_set(False)
        for o in [arm] + list(objs):
            o.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(filepath=str(OUT / f"{naam}.fbx"), use_selection=True,
                                 object_types={"ARMATURE", "MESH"}, apply_scale_options="FBX_SCALE_NONE",
                                 add_leaf_bones=False, bake_anim=False, use_mesh_modifiers=True,
                                 mesh_smooth_type="FACE", use_armature_deform_only=False,
                                 colors_type="LINEAR", prioritize_active_color=True)   # ronde 5: vertexkleur Slijtage
        print(f"GEEXPORTEERD: {naam}.fbx")


def lijfje_weg(v, o):
    """Lijfje (zonder mouwen, open voor) uit de blouse: alleen romp tussen 0,93 en 1,29 m."""
    g = main_group(v, o)
    if v.co.z < 0.93 or g.startswith(("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")):
        return True
    return abs(v.co.x) < 0.035 and v.co.y < 0.0


def lijfje_uit_tuniek(boven, patroon, z0=0.93, open_voor=0.035, af=0.007, armgat=None):
    """Lijfje (zonder mouwen, open voor) als laag op de genaaide tuniek (ronde 2): kopie van voor- en achterpand van
    z0 tot de schouders, midden voor een strook weg, `af` naar buiten langs de normaal (volgt de plooien), gewichten
    van de tuniek (meegekopieerd). De oude schil van de blouse lag binnen de gevallen tuniek.
    Ronde 11 (R13, regisseur v12: "Golnar opgeblazen schouders en bovenarmen"): de panden van de T-tuniek lopen tot
    over de bovenarm; het lijfje krijgt nu een armsgat (`armgat`: |x| vanaf het schoudergewricht, oksel 3 cm smaller)."""
    o = patroon.alleen_panden(boven)
    o.name = "Lijfje"
    bm = bmesh.new()
    bm.from_mesh(o.data)
    def arm_weg(v):
        if armgat is None or v.co.z < 1.02:
            return False
        return abs(v.co.x) > armgat - 0.03 * (1.0 - _glad((v.co.z - 1.08) / 0.10))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z0 or (abs(v.co.x) < open_voor and v.co.y < 0.0)
                               or arm_weg(v)], context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * af
    for _ in range(2):                                # randen iets strijken (trapjes van het net)
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=0.4,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
    rand = [v for v in bm.verts if v.is_boundary]     # ronde 11: armsgat/voorrand langs zichzelf strijken (geen
    for _ in range(10):                               # rafelige trapjes van het weggeknipte net)
        nieuw = {}
        for v in rand:
            nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                nieuw[v] = v.co * 0.5 + (nb[0] + nb[1]) * 0.25
        for v, q in nieuw.items():
            v.co = q
    bm.to_mesh(o.data)
    bm.free()
    for a in [a for a in o.data.attributes if a.name == "borduur"]:
        o.data.attributes.remove(a)
    o.modifiers.new("Dikte", "SOLIDIFY").thickness = 0.003
    return o


def mat(naam, rgb):
    m = bpy.data.materials.get(naam) or bpy.data.materials.new(naam)
    m.diffuse_color = (*rgb, 1.0)
    return m


def solid_toepassen(o, dikte):
    sol = o.modifiers.new("Dikte", "SOLIDIFY")
    sol.thickness = dikte
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="Dikte")
    o.select_set(False)


# ronde 5 (R9 slijtage): stof/vuil en verbleking als vertexkleur "Slijtage" in de FBX (Unreal: M_EW_Weefsel leest
# VertexColor, zie Tools/Unreal/mahrokh_kleding.py weefsel_slijtage). Codering: wit = schoon (meshes zonder
# vertexkleur geven in Unreal wit = geen slijtage): R = 1 - stof/vuil, G = 1 - verbleking, B = A = 1.
STOFKLEUR = (0.36, 0.24, 0.12)   # woestijnstof (lineair), gelijk aan de parameter Stofkleur in Unreal (ronde 6: was
                                 # 0,45/0,30/0,16, viel op lichte stof weg in het middaglicht)


def _glad(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def slijtage(o, soort, arm, vuil=None):
    """Vertexkleur "Slijtage" (eigen maat, m; na `terug`). soort: "kleding" (mantel+broek+sjerp), "hoofd"
    (tulband/doek/muts) of "schoen". vuil (0..1, P["vuil"]): reizigers en werkvolk 0,8-1, Ahmed 0,25.
    Stof: zoom (afstand tot de onderranden), opspattend van de grond, knieen (voorkant, geknield), sjerpeinden (ook
    onderranden), vlekken (ruis); schoenen: zool, neus en wreef. Verbleking: wat naar boven kijkt op schouders, rug
    en bovenkant van het hoofddeksel (zon)."""
    from mathutils import noise
    from mathutils.kdtree import KDTree
    vuil = P.get("vuil", 0.5) if vuil is None else vuil
    vz = vuil if vuil < 0.2 else max(vuil, 0.65)      # ronde 10: zoom en schoenen (Ahmed < 0,2 blijft schoon)
    me = o.data
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    mw = arm.matrix_world
    H = _ANKERS[-1][0]                                # kruin (eigen maat): Taro 1,85, Ada 1,70
    knie = [mw @ arm.data.bones[f"calf_{k}"].head_local for k in ("l", "r")]
    # onderranden (zoom, mouwranden, sjerpeinden): na de dikte (solidify) is de mesh dicht; een rand herken je aan
    # een korte rib (de dikte, < 6,5 mm) langs de normaal; onderrand = normaal wijst iets naar beneden
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()

    def is_rand(v):
        for e in v.link_edges:
            d = e.other_vert(v).co - v.co
            # ronde 11: < 4,5 mm en goed langs de normaal (na zoom_fijn zijn de vakjes ~6 mm: plooiribben telden mee
            # en gaven stofvlekken tot de knie)
            if 1e-5 < d.length < 0.0045 and abs(d.normalized().dot(v.normal)) > 0.7:
                return True
        return v.is_boundary
    # ronde 9: alleen de onderste zoom (rok/jas, < 0,45 H), geen mouwranden of sjerpeinden: één doorlopende band
    zoom = [v.co.copy() for v in bm.verts if soort == "kleding" and v.co.z < 0.45 * H and v.normal.z < -0.30
            and is_rand(v)]                           # ronde 11: normaal duidelijk omlaag (was -0,05)
    if soort == "kleding":                            # ronde 12 (R9, regisseur v13: "Salim schoon aan de zoom"): per
        jas = {i for i, m in enumerate(me.materials) if m and m.name.endswith(("_Mantel", "_Streep", "_Borduur"))}
        laagst = {}                                   # 5 graden ook het laagste punt van de mantelstof: de band loopt
        for f in bm.faces:                            # altijd helemaal rond (geen gaten waar de rand niet herkend werd)
            if f.material_index not in jas:
                continue
            for v in f.verts:
                if v.co.z < 0.45 * H:
                    k = int((math.atan2(v.co.y, v.co.x) + math.pi) / (2 * math.pi) * 72) % 72
                    if k not in laagst or v.co.z < laagst[k].z:
                        laagst[k] = v.co.copy()
        extra_z = []
        for k, q in laagst.items():                   # plus een kort kettinkje langs de rand (kd0 telt buren)
            extra_z += [q + Vector((0, 0, 0.002 * i)) for i in range(6)]
        zoom += extra_z
    bm.free()
    if zoom:                                          # ronde 11: losse "randpunten" (plooiknikken) weg: een echte
        kd0 = KDTree(len(zoom))                       # zoom is een ketting (>= 5 buren binnen 3 cm)
        for i, q in enumerate(zoom):
            kd0.insert(q, i)
        kd0.balance()
        zoom = [q for q in zoom if len(kd0.find_range(q, 0.03)) >= 6]
    kd = None
    if zoom:
        kd = KDTree(len(zoom))
        for i, q in enumerate(zoom):
            kd.insert(q, i)
        kd.balance()
    zmin = min(v.co.z for v in me.vertices)
    VLEK = bool(P.get("stof_vlek"))                   # ronde 13: vlekkerige stof (Kamran, Jalal, Salim)
    m_ = P.get("mantel", (0.5, 0.5, 0.5))
    lum_m = 0.3 * m_[0] + 0.59 * m_[1] + 0.11 * m_[2]
    DONKER = 1.0 + 0.9 * _glad((0.14 - lum_m) / 0.10)  # ronde 13: donkere mantel -> schouders meer verbleekt
    kleur = []
    for v in me.vertices:
        p, n = v.co, v.normal
        zr = p.z / H
        ruis = 0.5 + 0.5 * noise.noise(p * 7.0) + 0.3 * noise.noise(p * 23.0 + Vector((3.1, 1.7, 0.4)))
        vlek = max(0.0, noise.noise(p * 13.0 + Vector((7.7, 2.2, 5.5))) - 0.45) * 2.5
        if soort == "schoen":
            # ronde 9 (R9, regisseur v10: "laarzen schoon"): doorlopend stof op neus, hiel en het onderste deel van de
            # schacht (tot ~10 cm vol, uitlopend tot 16 cm), zool helemaal; daarboven nog een zweem
            # ronde 12 (R9, regisseur v13: "vlek leest als verf"): één zachte gradient van de zool omhoog (geen
            # plateau's of randen), neus iets meer; lage ruis voor ongelijkheid, geen fijne vlekken
            h = max(0.0, p.z - ZOOL_Z - ZOOL_H)       # ronde 13: gradient begint boven de zool
            g = 0.25 + 0.75 * math.exp(-h / 0.085)
            neus = 0.20 * _glad((-0.06 - p.y) / 0.10) * math.exp(-h / 0.12)
            stof = min(1.0, g + neus) * (0.90 + 0.10 * noise.noise(p * 3.0))
            verbl = 0.25 * max(0.0, n.z)
            stof = stof * vz / max(vuil, 1e-3)            # ronde 10: stof op 1 m leesbaar (minstens vz)
            ruis = 0.95                                   # ronde 12: geen fijne ruis op schoenen
            # ronde 13 (R6): de zool zelf donker leer (de stof op de zoolrand las als lichte sneakerzool), overgang
            # in 3 mm naar de schacht; stof op de schacht vlekkerig (laag frequent), niet als verf
            stof *= 0.25 + 0.75 * _glad((p.z - ZOOL_Z - ZOOL_H + 0.001) / 0.004)
            stof *= 0.75 + 0.35 * max(-0.3, min(1.0, noise.noise(p * 9.0 + Vector((1.3, 4.1, 0.7)))))
        elif soort == "hoofd":
            stof = 0.10 + (0.45 * math.exp(-(p.z - zmin) / 0.02) if vuil > 0.5 else 0.0)   # zweet/stof onderrand
            verbl = 0.8 * max(0.0, n.z) ** 1.5
        else:
            zoomt = zb = 0.0
            if kd:
                _, _, d = kd.find(p)
                # ronde 6 (in het middaglicht nauwelijks te zien): volle stofband van 8 cm boven de zoom, tot 15 cm
                # uitlopend (rand golft met de ruis), daarboven nog een zweem
                # ronde 9 (regisseur v10: "losse spatten i.p.v. stofband"): vol tot 9 cm, uitlopend tot ~15 cm, rand
                # golft zacht (lage frequentie), geen spatten
                band = 1.0 - _glad((d - 0.09 - 0.02 * noise.noise(p * 3.0)) / 0.06)
                zoomt = band + 0.20 * math.exp(-d / 0.20)
                # ronde 10 (R9, regisseur v11: "op 1 m schoon"): band op 1 m leesbaar: sterkte minstens vz (ook
                # bij lichte vuil), onderste 3 cm donkerder (duidelijke gradient naar de rand)
                zoomt = min(1.0, zoomt) * (0.80 + 0.20 * math.exp(-d / 0.03)) * vz / max(vuil, 1e-3)
                # ronde 11 (R9, regisseur v12: "op 1 m nog schoon bij Golnar, Yadgar, Salim"): een doorlopende band
                # zonder ruis, vol tot 8 cm, zacht uitlopend tot ~12 cm (rand golft alleen laagfrequent), sterkte
                # minstens 0,85 (Ahmed < 0,2 blijft licht); op 10 m één effen band, geen vlekken
                if vuil >= 0.2 and not VLEK:
                    zb = (1.0 - _glad((d - P.get("stofband", 0.08) - 0.012 * noise.noise(p * 2.5)) / 0.045))                         * (0.90 + 0.10 * math.exp(-d / 0.03)) * max(vz, 0.85)
                elif vuil >= 0.2:                     # ronde 13 (R9, regisseur v14: "nette verfgradient"): band met
                    hb = P.get("stofband", 0.08) * (0.65 + 0.7 * (0.5 + 0.5 * noise.noise(p * 3.5 + Vector((2, 7, 1)))))
                    plek = max(0.0, min(1.0, 0.55 + 0.9 * noise.noise(p * 6.0 + Vector((5.2, 1.1, 3.3)))))
                    zb = (1.0 - _glad((d - hb) / 0.06)) * (0.45 + 0.55 * plek)                         * (0.85 + 0.15 * math.exp(-d / 0.03)) * max(vz, 0.85)
            grond = math.exp(-max(0.0, p.z) / 0.30)
            kn = 0.0
            if n.y < -0.1:                                                          # voorkant (voor = -y)
                for K in knie:
                    d = (p - (K + Vector((0, -0.05, -0.01)))).length
                    kn = max(kn, (1.0 - _glad((d - 0.07) / 0.06)) * min(1.0, -n.y * 2.5))   # ronde 9: knievlak ~13 cm
            if kd:                                    # ronde 11: knievlak alleen bij korte jassen (zoom vlak bij
                _, _, dk = kd.find(p)                 # de knie); bij lange rokken las het als losse vlekken
                kn *= 1.0 - _glad((dk - 0.15) / 0.15)
            if VLEK:                                  # ronde 13: knieen duidelijk, spatten op de schenen (voorkant)
                kn = 0.0
                if n.y < 0.2:
                    for K in knie:
                        dkn = (p - (K + Vector((0, -0.04, 0.0)))).length
                        kn = max(kn, 1.0 - _glad((dkn - 0.05 - 0.02 * noise.noise(p * 8.0)) / 0.05))
                    kn *= 0.55 + 0.45 * max(0.0, min(1.0, 0.5 + noise.noise(p * 11.0)))
                spat = max(0.0, noise.noise(p * 38.0 + Vector((0.5, 9.1, 2.2))) - 0.18) * 2.6                     * math.exp(-max(0.0, p.z) / 0.28) * (1.0 if n.y < 0.3 else 0.4)
                kn = max(kn, min(1.0, spat))
            stof = max(zoomt, grond * 0.9, kn * 0.85) + 0.08 * (1.0 - zr)
            if zr > 0.45:                             # ronde 11: sjerp/romp hoog op het lijf: weinig, zacht stof
                stof = min(stof, 0.15)
            # ronde 9: schouders en bovenrug duidelijk verbleekt (zon), naar de borst uitlopend
            verbl = max(0.0, n.z) ** 0.8 * _glad((zr - 0.66) / 0.10) + 0.30 * _glad((zr - 0.68) / 0.12)
            verbl *= DONKER                           # ronde 13 (R9): op donkere stof sterker verbleekte schouders
        stof = min(vz, max(0.0, stof * (0.88 + 0.22 * ruis) * vuil))   # ronde 9: ruis 0,88-1,1; ronde 10: max vz
        if soort == "kleding" and kd and vuil >= 0.2:
            stof = max(stof, zb)                      # ronde 11: effen stofband langs de zoom
        verbl = min(1.0, max(0.0, verbl * (0.7 + 0.4 * ruis))) * min(1.0, vuil * 0.9)
        kleur.append((1.0 - stof, 1.0 - verbl, 1.0, 1.0))
    ca = me.color_attributes.new("Slijtage", "FLOAT_COLOR", "POINT")
    for d, c in zip(ca.data, kleur):
        d.color = c
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0
    s = [1 - c[0] for c in kleur]
    f = [1 - c[1] for c in kleur]
    print(f"SLIJTAGE {o.name}: vuil {vuil}, stof gem {sum(s) / len(s):.2f} max {max(s):.2f}, verbleking gem "
          f"{sum(f) / len(f):.2f} max {max(f):.2f}, {len(zoom)} zoompunten")


def slijtage_kleur(rgb, stof, verbl):
    """Zelfde formule als in Unreal (M_EW_Weefsel): eerst verbleken (lichter, minder verzadigd), dan stof erover."""
    lum = 0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
    vb = [c + (lum * 1.15 + 0.05 - c) * 0.6 * verbl for c in rgb]
    return [c + (s - c) * 0.9 * stof for c, s in zip(vb, STOFKLEUR)]


def foto_kleuren(objs, huid=None):
    """Voor de Workbench-foto: vertexkleur "Foto" (hoekpunten) = materiaalkleur met slijtage (zoals in Unreal)."""
    for o in objs:
        me = o.data
        sl = me.color_attributes.get("Slijtage")
        ca = me.color_attributes.get("Foto") or me.color_attributes.new("Foto", "FLOAT_COLOR", "CORNER")
        cols = [list(m.diffuse_color[:3]) if m else [0.5, 0.5, 0.5] for m in me.materials] or [[0.5, 0.5, 0.5]]
        for poly in me.polygons:
            rgb = huid if huid else cols[min(poly.material_index, len(cols) - 1)]
            for li in poly.loop_indices:
                if sl and not huid:
                    c = sl.data[me.loops[li].vertex_index].color
                    k = slijtage_kleur(rgb, 1.0 - c[0], 1.0 - c[1])
                else:
                    k = rgb
                ca.data[li].color = (*k, 1.0)
        me.color_attributes.active_color = ca


def foto_weg(objs):
    for o in objs:
        a = o.data.color_attributes.get("Foto")
        if a:
            o.data.color_attributes.remove(a)
        sl = o.data.color_attributes.get("Slijtage")
        if sl:
            o.data.color_attributes.active_color = sl
            o.data.color_attributes.render_color_index = 0


def render_foto(arm, meshes, kleding, voorvoegsel):
    """Workbench-foto's (patroon.render) van lichaam + gezicht + kleding in eigen maat: <voorvoegsel>_<wie>_<richting>.png
    (heel) en ..._hoofd_<richting>.png."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    voor = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(BODY.parent / f"{BRONNEN[3]}.fbx"))
    nieuw = [o for o in bpy.data.objects if o not in voor]
    gezicht = [o for o in nieuw if o.type == "MESH"]
    huid = mat("Huid_foto", (0.62, 0.45, 0.36))
    lijf = [meshes["f_med_nrw_body"]] + gezicht
    for o in lijf:
        o.data.materials.clear()
        o.data.materials.append(huid)
    hz = terug(1.43)
    # ronde 5: kleur per hoekpunt (materiaal + slijtage, zoals M_EW_Weefsel in Unreal), Workbench in vertexkleur
    foto_kleuren(kleding)
    foto_kleuren(lijf, huid=list(huid.diffuse_color[:3]))
    ks = "VERTEX"
    for r in ("voor", "zij", "achter"):
        patroon.render(lijf + kleding, f"{voorvoegsel}_{WIE}_{r}.png", None, r, (0, 0, terug(0.86)), terug(1.80), kleur=ks)
        patroon.render(lijf + kleding, f"{voorvoegsel}_{WIE}_hoofd_{r}.png", None, r, (0, 0, hz), 0.62, kleur=ks)
    patroon.render(lijf + kleding, f"{voorvoegsel}_{WIE}_hoofd_schuin.png", None, "schuin", (0, 0, hz), 0.62, kleur=ks)
    patroon.render(kleding, f"{voorvoegsel}_{WIE}_rug.png", None, "achter", (0, 0, terug(1.18)), 0.75, kleur=ks)
    patroon.render(kleding, f"{voorvoegsel}_{WIE}_onder.png", None, "schuin", (0, 0, terug(0.35)), 0.9, kleur=ks)
    foto_weg(kleding)
    for o in nieuw:
        bpy.data.objects.remove(o)


LOOP = (("thigh_l", -22), ("calf_l", 30), ("foot_l", -12), ("thigh_r", 12), ("calf_r", 22), ("foot_r", 18),
        ("ball_r", -30))           # graden om de wereld-x-as (bovenbeen naar voren = negatief)


def loop_foto(arm, kleding, voorvoegsel):
    """Loophouding (ronde 4): linkerbeen naar voren (knie 30 graden, enkel omhoog), rechterbeen achter op de bal; foto's
    zij/schuin/voor van de benen en heel (kleding zonder het lichaam: dat heeft twee armature-modifiers uit de FBX en
    vervormt dubbel). Daarna terug naar de rusthouding."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import patroon
    from mathutils import Matrix
    for o in kleding:
        if not any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers):
            o.modifiers.new("Armature", "ARMATURE").object = arm
    for naam, hoek in LOOP:
        b = arm.pose.bones[naam]
        h = b.head.copy()
        b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(hoek), 4, "X") @ Matrix.Translation(-h) @ b.matrix
        bpy.context.view_layer.update()
    for r in ("zij", "schuin", "voor"):
        patroon.render(kleding, f"{voorvoegsel}_{WIE}_loop_{r}.png", None, r, (0, -0.05, 0.32), 0.95, res=(700, 700))
    patroon.render(kleding, f"{voorvoegsel}_{WIE}_loop_heel.png", None, "schuin", (0, 0, 0.92), 2.0)
    for b in arm.pose.bones:
        b.matrix_basis = Matrix()
    bpy.context.view_layer.update()


def main():
    arm, meshes = load_body()
    body = meshes["f_med_nrw_slacks"]
    shirt = meshes["f_med_nrw_shirt"]
    # bovenstuk met stof (proef 2026-12-03, -- --stof-boven): mislukt, mouwen verfrommelen (net van de blouse te
    # onregelmatig); standaard uit. Betere aanpak later: genaaide patroonstukken (cloth met naden).
    STOF_BOVEN = STOF and "--stof-boven" in _A
    TUNIEK = STOF and "--tuniek" in _A
    boven = bovenstuk(arm, shirt, offset=0.020 if STOF_BOVEN else None)
    # patroon (2026-12-03, -- --patroon): bovenstuk = genaaide T-tuniek uit platte patroonstukken (patroon.py), gevallen
    # langs één glad botslichaam; borduurbanden als vlakken van het patroon i.p.v. losse buizen
    PATROON = "--patroon" in _A
    if PATROON:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import patroon
        oud = boven
        if BASIS == "ada":
            vorm, extra = shirt, {}
            if P.get("pas"):                          # ronde 8 (Mahrokh, regisseur v09: "ballonmouw"): nauwere mouw,
                extra = dict(maat=dict(patroon.maat_mahrokh_b(), **P["pas"]))
        else:                                         # mannen (Taro): vorm = schoongemaakte hoodie (zonder capuchon,
            vorm = oud                                # koordjes en onderband), botten naar vrouwenmaat, ruimer
            mw = arm.matrix_world
            ketting = []
            for b in ("upperarm_l", "lowerarm_l", "hand_l"):
                q = mw @ arm.data.bones[b].head_local
                q.z = naar_vrouw(q.z)
                ketting.append(q)
            armlengte = (ketting[1] - ketting[0]).length + (ketting[2] - ketting[1]).length
            # ronde 7 (R13, regisseur v08: "romp en mouwen opgeblazen, Ahmed van achter een bolle ton"): pand 70 -> 58
            # cm (omtrek 1,40 -> 1,16 m), mouw 50 -> 40 cm, taps naar 30 cm aan de pols; botslichaam 1,5 cm (romp)
            # en 1,2 cm (armen) binnen Taro's ruime hoodie. Overslag of open voorkant per persoon (R4).
            maat = dict(patroon.maat_mahrokh_b(), breedte=0.58, mouw_omtrek=0.40, mouw_pols=0.30, hals_breed=0.19,
                        mouw_lengte=round(armlengte - 0.10 - 0.04 + 0.02, 3))   # tot net boven de pols (+2 cm:
            maat.update(P.get("pas", {}))                                        # de taps-krimp kort iets in)
            if "--maat" in _A:                        # proef: maten overschrijven (JSON)
                import json
                maat.update(json.loads(_A[_A.index("--maat") + 1]))
            print(f"PATROON man: armlengte {armlengte:.3f} m, maat {maat}")
            extra = dict(maat=maat, zmap=naar_vrouw, romp=dict(cx=0.0, cy=-0.01, a=0.23, b=0.25, zoom_z=0.80),
                         oksel_x=0.22, mouw_straal=0.095, romp_in=0.015, arm_in=0.012,
                         plat=dict(z0=0.97, z_ref=1.16, voor=0.010, zij=0.010))   # ronde 8: geen buik in de botser
            if "--extra" in _A:                       # proef: (JSON) romp, oksel_x, mouw_straal, romp_in, arm_in
                import json
                extra.update(json.loads(_A[_A.index("--extra") + 1]))
            # ronde 3: jas van wol stijver tegen buigen (1,5 -> 4): bredere plooien die het net van 2,2 cm kan dragen
            # (met 1,5 kreukte de rug in plooitjes van één vakje: in het spel hoekige trapjes)
            extra["stof"] = P.get("stof") or dict(patroon.STOFFEN["wol"], bending=4.0)
        if "--buig" in _A:                            # proef: stijfheid tegen buigen
            extra["stof"] = dict(patroon.STOFFEN["wol"], bending=float(_A[_A.index("--buig") + 1]))
        extra["strijken"] = (8, 0.5)                  # ronde 3: Taubin-strijken na het samenvoegen (alle patroonstukken)
        if "--strijk" in _A:                          # proef: "iteraties,lambda" (0,0 = uit)
            it, la = _A[_A.index("--strijk") + 1].split(",")
            extra["strijken"] = (int(it), float(la)) if int(it) else None
        boven, botser, _ = patroon.mahrokh_bovenstuk(arm, vorm, body, naam="Mantel_Boven", **extra)
        patroon.gewichten(boven, vorm)
        laag7 = []                                    # ronde 7: overslag/beleg, strik en hemd (gaan mee in de mantel)
        hemd_o = None
        if BASIS != "ada" or extra.get("maat"):
            mw = arm.matrix_world
            assen = {}
            for side, sx in (("l", 1), ("r", -1)):
                q = [mw @ arm.data.bones[f"{b}_{side}"].head_local for b in ("upperarm", "lowerarm", "hand")]
                for x in q:
                    x.z = naar_vrouw(x.z)
                assen[sx] = patroon.As(q)
            if extra["maat"].get("mouw_pols"):        # (ook Mahrokh, ronde 8)
                mouw_taps(boven, assen, botser, extra["maat"])
            if P.get("plat", BASIS != "ada"):         # ronde 8 (R1/R13): romp boven de sjerp op het lijf (ronde 10: ook Mahrokh)
                pl = dict(P.get("plat") or {})
                if BASIS != "ada":                    # ronde 11 (R1/R13/R2, regisseur v12: "ruggen breed en
                    pl.setdefault("rug", 0.6)         # blokvormig, schouders blokkig, ruggen glad"): alle mannen
                    pl.setdefault("rug_plooi", 1.4)   # smallere rug, rugplooien, ronde schouders
                    pl.setdefault("schouder", dict(k=0.2, straal=0.12))
                    pl.setdefault("rug_lijf", False)  # ronde 13 (regisseur v14: "alle mannen rugplooien zoals
                    pl.setdefault("rug_glad", 4)      # Hovsep"): gedrapeerde rugplooien (Salim, Ahmed)
                    pl.setdefault("rug_drapeer", 0.014)
                if pl.pop("lijf", False):             # ronde 9: ook het lichaam zelf als grens (Kamran, Hovsep)
                    pl["lijf"] = meshes["f_med_nrw_body"]
                sr = pl.pop("schouder", None)
                romp_plat(boven, botser, **pl)
                if sr:                                # ronde 10 (R13): schouders rond (geen T-hoek)
                    schouder_rond(boven, botser, [assen[1].p[0], assen[-1].p[0]], **(sr if isinstance(sr, dict) else {}))
                bm_ = bmesh.new()                     # ronde 11: dichtgeklapte vouwen (na het platleggen) open
                bm_.from_mesh(boven.data)
                _ontvouw(bm_)
                bm_.to_mesh(boven.data)
                bm_.free()
        if BASIS != "ada" and extra["maat"].get("overslag"):
            strook, eind, OL = patroon.overslag_band(boven, extra["maat"])
            kopieer_gewichten(boven, strook)
            strook.parent = arm
            laag7.append(strook)
            if eind:
                laag7.append(strik(arm, eind[0], eind[1], boven))
            kaart = patroon.uv_kaart(boven)
            pv = OL["P"] if OL["soort"] == "kruis" else OL["PL"]
            z_v = kaart(*pv)[0].z
            hemd_o = hemd(arm, botser, boven, vorm, assen, 0.10 + extra["maat"]["mouw_lengte"], z_v,
                          lijf=meshes["f_med_nrw_body"])
            if "--geen_hemdonder" not in _A:          # ronde 13: geen witte puntjes op de schoudernaad
                hemd_onder(hemd_o, boven)
        patroon.mahrokh_borduur(boven, patroon.maat_mahrokh_b())
        if P.get("bont"):                             # ronde 3 (Ahmed): bontrand = mouwband van het patroon, opgebold
            bont_rand(boven, P.get("bont_dik", 0.011))
        if P.get("tuniek_tot"):                       # ronde 6 (Ahmed): rafelige groene zoom onder de sjerp: de
            bm = bmesh.new()                          # kaftan eindigt onder de sjerp (rok begint daar al)
            bm.from_mesh(boven.data)
            weg = [f for f in bm.faces if max(v.co.z for v in f.verts) < P["tuniek_tot"]]
            bmesh.ops.delete(bm, geom=weg, context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            bm.to_mesh(boven.data)
            bm.free()
            print(f"TUNIEK tot {P['tuniek_tot']} m: {len(weg)} vlakken weg")
        boven.parent = arm
        sol = boven.modifiers.new("Dikte", "SOLIDIFY")
        sol.thickness = 0.003
        bpy.data.objects.remove(oud)
        botser.hide_render = True                     # blijft tot de hoofddoek (botslichaam lijf onder de cape),
        botser.modifiers.remove(botser.modifiers["Botsing"])   # maar botst niet mee met de rok
    if TUNIEK:                                        # genaaide T-tuniek i.p.v. de schil van de blouse
        oud = boven
        boven = tuniek(arm, oud)
        boven.name = "Mantel_Boven"
        laat_vallen(boven, [romp_hulp(arm, shirt)] + arm_hulp(arm, shirt), frames=90, vast_boven=1.27, naaien=True)
        # naden: losse randen weg, voor- en achterpand samenvoegen waar ze elkaar raken
        bm = bmesh.new()
        bm.from_mesh(boven.data)
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES_FACES")
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.008)
        bm.to_mesh(boven.data)
        bm.free()
        sol = boven.modifiers.new("Dikte", "SOLIDIFY")
        sol.thickness = 0.003
        bpy.data.objects.remove(oud)
    onder = rok(arm, body)
    if STOF_BOVEN:                                    # bovenstuk: hals en schouders vast, mouwen en romp vallen
        laat_vallen(boven, [romp_hulp(arm, shirt)] + arm_hulp(arm, shirt), frames=80, vast_boven=1.20)
    if STOF:                                          # rok laten vallen langs benen en heupen (broek = vorm benen)
        ruim = P.get("broek") or (SCHOEN and SCHOEN["soort"] == "laars")   # ronde 4: laars onder de rok
        laat_vallen(onder, [] if "--zonder" in _A else [benen_hulp(arm, body, 0.014 if ruim else 0.005)])
        if "--geen_zoomfijn" not in _A:               # ronde 10: zoom zonder trapjes, fijner net voor de stofband
            zoom_fijn(onder)
    band_z = None
    if PATROON:                                       # sjerp om de ingesnoerde romp van de tuniek (zonder de mouwen,
        romp = patroon.alleen_panden(boven)           # die hangen naast de taille: gaf een brede schijf)
        band = sjerp(arm, body, romp, GORDEL, onder=onder)
        bpy.data.objects.remove(romp)
        sjerp_onder(band, [boven, onder] + laag7 + ([hemd_o] if hemd_o else []))   # ronde 11: geen doorsteek
        band_z = (min(v.co.z for v in band.data.vertices), max(v.co.z for v in band.data.vertices))
    else:
        band = sjerp(arm, body, boven if BASIS != "ada" else None, onder=onder)   # zelfde vormbron als de rok (+ bovenstuk bij Taro)
    gezicht = gezicht_punten()
    DOEK_PATROON = PATROON and not MAN_HOOFD
    if DOEK_PATROON:                                  # ronde 2: hoofddoek als genaaide kap + cape (patroon.py)
        dmaat = dict(kruin_dip=float(_A[_A.index("--kruin") + 1])) if "--kruin" in _A else None   # proef
        if "--doekmaat" in _A:                        # proef: maten hoofddoek (JSON), bv. {"cape_hoek": 240}
            import json
            dmaat = dict(dmaat or {}, **json.loads(_A[_A.index("--doekmaat") + 1]))
        if "--doekstof" in _A:                        # proef: stofwaarden hoofddoek (JSON)
            import json
            patroon.STOF_DOEK = dict(patroon.STOF_DOEK, **json.loads(_A[_A.index("--doekstof") + 1]))
        doek, dbot, _ = patroon.hoofddoek_patroon(gezicht, boven, naam="Hoofddoek", lijf=botser, maat=dmaat)
        bpy.data.objects.remove(botser)
        doek.parent = arm
        if "--geen_snit" not in _A:                   # ronde 9: vorm van een vierkante doek (#13), smal opzij
            cape_snijden(doek, **P.get("snit", {}))
        if "--geen_aanleg" not in _A:                 # ronde 9: cape tegen het lijf (geen tent/nonnenkap)
            cape_aanleggen(doek, boven, **P.get("aanleg", {}))
        cape_strijken(doek, int(P.get("cape_glad", 4)))   # ronde 8: geen frommel in de panden
        kruin_glad(doek, gezicht)                     # ronde 7: geen frommel boven het voorhoofd (kruinnaad)
        if "--geen_open" not in _A:                   # ronde 10: geen kap meer, doek op de kruin (#13)
            doek_open(doek, gezicht, P.get("doekband"), **P.get("open", {}))
        if "--geen_schedel" not in _A:                # ronde 12: doek op de schedel, rond, zacht naar de nek (#14)
            doek_schedel(doek, gezicht, **P.get("schedel", {}))
        if P.get("vallend") is not None and "--geen_vallend" not in _A:   # ronde 13: echte lap tot de nek (#14)
            doek_vallend(doek, gezicht, **P["vallend"])
        doek_gewichten(doek)
        cape_op_mantel(doek, boven)                   # ronde 5: cape volgt de mantel (gaten bij de schouders)
        doek.modifiers.new("Dikte", "SOLIDIFY").thickness = 0.0012   # ronde 5: dun linnen (was 3 mm: "dikke capuchon")
        bpy.data.objects.remove(dbot)
        if boven.modifiers.get("Botsing"):
            boven.modifiers.remove(boven.modifiers["Botsing"])
    else:
        if PATROON:
            bpy.data.objects.remove(botser)
        if P.get("hoofd") == "tulband":
            doek = tulband_wikkel(arm, gezicht, **P.get("tulband", {}))   # ronde 5: wikkelslagen om een kalotje
        elif P.get("hoofd") == "muts":
            doek = muts(arm, gezicht, **P.get("muts", {}))
        else:
            doek = hoofddoek(arm, gezicht, shirt)
    if STOF and not MAN_HOOFD and not DOEK_PATROON:   # hoofd vast, kap valt over de schouders
        laat_vallen(doek, [romp_hulp(arm, shirt)] + ([boven] if PATROON else []), frames=90, vast_boven=1.43, zelf=True)
        if PATROON and boven.modifiers.get("Botsing"):
            boven.modifiers.remove(boven.modifiers["Botsing"])
        weg_van(doek, [q for q in gezicht if q.z < 1.42], 0.014)   # gezichtsmodel loopt over de schouders door
        # een kleine vouw opzij (z ~1,30) klapte binnenstebuiten (straaltest: binnenkant zichtbaar): kap licht strijken
        bm = bmesh.new()
        bm.from_mesh(doek.data)
        kap = [v for v in bm.verts if v.co.z < 1.42 and not v.is_boundary]
        for _ in range(5):
            bmesh.ops.smooth_vert(bm, verts=kap, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(doek.data)
        bm.free()
    if P["lijfje"] and PATROON:                       # ronde 2: lijfje als laag óp de gevallen tuniek
        sx = abs((arm.matrix_world @ arm.data.bones["upperarm_l"].head_local).x)
        lijf = lijfje_uit_tuniek(boven, patroon, armgat=sx + 0.01, af=P.get("lijfje_af", 0.007))   # ronde 11: armsgat
    else:
        lijf = bovenstuk(arm, shirt, offset=0.016, weg_extra=lijfje_weg, naam="Lijfje") if P["lijfje"] else None
    for o in bpy.data.objects:
        o.select_set(False)
    broek_o = broek(arm, body, P.get("broek_wijd", 0.02), in_schoen=naar_vrouw(SCHOEN["top"]) if SCHOEN else None) \
        if P.get("broek") else None
    # ronde 4: broek (zonder dikte, eigen maat) als vorm voor de schacht van de schoenen
    broek_ref = [(Vector((v.co.x, v.co.y, terug(v.co.z))), v.normal.copy()) for v in broek_o.data.vertices
                 if v.co.z < 0.5] if broek_o and SCHOEN else None
    for o in (boven, onder, band, doek) + ((lijf,) if lijf else ()) + ((broek_o,) if broek_o else ()):
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        n0 = len(o.data.polygons)
        bpy.ops.object.modifier_apply(modifier="Dikte")
        o.select_set(False)
        if o in (boven, onder, lijf):                 # ronde 12 (R3): randvlakken van de dikte vlak belicht: een
            for poly in o.data.polygons[2 * n0:]:     # scherpe dunne stofrand i.p.v. een ronde rolrand
                poly.use_smooth = False
    if broek_o:                                       # ronde 6 (looptest): broek onder de rok volgt de rok
        broek_onder_rok(broek_o, onder)
        if band_z:                                    # ronde 12 (R9, regisseur v13: "donkere vlekken op de sjerp
            zc_ = band_z[0] - 0.03                    # Kamran/Jalal" = broekband door de sjerp): broek eindigt 3 cm
            bm = bmesh.new()                          # onder de sjerp (de rok/tuniek dekt de heup)
            bm.from_mesh(broek_o.data)
            weg = [f for f in bm.faces if min(v.co.z for v in f.verts) > zc_]
            bmesh.ops.delete(bm, geom=weg, context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            bm.to_mesh(broek_o.data)
            bm.free()
            print(f"BROEK tot {zc_:.3f} m: {len(weg)} vlakken weg (onder de sjerp)")
    randen = (mouwranden(arm, boven) + [voorband(arm, boven)]) if P["randen"] and not PATROON else []
    materiaal([boven, onder], f"MI_{N}_Mantel", P["mantel"])
    bor = mat(f"MI_{N}_Borduur", (0.5, 0.35, 0.08))
    if P["borduur"]:
        onder.data.materials.append(bor)              # slot 1 van de rok: de band
        if PATROON and "borduur" in boven.data.attributes:   # patroon: mouwranden en voorband zijn vlakken
            boven.data.materials.append(bor)
            ba = boven.data.attributes["borduur"].data
            for poly in boven.data.polygons:
                if ba[poly.index].value:
                    poly.material_index = 1
        uvl = onder.data.uv_layers[UV]
        band_set, voor_set = set(onder.get("band_vlakken", [])), set(onder.get("voor_vlakken", []))
        for poly in onder.data.polygons:              # pas nu: zonder materialen zette Blender de nummers op 0
            # vlakken zijn na de dikte dubbel (binnen + buiten): index modulo het aantal vlakken van één laag
            nv = onder.get("n_vlakken", 0)
            k = (poly.index if poly.index < nv else poly.index - nv if poly.index < 2 * nv else -1) if STOF else poly.index
            if (STOF and k in band_set) or (not STOF and BAND[0] - 0.01 <= poly.center.z <= BAND[1] + 0.01
                                            and abs(poly.normal.z) < 0.7):
                poly.material_index = 1
            elif (STOF and k in voor_set) or (not STOF and poly.center.z > BAND[1]
                                               and abs(math.degrees(math.atan2(poly.center.y, poly.center.x)) + 90) < 7.6):
                poly.material_index = 1               # v07: voorband loopt door over de rok tot de zoomband
                for li in poly.loop_indices:
                    co = onder.data.vertices[onder.data.loops[li].vertex_index].co
                    a = math.degrees(math.atan2(co.y, co.x)) + 90
                    uvl.data[li].uv = ((0.98 - co.z) / 2.3 * 2.0 + 0.33, min(1.0, max(0.0, (a + 7.5) / 15.0)))
    materiaal([band], f"MI_{N}_{GORDEL_MAT}", P[{"sjerp": "linnen", "riem": "riem", "touw": "touw"}[GORDEL]])
    if broek_o:
        materiaal([broek_o], f"MI_{N}_Broek", P["broek"])
    if P.get("streep"):                               # ronde 3 (Salim): strepen als vlakken met een eigen slot
        strepen(boven, onder, mat(f"MI_{N}_Streep", P["streep"]))
    if P.get("bont"):
        boven.data.materials.append(mat(f"MI_{N}_Bont", P["bont"]))
        ba = boven.data.attributes["bont"].data
        for poly in boven.data.polygons:
            if ba[poly.index].value:
                poly.material_index = len(boven.data.materials) - 1
    if P["doek"]:
        materiaal([doek], f"MI_{N}_Doek", P["doek"])
    else:
        materiaal([doek], f"MI_{N}_Linnen", P["linnen"])
    if "kap" in doek.data.attributes:                 # ronde 5: kalotje onder de tulband (slot Kap)
        doek.data.materials.append(mat(f"MI_{N}_Kap", P.get("kap", P["doek"])))
        ka = doek.data.attributes["kap"].data
        for poly in doek.data.polygons:
            poly.material_index = 1 if ka[poly.index].value else 0
        print(f"KAP: {sum(1 for x in ka if x.value)} vlakken")
    if "rand" in doek.data.attributes:                # ronde 8 (Hovsep): geborduurde band onderaan de arakhchi (slot Rand)
        doek.data.materials.append(mat(f"MI_{N}_Rand", P.get("rand", (0.30, 0.12, 0.05))))
        ra = doek.data.attributes["rand"].data
        for poly in doek.data.polygons:
            if ra[poly.index].value:
                poly.material_index = len(doek.data.materials) - 1
        print(f"RAND: {sum(1 for x in ra if x.value)} vlakken")
    if "doekband" in P and DOEK_PATROON and P.get("vallend") is None:   # ronde 5 (Golnar): band om de hoofddoek, zelfde stof als de sjerp; ronde 13: niet bij de vallende doek
        db = doekband(arm, doek, **P["doekband"])
        db.data.materials.append(bor if P["doekband"].get("borduur") else bpy.data.materials[f"MI_{N}_{GORDEL_MAT}"])
        for x in bpy.data.objects:
            x.select_set(x in (doek, db))
        bpy.context.view_layer.objects.active = doek
        bpy.ops.object.join()
        for x in bpy.data.objects:
            x.select_set(False)
    if lijf:
        materiaal([lijf], f"MI_{N}_Lijfje", P["lijfje"])
    for o in randen:
        o.data.materials.append(bor)
        solid_toepassen(o, 0.002)
    extra = []
    if PATROON and BASIS != "ada":                    # ronde 7: beleg en strik in de mantelstof, hemd eigen slot
        for o in laag7:
            o.data.materials.append(bpy.data.materials[f"MI_{N}_Mantel"])
            solid_toepassen(o, 0.0022)
            extra.append(o)
        if hemd_o:
            hemd_o.data.materials.append(mat(f"MI_{N}_Hemd", P.get("hemd", (0.78, 0.75, 0.68))))
            solid_toepassen(hemd_o, 0.0015)
            extra.append(hemd_o)
    if P["knoop"]:
        if GORDEL == "sjerp":                         # ronde 7: gevouwen knoop met draaiende slippen
            knoop = knoop_gevouwen(arm, body, onder, **(P.get("knoop_maat") or {}))
        else:
            knoop = knoop_en_slippen(arm, body, onder, touw=GORDEL == "touw")
        knoop.data.materials.append(bpy.data.materials[f"MI_{N}_{GORDEL_MAT}"])
        solid_toepassen(knoop, 0.003)
        extra.append(knoop)
    if P["sleutels"]:
        sleutels = sleutelbos(arm, body, onder)
        sleutels.data.materials.append(mat(f"MI_{N}_IJzer", (0.06, 0.055, 0.05)))
        extra.append(sleutels)
    # mantel + sjerp (+ lijfje, randen, knoop, sleutels) = één mesh (onderdeel Torso); hoofddoek apart (onderdeel Legs)
    for o in (boven, onder, band, *extra, *randen) + ((lijf,) if lijf else ()) + ((broek_o,) if broek_o else ()):
        o.select_set(True)
    bpy.context.view_layer.objects.active = boven
    bpy.ops.object.join()
    mantel = boven
    if PATROON and band_z:                            # ronde 11: laatste controle, alle lagen samen
        sjerp_na(mantel, mantel.data.materials.find(f"MI_{N}_{GORDEL_MAT}"), *band_z)
    mantel.name = f"SK_{N}_Mantel"
    doek.name = f"SK_{N}_Hoofddoek"
    for m in meshes.values():
        m.hide_set(True)
    if BASIS != "ada":                                # kleding terug naar de eigen maat (armature is nooit veranderd)
        for o in list(meshes.values()) + [mantel, doek]:
            for v in o.data.vertices:
                v.co.z = terug(v.co.z)
    schoen = None
    if SCHOEN:                                        # ronde 4: schoenen in eigen maat, voor het onderdeel Feet
        lijf = meshes["f_med_nrw_body"]
        slacks = meshes["f_med_nrw_slacks"]
        stomp = [(v.co.copy(), v.normal.copy()) for v in lijf.data.vertices if v.co.z < 0.2]
        ref = broek_ref or [(v.co.copy(), v.normal.copy()) for v in slacks.data.vertices if v.co.z < 0.5]
        schoen = schoenen(arm, stomp, ref, slacks, **SCHOEN)
        schoen.name = f"SK_{N}_Schoenen"
    kleding = [mantel, doek] + ([schoen] if schoen else [])
    # ronde 5 (R9): slijtage als vertexkleur (eigen maat), gaat mee in de FBX
    slijtage(mantel, "kleding", arm)
    slijtage(doek, "hoofd", arm)
    if schoen:
        slijtage(schoen, "schoen", arm)
    if "--render" in _A:                              # foto's voor/zij/achter (Workbench), heel en hoofd
        render_foto(arm, meshes, kleding, _A[_A.index("--render") + 1])
    if "--loop" in _A:                                # ronde 4: loophouding (knie en enkel gebogen)
        loop_foto(arm, kleding, _A[_A.index("--loop") + 1])
    if "--proef" not in _A:                           # proef: alleen foto's, export en .blend blijven zoals ze waren
        sets = {f"SK_{N}_Mantel": [mantel], f"SK_{N}_Hoofddoek": [doek]}
        if schoen:
            sets[f"SK_{N}_Schoenen"] = [schoen]
        export(arm, sets)
        BLEND.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    elif "--bewaar" in _A:                            # proef: .blend elders bewaren (voor stap_test/toer)
        for o in kleding:
            (o.modifiers.get("Armature") or o.modifiers.new("Armature", "ARMATURE")).object = arm
        bpy.ops.wm.save_as_mainfile(filepath=_A[_A.index("--bewaar") + 1])
    zs = [v.co.z for v in mantel.data.vertices]
    print(f"MANTEL {N}: {len(mantel.data.vertices)} punten, z {min(zs):.1f}..{max(zs):.1f} cm, "
          f"materialen {[m.name for m in mantel.data.materials]}")
    zs = [v.co.z for v in doek.data.vertices]
    print(f"HOOFDDOEK {N}: {len(doek.data.vertices)} punten, z {min(zs):.1f}..{max(zs):.1f} cm")
    if schoen:
        zs = [v.co.z for v in schoen.data.vertices]
        print(f"SCHOENEN {N}: {len(schoen.data.vertices)} punten, z {min(zs):.1f}..{max(zs):.1f} cm, "
              f"materialen {[m.name for m in schoen.data.materials]}")


if __name__ == "__main__":                            # patroon.py importeert dit script (load_body e.d.)
    main()
