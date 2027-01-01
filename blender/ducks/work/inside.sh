#!/bin/bash
# inside.sh step scene[:a:b] ... : where can the camera look into the shirt and see the white band from inside?
S=${WORK:?set WORK to the working folder}; cd "$S/blenderkit/Blender Kit"; export MHDATA=$S/chars DUCKSIM=$S/sim/fb; st=$1; shift; mkdir -p $S/inside
declare -A N=([s1]=88 [s2]=157 [s3]=142 [s4]=546 [s6]=238 [s7]=183 [s8]=240 [s9]=278 [s10]=319); H="$PWD/.claude/skills/blender-shots/scripts"
for j in "$@"; do IFS=: read s a b <<< "$j"; nice blender -b --factory-startup --python-exit-code 1 -t 2 --python-expr "import sys; sys.path.insert(0, '$H'); sys.path.insert(0, '$S')" -P shots/duck/$s.py --python-expr "import inside; inside.run($st,${a:-1},${b:-None})" -- --frames ${N[$s]} --fps 30 --size 360x640 --out-dir $S/inside/$s --arg name=v5_$s --arg water=0 > $S/inside/$s.log 2>&1; echo "$s $(grep 'KIT inside\|Error' $S/inside/$s.log || tail -4 $S/inside/$s.log)"; done
