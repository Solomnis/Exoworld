# herstart de editor alleen als er niets onopgeslagen is
cd "/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/695908611971/scratchpad}"; H="$(cygpath -m "$(dirname "$(readlink -f "$0")")")"
if tasklist | grep -qi unrealeditor.exe; then
rm -f "$PAD/mh_dirty4.txt"; MSYS_NO_PATHCONV=1 python Tools/Scripts/ue_mcp.py cmd "py \"$H/mh_dirty4.py\"" >/dev/null; for i in $(seq 1 15); do [ -f "$PAD/mh_dirty4.txt" ] && break; sleep 2; done; X=$(cat "$PAD/mh_dirty4.txt"); echo "niet opgeslagen: $X"
[ "$X" = "niets" ] || exit 1
python Tools/Scripts/ue_mcp.py cmd "QUIT_EDITOR" >/dev/null; for i in $(seq 1 30); do tasklist | grep -qi unrealeditor.exe || break; sleep 3; done; tasklist | grep -qi unrealeditor.exe && { echo "NOG OPEN"; exit 1; }
fi
"/c/Program Files (x86)/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$(cygpath -w "$PWD/ExoWorld.uproject")" >/dev/null 2>&1 &
sleep 25; for i in $(seq 1 50); do timeout 10 python Tools/Scripts/ue_mcp.py list >/dev/null 2>&1 && { echo "opnieuw gestart"; exit 0; }; sleep 5; done; echo "start mislukt"; exit 1
