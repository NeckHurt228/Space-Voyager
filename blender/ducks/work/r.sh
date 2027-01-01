#!/bin/bash
# r.sh scene name frames size stills [more args]
cd "${WORK:?set WORK to the working folder}/blenderkit/Blender Kit"; export MHDATA=${WORK:?set WORK to the working folder}/chars; mkdir -p shots/full
[ "$2" = v5_s1 ] && [ -e ${WORK:?set WORK to the working folder}/hold_s1 ] && { echo "on hold"; exit 0; }
W=${WORK:?set WORK to the working folder}/waiting; mkdir -p $W
case "$2" in v5_*) for i in $(seq 1 240); do g=0; for p in $(ls $W); do kill -0 $p 2>/dev/null && g=1 || rm -f $W/$p; done; [ $g = 0 ] && break; sleep 5; done;; *) touch $W/$$; trap 'rm -f '$W/$$ EXIT;; esac      # tests go before the big render
s=$1; n=$2; f=$3; z=$4; st=$5; shift 5
# every finished picture of a big render is saved at once: if Blender is stopped, only the last one is lost
case "$n" in v5_*) ( while kill -0 $$ 2>/dev/null; do sleep 12; d=$(ps -eo args | grep "[b]in/blender -b" | grep -- "name=$n\b" | grep -o "[^ ]*/blender-shot-[a-z0-9_]*" | head -1); [ -n "$d" ] && for p in $(find "$d" -name "still_*.png" -mmin +0.05 2>/dev/null); do q="shots/full/$n-still-$(basename "$p" .png | cut -c7-).png"; [ -s "$q" ] || { cp "$p" "$q.part" 2>/dev/null && mv "$q.part" "$q"; }; done; done ) & CP=$!; trap 'kill $CP 2>/dev/null' EXIT;; esac
python3 .claude/skills/blender-shots/scripts/render_blender.py shots/duck/$s.py --out shots/full/$n.mp4 --frames $f --size $z ${st:+--stills $st} --wait 7000 --arg name=$n "$@" > shots/full/$n.log 2>&1; grep -qE "\"ok\": true" shots/full/$n.log && echo ok $(grep -oE "\"seconds\": [0-9.]+" shots/full/$n.log) || tail -5 shots/full/$n-blender.log; grep -h "^KIT [^r]" shots/full/$n.log | tail -4
