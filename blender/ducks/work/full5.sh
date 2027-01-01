#!/bin/bash
# full5.sh scene:a-b[,c-d] ... : renders these pictures in full size in portions, tries missing ones again, puts them into the finished scene and then removes its own single pictures
S=${WORK:?set WORK to the working folder}; K="$S/blenderkit/Blender Kit/shots"; export DUCKSIM=$S/sim/fb; cd $S
declare -A N=([s1]=88 [s2]=157 [s3]=142 [s4]=546 [s6]=238 [s7]=183 [s8]=240 [s9]=278 [s10]=319); mkdir -p "$K/final/v3d"; declare -A PN=([s4]=64)                # portions: more pictures in one go and Blender runs out of memory (14 GB at picture 74 of scene 4)
for j in "$@"; do s=${j%%:*}; A=(); h0=$(ls "$K"/full/v5_$s-still-*.png 2>/dev/null | wc -l); for r in $(tr , ' ' <<< "${j#*:}"); do A+=($(seq ${r%-*} ${r#*-})); done; n=v5_$s; ex=(); [ $s = s2 ] && ex=(--arg dbg=$S/chk/touch.txt)
  pn=${PN[$s]:-110}; for t in $(seq 1 24); do L=""; k=0; for f in "${A[@]}"; do [ -s "$K/full/$n-still-$(printf %04d $f).png" ] || { [ $k -lt $pn ] && L="$L${L:+,}$f"; k=$((k + 1)); }; done; [ -z "$L" ] && break
    echo "$(date -u +%H:%M:%S) $s try $t from ${L%%,*} to ${L##*,}"; $S/r.sh $s $n ${N[$s]} 1080x1920 $L "${ex[@]}" | tail -2; h=$(ls "$K"/full/$n-still-*.png 2>/dev/null | wc -l); [ $h = "${h0:-x}" ] && { pn=$((pn / 2 > 8 ? pn / 2 : 8)); echo "   nothing new, portions of $pn now"; }; h0=$h; done
  have=$(ls "$K"/full/$n-still-*.png 2>/dev/null | wc -l); [ $have = ${#A[@]} ] || { echo "$s NOT COMPLETE $have/${#A[@]}"; continue; }
  [ -e "$K/final/v3d/$s.mp4" ] || { cp "$K/final/$s.mp4" "$K/final/v3d/$s.mp4"; [ -e "$K/final/${s}_before.mp4" ] && mv "$K/final/${s}_before.mp4" "$K/final/v3d/${s}_older.mp4"; }
  python3 $S/splice.py $s $n && c=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$K/final/$s.mp4") && [ "$c" = "${N[$s]}" ] && { rm -f "$K"/full/$n-still-*.png; rm -f "$K/final/${s}_before.mp4"; echo "$(date -u +%H:%M:%S) $s DONE"; }
done
