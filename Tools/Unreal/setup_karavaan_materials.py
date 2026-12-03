"""Bouwmaterialen voor karavaanland (2026-12-02, roadmap 2.4).

  py "<repo>/Tools/Unreal/setup_karavaan_materials.py"      (vóór het importeren van SM_Serai_*)

Reden: de bouwmaterialen van Hadem (M_EW_Surface + MF_EW_Nat) lezen voor natheid en plassen de kaart landlat van Hattem
op wereldpositie. Op een andere kaart geeft dat willekeurige natte, grijze plekken (gezien op de karavanserai: daken van
dezelfde kamer half grijs, half bruin). Daarom eigen kopieën met natheid en verwering uit, en kalksteen warmer dan de
grijze zandsteen van Hadem (HUIZEN_RANGEN_KLEDING §2.2: grijs/crème kalksteen, stoffig leem).
Bestaat een kopie al, dan worden alleen de waarden opnieuw gezet. Logregels: [EW] karavaanmat: ...
"""
import unreal

DIR = "/Game/Exoworld/Era1500/Materials"
# naam -> (kopie van, tint (lineair, keer de textuur))
MATS = {"MI_K_Leem": ("MI_Leem", (1.0, 0.92, 0.82)),
        "MI_K_Kalksteen": ("MI_Zandsteen", (1.35, 1.2, 0.95)),
        "MI_K_Hout": ("MI_EikenbalkProp", (1.0, 1.0, 1.0)),
        "MI_K_Baksteen": ("MI_Baksteen_Klein", (0.84, 0.70, 0.52)),  # badhuisgewelven; oker i.p.v. roze (2026-12-03: 's nachts mauve)
        "MI_K_Tentdoek": ("MI_Zeildoek", (0.07, 0.06, 0.055)),           # zwart geitenhaar (roverskamp)
        "MI_K_Kleed": ("MI_Kleed", (1.5, 0.62, 0.45)),                     # warm rood (2026-12-03: was grijs)
        "MI_K_Rots": ("MI_Zandsteen", (1.0, 1.0, 1.0)),
        "MI_K_Stro": ("MI_Stro", (1.55, 1.2, 0.62)),                       # hooi in de dorpsstallen (2026-12-03)
        "MI_K_Leer": ("MI_Leer", (0.42, 0.3, 0.22)),
        "MI_K_Pleister": ("MI_Leem", (1.04, 0.96, 0.86))}                  # muren v03: aangesmeerde pleisterplekken                        # v06: donkerder (v05 was grijs)                        # halsters van paarden en ezels (v05)                       # hooi in de dorpsstallen (2026-12-03)
VERWERING = {"MI_K_Leem": 1.0, "MI_K_Kalksteen": 0.9, "MI_K_Baksteen": 0.8, "MI_K_Hout": 1.0}
# eigen kleurtextuur (parameter "Kleur", zoals setup_church_furniture_materials.py)
TEXTURES = {"MI_K_Rots": "/Game/Exoworld/Shared/Textures/Landscape_Karavaan/marble_cliff_01_diff_2k"}
# textuurmaat in m (TegelX/Y van M_EW_Surface): rots groter, anders herhaalt het patroon zichtbaar op het rotsgraf (2026-12-03)
TEGEL = {"MI_K_Rots": 3.5}
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary


def log(m):
    unreal.log_warning(f"[EW] karavaanmat: {m}")


for name, (src, tint) in MATS.items():
    path = f"{DIR}/{name}"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset(f"{DIR}/{src}", path)
    if not mi:
        log(f"FOUT: {name} niet gemaakt (bron {src})")
        continue
    mel.set_material_instance_scalar_parameter_value(mi, "Natgevoeligheid", 0.0)
    mel.set_material_instance_scalar_parameter_value(mi, "NatGlans", 0.0)
    # serai v02 (2026-12-03): verwering AAN voor gebouwmaterialen (vertexkleur uit props_1535.weather_props): stof en
    # vuil onderaan, ontkleuring; geen mos en geen vochtrand (droog klimaat)
    bouw = name in VERWERING
    mel.set_material_instance_static_switch_parameter_value(mi, "GebruikVerwering", bouw)
    if bouw:
        mel.set_material_instance_scalar_parameter_value(mi, "Verwering", VERWERING[name])
        mel.set_material_instance_scalar_parameter_value(mi, "Verwering_Mos", 0.0)
        mel.set_material_instance_scalar_parameter_value(mi, "Verwering_Vocht", 0.0)
        mel.set_material_instance_scalar_parameter_value(mi, "Verwering_Vuil", 1.4)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
    if name in TEGEL:
        mel.set_material_instance_scalar_parameter_value(mi, "TegelX", TEGEL[name])
        mel.set_material_instance_scalar_parameter_value(mi, "TegelY", TEGEL[name])
    if name in TEXTURES:
        mel.set_material_instance_texture_parameter_value(mi, "Kleur", eal.load_asset(TEXTURES[name]))
    mel.update_material_instance(mi)
    ok = eal.save_loaded_asset(mi, only_if_is_dirty=False)
    log(f"{name}: kopie van {src}, nat {mel.get_material_instance_scalar_parameter_value(mi, 'Natgevoeligheid')}, "
        f"verwering {mel.get_material_instance_static_switch_parameter_value(mi, 'GebruikVerwering')}, opgeslagen {ok}")
# water voor reservoir en goten: instantie van M_EW_Water (Hattem), stil en wat troebel
WPATH = f"{DIR}/MI_K_Water"
if not eal.does_asset_exist(WPATH):
    f = unreal.MaterialInstanceConstantFactoryNew()
    wmi = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_K_Water", DIR, unreal.MaterialInstanceConstant, f)
    wmi.set_editor_property("parent", eal.load_asset("/Game/Exoworld/Shared/Materials/Water/M_EW_Water"))
    log(f"MI_K_Water gemaakt, opgeslagen {eal.save_loaded_asset(wmi, only_if_is_dirty=False)}")
else:
    log("MI_K_Water bestaat al")
log("klaar")
