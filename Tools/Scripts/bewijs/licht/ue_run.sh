# ue_run.sh <tekst in de logregel die het einde aangeeft> <seconden> <script> [argumenten]: draait een script en toont alleen nieuwe logregels
cd "/c/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld"; END="$1"; MAX=$2; S="$3"; shift 3
L=$(ls -t Saved/Logs/*.log | head -1); n=$(wc -l < "$L")
MSYS_NO_PATHCONV=1 python Tools/Scripts/ue_mcp.py cmd "py \"$S\" $*" >/dev/null
for i in $(seq 1 $((MAX/2))); do tail -n +$((n+1)) "$L" | grep -qE "$END|LogPython: Error" && break; sleep 2; done; sleep 2
tail -n +$((n+1)) "$L" | grep -E "\[EW\]|LogPython: Error|\[IMPORT|import" | sed -E 's/^\[[^]]*\]\[[^]]*\]//; s/LogPython: (Warning|Display|Error): //' | cut -c1-260
