"""
Marktopstelling op de Markt van Hattem (L_Hattem_1535): kramen met luifels, waren, waterput en waagbalk
(roadmap fase 2 "Markt mooier"; onderzoek: docs/research/MARKT_1535.md).

Stappen:
1. Materiaalinstanties voor de nieuwe slots (MI_Kaas, MI_Vlechtwerk, ...) als kind van M_EW_Surface, met de textures
   van een bestaande instantie (MI_Linnen, MI_Leem, MI_Riet, ...) en een eigen tint/ruwheid. Bestaan ze al, dan worden
   alleen de parameters bijgewerkt. Vereist: Tools/Unreal/setup_building_materials.py is ooit gedraaid.
2. Import van de modellen (Tools/Blender/generators/market_1535.py -> Tools/Scripts/Export-BlenderAssets.ps1 ->
   Art/Export/Era1500/Props/SM_Markt_*) via import_assets.py --filter SM_Markt_ (alleen wat gewijzigd is).
3. Opruimen: alle actors met een label dat met "Markt_" begint (ook in niet-geladen World Partition-cellen), plus de
   drie oude blokmodel-kramen met hun aardewerk (Blockout/Rekwisieten, Tools/Terrain/build_hattem_blockout.py MARKET).
   Let op: setup_hattem_blockout.py zet die oude kramen terug; draai daarna dit script opnieuw.
4. Plaatsen in de outlinermap "Markt" (labels "Markt_..."): twee rijen kramen met een breed middenpad, de put midden
   op het plein, de waagbalk voor de kerktoren. Vrij gehouden: >= 4 m langs de gevels aan de westkant (deuren), de
   straat naar het noorden, de doorgang naar het noordoosten en het plekje van de NPC-marktvrouw (setup_npcs.py:
   gemiddelde van de oude kramen, 6 m zuidelijker = RD 201371,9 / 498751,2).

Gebruik (editor):   py "<repo>/Tools/Unreal/setup_hattem_market.py" [--no-import] [--keep-old] [--quit]
Of bij het starten: UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hattem_market.py --quit"
Logregels: [EW] markt: ...
"""
import json
import math
import runpy
import struct
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
PROPS = "/Game/Exoworld/Era1500/Props"
MAT_DIR = "/Game/Exoworld/Era1500/Materials"
FOLDER = "Markt"
LABEL = "Markt_"
# oude blokmodel-kramen (labels uit setup_hattem_blockout.py: modelnaam zonder "SM_Prop_") rond dit punt
OLD_CENTER = (201371.9, 498757.2)
OLD_LABELS = ("Marktkraam", "Kruik", "Kan", "Kom", "Grape")

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    unreal.log_warning(f"[EW] markt: {msg}")


# --- hoogte en coördinaten (zelfde als setup_hattem_blockout.py) -------------------------------------
meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def ground_map(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def rd_yaw(angle_deg):
    """Hoek in RD (tegen de klok in vanaf oost) -> Unreal-yaw (Y = zuid)."""
    return -angle_deg


def ground(x, y):
    """Maaiveld (m): eerst een lijn naar beneden op het landschap (de hoogtes kunnen in de editor bijgewerkt zijn),
    anders de hoogtekaart."""
    g = ground_map(x, y)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    try:
        hits = unreal.SystemLibrary.line_trace_multi_for_objects(
            w, world(x, y, g + 5.0), world(x, y, g - 5.0), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1], True, [],
            unreal.DrawDebugTrace.NONE, True)
        for h in hits or []:
            t = h.to_tuple()
            actor = t[9]
            if actor and "Landscape" in actor.get_class().get_name():
                return t[4].z / 100.0
    except Exception as exc:  # noqa: BLE001
        log(f"lijn naar het landschap mislukt ({exc}); hoogtekaart gebruikt")
    return g


# --- 1. materialen -----------------------------------------------------------------------------
# naam: (bron-instantie, tint, ruwheid (factor op ARM.G), tegelfactor)
MATERIALS = {
    "MI_HoutGrijs": ("MI_Eiken", (0.95, 0.92, 0.88), 1.1, 1.0),        # verweerd, grijzig eiken (palen, schragen)
    "MI_EikenbalkGrijs": ("MI_Eikenbalk", (0.95, 0.92, 0.88), 1.1, 1.0),  # v3: gehakt, verweerd eiken (put-dak, palen)
    "MI_Zeildoek": ("MI_Linnen", (1.0, 0.80, 0.52), 1.0, 1.0),         # okergeel getaand zeildoek
    "MI_Laken_Rood": ("MI_Linnen", (0.78, 0.20, 0.14), 1.0, 0.6),      # meekrap
    "MI_Laken_Blauw": ("MI_Linnen", (0.30, 0.40, 0.68), 1.0, 0.6),     # wede
    "MI_Vlechtwerk": ("MI_Riet", (0.95, 0.80, 0.58), 1.0, 0.25),       # wilgentenen: fijne rietstructuur
    "MI_Kaas": ("MI_Leem", (1.35, 1.05, 0.45), 0.75, 0.5),
    "MI_Brood": ("MI_Leem", (0.95, 0.66, 0.40), 1.0, 0.5),
    "MI_Kool": ("MI_Linnen", (0.48, 0.72, 0.32), 0.7, 0.5),
    "MI_Raap": ("MI_Linnen", (1.0, 0.88, 0.92), 0.6, 0.5),
    "MI_Ui": ("MI_Leem", (1.15, 0.78, 0.42), 0.6, 0.5),
    # vis en pekel (2026-11-07): was MI_Leien, maar die heeft sinds gebouwen v2 een leien-fotoscan (dakpatroon op de vis).
    # Nu MI_Linnen (egaal, fijn weefsel op 15 cm = schubachtig): zilveren flank/buik, donkere blauwgroene rug, donkere
    # glanzende pekel. Tints t.o.v. het gemiddelde van linnen (lineair ~0,55/0,48/0,33).
    "MI_Vis": ("MI_Linnen", (0.76, 0.94, 1.45), 0.38, 0.15),
    "MI_VisRug": ("MI_Linnen", (0.07, 0.12, 0.20), 0.42, 0.15),
    "MI_Pekel": ("MI_Linnen", (0.09, 0.094, 0.106), 0.12, 1.0),
    "MI_Koper": ("MI_IJzer", (1.65, 1.10, 0.55), 0.6, 1.0),
    "MI_Glazuur": ("MI_Aardewerk", (0.95, 0.82, 0.38), 0.35, 1.0),
    # kleed op de grond (stap 7a, 2026-11-20): MI_Linnen las als wit papier op de keien -> gebruikt, grauw grijsbruin
    "MI_Kleed": ("MI_Linnen", (0.62, 0.55, 0.48), 1.0, 0.8),
    # Markt diverser (stap 7a2, 2026-11-20); tints t.o.v. het gemiddelde van de bron (linnen ~0,55/0,48/0,33 lineair)
    "MI_Appel": ("MI_Linnen", (0.80, 0.24, 0.13), 0.45, 0.3),
    "MI_AppelGeel": ("MI_Linnen", (0.75, 0.80, 0.25), 0.45, 0.3),
    "MI_Ei": ("MI_Linnen", (1.25, 1.12, 1.05), 0.55, 0.3),
    "MI_Kip": ("MI_Riet", (0.75, 0.52, 0.38), 0.95, 0.25),       # v1 te roze -> bruin, veerachtige rietstructuur
    "MI_Stro": ("MI_Riet", (1.35, 1.15, 0.75), 1.0, 0.4),
    "MI_Kruid": ("MI_Riet", (0.65, 0.75, 0.45), 1.0, 0.3),
    "MI_Wilg": ("MI_Eikenbalk", (1.9, 1.75, 1.5), 0.7, 0.5),     # v1 (leem) leek op brood -> licht hout met nerf
}


def ensure_materials():
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    made = 0
    for name, (base_name, tint, rough, tile) in MATERIALS.items():
        base = eal.load_asset(f"{MAT_DIR}/{base_name}")
        if not base:
            log(f"bron {base_name} ontbreekt (eerst setup_building_materials.py); {name} overgeslagen")
            continue
        path = f"{MAT_DIR}/{name}"
        mi = eal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(
            name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, base.get_editor_property("parent"))
        for p in ("Kleur", "Normal", "ARM"):
            mel.set_material_instance_texture_parameter_value(mi, p, mel.get_material_instance_texture_parameter_value(base, p))
        for p in ("TegelX", "TegelY"):
            mel.set_material_instance_scalar_parameter_value(mi, p, mel.get_material_instance_scalar_parameter_value(base, p) * tile)
        for p in ("Natgevoeligheid", "NatGlans"):
            mel.set_material_instance_scalar_parameter_value(mi, p, mel.get_material_instance_scalar_parameter_value(base, p))
        mel.set_material_instance_scalar_parameter_value(mi, "ModuleX", 0.0)
        mel.set_material_instance_scalar_parameter_value(mi, "ModuleY", 0.0)
        mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
        eal.save_loaded_asset(mi)
        made += 1
    log(f"{made} materiaalinstanties klaar")


# --- 2. import ---------------------------------------------------------------------------------
def import_meshes():
    saved = sys.argv
    sys.argv = [str(Path(__file__).with_name("import_assets.py")), "--filter", "SM_Markt_"]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        sys.argv = saved


# --- 3. opruimen -------------------------------------------------------------------------------
def is_old(label, loc_rd):
    if label.startswith(LABEL):
        return True
    if "--keep-old" in ARGS:
        return False
    base = label.split("_")[0].rstrip("0123456789")
    return base in OLD_LABELS and math.dist(loc_rd, OLD_CENTER) < 12.0


def cleanup():
    # World Partition: eerst de passende actors laden (ook in niet-geladen cellen), anders blijven oude versies staan
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        try:
            res = wpl.get_actor_descs()
            descs = res[1] if isinstance(res, tuple) else res
            guids = []
            for d in descs or []:
                label = str(d.label)
                b = d.bounds
                c = ((b.min.x + b.max.x) / 200.0 + ORIGIN_RD[0], ORIGIN_RD[1] - (b.min.y + b.max.y) / 200.0)
                if is_old(label, c):
                    guids.append(d.guid)
            if guids:
                wpl.load_actors(guids)
            log(f"{len(guids)} oude markt-actors geladen om op te ruimen")
        except Exception as exc:  # noqa: BLE001
            log(f"laden via World Partition mislukt ({exc}); alleen geladen actors worden opgeruimd")
    old = []
    for a in actors_ss.get_all_level_actors():
        loc = a.get_actor_location()
        if is_old(a.get_actor_label(), (loc.x / 100.0 + ORIGIN_RD[0], ORIGIN_RD[1] - loc.y / 100.0)):
            old.append(a)
    if old:
        actors_ss.destroy_actors(old)
    return len(old)


# --- 4. opstelling -----------------------------------------------------------------------------
# Kramen: (asset, RD x, RD y, RD-hoek). Klantkant = lokale -Y van het model; RD-hoek 90 = klant aan de oostkant
# (west-rij, rug naar de huizen), -90 = klant aan de westkant (oost-rij). Lengte van de kraam ligt dan noord-zuid.
# Tafelhoogte per model (market_1535.py): A 0,88, B 0,86, C 0,87, Open 0,86, Schragentafel 0,85.
TABLE_H = {"Kraam_A": 0.88, "Kraam_B": 0.86, "Kraam_C": 0.87, "Kraam_Open": 0.86, "Schragentafel": 0.85, "Kraam_Haken": 0.85}

# Waren per kraam: (asset, lokaal x, lokaal y, lokale draaiing, "tafel" | "grond" | hoogte in m)
# lokaal: +X langs de tafel, -Y = klantkant. Assets zonder pad-voorvoegsel zijn SM_Markt_*, "Prop_*" = SM_Prop_*.
GROENTE = [("Mand_Groente", -0.75, 0.05, 20, "tafel"), ("Mand_Groente", 0.35, -0.05, -35, "tafel"),
           ("Mand_Leeg", 1.0, 0.15, 0, "tafel"), ("Mand_Groente", 1.1, -0.95, 10, "grond"),
           ("Prop_Zak", -0.6, 0.95, 15, "grond"), ("Prop_Zak", -0.05, 1.0, -20, "grond")]
BROOD = [("Mand_Brood", -0.7, 0.0, 0, "tafel"), ("Mand_Brood", 0.15, 0.05, 40, "tafel"),
         ("Mand_Brood", 0.95, -0.05, 75, "tafel"), ("Mand_Leeg", -1.0, 0.9, 0, "grond"), ("Prop_Zak", 0.5, 0.95, 0, "grond")]
KAAS = [("Kaas_Stapel", 0.0, -1.05, 0, "grond"), ("Prop_Kan", -0.55, 0.05, 0, "tafel"), ("Prop_Kom", -0.2, -0.1, 0, "tafel"),
        ("Prop_Kom", 0.3, 0.1, 30, "tafel"), ("Prop_Kuip", 0.7, 0.85, 0, "grond")]
AARDEWERK = [("Aardewerk_Stapel", -0.45, 0.02, 0, "tafel"), ("Prop_Kruik", 0.35, -0.1, 0, "tafel"),
             ("Prop_Kan", 0.62, 0.12, 50, "tafel"), ("Prop_Grape", 0.78, -0.12, 0, "tafel"),
             # op de treden van het rek (y = 0,57 / 0,81 / 1,05 m, hoogte 0,95 / 1,18 / 1,41 m)
             ("Prop_Kruik", -0.75, 0.57, 0, 0.95), ("Prop_Kruik", -0.35, 0.57, 60, 0.95), ("Prop_Kom", 0.1, 0.57, 0, 0.95),
             ("Prop_Kom", 0.5, 0.57, 0, 0.95), ("Prop_Kan", -0.55, 0.81, 0, 1.18), ("Prop_Grape", 0.0, 0.81, 0, 1.18),
             ("Prop_Kan", 0.6, 0.81, 30, 1.18), ("Prop_Kom", -0.3, 1.05, 0, 1.41), ("Prop_Kruik", 0.35, 1.05, 0, 1.41)]
LAKEN = [("Kist_Laken", 0.7, 0.05, 0, "tafel"), ("Mand_Leeg", -0.5, 0.0, 0, "tafel"), ("Prop_Ton", -0.9, 0.95, 0, "grond")]
VIS = [("Visplank", -0.4, 0.0, 0, "tafel"), ("Mand_Leeg", 0.55, 0.05, 0, "tafel"), ("Haringvat", -1.35, -0.15, 0, "grond"), ("Haringvat", 1.4, -0.1, 0, "grond"),
       ("Haringvat", 1.45, 0.45, 0, "grond"), ("Prop_Kuip", -0.4, 0.95, 0, "grond")]

# stap 7a2 (2026-11-20, gebruiker: "diverser"): nieuwe waren
FRUIT = [("Mand_Appels", -0.7, 0.0, 0, "tafel"), ("Mand_Appels", 0.1, 0.05, 40, "tafel"), ("Mand_Groente", 0.8, -0.05, 0, "tafel"),
         ("Mand_Appels", 0.9, 0.95, 0, "grond"), ("Prop_Zak", -0.7, 0.95, 20, "grond")]
PLUIMVEE = [("Mand_Eieren", -0.6, 0.0, 0, "tafel"), ("Mand_Eieren", 0.2, -0.05, 60, "tafel"), ("Kippenkooi", -0.7, -1.05, 0, "grond"),
            ("Kippenkooi", 0.35, -1.1, 30, "grond"), ("Mand_Leeg", 0.9, 0.9, 0, "grond")]
KLOMPEN = [("Klompen", -0.45, 0.0, 0, "tafel"), ("Klompen", 0.55, 0.0, 0, "tafel"), ("Touw", 0.3, 0.95, 0, "grond")]
MANDEN = [("Manden_Stapel", -0.6, 0.0, 0, "tafel"), ("Mand_Leeg", 0.5, 0.0, 0, "tafel"), ("Manden_Stapel", -0.3, -1.0, 90, "grond"),
          ("Mand_Leeg", 0.7, -1.0, 0, "grond")]
KRUIDEN = [("Mand_Groente", -0.5, 0.05, 0, "tafel"), ("Prop_Kom", 0.1, -0.1, 0, "tafel"), ("Prop_Kruik", 0.45, 0.1, 0, "tafel")]
TOUW = [("Touw", -0.45, 0.0, 0, "tafel"), ("Touw", 0.5, 0.0, 70, "tafel"), ("Prop_Ton", 0.9, 0.95, 0, "grond")]

STALLS = [
    # west-rij (x 201 371,8), van noord naar zuid; achter de rij ~5 m vrij tot de gevels
    ("Kraam_A", 201371.8, 498787.0, 90.0, GROENTE),
    ("Kraam_C", 201371.8, 498783.0, 90.0, KAAS),
    ("Kraam_Open", 201371.8, 498779.3, 90.0, AARDEWERK),
    ("Kraam_B", 201371.8, 498774.9, 90.0, LAKEN),
    ("Schragentafel", 201371.8, 498769.6, 90.0, VIS),
    # oost-rij (x 201 389,5), klant aan de westkant; middenpad ~15 m met de put erin
    ("Kraam_B", 201389.5, 498787.5, -90.0, FRUIT),
    ("Kraam_A", 201389.5, 498782.7, -90.0, BROOD),
    ("Kraam_Haken", 201389.5, 498778.6, -90.0, KRUIDEN),
    # stap 7a (2026-11-20): oost-rij naar het zuiden verlengd en een derde rij aan de oostkant (klant aan de westkant,
    # ~4,5 m vrij tot de gevels); het plein was een kale keienvlakte (opnames sessie 36)
    ("Schragentafel", 201389.5, 498774.4, -90.0, KAAS),
    ("Kraam_A", 201389.5, 498769.8, -90.0, VIS),
    ("Kraam_B", 201401.5, 498786.0, -90.0, PLUIMVEE),
    ("Kraam_C", 201401.5, 498781.6, -90.0, BROOD),
    ("Kraam_Open", 201401.5, 498777.3, -90.0, AARDEWERK),
    ("Schragentafel", 201401.5, 498772.9, -90.0, KLOMPEN),
    # zuid-rij voor de kerk (klant aan de noordkant), links en rechts van de waag; ~5 m vrij tot de kerkmuur
    ("Kraam_C", 201372.6, 498751.6, 180.0, KAAS),
    ("Schragentafel", 201377.0, 498751.6, 180.0, MANDEN),
    ("Kraam_B", 201390.2, 498751.4, 180.0, VIS),
    ("Kraam_A", 201394.6, 498751.2, 180.0, BROOD),
    ("Kraam_C", 201399.0, 498751.0, 180.0, TOUW),
]
# verkoop op een kleed op de grond (stap 7a): (kleed, RD x, RD y, RD-hoek, waren op het kleed als (asset, lx, ly, rot))
KLEDEN = [
    ("Kleed_Groente", 201374.6, 498758.6, 8.0, [("Mand_Leeg", 0.95, 0.55, 0)]),
    ("Kleed_Groente", 201394.2, 498760.4, -18.0, [("Mand_Groente", -1.0, 0.5, 30), ("Prop_Zak", 1.05, 0.45, 60)]),
    ("Kleed", 201397.6, 498757.9, 12.0, [("Prop_Kruik", -0.5, 0.2, 0), ("Prop_Kom", -0.1, -0.25, 0), ("Prop_Kom", 0.25, 0.1, 40),
                                         ("Prop_Grape", 0.55, -0.2, 0), ("Prop_Kan", 0.6, 0.3, 20), ("Prop_Kruik", -0.2, 0.35, 70)]),
    ("Kleed", 201377.9, 498761.2, -5.0, [("Mand_Brood", -0.4, 0.0, 0), ("Mand_Brood", 0.35, 0.1, 50)]),
]
# vertrapte modder (grondvlak uit de bouwset, Modulate): (variant A-D, RD x, RD y, RD-hoek, lengte, breedte in m)
MODDER = [
    ("A", 201380.5, 498772.0, 20.0, 5.0, 4.2),      # rond de put
    ("C", 201380.6, 498781.0, 90.0, 7.0, 3.0),      # middenpad
    ("B", 201383.4, 498756.2, 0.0, 3.6, 3.0),       # bij de waag
    ("D", 201395.6, 498779.0, 90.0, 9.0, 2.6),      # pad tussen oost-rij en derde rij
    ("B", 201399.5, 498765.8, 10.0, 4.0, 3.0),      # bij de tweede kar
    ("C", 201375.0, 498766.0, -30.0, 4.0, 2.5),     # looppad kerk -> noordstraat
    ("A", 201386.0, 498754.0, 0.0, 9.0, 3.0),       # voor de zuid-rij
]
# losse stukken: (asset, RD x, RD y, RD-hoek)
SINGLES = [
    ("Waterput", 201380.5, 498772.0, 0.0),
    ("Prop_Kuip", 201381.9, 498770.9, 0.0),                     # bij de put
    ("Mand_Leeg", 201379.2, 498770.8, 0.0),
    ("Waagbalk", 201383.5, 498756.0, 0.0),                      # voor de kerktoren, balk oost-west
    ("Prop_Zak", 201385.6, 498755.4, 10.0), ("Prop_Zak", 201386.1, 498756.1, -25.0),
    ("Kaas_Stapel", 201381.0, 498754.4, 0.0),                   # kazen wachten op de waag
    ("Prop_Kar", 201395.5, 498790.0, 200.0),                    # kar van een boer, achter de oost-rij
    ("Prop_Ton", 201391.4, 498784.9, 0.0), ("Prop_Ton", 201391.7, 498785.6, 0.0),
    ("Haringvat", 201391.2, 498776.4, 0.0),
    ("Mand_Groente", 201390.9, 498789.9, 30.0),
    # verkoop op de grond (zonder kraam), aan weerszijden van het looppad kerk -> noordstraat
    ("Mand_Groente", 201376.2, 498764.6, 0.0), ("Mand_Groente", 201376.9, 498764.1, 40.0),
    ("Mand_Leeg", 201375.6, 498763.9, 0.0), ("Prop_Zak", 201376.6, 498765.4, 70.0),
    ("Haringvat", 201385.4, 498765.2, 0.0), ("Mand_Leeg", 201384.8, 498764.6, 0.0), ("Prop_Kuip", 201386.1, 498764.7, 0.0),
    # stap 7a2: handkar met appels tussen het middenpad en de zuid-rij
    ("Handkar", 201385.0, 498760.3, 75.0), ("Mand_Appels", 201386.2, 498759.0, 0.0),
    # stap 7a: tweede kar (uitgespannen, dissel op de grond) met tonnen en zakken ernaast, voorraad achter de derde rij
    ("Prop_Kar", 201399.6, 498765.4, 105.0),
    ("Prop_Ton", 201397.8, 498764.0, 0.0), ("Prop_Ton", 201398.4, 498763.3, 0.0), ("Prop_Zak", 201401.4, 498764.2, 30.0),
    ("Prop_Ton", 201403.6, 498775.1, 0.0), ("Prop_Ton", 201403.9, 498775.9, 0.0), ("Haringvat", 201403.7, 498779.6, 0.0),
    ("Mand_Leeg", 201403.4, 498784.0, 0.0), ("Prop_Zak", 201403.8, 498783.2, 45.0),
]


def asset_path(name):
    if name.startswith("Kit_"):
        return f"/Game/Exoworld/Era1500/Architecture/SM_{name}"
    return f"{PROPS}/SM_{name}" if name.startswith("Prop_") else f"{PROPS}/SM_Markt_{name}"


meshes = {}
counter = {}


def spawn(name, x, y, z, ang_rd, scale=None):
    path = asset_path(name)
    if path not in meshes:
        meshes[path] = eal.load_asset(path) if eal.does_asset_exist(path) else None
        if meshes[path] is None:
            log(f"model ontbreekt: {path}")
    if meshes[path] is None:
        return None
    actor = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(x, y, z), unreal.Rotator(0, 0, rd_yaw(ang_rd)))
    actor.static_mesh_component.set_static_mesh(meshes[path])
    if scale:
        actor.set_actor_scale3d(unreal.Vector(*scale))
    if name.startswith("Kit_Decal"):
        actor.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        actor.static_mesh_component.set_editor_property("cast_shadow", False)
    n = counter.get(name, 0)
    counter[name] = n + 1
    actor.set_actor_label(f"{LABEL}{name}_{n:02d}")
    actor.set_folder_path(FOLDER)
    return actor


def rel(cx, cy, ang_deg, lx, ly):
    a = math.radians(ang_deg)
    c, s = math.cos(a), math.sin(a)
    return cx + lx * c - ly * s, cy + lx * s + ly * c


def place_all():
    # eerst alle grondhoogtes (lijnen naar beneden), dan pas plaatsen: anders raakt de lijn de nieuwe tafels
    plan = []
    for stall, x, y, ang, goods in STALLS:
        gz = ground(x, y)
        plan.append((stall, x, y, gz, ang))
        for g, lx, ly, lrot, where in goods:
            px, py = rel(x, y, ang, lx, ly)
            if where == "tafel":
                z = gz + TABLE_H[stall]
            elif where == "grond":
                z = ground(px, py)
            else:
                z = gz + float(where)
            plan.append((g, px, py, z, ang + lrot))
    for name, x, y, ang in SINGLES:
        plan.append((name, x, y, ground(x, y), ang))
    for name, x, y, ang, goods in KLEDEN:
        gz = ground(x, y)
        plan.append((name, x, y, gz, ang))
        for g, lx, ly, lrot in goods:
            px, py = rel(x, y, ang, lx, ly)
            plan.append((g, px, py, gz + 0.015, ang + lrot))
    plan = [p + (None,) for p in plan]
    for v, x, y, ang, ln, br in MODDER:
        plan.append((f"Kit_Decal_Modder_{v}", x, y, ground(x, y), ang, (ln, br, 1.0)))
    n = sum(1 for name, x, y, z, ang, sc in plan if spawn(name, x, y, z, ang, sc))
    return n


def main():
    if "--no-import" not in ARGS:
        ensure_materials()
        import_meshes()
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world_now = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world_now or world_now.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    removed = cleanup()
    n = place_all()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{n} stukken geplaatst ({len(STALLS)} kramen), {removed} oude verwijderd; map '{FOLDER}', labels '{LABEL}*'")


try:
    main()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
