# meet3.sh <map>: alle metingen v03
D=$1; cd /c/Users/jerem/AppData/Local/Temp/claude/a276efbf6113a836/5355e99e-4665-4818-a47d-07c81d9c30ee/scratchpad
sed "s#DIR#$D#" full_pairs3.json > fp_$D.json; python meet_patch.py fp_$D.json | sed -E 's/zon \[[^]]*\] schaduw \[[^]]*\]  //'
sed "s#DIR#$D#" kleur_set3.json > ks_$D.json; python hue.py ks_$D.json; python meet_vlak.py ks_$D.json | grep -E "zongevel|leem zon|zonmuur"
sed "s#DIR#$D#" l8.json > l8_$D.json; python meet_vlak.py l8_$D.json | cut -c1-80; python contrast.py l8_$D.json
