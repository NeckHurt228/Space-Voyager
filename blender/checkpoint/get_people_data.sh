#!/bin/bash
# get_people_data.sh DIR : fetches the free (CC0) MakeHuman character data that human.py needs, about 200 MB, then: export MHDATA=DIR
set -e; mkdir -p "$1/x_ara" "$1/x_anny" && cd "$1"
npm pack ara3d-data@1.4.0 >/dev/null && tar xzf ara3d-data-1.4.0.tgz -C x_ara && rm ara3d-data-1.4.0.tgz
python3 -m pip download --no-deps --no-binary :none: anny==0.6.2 -d . >/dev/null && (unzip -qo anny-0.6.2*.whl -d x_anny 2>/dev/null || tar xzf anny-0.6.2*.tar.gz -C x_anny --strip-components 1); rm -f anny-0.6.2*
test -f x_ara/package/assets/base.pack && test -f x_anny/anny/data/mpfb2/targets/macrodetails/universal-male-young-averagemuscle-averageweight.target.gz && echo "ready: export MHDATA=$PWD"
