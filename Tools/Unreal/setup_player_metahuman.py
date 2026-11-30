"""MetaHuman voor de speler: character-asset maken (of hergebruiken), lichaam instellen, rig aanvragen en assembleren.

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_player_metahuman.py [opties] --quit"
  --char <pad>       bestaand eigen character (standaard .../MetaHumans/MHC_Speler), bijv. Talora, Jeremy of een NPC
  --out <map>        uitvoermap van --build (standaard .../MetaHumans/Speler); kies per character een eigen map
  --quality <q>      kwaliteit van --build: low, medium (standaard) of high; gebruik per kwaliteit een eigen --out
  --rebuild          character-asset opnieuw maken (niet samen met --char)
  --body <type>      vast lichaamstype uit EMetaHumanBodyType (vereist MetaHuman Optional Content)
  --list             parametrische lichaamsmaten (constraints) loggen
  --shape A=1,B=2    parametrische maten zetten (naam=doelwaarde, cm; geen spaties: _ wordt spatie), werkt zonder Optional Content
  --rig              auto-rigging aanvragen (Epic-clouddienst; opent zo nodig een inlogvenster) en wachten
  --blendshapes      met --rig: ook gezichtsvormen (morphs); nodig voor praten (UEWAppearanceComponent::Talk)
  --textures         huidtexturen aanvragen (Epic-clouddienst; nodig voor assembleren)
  --build            assembleren (alleen als het character gerigd is)
Uitvoer: /Game/Exoworld/Shared/Characters/MetaHumans/MHC_Speler (character) en de geassembleerde blueprint +
meshes in /Game/Exoworld/Shared/Characters/MetaHumans/Speler (BuildMetaHuman, geoptimaliseerde pijplijn).
Logregels: [EW] metahuman: ...
"""
import sys
import time

import unreal

ARGS = list(sys.argv)  # kopie: sys.argv is in latere tick-callbacks al van een ander script
DIR = "/Game/Exoworld/Shared/Characters/MetaHumans"
CHAR = ARGS[ARGS.index("--char") + 1] if "--char" in ARGS else f"{DIR}/MHC_Speler"
BUILD_DIR = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else f"{DIR}/Speler"
CHAR_DIR, NAME = CHAR.rsplit("/", 1)
RIG_TIMEOUT = 600.0
eal = unreal.EditorAssetLibrary
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)


def log(msg):
    unreal.log_warning(f"[EW] metahuman: {msg}")


def arg(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        return ARGS[i + 1] if i + 1 < len(ARGS) else default
    return default


def finish():
    if character and sub.is_object_added_for_editing(character):
        sub.remove_object_to_edit(character)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


def build():
    if not sub.can_build_meta_human(character, True):
        log("assembleren kan niet (zie fout hierboven)")
        return
    params = unreal.MetaHumanCharacterEditorBuildParameters()
    params.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED
    params.pipeline_quality = getattr(unreal.MetaHumanQualityLevel, arg("--quality", "medium").upper())
    params.absolute_build_path = BUILD_DIR
    params.common_folder_path = f"{DIR}/Common"
    params.enable_wardrobe_item_validation = False
    sub.build_meta_human(character=character, params=params)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    built = eal.list_assets(BUILD_DIR, recursive=True)
    log(f"geassembleerd: {len(built)} assets in {BUILD_DIR}: {[p.split('/')[-1].split('.')[0] for p in built][:30]}")


def setup():
    global character
    path = CHAR
    if "--char" in ARGS and not eal.does_asset_exist(path):
        log(f"{path} bestaat niet")   # bij een eigen character nooit stilletjes een leeg character maken
        return False
    if "--rebuild" in ARGS and "--char" not in ARGS and eal.does_asset_exist(path):
        eal.delete_asset(path)
    if eal.does_asset_exist(path):
        character = eal.load_asset(path)
        log(f"{NAME} bestaat al")
    else:
        character = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            asset_name=NAME, package_path=CHAR_DIR, asset_class=unreal.MetaHumanCharacter,
            factory=unreal.MetaHumanCharacterFactoryNew())
        log(f"{NAME} aangemaakt")

    body = arg("--body")
    if body:
        bt = getattr(unreal.MetaHumanBodyType, body.upper(), None)
        ok = bt is not None and unreal.EWEditorBlueprintLibrary.set_meta_human_fixed_body_type(character, bt)
        log(f"vast lichaamstype gezet: {ok}")

    if not sub.try_add_object_to_edit(character):
        log("character kan niet bewerkt worden (al open?)")
        character = None
        return False

    if "--list" in ARGS or arg("--shape"):
        cons = list(sub.get_body_constraints(character))
        if "--list" in ARGS:
            for c in cons:
                log(f"maat {c.name}: actief={c.is_active} doel={c.target_measurement:.1f} "
                    f"bereik={c.min_measurement:.1f}..{c.max_measurement:.1f}")
        shape = arg("--shape")
        if shape:
            wanted = dict(kv.split("=") for kv in shape.replace("_", " ").split(",") if "=" in kv)
            for c in cons:
                if str(c.name) in wanted:
                    c.is_active = True
                    c.target_measurement = float(wanted[str(c.name)])
            missing = set(wanted) - {str(c.name) for c in cons}
            sub.set_body_constraints(character, cons)
            sub.commit_body_state(character)
            log(f"maten gezet: {len(wanted) - len(missing)}; onbekend: {sorted(missing)}")
    eal.save_loaded_asset(character)
    return True


character = None
try:
    ready = setup()
except Exception as e:  # noqa: BLE001
    log(f"fout: {e}")
    ready = False

if not ready:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
elif "--rig" in ARGS or "--textures" in ARGS:
    # Cloudaanvragen (Epic-account): rig en/of huidtexturen; daarna wachten tot assembleren kan.
    if "--rig" in ARGS:
        rp = unreal.MetaHumanCharacterAutoRiggingRequestParams()  # standaard JointsOnly: geen morphs, mond beweegt niet
        if "--blendshapes" in ARGS:
            rp.rig_type = unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
        if sub.can_build_meta_human(character):
            # oude rig eerst weg, anders lijkt de aanvraag meteen klaar (can_build is dan al waar)
            sub.remove_face_rig(character)
            log("oude rig weggehaald")
        rp.report_progress = True
        sub.request_auto_rigging(character, rp)
        log(f"auto-rigging aangevraagd ({rp.rig_type})")
    if "--textures" in ARGS:
        tp = unreal.MetaHumanCharacterTextureRequestParams()
        tp.report_progress = True
        sub.request_texture_sources(character, tp)
        log("huidtexturen aangevraagd")
    start = time.time()
    state = {"last": 0.0}

    def tick(_dt):
        now = time.time() - start
        ready = now > 5 and sub.can_build_meta_human(character)
        if ready or now > RIG_TIMEOUT:
            unreal.unregister_slate_post_tick_callback(handle)
            log(f"cloudaanvragen {'klaar' if ready else 'NIET klaar (time-out)'} na {now:.0f} s")
            try:
                if "--build" in ARGS:
                    build()
            finally:
                finish()
        elif now - state["last"] > 30:
            state["last"] = now
            log(f"nog bezig ({now:.0f} s)")

    handle = unreal.register_slate_post_tick_callback(tick)
else:
    try:
        if "--build" in ARGS:
            build()
    finally:
        finish()
