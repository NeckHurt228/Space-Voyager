#!/bin/bash
# film.sh folder out size first last : puts scenes together
export CAPFONT="${WORK:?set WORK to the working folder}/blenderkit/Blender Kit/shots/ck2/Poppins-Bold.ttf" DUCKCACHE=${DC:-"${WORK:?set WORK to the working folder}/blenderkit/Blender Kit/shots/duck_cache/s6"}; python3 $(dirname "$0")/../film.py "$@"
