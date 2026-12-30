#!/bin/bash
# get_world_textures.sh [SHOT_FOLDER] : fetches the leaf, bark, grass and soil pictures (npm @dgreenheck/ez-tree, MIT licence) and
# turns them into SHOT_FOLDER/tex with tex.py. Needs curl, tar and a Python with opencv-python-headless and numpy.
set -e
D=$(cd "$(dirname "$0")" && pwd); OUT=${1:-$D}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; V=1.1.0
curl -fsS -o "$T/a.tgz" "https://registry.npmjs.org/@dgreenheck/ez-tree/-/ez-tree-$V.tgz"
mkdir "$T/x"; tar xzf "$T/a.tgz" -C "$T/x" --no-same-owner package/src/lib/assets package/src/app/public package/LICENSE
python3 -I "$D/tex.py" "$T/x/package/src" "$OUT/tex"; cp "$T/x/package/LICENSE" "$OUT/tex/LICENSE-ez-tree.txt"; echo "ready: $OUT/tex"
