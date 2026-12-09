"""Voorwerpen die je op de markt kunt kopen (2026-11-27, feedback "ik kan nog niets kopen op de markt").
Maakt/werkt bij: /Game/Exoworld/Shared/Data/Items/DA_Item_<naam> (UEWItemDefinition) voor de waren uit
Config/EWWinkels.json, met een wereldmesh om neer te leggen/vast te houden.

Gebruik (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_market_items.py;QUIT_EDITOR"
"""
import unreal

DIR = "/Game/Exoworld/Shared/Data/Items"
PROPS = "/Game/Exoworld/Era1500/Props"
# naam -> (weergavenaam, beschrijving, gewicht kg, max stapel, mesh, schaal)
ITEMS = {
    "Brood": ("Brood", "Een rond roggebrood van de bakker.", 0.6, 6, "SM_Prop_Broodje", 1.0),
    "Kaas": ("Kaas", "Een kleine boerenkaas.", 1.0, 4, "SM_Markt_Kaas_Stapel", 0.35),
    "Vis": ("Vis", "Gezouten vis uit de ton.", 0.4, 6, "SM_Markt_Visplank", 0.3),
    "Kool": ("Kool", "Een kool van het land.", 0.8, 4, "SM_Markt_Mand_Appels", 0.3),
    "Appels": ("Appels", "Een handvol appels.", 0.5, 6, "SM_Markt_Mand_Appels", 0.4),
    "Kom": ("Kom", "Een aardewerken kom.", 0.4, 4, "SM_Prop_Kom", 1.0),
    "Eieren": ("Eieren", "Een paar eieren in stro.", 0.3, 6, "SM_Erf_Fruitmand", 0.3),
    # munitie voor de bus (2026-11-28; AEWCannon verbruikt 1 kogel + 1 kruitzak per lading)
    "Kogel": ("IJzeren kogel", "Een ijzeren kogel voor de bus.", 0.9, 6, "SM_Prop_Kogel", 1.0),
    # HQ01 (2026-12-09): het touw van de touwslager voor Berends veer (give_item in EWGesprekken.json)
    "Touw": ("Touw", "Twaalf vadem hennep voor Berends veer. Niet laten slepen.", 3.0, 1, "SM_Markt_Touw", 0.5),
    "Kruit": ("Kruitzak", "Een linnen zak met buskruit, genoeg voor één schot.", 0.4, 6, "SM_Prop_Kruitzak", 1.0),
}

tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
made = 0
for key, (name, desc, weight, stack, mesh, scale) in ITEMS.items():
    path = f"{DIR}/DA_Item_{key}"
    if eal.does_asset_exist(path):
        da = eal.load_asset(path)
    else:
        f = unreal.DataAssetFactory()
        f.set_editor_property("data_asset_class", unreal.EWItemDefinition)
        da = tools.create_asset(f"DA_Item_{key}", DIR, unreal.EWItemDefinition, f)
    da.set_editor_property("display_name", unreal.Text(name))
    da.set_editor_property("description", unreal.Text(desc))
    da.set_editor_property("weight", weight)
    da.set_editor_property("max_stack", stack)
    # plek op het lichaam (zonder voorkeursplek past een voorwerp nergens: "Gij kunt niets meer dragen", 2026-11-27)
    # plekken overnemen van bestaande voorwerpen (stuiver = buidel, meelzak = rug); licht spul eerst in de buidel
    pouch = list(eal.load_asset(f"{DIR}/DA_Item_Stuiver").get_editor_property("preferred_slots"))
    back = list(eal.load_asset(f"{DIR}/DA_Item_FlourSack").get_editor_property("preferred_slots"))
    da.set_editor_property("preferred_slots", (pouch + back) if weight <= 0.5 else back)
    sm = eal.load_asset(f"{PROPS}/{mesh}")
    if sm:
        da.set_editor_property("world_mesh", sm)
        da.set_editor_property("world_scale", unreal.Vector(scale, scale, scale))
    eal.save_loaded_asset(da)
    made += 1
unreal.log_warning(f"[EW] marktwaren: {made} voorwerpen in {DIR}")
