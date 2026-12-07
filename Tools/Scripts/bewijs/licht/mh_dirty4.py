import unreal
u=unreal.EditorLoadingAndSavingUtils
open(r"C:/Users/jerem/AppData/Local/Temp/claude/s/695908611971/scratchpad/mh_dirty4.txt","w").write("\n".join([p.get_name() for p in list(u.get_dirty_content_packages())+list(u.get_dirty_map_packages())]) or "niets")
