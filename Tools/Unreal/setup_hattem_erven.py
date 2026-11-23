"""
Open ruimtes in de zuidoosthoek van Hattem 1535 (roadmap "Open ruimtes invullen", 2026-11-20).

Ontwerp: docs/research/OPEN_RUIMTES_1535.md (§1 stadswerf achter de Waterpoort, §2 stadshof bij de Verkentoren).
Vormen: blockout.json "open_spaces" (Tools/Terrain/build_hattem_blockout.py OPEN_SPACES); de grond (modder/gras/
moestuinaarde) komt uit build_hattem_landmask.py, de appelbomen en brandnetels uit build_hattem_scatter.py (categorie
"tuin", geplaatst door setup_hattem_scatter.py). Dit script zet alleen de voorwerpen.

Modellen: Tools/Blender/generators/erf_1535.py (SM_Erf_*), props_1535.py (SM_Prop_*), market_1535.py (SM_Markt_*).
Hoeken: RD-graden tegen de klok in vanaf oost voor lokaal +X (zoals setup_hattem_kerkhof.py), Unreal-yaw = -hoek.
Voorwerpen met een 'rug' (afdak, houtstapel, steiger) hebben de rug aan lokaal -Y.

1. import SM_Erf_* (alleen gewijzigde, --no-import slaat over)
2. opruimen: alle actors met label "Erf_"/"Doelen_" (ook in niet-geladen World Partition-cellen)
3. plaatsen uit LAYOUT (vaste plekken), daarna de erfregel uit erven.json (Tools/Terrain/build_hattem_erven.py) + moestuinbedden en vlechtheg langs de vorm 'hof' en de schuttersdoelen langs
   de banen van 'doelen' (berekend; modellen Tools/Blender/generators/doelen_1535.py, SM_Doelen_*)

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_hattem_erven.py" [--no-import] [--quit]
Logregels: [EW] erven: ...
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
FOLDER = "Erven"
LABELS = ("Erf_", "Doelen_")
HEG_LEN = 2.0

# (asset zonder SM_, x, y (RD), hoek (graden), extra) -- extra: {"s": schaal, "dz": m, "step": True}
LAYOUT = {
    # §1 stadswerf achter de Waterpoort (Waterpoort 201517, 498703; Bourgondische toren 201505,7, 498682,5, straal 4 m)
    "werf": [
        ("Erf_Loods", 201486.6, 498703.4, 206.6, {}),                # langs de noordrand; open kant (+Y) naar de werf (ZO)
        ("Erf_Balkstapel", 201481.0, 498692.2, 14.0, {"step": True}),
        ("Erf_Balkstapel", 201483.6, 498689.3, 8.0, {"step": True}),
        ("Erf_Steenstapel", 201495.8, 498687.6, 28.0, {"step": True}),
        ("Erf_Steenstapel", 201497.4, 498688.6, 31.0, {"step": True}),
        ("Erf_Steenstapel", 201494.6, 498689.4, 24.0, {"step": True}),
        ("Erf_Leistapel", 201499.2, 498690.9, 52.0, {}),
        ("Erf_Kalkkuip", 201491.6, 498692.0, 0.0, {}),
        ("Erf_Mortelbak", 201493.4, 498693.6, 38.0, {}),
        ("Erf_Zaagbok", 201487.6, 498696.2, 26.6, {}),
        ("Erf_Kraan", 201503.4, 498703.2, 160.0, {}),                # bij de poort: vracht van de trap takelen
        # rug (-Y, muurvlak y -0,75) tegen de stadsmuur naast de Bourgondische toren (2026-11-21: stond eerst tegen de
        # toren, precies voor de torendeur; nu 6 m langs de muur richting de Waterpoort, toren-lokaal (-6, -2,5))
        ("Erf_Steiger", 201507.17, 498688.82, 54.5, {}),
        ("Prop_Kar", 201489.8, 498689.6, 200.0, {}),
        ("Prop_Ton", 201482.6, 498695.6, 0.0, {}),
        ("Prop_Ton", 201483.3, 498696.3, 40.0, {}),
        ("Prop_Bank", 201480.4, 498695.0, 14.0, {}),                 # praatkring op de balken, met een ton bier
        ("Prop_Kuip", 201494.6, 498695.4, 0.0, {}),
        # 2026-11-23: geen losse schop meer; de metselaar schept met zijn eigen schop (anders twee schoppen)
        ("Prop_Hakblok", 201486.0, 498697.8, 0.0, {}),
    ],
    # §2 boomgaard (appelbomen uit de scatter), kippenren, bijenschans; moestuin; varkenshof; wal
    "boomgaard": [
        ("Erf_Bijenschans", 201471.6, 498655.4, 180.0, {}),          # open kant (+Y) naar het zuiden (zon)
        ("Erf_Kippenren", 201480.6, 498681.0, 200.0, {}),
        ("Erf_Putwip", 201467.9, 498659.2, 95.0, {}),                # put tussen moestuin en boomgaard
        ("Prop_Bank", 201477.6, 498673.8, 95.0, {}),
        ("Erf_Fruitmand", 201478.4, 498672.4, 10.0, {}),
        ("Erf_Fruitmand", 201478.9, 498672.0, 70.0, {}),
    ],
    "varkenshof": [
        ("Erf_Varkenskot", 201443.2, 498634.6, 8.0, {}),
        ("Erf_Mesthoop", 201448.6, 498632.2, 20.0, {}),
        ("Prop_Hooivork", 201447.6, 498633.6, 110.0, {}),
    ],
}
BED_EDGE = 1.1      # m: bedden zo ver van de heg
BED_PITCH = 1.8     # m: bed 1,2 + pad 0,6


eal = unreal.EditorAssetLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def log(msg):
    unreal.log_warning(f"[EW] erven: {msg}")


def ground_map(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def ground(x, y):
    g = ground_map(x, y)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    try:
        hits = unreal.SystemLibrary.line_trace_multi_for_objects(
            w, world(x, y, g + 5.0), world(x, y, g - 5.0), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1], True, [],
            unreal.DrawDebugTrace.NONE, True)
        for h in hits or []:
            t = h.to_tuple()
            if t[9] and "Landscape" in t[9].get_class().get_name():
                return t[4].z / 100.0
    except Exception as exc:  # noqa: BLE001
        log(f"lijn naar het landschap mislukt ({exc})")
    return g


def ground_low(x, y, ang, half_x, half_y):
    """Laagste maaiveld onder de hoeken + het midden: dan zweeft niets op een helling (de voet steekt iets in de grond)."""
    a = math.radians(ang)
    pts = [(x, y)] + [(x + sx * half_x * math.cos(a) - sy * half_y * math.sin(a),
                       y + sx * half_x * math.sin(a) + sy * half_y * math.cos(a)) for sx in (-1, 1) for sy in (-1, 1)]
    return min(ground(px, py) for px, py in pts)


# --- geometrie -----------------------------------------------------------------------------------
def inside(p, poly):
    x, y = p
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def dseg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def dpoly(p, poly):
    return min(dseg(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def plan_hof(osp, gate_side=1):
    """Vlechtheg langs de vorm (stukken van ~2 m, gerekt), een hekje midden op zijde gate_side; bedden haaks op de
    lange zijde (bed_yaw_deg), om en om kool/prei-uien, de laatste rij bonenstokken."""
    poly = [tuple(p) for p in osp["poly"]]
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        L = math.dist(a, b)
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        n = max(1, round(L / HEG_LEN))
        seg = L / n
        for k in range(n):
            t = (k + 0.5) / n
            c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if i == gate_side and k == n // 2:
                out.append(("Erf_Hekje", c[0], c[1], ang, {"s": (seg / 2.0, 1.0, 1.0) if seg > 2.3 else None}))
                continue
            out.append(("Erf_Heg_2m", c[0], c[1], ang, {"s": (seg / HEG_LEN * 1.01, 1.0, 1.0)}))
    yaw = osp.get("bed_yaw_deg", 90.0)
    ux, uy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))      # lange as van de bedden
    vx, vy = -uy, ux                                                       # dwars: rij na rij
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    rows = []
    for i in (0, 1):                                                       # twee blokken achter elkaar (pad 0,8 m)
        for j in range(-12, 13):
            bx = cx + ux * (i - 0.5) * 4.8 + vx * j * BED_PITCH
            by = cy + uy * (i - 0.5) * 4.8 + vy * j * BED_PITCH
            # bed van 4 m langs u: alle vier de hoeken binnen de vorm en >= BED_EDGE van de heg
            corners = [(bx + ux * su * 2.0 + vx * sv * 0.6, by + uy * su * 2.0 + vy * sv * 0.6)
                       for su in (-1, 1) for sv in (-1, 1)]
            if all(inside(c, poly) and dpoly(c, poly) >= BED_EDGE for c in corners):
                rows.append((i, j, bx, by))
    last = max((r[1] for r in rows if r[0] == 1), default=None)
    for i, j, bx, by in rows:
        name = "Erf_Bonenstokken" if (i, j) == (1, last) else ("Erf_Bed_A" if (i + j) % 2 == 0 else "Erf_Bed_B")
        out.append((name, bx, by, yaw, {}))
    return out


def plan_doelen(osp, gate=(201097.0, 498797.0)):
    """Schuttersdoelen (OPEN_RUIMTES_1535.md §3). Baanassen uit osp["lanes"] (schietlijn -> doel). Lokaal baanraam:
    u = schietrichting, v = links daarvan. Doelen-modellen: schietrichting = lokaal +X, doel/heuvel kijken naar -X;
    de keet is open aan lokaal -Y."""
    out = []
    lanes = [(tuple(a), tuple(b)) for a, b in osp["lanes"]]
    (sx, sy), (ex, ey) = lanes[0]
    ang = math.degrees(math.atan2(ey - sy, ex - sx))
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    vx, vy = -uy, ux

    def at(u, v):
        return sx + ux * u + vx * v, sy + uy * u + vy * v
    for k, ((ax, ay), (bx, by)) in enumerate(lanes):
        L = math.dist((ax, ay), (bx, by))
        out.append(("Doelen_Schietpaal", ax, ay, ang, {}))
        out.append(("Doelen_Schijf" if k == 0 else "Doelen_Blaas", bx, by, ang, {}))
        out.append(("Doelen_Heuvel", bx + ux * 2.6, by + uy * 2.6, ang, {"step": True}))
        out.append(("Doelen_Pijlen", bx - ux * 1.2 + vx * (1.6 - k), by - uy * 1.2 + vy * (1.6 - k), ang + 30 * k, {}))
        out.append(("Doelen_Pijlen", ax + ux * L * 0.55 + vx * (2.2 if k else -2.0), ay + uy * L * 0.55 + vy * (2.2 if k else -2.0),
                    ang - 70, {}))
    x, y = at(-4.0, -9.5)
    out.append(("Doelen_Keet", x, y, ang + 180.0, {}))
    x, y = at(-7.5, -5.0)
    out.append(("Doelen_Schragen", x, y, ang + 90.0, {}))
    for u_, v_ in ((-3.2, -1.0), (-3.4, 6.5)):
        x, y = at(u_, v_)
        out.append(("Doelen_Bank", x, y, ang + 90.0, {}))
    x, y = at(22.0, -13.0)
    out.append(("Doelen_Wip", x, y, ang, {}))
    # schutting langs de Dorpsweg (eerste zijde van de vorm), met een opening bij de ingang
    poly = [tuple(p) for p in osp["poly"]]
    (ax, ay), (bx, by) = poly[0], poly[1]
    L = math.dist((ax, ay), (bx, by))
    a2 = math.degrees(math.atan2(by - ay, bx - ax))
    n = max(1, round(L / 4.0))
    for k in range(n):
        t = (k + 0.5) / n
        c = (ax + (bx - ax) * t, ay + (by - ay) * t)
        if math.dist(c, gate) < L / n / 2 + 1.2:
            continue
        out.append(("Doelen_Schutting", c[0], c[1], a2, {"s": (L / n / 4.0 * 1.01, 1.0, 1.0)}))
    return out


meshes = {}
counter = {}
SIZES = {}   # asset -> (half_x, half_y) in m, uit de bounds


def mesh(name):
    path = f"{PROPS}/SM_{name}"
    if path not in meshes:
        meshes[path] = eal.load_asset(path) if eal.does_asset_exist(path) else None
        if meshes[path] is None:
            log(f"model ontbreekt: {path}")
        else:
            ext = meshes[path].get_bounds().box_extent
            SIZES[name] = (ext.x / 100.0, ext.y / 100.0)
    return meshes[path]


def spawn(name, x, y, ang, extra):
    m = mesh(name)
    if m is None:
        return False
    hx, hy = SIZES.get(name, (0.5, 0.5))
    s = extra.get("s")
    if s:
        hx *= s[0]
    z = ground_low(x, y, ang, hx * 0.8, hy * 0.8) + extra.get("dz", 0.0)
    a = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, world(x, y, z), unreal.Rotator(0, 0, -ang))
    a.static_mesh_component.set_static_mesh(m)
    if s:
        a.set_actor_scale3d(unreal.Vector(*s))
    if extra.get("step"):
        a.static_mesh_component.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_YES)
    # 2026-11-23 (verfijnronde): ook de lage mortelbak (30 cm): de navmesh hield de metselaar 54 cm van zijn plek, ~1,2 m van
    # het midden van de bak, zodat zijn schop naast de bak schepte
    if name in ("Erf_Hekje", "Erf_Mortelbak"):
        # 2026-11-23: het open hekje (horde 35 graden open) sloot de navmesh af: de moestuin was een eiland en de tuinvrouw
        # bleef buiten staan (gezien met 'show Navigation'). Botsing blijft (stijlen), alleen niet meer voor de navmesh.
        a.static_mesh_component.set_editor_property("can_ever_affect_navigation", False)
    k = counter.get(name, 0)
    counter[name] = k + 1
    label = name if name.startswith(LABELS) else f"Erf_{name}"     # Prop_* ook onder Erf_ (anders niet opgeruimd)
    a.set_actor_label(f"{label}_{k:03d}")
    a.set_folder_path(FOLDER)
    return True


# nieuwe materialen van erf_1535.py en doelen_1535.py: (naam, basis, tint, tegelfactor, ruwheid)
NEW_MATS = [("MI_Moppen", "MI_Aardewerk", (0.62, 0.42, 0.36), 1.0, 0.9),
            ("MI_Lei", "MI_Leem", (0.30, 0.32, 0.38), 0.5, 0.6),
            ("MI_Mest", "MI_Leem", (0.28, 0.22, 0.17), 0.7, 0.95),
            # doelen_1535.py: verf op de schijf en de papegaai
            ("MI_Verf_Zwart", "MI_Kalk", (0.04, 0.04, 0.04), 1.0, 0.7),
            ("MI_Verf_Groen", "MI_Kalk", (0.10, 0.32, 0.10), 1.0, 0.6)]


def ensure_materials():
    mel = unreal.MaterialEditingLibrary
    mat_dir = "/Game/Exoworld/Era1500/Materials"
    for name, base_name, tint, tile, rough in NEW_MATS:
        base = eal.load_asset(f"{mat_dir}/{base_name}") or eal.load_asset(f"{mat_dir}/MI_Leem")
        if not base:
            log(f"{base_name}/MI_Leem ontbreekt; {name} overgeslagen")
            continue
        path = f"{mat_dir}/{name}"
        mi = eal.load_asset(path) if eal.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, mat_dir, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, base.get_editor_property("parent"))
        for prm in ("Kleur", "Normal", "ARM"):
            tex = mel.get_material_instance_texture_parameter_value(base, prm)
            if tex:
                mel.set_material_instance_texture_parameter_value(mi, prm, tex)
        for prm in ("TegelX", "TegelY"):
            mel.set_material_instance_scalar_parameter_value(
                mi, prm, mel.get_material_instance_scalar_parameter_value(base, prm) * tile)
        mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", rough)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
        eal.save_loaded_asset(mi)
        log(f"materiaal {name} (basis {base.get_name()})")


def import_meshes():
    saved = sys.argv
    try:
        for flt in ("SM_Erf_", "SM_Doelen_"):
            sys.argv = [str(Path(__file__).with_name("import_assets.py")), "--filter", flt]
            runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        sys.argv = saved


def cleanup():
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        try:
            res = wpl.get_actor_descs()
            descs = res[1] if isinstance(res, tuple) else res
            guids = [d.guid for d in descs or [] if str(d.label).startswith(LABELS + ("Prop_",))]
            if guids:
                wpl.load_actors(guids)
        except Exception as exc:  # noqa: BLE001
            log(f"laden via World Partition mislukt ({exc})")
    # tot 2026-11-20 heetten de props_1535-stukken hier "Prop_*" (map Erven): die ook opruimen
    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABELS)
           or (a.get_actor_label().startswith("Prop_") and str(a.get_folder_path()) == FOLDER)]
    if old:
        actors_ss.destroy_actors(old)
    return len(old)


def main():
    if "--no-import" not in ARGS:
        ensure_materials()
        import_meshes()
    blk = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    spaces = blk.get("open_spaces") or []
    if not spaces:
        log("geen 'open_spaces' in blockout.json (build_hattem_blockout.py)")
        return
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not w or w.get_path_name().split(".")[0] != MAP_PATH:
        levels.load_level(MAP_PATH)
    removed = cleanup()
    items = []
    for osp in spaces:
        items += LAYOUT.get(osp["type"], [])
        if osp["type"] == "hof":
            items += plan_hof(osp)
        elif osp["type"] == "doelen":
            items += plan_doelen(osp)
    n_open = len(items)
    erven = TERRAIN / "erven.json"                      # erfregel (Tools/Terrain/build_hattem_erven.py)
    if erven.exists():
        for it in json.loads(erven.read_text(encoding="utf-8"))["items"]:
            items.append((it["m"], it["x"], it["y"], it["yaw"], {"step": it["m"] in ("Erf_Houtstapel",)}))
    else:
        log("erven.json ontbreekt (python Tools/Terrain/build_hattem_erven.py): alleen de open ruimtes")
    n = sum(1 for nm, x, y, ang, ex in items if spawn(nm, x, y, ang, ex))
    log(f"open ruimtes {n_open} stukken, erfregel {len(items) - n_open} stukken")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{n}/{len(items)} stukken geplaatst, {removed} oude verwijderd; map '{FOLDER}'; per soort {counter}")


try:
    main()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
