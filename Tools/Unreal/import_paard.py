"""Paard als skeletmesh in Unreal (roadmap 2.8, 2026-12-03). Leest Art/Export/Era1500/Animals/SK_Paard.fbx (gemaakt door
Tools/Blender/animals/paard_spel.py) en de textures in Art/Textures/Era1500/Animals/Paard/, maakt:

  /Game/Exoworld/Era1500/Animals/Paard/SK_Paard (+ skelet, physics asset)
  M_EW_Paard (huid: textuur x vachtkleur 'Kleur', ruwheid) + MI_Paard_Valk (de bronvacht)
  M_EW_PaardOog (donker, glanzend), MI_Paard_Haar (donker, voor de haarkaarten later)

  py "<repo>/Tools/Unreal/import_paard.py" [--anim] [--ezel]      (--anim: alleen de animaties AS_Paard_*)
Logregels: [EW] paard-import: ...
"""
from pathlib import Path

import unreal

import sys

REPO = Path(__file__).resolve().parents[2]
DIER = "Ezel" if "--ezel" in sys.argv else "Paard"          # --ezel: SK_Ezel (ezel_spel.py), eigen skelet, ezelvacht
FBX = REPO / f"Art/Export/Era1500/Animals/SK_{DIER}.fbx"
TEX = REPO / "Art/Textures/Era1500/Animals/Paard"
PDEST = "/Game/Exoworld/Era1500/Animals/Paard"                 # materialen en textures (gedeeld)
DEST = f"/Game/Exoworld/Era1500/Animals/{DIER}"
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(m):
    unreal.log_warning(f"[EW] paard-import: {m}")


def import_texture(name, srgb=True):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(TEX / f"{name}.png"))
    t.set_editor_property("destination_path", DEST)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{DEST}/{name}")
    if tex and not srgb:
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        eal.save_loaded_asset(tex)
    return tex


def new_material(name):
    path = f"{DEST}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    return tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())


def normal_texture():
    """T_Paard_Normaal (paard_normaal.py, v03): normal map; Blender = OpenGL -> groen omkeren voor Unreal."""
    tex = import_texture("T_Paard_Normaal", srgb=False)
    if tex:
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("flip_green_channel", True)
        eal.save_loaded_asset(tex)
    return tex


def _expr(m, cls, x, y, **props):
    e = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def _param(m, name, val, x, y):
    if isinstance(val, tuple):
        return _expr(m, unreal.MaterialExpressionVectorParameter, x, y, parameter_name=name,
                     default_value=unreal.LinearColor(*val, 1))
    return _expr(m, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=val)


def vacht_v11(m, kleur, ruw):
    """Vacht niet als plastic (speeltest D, v11, 2026-12-05):
    - zachte glans van kort haar via het Cloth-model (Substrate maakt er een Slab met Fuzz van): 'Fuzz' (hoeveel) en
      'FuzzHelderheid' (fuzzkleur = vachtkleur x helderheid); vervangt de Fresnel-truc (Glans standaard 0);
    - stof op benen en buik: onder 'StofHoogte' cm (lokale ruststand, PreSkinnedPosition) mengt de kleur naar 'StofKleur'
      en wordt hij ruwer, overgang 'StofOvergang' cm, sterkte 'Stof' (ezel/werkpaard hoger)."""
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLOTH)
    pos = _expr(m, unreal.MaterialExpressionPreSkinnedPosition, -1100, 1300)
    z = _expr(m, unreal.MaterialExpressionComponentMask, -900, 1300, r=False, g=False, b=True, a=False)
    # PreSkinnedPosition bestaat alleen in de vertex shader (2026-12-05: M_EW_Paard compileerde niet, grijs raster):
    # via een VertexInterpolator naar de pixel shader
    vi = _expr(m, unreal.MaterialExpressionVertexInterpolator, -1000, 1300)
    mel.connect_material_expressions(pos, "", vi, "")
    mel.connect_material_expressions(vi, "", z, "")
    sub = _expr(m, unreal.MaterialExpressionSubtract, -700, 1300)
    mel.connect_material_expressions(_param(m, "StofHoogte", 75.0, -900, 1400), "", sub, "A")
    mel.connect_material_expressions(z, "", sub, "B")
    div = _expr(m, unreal.MaterialExpressionDivide, -550, 1300)
    mel.connect_material_expressions(sub, "", div, "A")
    mel.connect_material_expressions(_param(m, "StofOvergang", 40.0, -700, 1450), "", div, "B")
    sat = _expr(m, unreal.MaterialExpressionSaturate, -400, 1300)
    mel.connect_material_expressions(div, "", sat, "")
    mask = _expr(m, unreal.MaterialExpressionMultiply, -250, 1300)
    mel.connect_material_expressions(sat, "", mask, "A")
    mel.connect_material_expressions(_param(m, "Stof", 0.35, -400, 1450), "", mask, "B")
    basis = _expr(m, unreal.MaterialExpressionLinearInterpolate, 150, 100)
    mel.connect_material_expressions(kleur, "", basis, "A")
    mel.connect_material_expressions(_param(m, "StofKleur", (0.30, 0.25, 0.19), -100, 1400), "", basis, "B")
    mel.connect_material_expressions(mask, "", basis, "Alpha")
    ruwheid = _expr(m, unreal.MaterialExpressionLinearInterpolate, 150, 500, const_b=1.0)
    mel.connect_material_expressions(ruw, "", ruwheid, "A")
    mel.connect_material_expressions(mask, "", ruwheid, "Alpha")
    fuzz = _expr(m, unreal.MaterialExpressionMultiply, 300, 250)
    mel.connect_material_expressions(basis, "", fuzz, "A")
    mel.connect_material_expressions(_param(m, "FuzzHelderheid", 1.8, 150, 350), "", fuzz, "B")
    mel.connect_material_property(fuzz, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)     # Cloth: Fuzz Color
    # UE 5.8 Python kent MP_CUSTOM_DATA0 niet (2026-12-05): dan zonder Cloth-hoeveelheid; fuzz-kleur gaat via Subsurface Color
    _mp = getattr(unreal.MaterialProperty, "MP_CUSTOM_DATA0", None)
    if _mp is not None:
        mel.connect_material_property(_param(m, "Fuzz", 0.6, 300, 400), "", _mp)
    else:
        unreal.log_warning("[EW] paard-import: MP_CUSTOM_DATA0 bestaat niet; Fuzz-hoeveelheid niet gekoppeld")
    return basis, ruwheid


def haar_detail(m, nm, detail):
    """Fijne haarstructuur (v11): tegelende detail-normal (T_Paard_HaarDetail uit paard_haar.py --detail) over de
    gebakken normal map: xy opgeteld x 'HaarDetail', z van de basis ('whiteout'), UV x 'HaarTegels'."""
    tc = _expr(m, unreal.MaterialExpressionTextureCoordinate, -1100, 1150, u_tiling=48.0, v_tiling=48.0)
    dm = _expr(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, 1150, parameter_name="HaarDetailTex",
               texture=detail, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(tc, "", dm, "UVs")
    drg = _expr(m, unreal.MaterialExpressionComponentMask, -650, 1150, r=True, g=True, b=False, a=False)
    mel.connect_material_expressions(dm, "RGB", drg, "")
    sc = _expr(m, unreal.MaterialExpressionMultiply, -500, 1150)
    mel.connect_material_expressions(drg, "", sc, "A")
    mel.connect_material_expressions(_param(m, "HaarDetail", 0.35, -650, 1250), "", sc, "B")
    nrg = _expr(m, unreal.MaterialExpressionComponentMask, -500, 1050, r=True, g=True, b=False, a=False)
    mel.connect_material_expressions(nm, "RGB", nrg, "")
    nb = _expr(m, unreal.MaterialExpressionComponentMask, -500, 1000, r=False, g=False, b=True, a=False)
    mel.connect_material_expressions(nm, "RGB", nb, "")
    s = _expr(m, unreal.MaterialExpressionAdd, -350, 1100)
    mel.connect_material_expressions(nrg, "", s, "A")
    mel.connect_material_expressions(sc, "", s, "B")
    ap = _expr(m, unreal.MaterialExpressionAppendVector, -200, 1100)
    mel.connect_material_expressions(s, "", ap, "A")
    mel.connect_material_expressions(nb, "", ap, "B")
    return ap


def skin_material(huid, ruw, normaal=None):
    m = new_material("M_EW_Paard")
    t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    t.set_editor_property("parameter_name", "Huid")
    t.set_editor_property("texture", huid)
    kleur = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 250)
    kleur.set_editor_property("parameter_name", "Kleur")
    kleur.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 50)
    mel.connect_material_expressions(t, "RGB", mul, "A")
    mel.connect_material_expressions(kleur, "", mul, "B")
    # lichte delen (ezel: snuit, oogringen, buik) via vertexkleur R x 'Lichtheid' (paarden 0), 2026-12-03
    vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -700, 650)
    lh = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 800)
    lh.set_editor_property("parameter_name", "Lichtheid")
    lh.set_editor_property("default_value", 0.0)
    licht = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 900)
    licht.set_editor_property("parameter_name", "Licht")
    licht.set_editor_property("default_value", unreal.LinearColor(0.55, 0.5, 0.44, 1))
    am = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -450, 700)
    mel.connect_material_expressions(vc, "R", am, "A")
    mel.connect_material_expressions(lh, "", am, "B")
    lp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -200, 150)
    mel.connect_material_expressions(mul, "", lp, "A")
    mel.connect_material_expressions(licht, "", lp, "B")
    mel.connect_material_expressions(am, "", lp, "Alpha")
    # v04 (2026-12-03): glans van kort haar: aan de randen (Fresnel) iets lichter, in de vachtkleur
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -450, -250)
    fr.set_editor_property("exponent", 3.0)
    fr.set_editor_property("base_reflect_fraction", 0.0)
    gl = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -450, -150)
    gl.set_editor_property("parameter_name", "Glans")
    gl.set_editor_property("default_value", 0.0)     # v11: glans via Cloth/Fuzz (vacht_v11); was 0,12, daarvoor 0,35
    f1 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, -200)
    mel.connect_material_expressions(fr, "", f1, "A")
    mel.connect_material_expressions(gl, "", f1, "B")
    f2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -100, -150)
    mel.connect_material_expressions(lp, "", f2, "A")
    mel.connect_material_expressions(f1, "", f2, "B")
    add = mel.create_material_expression(m, unreal.MaterialExpressionAdd, 50, 0)
    mel.connect_material_expressions(lp, "", add, "A")
    mel.connect_material_expressions(f2, "", add, "B")
    r = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 450)
    r.set_editor_property("parameter_name", "Ruwheid")
    r.set_editor_property("texture", ruw)
    r.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    rm = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 500)   # v04: iets gladder
    mel.connect_material_expressions(r, "R", rm, "A")
    rk = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 560)
    rk.set_editor_property("parameter_name", "Ruwheidsfactor")
    rk.set_editor_property("default_value", 0.95)    # matter (was 0,82)
    mel.connect_material_expressions(rk, "", rm, "B")
    basis, ruwheid = vacht_v11(m, add, rm)
    mel.connect_material_property(basis, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(ruwheid, "", unreal.MaterialProperty.MP_ROUGHNESS)
    if normaal:                                                    # v03: spier- en huiddetail uit de multires
        nm = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 1050)
        nm.set_editor_property("parameter_name", "Normaal")
        nm.set_editor_property("texture", normaal)
        nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        detail = import_texture("T_Paard_HaarDetail", srgb=False) if (TEX / "T_Paard_HaarDetail.png").exists() else None
        if detail:
            detail.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            detail.set_editor_property("flip_green_channel", True)
            eal.save_loaded_asset(detail)
            mel.connect_material_property(haar_detail(m, nm, detail), "", unreal.MaterialProperty.MP_NORMAL)
        else:
            mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def flat_material(name, rgb, rough, spec=0.5):
    m = new_material(name)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    s = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300)
    s.set_editor_property("r", spec)
    mel.connect_material_property(s, "", unreal.MaterialProperty.MP_SPECULAR)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def hair_material(tex):
    """Haarkaarten (2026-12-03): gemaskeerd, tweezijdig; kleur = textuur x 'Kleur' (donkerbruin), masker = alfa."""
    m = new_material("M_EW_PaardHaar")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("opacity_mask_clip_value", 0.33)
    t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    t.set_editor_property("parameter_name", "Haar")
    t.set_editor_property("texture", tex)
    kleur = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 250)
    kleur.set_editor_property("parameter_name", "Kleur")
    kleur.set_editor_property("default_value", unreal.LinearColor(0.035, 0.024, 0.017, 1))
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 50)
    mel.connect_material_expressions(t, "RGB", mul, "A")
    mel.connect_material_expressions(kleur, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    # (DitherTemporalAA bestaat niet in de Python-API van 5.8; de zachtheid komt nu uit de fijnere textuur, v02)
    mel.connect_material_property(t, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -350, 300)
    r.set_editor_property("r", 0.5)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def instance(name, parent, kleur=None):
    path = f"{DEST}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    mi = tools.create_asset(name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    if kleur:
        mel.set_material_instance_vector_parameter_value(mi, "Kleur", unreal.LinearColor(*kleur, 1))
    eal.save_loaded_asset(mi)
    return mi


def legacy_fbx(on):
    """Oude FBX-importeur aan/uit (2026-12-03): via Interchange hield SK_Paard maar 2 van de 64 botten over."""
    unreal.SystemLibrary.execute_console_command(None, f"Interchange.FeatureFlags.Import.FBX {0 if on else 1}")


def import_mesh():
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("create_physics_asset", True)
    sk = ui.get_editor_property("skeletal_mesh_import_data")
    sk.set_editor_property("import_morph_targets", True)
    sk.set_editor_property("import_uniform_scale", 100.0)          # FBX_SCALE_ALL schrijft meters; Unreal = cm
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", str(FBX))
    t.set_editor_property("destination_path", DEST)
    t.set_editor_property("destination_name", f"SK_{DIER}")
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("automated", True)
    t.set_editor_property("save", True)
    t.set_editor_property("options", ui)
    legacy_fbx(True)
    try:
        tools.import_asset_tasks([t])
    finally:
        legacy_fbx(False)
    return unreal.load_asset(f"{DEST}/SK_{DIER}")


def coats(skin, haar):
    """Vachten (Tools/Textures/paard_vachten.py): per vacht een huid-instantie met eigen textuur en een haar-instantie."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("paard_vachten", REPO / "Tools/Textures/paard_vachten.py")
    pv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pv)
    made = []
    for naam, (_, _, hair_rgb, _) in pv.VACHTEN.items():
        tex = import_texture(f"T_Paard_Huid_{naam}")
        mi = instance(f"MI_Paard_{naam}", skin)
        mel.set_material_instance_texture_parameter_value(mi, "Huid", tex)
        eal.save_loaded_asset(mi)
        if naam == "Ezel":
            mel.set_material_instance_scalar_parameter_value(mi, "Lichtheid", 1.0)
            # v11: ezel kleiner (schoft 1,15 m), stoffiger en doffer
            for p, v in (("StofHoogte", 55.0), ("StofOvergang", 30.0), ("Stof", 0.5), ("Fuzz", 0.35)):
                mel.set_material_instance_scalar_parameter_value(mi, p, v)
            eal.save_loaded_asset(mi)
        hi = instance(f"MI_Paard_Haar_{naam}", haar, hair_rgb)
        made.append(naam)
    log(f"vachten: {made}")


ANIMS = ("Staan", "Grazen", "Stappen")                     # Tools/Blender/animals/paard_anim.py


def import_anims():
    skel = unreal.load_asset(f"{DEST}/SK_{DIER}_Skeleton")
    for naam in ANIMS:
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", False)
        ui.set_editor_property("import_animations", True)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
        ui.set_editor_property("skeleton", skel)
        ui.get_editor_property("anim_sequence_import_data").set_editor_property("import_uniform_scale", 100.0)
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", str(FBX.parent / f"AS_{DIER}_{naam}.fbx"))
        t.set_editor_property("destination_path", DEST)
        t.set_editor_property("destination_name", f"AS_{DIER}_{naam}")
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("automated", True)
        t.set_editor_property("save", True)
        t.set_editor_property("options", ui)
        legacy_fbx(True)
        try:
            tools.import_asset_tasks([t])
        finally:
            legacy_fbx(False)
        a = unreal.load_asset(f"{DEST}/AS_{DIER}_{naam}")
        log(f"animatie {naam}: {type(a).__name__ if a else 'MISLUKT'}"
            + (f", {a.get_editor_property('sequence_length'):.1f} s" if isinstance(a, unreal.AnimSequence) else ""))


def main():
    import sys
    if "--anim" in sys.argv:
        import_anims()
        return
    if DIER == "Ezel":                                             # materialen van het paard, ezelvacht
        mesh = import_mesh()
        mi = unreal.load_asset(f"{PDEST}/MI_Paard_Ezel")
        hair = unreal.load_asset(f"{PDEST}/MI_Paard_Haar_Ezel")
        oog = unreal.load_asset(f"{PDEST}/M_EW_PaardOog")
        pick = {"horse_material": mi, "eyes": oog, "horse_hair": hair,
                "MI_K_Leer": unreal.load_asset("/Game/Exoworld/Era1500/Materials/MI_K_Leer")}
        mats = []
        for old in mesh.get_editor_property("materials"):
            slot = old.get_editor_property("material_slot_name")
            sm = unreal.SkeletalMaterial()
            sm.set_editor_property("material_interface", pick.get(str(slot).replace(" ", "_")))
            sm.set_editor_property("material_slot_name", slot)
            mats.append(sm)
        mesh.modify()
        mesh.set_editor_property("materials", mats)
        eal.save_loaded_asset(mesh, False)
        log(f"SK_Ezel: {len(mats)} vakken, maat {mesh.get_bounds().box_extent}")
        return
    huid = import_texture("T_Paard_Huid")
    ruw = import_texture("T_Paard_Ruwheid", srgb=False)
    skin = skin_material(huid, ruw, normal_texture())
    valk = instance("MI_Paard_Valk", skin)                          # de bronvacht (valk/bruin)
    oog = flat_material("M_EW_PaardOog", (0.035, 0.022, 0.015), 0.08, 0.8)
    haar = hair_material(import_texture("T_Paard_Haar"))
    coats(skin, haar)
    mesh = import_mesh()
    if not isinstance(mesh, unreal.SkeletalMesh):
        log(f"FOUT: geen skeletmesh ({mesh})")
        return
    leer = unreal.load_asset("/Game/Exoworld/Era1500/Materials/MI_K_Leer")       # halster (v05)
    pick = {"horse_material": valk, "eyes": oog, "horse_hair": haar, "MI_K_Leer": leer}   # Unreal maakt van spaties _
    # nieuwe SkeletalMaterial-structs + modify(): de structs uit get_editor_property aanpassen werd niet bewaard
    # (2026-12-03: paard bleef grijs met WorldGridMaterial)
    mats = []
    for old in mesh.get_editor_property("materials"):
        slot = old.get_editor_property("material_slot_name")
        sm = unreal.SkeletalMaterial()
        key = str(slot).replace(" ", "_")                                       # oude importeur houdt spaties
        sm.set_editor_property("material_interface", pick.get(key) or old.get_editor_property("material_interface"))
        sm.set_editor_property("material_slot_name", slot)
        mats.append(sm)
    mesh.modify()
    mesh.set_editor_property("materials", mats)
    eal.save_loaded_asset(mesh, False)
    skel = mesh.get_editor_property("skeleton")
    b = mesh.get_bounds()
    log(f"SK_Paard: {len(mats)} vakken {[str(m.get_editor_property('material_slot_name')) for m in mats]}, "
        f"skelet {skel.get_name() if skel else None}, maat {b.box_extent}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
