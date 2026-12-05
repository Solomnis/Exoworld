S=/c/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad; W="C:/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad"; cd "/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
bash $S/herstart.sh | tail -1
bash $S/ue_run.sh "karavaangrond: klaar" 400 "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/setup_karavaan_landscape_material.py" | grep -E "karavaangrond: (op|FOUT)"
bash $S/ue_run.sh "licht: klaar" 120 "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/setup_karavaan_licht.py" | grep -E "gezet|FOUT|kaats" | cut -c1-120
bash $S/ue_run.sh "alles-opslaan" 60 "$W/save_all.py" | grep opslaan
python Tools/Scripts/ue_mcp.py cmd "QUIT_EDITOR" >/dev/null; for i in $(seq 1 60); do tasklist | grep -qi unrealeditor.exe || break; sleep 3; done; tasklist | grep -qi unrealeditor && echo "NOG OPEN" || echo dicht
