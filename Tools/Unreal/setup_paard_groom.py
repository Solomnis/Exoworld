"""Echt haar (groom) op paarden en ezels (speeltest D, v11, 2026-12-05; v14: ezel ook GR_Ezel_Kwast).

Leest de Alembic-grooms van Tools/Blender/animals/paard_haar.py (Art/Export/Era1500/Animals/GR_{Paard,Ezel}_{Manen,Staart}.abc)
en maakt:
  /Game/Exoworld/Era1500/Animals/{Paard,Ezel}/GR_*        groom-assets (Rotation 0, Scale 1: de abc staat al in cm/Unreal-assen)
  .../GB_*                                                 groom-bindings op SK_Paard / SK_Ezel (skinning, 100 RBF-punten)
  /Game/Exoworld/Era1500/Animals/Paard/M_EW_PaardStrand    haarmateriaal (shading model Hair, Used with Hair Strands)
  MI_Paard_Strand_<vacht>                                  per vacht de kleur van manen/staart (paard_vachten.py)
  M_EW_Onzichtbaar                                         voor het oude haarkaartvak (vak 1 'horse hair')
en hangt met --plaats in de geladen kaart aan elke Rovers_Ros*/Ezel*-actor twee GroomActors (manen + staart) en zet
het kaartenvak onzichtbaar. De haarkaarten blijven in de mesh: de staartharen binden aan de kaartenkern, die aan
DEF-tail.001-004 hangt, zodat de groom het zwiepen volgt.

  py "<repo>/Tools/Unreal/setup_paard_groom.py"                    (1: import + instellingen)
  py "<repo>/Tools/Unreal/setup_paard_groom.py" --instellingen      (1, v15: zonder herimport, alleen simulatie/gidsen)
  py "<repo>/Tools/Unreal/setup_paard_groom.py" --binding --plaats  (2: bindings, en in de open kaart; kaart opslaan)
  py "<repo>/Tools/Unreal/setup_paard_groom.py" --strand            (v17: alleen glans/ruwheid van MI_Paard_Strand_*)
Logregels: [EW] groom: ...
"""
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
ABC = REPO / "Art/Export/Era1500/Animals"
BASE = "/Game/Exoworld/Era1500/Animals"
DELEN = ("Manen", "Staart")
DELEN_DIER = {"Paard": DELEN, "Ezel": DELEN + ("Kwast",)}    # v14: ezelstaart = touw (vachtkleur) + donkere kwast
# v14: korte staarthaar in vachtkleur (grijsbruin). Het Hair-model kleurt sterk niet-lineair: 0,11 en 0,06 gaven
# lichtgrijs/wit in de zon, daarom zo donker
EZEL_STAART_KLEUR = (0.04, 0.03, 0.019)
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(m):
    unreal.log_warning(f"[EW] groom: {m}")


def setp(obj, name, value):
    """set_editor_property met log in plaats van een harde fout (eigenschapsnamen per UE-versie nakijken)."""
    try:
        obj.set_editor_property(name, value)
        return True
    except Exception as e:  # noqa: BLE001
        log(f"  {type(obj).__name__}.{name}: {e}")
        return False


def import_groom(dier, deel):
    src = ABC / f"GR_{dier}_{deel}.abc"
    if not src.exists():
        log(f"ontbreekt: {src}")
        return None
    opt = unreal.GroomImportOptions()
    conv = unreal.GroomConversionSettings()
    setp(conv, "rotation", unreal.Vector(0, 0, 0))       # paard_haar.py schrijft al in Unreal-assen
    setp(conv, "scale", unreal.Vector(1, 1, 1))          # en in cm
    setp(opt, "conversion_settings", conv)
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(src))
    t.set_editor_property("destination_path", f"{BASE}/{dier}")
    t.set_editor_property("destination_name", f"GR_{dier}_{deel}")
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    t.set_editor_property("options", opt)
    fac = getattr(unreal, "HairStrandsFactory", None)    # anders kiest .abc soms de gewone Alembic-importeur
    if fac:
        t.set_editor_property("factory", fac())
    tools.import_asset_tasks([t])
    g = unreal.load_asset(f"{BASE}/{dier}/GR_{dier}_{deel}")
    log(f"{dier} {deel}: {type(g).__name__ if g else 'MISLUKT'}")
    return g if isinstance(g, unreal.GroomAsset) else None


# v15 (oordeel v14 P5 = 0, "staarten hangen stil"): de simulatie stond nooit aan. Oorzaak: `for p in phys:` geeft
# kopieen van de structs; set_editor_property op die kopie kwam niet in de array (EnableSimulation bleef False, ook de
# haarbreedte werd zo nooit gezet). Nu per index terugschrijven.
# Per deel: (gidsdichtheid, buigstijfheid, demping, zwaartekrachtvoorbelasting, luchtweerstand)
SIM = {"Staart": (0.06, 0.004, 0.02, 0.6, 0.15),     # lang en zwaar: zwiept na, hangt door
       "Kwast": (0.08, 0.004, 0.02, 0.6, 0.15),
       "Manen": (0.08, 0.03, 0.03, 0.9, 0.1)}        # kort en stug: vorm houden, wel nawippen bij hoofdschudden


# v16: haarbreedte (cm). v14 had (zonder het te weten) de standaard 0,01; v15 voor het eerst 0,03-0,05 -> staarten lazen
# vol en grijs ("pruik"). Ref #1/#2: losse, fijne haren, doorschijnend aan de punten -> dunner.
BREEDTE = {"Manen": 0.018, "Staart": 0.02, "Kwast": 0.022, ("Ezel", "Staart"): 0.02}   # v19: ezeltouw dunner
# v16 (prestaties: 1% low 58 met simulatie, 81 zonder): LOD's met schermgrootte. LOD1/2 zonder simulatie en met minder
# haren. Schermgrootte = 2 x 0,89 x straal / afstand (fov 90); de groepsgrens is ongeveer het hele dier (straal ~1,3 m):
# eerste poging 0,3/0,12 hield het kamp (6 m, ~0,39) op LOD0 (GPU 9,8 ms; met r.HairStrands.MinLOD 1: 8,2 ms).
# Nu: simulatie tot ~3,9 m (fov 90), daarna LOD1, vanaf ~9 m LOD2. (schermgrootte, curves, punten)
LODS = ((1.0, 1.0, 1.0), (0.6, 0.6, 1.0), (0.25, 0.3, 0.5))


def groom_lods(g):
    try:
        setp(g, "lod_mode", unreal.GroomLODMode.MANUAL)
        lg = g.get_editor_property("hair_groups_lod")
        for i in range(len(lg)):
            x = lg[i]
            lods = []
            for k, (ss, cd, vd) in enumerate(LODS):
                L = unreal.HairLODSettings()
                setp(L, "screen_size", ss)
                setp(L, "curve_decimation", cd)
                setp(L, "vertex_decimation", vd)
                setp(L, "simulation", unreal.GroomOverrideType.AUTO if k == 0 else unreal.GroomOverrideType.DISABLE)
                lods.append(L)
            setp(x, "lods", lods)
            lg[i] = x
        setp(g, "hair_groups_lod", lg)
        n = len(g.get_editor_property("hair_groups_lod")[0].get_editor_property("lods"))
        log(f"  LOD's: {n}, modus {g.get_editor_property('lod_mode')}")
    except Exception as e:  # noqa: BLE001
        log(f"lod: {e}")


def weg_uit_browser():
    """v18: oorzaak van de crashes (assert DataFlags_HasData) gevonden: de Content Browser stond open op Animals/Paard en
    maakte meteen een nieuwe miniatuur van een gewijzigde groom, terwijl die nog opnieuw gebouwd werd. Eerst de browser
    naar een andere map sturen."""
    try:
        eal.sync_browser_to_objects(["/Game/ThirdPerson/MI_ThirdPersonColWay"])
    except Exception as e:  # noqa: BLE001
        log(f"browser: {e}")


def groom_settings(g, deel, dier="Paard"):
    """Breedte, natuurkunde en gidsen per groep (structs per index terugschrijven, zie SIM)."""
    weg_uit_browser()
    g.modify()   # v16: zonder modify() was de groom niet 'dirty' en sloeg save_loaded_asset hem stil NIET op (v15!)
    try:
        rend = g.get_editor_property("hair_groups_rendering")
        for i in range(len(rend)):
            r = rend[i]
            geo = r.get_editor_property("geometry_settings")
            # cm; dikker dan echt (minder haren); v14: korte ezelstaarthaar iets dikker (moet een dicht touw vormen)
            setp(geo, "hair_width", BREEDTE.get((dier, deel), BREEDTE[deel]))
            setp(geo, "hair_root_scale", 1.0)
            setp(geo, "hair_tip_scale", 0.25)
            setp(r, "geometry_settings", geo)
            rend[i] = r
        setp(g, "hair_groups_rendering", rend)
    except Exception as e:  # noqa: BLE001
        log(f"rendering: {e}")
    _, buig, demp, voorbel, lucht = SIM.get(deel, SIM["Staart"])
    # gidsen NIET aanpassen (type of dichtheid): Imported -> Generated liet de editor crashen (assert DataFlags_HasData
    # in GroomResources.cpp, 2x, v15). Zonder gidsen in de abc maakt Unreal ze zelf; simulatie aanzetten alleen gaat goed.
    try:
        phys = g.get_editor_property("hair_groups_physics")
        for i in range(len(phys)):
            p = phys[i]
            sol = p.get_editor_property("solver_settings")
            # nabewegen (P5). v16 stond de ezel uit (crash bij opslaan); v18: de crash kwam van de Content Browser
            # (weg_uit_browser): de ezelkwast nu ook met simulatie; ezelmanen (kort, rechtop) en het korte haar van het
            # staarttouw niet (dat kostte bij de poort ~0,2 ms en 1% low 79 -> alleen de kwast).
            setp(sol, "enable_simulation", not (dier == "Ezel" and deel in ("Manen", "Staart")))
            setp(sol, "gravity_preloading", voorbel)    # rustvorm houdt tegen de zwaartekracht in
            setp(p, "solver_settings", sol)
            ext = p.get_editor_property("external_forces")
            setp(ext, "air_drag", lucht)
            setp(p, "external_forces", ext)
            mc = p.get_editor_property("material_constraints")
            bc = mc.get_editor_property("bend_constraint")
            setp(bc, "bend_stiffness", buig)
            setp(bc, "bend_damping", demp)
            setp(mc, "bend_constraint", bc)
            st = mc.get_editor_property("stretch_constraint")
            setp(st, "stretch_damping", demp)
            setp(mc, "stretch_constraint", st)
            cc = mc.get_editor_property("collision_constraint")
            setp(cc, "solve_collision", False)          # geen physics asset; haar-haar botsing kost alleen
            setp(mc, "collision_constraint", cc)
            setp(p, "material_constraints", mc)
            phys[i] = p
        setp(g, "hair_groups_physics", phys)
        ph = g.get_editor_property("hair_groups_physics")[0]
        it = g.get_editor_property("hair_groups_interpolation")[0].get_editor_property("interpolation_settings")
        log(f"{dier} {deel}: simulatie {ph.get_editor_property('solver_settings').get_editor_property('enable_simulation')}, "
            f"gidsen {it.get_editor_property('guide_type')} {it.get_editor_property('hair_to_guide_density')}")
    except Exception as e:  # noqa: BLE001
        log(f"physics: {e}")
    groom_lods(g)
    # v16: LOD's (decimatie) laten de groom opnieuw bouwen; direct opslaan crashte de editor (zelfde assert
    # DataFlags_HasData). Met --later-opslaan niet opslaan: na het (asynchrone) bouwen opslaan met save_dirty_packages.
    if "--later-opslaan" not in sys.argv:
        eal.save_loaded_asset(g, False)


def binding(dier, g, mesh, deel):
    path = f"{BASE}/{dier}/GB_{dier}_{deel}"
    if eal.does_asset_exist(path):
        # v15: verwijderen lukt niet als de kaart de binding gebruikt; dan maakte Unreal stil 'GB_..1' (wees) en bleef de
        # kaart de oude houden. Een bestaande binding wordt bij het laden zelf opnieuw gebouwd als groom of mesh
        # veranderde (afgeleide data), dus houden.
        if not eal.delete_asset(path):
            log(f"binding {path}: bestaat en is in gebruik, blijft (wordt zelf opnieuw gebouwd)")
            return unreal.load_asset(path)
    lib = getattr(unreal, "GroomBlueprintLibrary", None) or unreal.GroomLibrary   # UE 5.8: GroomLibrary
    b = lib.create_new_groom_binding_asset_with_path(path, g, mesh, 100)
    if b:
        eal.save_loaded_asset(b)
    log(f"binding {path}: {'ok' if b else 'MISLUKT'}")
    return b


# v17 (oordeel v16 P4: "staart bruin paard grijs/blond i.p.v. zwart"): de Kleur was al bijna zwart (0,018); het grijs
# kwam van de spiegeling (R-lob: hemel en zon op elke haar, zonder zelfschaduw) en van het ontbreken van voxels. Per
# vacht: (Spiegeling, Ruwheid). Donkere vachten weinig spiegeling, iets gladder (smallere glanslijn i.p.v. grijze waas).
# v18: optioneel een eigen Kleur (Vos: oordeel v17 "staart oranjeblond" -> donkerder roodbruin, was 0,10/0,04/0,017)
# v19 (oordeel v18: "korte wortelharen zilvergrijs"): nog minder spiegeling bij bruin/zwart; vos minder oranje
STRAND = {"Bruin": (0.05, 0.42), "Zwart": (0.045, 0.4), "Ezel": (0.12, 0.45), "Vos": (0.1, 0.45, (0.035, 0.016, 0.009)),
          "Schimmel": (0.3, 0.45), "EzelVacht": (0.1, 0.7)}


def strand_params():
    """Alleen de parameters van MI_Paard_Strand_* (geen materiaal opnieuw: veilig, geen groom wordt opgeslagen)."""
    d = f"{BASE}/Paard"
    for naam, waarden in STRAND.items():
        spec, ruw = waarden[:2]
        mi = unreal.load_asset(f"{d}/MI_Paard_Strand_{naam}")
        if not mi:
            continue
        if len(waarden) > 2:
            mel.set_material_instance_vector_parameter_value(mi, "Kleur", unreal.LinearColor(*waarden[2], 1))
        mel.set_material_instance_scalar_parameter_value(mi, "Spiegeling", spec)
        mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", ruw)
        eal.save_loaded_asset(mi, False)
    log(f"strengen: {list(STRAND)}")


def materials():
    """Haarmateriaal voor strengen: shading model Hair; kleur per vacht (Tools/Textures/paard_vachten.py, hair_rgb)."""
    d = f"{BASE}/Paard"
    path = f"{d}/M_EW_PaardStrand"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    m = tools.create_asset("M_EW_PaardStrand", d, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_HAIR)
    m.set_editor_property("used_with_hair_strands", True)
    m.set_editor_property("used_with_skeletal_mesh", True)
    k = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
    k.set_editor_property("parameter_name", "Kleur")
    k.set_editor_property("default_value", unreal.LinearColor(0.02, 0.014, 0.011, 1))
    mel.connect_material_property(k, "", unreal.MaterialProperty.MP_BASE_COLOR)
    # v14: ruwer en minder spiegeling (was 0,4 / 0,5): losse haren zonder zelfschaduw (voxels uit) gaven witte glinsters
    for name, val, prop, y in (("Ruwheid", 0.5, unreal.MaterialProperty.MP_ROUGHNESS, 200),
                               ("Spiegeling", 0.35, unreal.MaterialProperty.MP_SPECULAR, 300),
                               ("Verstrooiing", 0.0, unreal.MaterialProperty.MP_METALLIC, 400)):   # Hair: Metallic = Scatter
        e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, y)
        e.set_editor_property("parameter_name", name)
        e.set_editor_property("default_value", val)
        mel.connect_material_property(e, "", prop)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    import importlib.util
    spec = importlib.util.spec_from_file_location("paard_vachten", REPO / "Tools/Textures/paard_vachten.py")
    pv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pv)
    for naam, (_, _, hair_rgb, _) in pv.VACHTEN.items():
        mi = tools.create_asset(f"MI_Paard_Strand_{naam}", d, unreal.MaterialInstanceConstant,
                                unreal.MaterialInstanceConstantFactoryNew()) \
            if not eal.does_asset_exist(f"{d}/MI_Paard_Strand_{naam}") else unreal.load_asset(f"{d}/MI_Paard_Strand_{naam}")
        mel.set_material_instance_parent(mi, m)
        mel.set_material_instance_vector_parameter_value(mi, "Kleur", unreal.LinearColor(*hair_rgb, 1))
        eal.save_loaded_asset(mi)
    strand_params()
    # v14: korte haren van de ezelstaart in vachtkleur (de kwast en manen houden MI_Paard_Strand_Ezel, donker)
    pad = f"{d}/MI_Paard_Strand_EzelVacht"
    mi = unreal.load_asset(pad) if eal.does_asset_exist(pad) else tools.create_asset(
        "MI_Paard_Strand_EzelVacht", d, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, m)
    mel.set_material_instance_vector_parameter_value(mi, "Kleur", unreal.LinearColor(*EZEL_STAART_KLEUR, 1))
    mel.set_material_instance_scalar_parameter_value(mi, "Ruwheid", 0.75)
    mel.set_material_instance_scalar_parameter_value(mi, "Spiegeling", 0.2)
    eal.save_loaded_asset(mi)
    # onzichtbaar materiaal voor het oude haarkaartvak
    inv = f"{d}/M_EW_Onzichtbaar"
    if not eal.does_asset_exist(inv):
        o = tools.create_asset("M_EW_Onzichtbaar", d, unreal.Material, unreal.MaterialFactoryNew())
        o.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        o.set_editor_property("used_with_skeletal_mesh", True)
        c = mel.create_material_expression(o, unreal.MaterialExpressionConstant, -300, 0)
        c.set_editor_property("r", 0.0)
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_OPACITY_MASK)
        mel.recompile_material(o)
        eal.save_loaded_asset(o)
    log("materialen klaar")


def plaats():
    """GroomActors aan de paarden/ezels in de open kaart. Vacht volgt uit het materiaal in vak 0 (MI_Paard_<vacht>)."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # World Partition (2026-12-05: "0 grooms geplaatst"): eerst de paarden/ezels laden (zoals audit_props.py)
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        try:
            ds = [d for d in wpl.get_actor_descs() if str(d.get_editor_property("label")).startswith(("Rovers_Ros", "Ezel", "Groom_"))]
            wpl.load_actors([d.guid for d in ds])
            log(f"{len(ds)} actors geladen (World Partition)")
        except Exception as e:  # noqa: BLE001
            log(f"WP laden: {e}")
    inv = unreal.load_asset(f"{BASE}/Paard/M_EW_Onzichtbaar")
    oud = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Groom_")]
    eas.destroy_actors(oud)
    n = 0
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not isinstance(a, unreal.SkeletalMeshActor) or not lab.startswith(("Rovers_Ros", "Ezel")):
            continue
        dier = "Ezel" if lab.startswith("Ezel") else "Paard"
        smc = a.skeletal_mesh_component
        m0 = smc.get_material(0)
        vacht = m0.get_name().replace("MI_Paard_", "") if m0 and m0.get_name().startswith("MI_Paard_") else (
            "Ezel" if dier == "Ezel" else "Bruin")
        strand = unreal.load_asset(f"{BASE}/Paard/MI_Paard_Strand_{vacht}") or unreal.load_asset(
            f"{BASE}/Paard/MI_Paard_Strand_Bruin")
        vachtstrand = unreal.load_asset(f"{BASE}/Paard/MI_Paard_Strand_EzelVacht")
        for deel in DELEN_DIER[dier]:
            g = unreal.load_asset(f"{BASE}/{dier}/GR_{dier}_{deel}")
            b = unreal.load_asset(f"{BASE}/{dier}/GB_{dier}_{deel}")
            if not g:
                continue
            ga = eas.spawn_actor_from_class(unreal.GroomActor, a.get_actor_location(), a.get_actor_rotation())
            ga.set_actor_label(f"Groom_{lab}_{deel}")
            ga.attach_to_actor(a, "", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET,
                               unreal.AttachmentRule.KEEP_RELATIVE, False)
            gc = ga.get_component_by_class(unreal.GroomComponent)
            setp(gc, "groom_asset", g)
            if b:
                setp(gc, "binding_asset", b)
            mat = vachtstrand if (dier, deel) == ("Ezel", "Staart") and vachtstrand else strand
            if mat:
                gc.set_material(0, mat)
            try:
                ga.set_folder_path(a.get_folder_path())
            except Exception:  # noqa: BLE001
                pass
            n += 1
        if inv:
            a.modify()                                     # 2026-12-05: zonder modify werd het niet opgeslagen (WP-actor)
            smc.modify()
            # oude haarkaarten onzichtbaar: elk vak 'horse hair' (v15: SK_Ezel kreeg bij herimport dubbele vakken)
            for i, naam in enumerate(smc.get_material_slot_names()):
                if "hair" in str(naam):
                    smc.set_material(i, inv)
            # dubbele vakken: zelfde vacht/oog als de eerste
            namen = [str(x) for x in smc.get_material_slot_names()]
            for i, naam in enumerate(namen):
                eerste = namen.index(naam)
                if eerste != i and "hair" not in naam:
                    smc.set_material(i, smc.get_material(eerste))
    log(f"{n} grooms geplaatst")


def main():
    if "--strand" in sys.argv:
        strand_params()
        return
    # v15: instellingen en bindings in twee aparte aanroepen. Een binding maken direct na het wijzigen van de gidsen
    # (interpolatie) liet de editor crashen (assert DataFlags_HasData in GroomResources.cpp: de groom wordt nog
    # asynchroon opnieuw gebouwd). Dus: eerst import/instellingen, daarna (volgende aanroep) --binding [--plaats].
    if "--binding" in sys.argv:
        for dier in ("Paard", "Ezel"):
            mesh = unreal.load_asset(f"{BASE}/{dier}/SK_{dier}")
            for deel in DELEN_DIER[dier]:
                g = unreal.load_asset(f"{BASE}/{dier}/GR_{dier}_{deel}")
                if g and mesh:
                    binding(dier, g, mesh, deel)
        if "--plaats" in sys.argv:
            plaats()
        return
    alleen = "--instellingen" in sys.argv          # v15: niet opnieuw importeren, alleen instellingen
    if not alleen:
        materials()
    for dier in ("Paard", "Ezel"):
        if not unreal.load_asset(f"{BASE}/{dier}/SK_{dier}"):
            log(f"geen SK_{dier}")
            continue
        for deel in DELEN_DIER[dier]:
            g = unreal.load_asset(f"{BASE}/{dier}/GR_{dier}_{deel}") if alleen else import_groom(dier, deel)
            if g:
                groom_settings(g, deel, dier)
    log("instellingen klaar; nu (na het bouwen van de grooms) --binding [--plaats]")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
