#!/bin/bash
# t.sh name WxH still [args]
cd "$(dirname "$0")/../.."; n=$1; s=$2; f=$3; shift 3
python3 .claude/skills/blender-shots/scripts/render_blender.py shots/checkpoint/scene3.py --out shots/checkpoint/$n.mp4 --frames ${FR:-90} --size $s --threads 4 --stills $f "$@" 2>&1 | python3 -c "
import sys,json
for l in sys.stdin:
    if l.startswith('{'):
        d=json.loads(l); print(d['ok'],d.get('seconds'),d.get('error'),d.get('notes')); print('\n'.join(d.get('tail',[])[-9:]))"
