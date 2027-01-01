# Tools for rendering, checking and repairing
**Use `story3d.py` of the skill `one-take-story-shorts` instead** (render, fix, film, check, hands, clothes). This folder is how the duck film was made before that command existed. Still in use from here: `pokechk.py` and `inside.py`.

Made while building the duck film on a Linux machine without a graphics card. Set `WORK` to a working folder first. In it: `blenderkit/Blender Kit` (the user's own kit, not in this repo), `chars` (people data), `chk`, `full`, `deliver`, `pose`, `poke`.
On Windows use Git Bash, or rewrite `r.sh`, `full5.sh` and `watch.sh` in Python first: they read the process list and that part only works on Linux.

| Tool | What it does |
|---|---|
| `r.sh scene name frames size stills` | test pictures or a big render (name starts with `v5_`). Saves every finished picture at once, and tests go first |
| `full5.sh s4:1-546 s8:1-56,156-240` | renders these pictures at full size in portions, tries missing ones again, puts them into the finished scene. This is how single scenes or seconds get repaired |
| `queue_example.sh`, `watch.sh` | a waiting line of scenes, and a watcher that only speaks up when something happened |
| `two_lanes.sh "s7:1-183 s6:1-238" "s8:1-240 s3:1-142" "s4:476-546"` | two renders side by side, then the heavy scenes alone. Same pictures, nearly twice as fast on a machine without a graphics card |
| `early.sh 1172:1354 1355:1594` | puts finished parts of the film together while other scenes still render, so that the end is short |
| `splice.py scene name` | puts new pictures into a finished scene and compares the borders with the old ones |
| `film.sh`, `finish3.sh`, `finish4.sh out.mp4` | scenes to film, pieces that end at the hidden joins, then sound and a file every phone plays |
| `stl.py`, `sheet.py`, `old.py` | contact sheets: of test pictures, of a film, of an old scene |
| `crosses.py`, `../joints.py`, `pokes.sh` | arm through leg or body, broken wrists, trousers through the shirt |
| `inside.sh step scene[:first:last]` | where the camera can look into a sleeve and see the white band from inside |
| `poke.py` | where the wide sea looks out above the simulated water |
| `chin.py`, `lip.py`, `lip2.py` | how deep the shark lies in the water, worked out without rendering. Pattern for every big body in the sea |
| `check_film.py file part parts`, `check_sound.sh file` | repeated pictures, jumps, size; loudness and silent gaps to the last second |
| `play.js file port` | plays the finished file in a real browser and measures the sound that comes out |

Lessons about long renders are in `.claude/skills/one-take-story-shorts/detail-and-checks.md`, sections 7 and 8.
