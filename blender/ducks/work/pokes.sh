#!/bin/bash
# pokes.sh step scene ... : trousers through the shirt?
S=${WORK:?set WORK to the working folder}; cd "$S/blenderkit/Blender Kit"; export MHDATA=$S/chars DUCKSIM=$S/sim/fb; st=$1; shift
declare -A N=([s1]=88 [s2]=157 [s3]=142 [s4]=546 [s6]=238 [s7]=183 [s8]=240 [s9]=278 [s10]=319); H="$PWD/.claude/skills/blender-shots/scripts"
for s in "$@"; do t0=$(date +%s); nice blender -b --factory-startup --python-exit-code 1 -t 2 --python-expr "import sys; sys.path.insert(0, '$H'); sys.path.insert(0, '$S')" -P shots/duck/$s.py --python-expr "import pokechk; pokechk.run($st${RANGE:+,$RANGE})" -- --frames ${N[$s]} --fps 30 --size 360x640 --out-dir $S/poke/$s --arg name=p_$s --arg water=0 > $S/poke/$s.log 2>&1; echo "$s $(grep 'KIT poke\|KIT trousers\|Error' $S/poke/$s.log || tail -3 $S/poke/$s.log) $(($(date +%s) - t0)) s"; done
