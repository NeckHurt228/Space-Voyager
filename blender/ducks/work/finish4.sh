#!/bin/bash
# finish4.sh out.mp4 : full/silent3.mp4 + full/mix3.wav -> a file every phone can play: at most 16 Mb/s, one unbroken sound track of exactly the film's length
S=${WORK:?set WORK to the working folder}; M=$S/full/mix3.wav; A=$S/full/sound3.wav; T=73.033333
J=$(ffmpeg -nostats -hide_banner -i $M -af loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p'); v() { echo "$J" | grep "\"$1\"" | grep -oE -- '-?[0-9.]+' | tail -1; }
ffmpeg -v error -y -i $M -af "loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000,asetpts=N/SR/TB,apad,atrim=0:$T" -c:a pcm_s16le $A || exit 1
ffmpeg -v error -y -i $S/full/silent3.mp4 -i $A -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -maxrate 16M -bufsize 16M -profile:v high -level 4.1 -g 60 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -profile:a aac_low -b:a 192k -ar 48000 -ac 2 -movflags +faststart "$1" || exit 1
ls -la "$1"
