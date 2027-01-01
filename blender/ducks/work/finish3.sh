#!/bin/bash
# finish.sh out.mp4 : waits for the wave scene, then puts the film together in pieces that end at the hidden joins, checks every piece, adds the sound.
S=${WORK:?set WORK to the working folder}; F="$S/blenderkit/Blender Kit/shots/final"
for x in s1 s2 s3 s4 s6 s7 s8 s9 s10; do [ -f "$F/$x.done" ] || { echo "$x is not finished"; exit 1; }; done; pgrep -f "blender -b" > /dev/null && { echo "Blender is still running"; exit 1; }; mkdir -p $S/parts3; : > $S/parts3/list.txt
for r in 1:245 246:387 388:933 934:1171 1172:1354 1355:1594 1595:1872 1873:2191; do a=${r%:*}; b=${r#*:}; n=$((b - a + 1)); p=$S/parts3/p$a.mp4; [ $a = 1 ] && p=$S/parts3/a.mp4
cnt() { ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 $p 2>/dev/null; }
for t in 1 2 3; do [ "$(cnt)" = "$n" ] && break; $S/film.sh "$F" $p 1080x1920 $a $b > /dev/null; done
[ "$(cnt)" = "$n" ] || { echo "piece $r has $(cnt) pictures, not $n"; exit 1; }; echo "piece $r ok $(date -u +%H:%M:%S)"; echo "file '$p'" >> $S/parts3/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $S/parts3/list.txt -c copy -movflags +faststart $S/full/silent3.mp4 || exit 1
J=$(ffmpeg -nostats -hide_banner -i $S/full/mix3.wav -af loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p'); v() { echo "$J" | grep "\"$1\"" | grep -oE -- '-?[0-9.]+' | tail -1; }
ffmpeg -v error -y -i $S/full/silent3.mp4 -i $S/full/mix3.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.2:LRA=9:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000" -c:a aac -b:a 256k -movflags +faststart "$1" || exit 1
ffmpeg -nostats -i "$1" -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"; ffprobe -v error -show_entries stream=width,height,nb_frames,duration,r_frame_rate -of csv "$1"; ls -la "$1"
