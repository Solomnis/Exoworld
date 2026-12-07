#!/bin/bash
# meet4.sh <map in $PAD, bv. licht_v04b1>: alle metingen van de lichtrubric (moodboard v4). PAD = map met de opnames.
D=$1; H="$(cd "$(dirname "$0")" && pwd)"; PAD="${PAD:-C:/Users/jerem/AppData/Local/Temp/claude/s/695908611971/scratchpad}"; cd "$PAD"
sed "s#DIR#$D#" "$H/full_pairs4.json" > fp_$D.json; python "$H/meet_patch.py" fp_$D.json | sed -E 's/zon \[[^]]*\] schaduw \[[^]]*\]  //'
sed "s#DIR#$D#" "$H/kleur_set4.json" > ks_$D.json; python "$H/hue.py" ks_$D.json; python "$H/meet_vlak.py" ks_$D.json | grep -E "zongevel|leem zon|zonmuur|L9|verte"
sed "s#DIR#$D#" "$H/l8_4.json" > l8_$D.json; python "$H/meet_vlak.py" l8_$D.json | cut -c1-80; python "$H/contrast.py" l8_$D.json
