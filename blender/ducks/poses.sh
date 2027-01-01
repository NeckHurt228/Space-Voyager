#!/bin/bash
# poses.sh scene ... : writes every pose of these scenes to $OUT/<scene>.pkl, without cloth and without rendering (20 to 45 s each). Then: python3 joints.py $OUT/<scene>.pkl
# KIT = the folder "Blender Kit" (with shots/duck -> this folder), MHDATA = the character data, DUCKSIM = the saved wave simulation (only scene 3), OUT = where the poses go
: "${KIT:?set KIT to the Blender Kit folder}" "${MHDATA:?set MHDATA to the character data}"; OUT=$(realpath -m "${OUT:-./poses}"); mkdir -p "$OUT"; cd "$KIT" || exit 1; export MHDATA DUCKSIM POSELOG=1
declare -A N=([s1]=88 [s2]=157 [s3]=142 [s4]=546 [s6]=238 [s7]=183 [s8]=240 [s9]=278 [s10]=319); H="$PWD/.claude/skills/blender-shots/scripts"
for s in "$@"; do nice blender -b --factory-startup --python-exit-code 1 -t 2 --python-expr "import sys; sys.path.insert(0, '$H')" -P shots/duck/$s.py --python-expr "import human; human.dump('$OUT/$s.pkl')" -- --frames ${N[$s]} --fps 30 --size 360x640 --out-dir "$OUT/$s" --arg name=$s --arg cloth=0 > "$OUT/$s.log" 2>&1; echo "$s $(grep 'KIT poses' "$OUT/$s.log" || tail -3 "$OUT/$s.log")"; done
