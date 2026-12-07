# licht_zet.sh <args voor setup_karavaan_licht.py>: editor open, script draaien, opslaan, editor dicht
H="$(cygpath -m "$(dirname "$(readlink -f "$0")")")"
cd "/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"
bash "$H/herstart.sh" | tail -1
bash "$H/ue_run.sh" "licht: klaar" 120 "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/setup_karavaan_licht.py" "$@" | grep -E "gezet|FOUT|LET OP|nevelkleur|verzadiging"
bash "$H/ue_run.sh" "alles-opslaan" 60 "$H/save_all.py" | grep opslaan
python Tools/Scripts/ue_mcp.py cmd "QUIT_EDITOR" >/dev/null; for i in $(seq 1 40); do tasklist | grep -qi unrealeditor.exe || break; sleep 3; done; tasklist | grep -qi unrealeditor && echo "NOG OPEN" || echo dicht
