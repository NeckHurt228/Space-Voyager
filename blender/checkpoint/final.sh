#!/bin/bash
# final.sh : renders the five clips one after the other (about 50 minutes on 4 cores)
cd "$(dirname "$0")/../.."; R="python3 .claude/skills/blender-shots/scripts/render_blender.py"; D=shots/checkpoint; O="--size 1080x1920 --fps 30 --threads 4 --wait 60 --arg tracks=1"
run() { echo "$1 start $(date +%T)"; $R $D/$2 --out $D/$1 --frames $3 $O "${@:4}" 2>&1 | tail -1 | cut -c1-600; echo "$1 end $(date +%T)"; }
run beat2.mp4 scene1.py 84
run p2.mp4 scene3.py 63 --arg shot=2
run p3.mp4 scene3.py 54 --arg shot=3
run p4.mp4 scene3.py 41 --arg shot=4
run p5.mp4 scene3.py 58 --arg shot=5
