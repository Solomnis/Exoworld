import unreal
ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
unreal.log_warning(f"[EW] alles-opslaan: {ok}")
