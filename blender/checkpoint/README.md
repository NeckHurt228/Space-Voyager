# Checkpoint shot
Original test scene in the look described in `../STYLE-CARD.md`. Copy this folder to `shots/checkpoint/` in the Blender Kit, then:
1. `mkdir mesh`, then run `sculpt.py` with a Python that has numpy, scipy and scikit-image. It builds the characters into `mesh/`.
2. Render `checkpoint.py` with the kit's `render_blender.py` (`--size 1080x1920 --frames 90`, or `--size 2160x3840 --stills 60`).
3. `overlay.py` adds the caption and emojis to a still, `finish.py` to a clip.

Font and emoji paths are Linux ones (Montserrat, Comic Neue, Noto Color Emoji); change them on Windows or Mac.

## Beat 2: the same scene in motion (`checkpoint2.py`)
Salute, whip-pan, the guard says no, whip back, a concrete barrier flattens the cardboard base. 84 frames at 30 fps, 1080x1920.
1. Build the base meshes with `sculpt.py` (above), then `poses.py` for the in-between arm poses and the shocked face.
2. Test stills first, then render with the kit's `render_blender.py`: `--frames 84 --size 1080x1920 --arg tracks=1`.
   `tracks=1` writes `tracks.json`, the screen positions the effects need. 90 frames goes over the kit's 15-minute limit here.
3. `finish2.py clip.mp4 out.mp4` adds whip blur, falling blur, dust, burst, sparkles, debris, emojis and captions.
   Put `Poppins-Bold.ttf` (free, SIL Open Font License) next to it, or set `CAPFONT`. Needs opencv-python-headless and Pillow.
4. `sound2.py out.mp4 voice.wav final.mp4` adds made-from-scratch whooshes, pops and the slam under a voice line, at -14 LUFS.

Caption times in `finish2.py` (`WORDS`) are matched to one voice recording. Change them when the voice changes.

## 10 second preview: "How a cardboard box becomes an army base"
Five clips: `checkpoint2.py` (84 frames), then `preview3.py` with `--arg shot=2` (63), `3` (54), `4` (41), `5` (58). Render each on its own
with `--size 1080x1920 --arg tracks=1` and save them as `beat2.mp4`, `p2.mp4`, `p3.mp4`, `p4.mp4`, `p5.mp4` in this folder.
1. `poses.py`, then `poses3.py`, for the extra arm poses and faces.
2. `finish3.py silent.mp4` joins the clips and draws the effects. Caption times are in `words3.json` (seconds, word, colour, height).
3. `sound3.py silent.mp4 voice.wav final.mp4` adds the sound effects (needs scipy).

## Real characters (replaces the sculpted dolls)
The boy and the guard are now real rigged people: skeleton, 52 face controls, eyes that look, fingers, fitted clothes. Same story, same set.
1. `bash get_people_data.sh DIR`, then `export MHDATA=DIR`. It fetches the MakeHuman character data (CC0: free, also for monetised videos, no credit needed).
2. `sculpt.py` is still needed for the sandbag, helmet and vest meshes. `poses.py` and `poses3.py` are not.
3. `final.sh` renders all five clips from `scene1.py` and `scene3.py` (about 40 to 50 minutes on 4 cores), then `finish3.py` and `sound3.py` as before.

| File | What it does |
|---|---|
| `mh.py` | reads the character data, shapes a body (age, build, face), fits clothes and hair to it |
| `human.py` | builds the rigged person in Blender and turns a pose into bones. Hands and feet are placed by position, so they can hold and stand on things |
| `cast.py` | the two characters: face, build, outfit, colours. Copy one of the two functions to make a new character |
| `act.py` | plays a list of moves `(start frame, frames, pose)` with overshoot, breathing, sway and blinks |
| `people.py` | puts both into the set with helmet, vest and clipboard, and holds the library of faces and arm poses |

Trap: Blender 5.2 switches every new shape key on (value 1). `human.py` sets them to 0; without that all 52 expressions play at once.

## The world (`world.py`)
The army base around the characters: guard hut, watchtower, tents, forest, meadow, hills, sky. It replaces the simple set inside `checkpoint.py`.
1. `bash get_world_textures.sh` makes the `tex` folder (real photos of branches, bark, grass and soil from the MIT-licensed ez-tree kit).
2. `scene1.py` and `scene3.py` load `world.py` on their own. Nothing else to do.

| Part | How to change it |
|---|---|
| Trees | `pine()` and `leafy()` grow a tree from a number, `plant()` places it, `ring()` scatters a forest. New number, new tree |
| Buildings | `Geo.beam()` is one plank from point A to B. Hut, tower, crates and poles are all made of it |
| Tents, barrels, tyres | `tent()`, `barrel()`, `jerry()`, `tyre()`, `crate()`: call with a position |
| Sky and light | `sky_real()`: one sky for the camera, a calmer one for the light, so shadows do not turn blue |

What made it fast (26 down to 9 seconds a frame): leaves are cut out along their outline as solid shapes, not see-through pictures.
The sandbags and the vest had far more triangles than anyone can see. `finish3.py` now also smooths jagged edges.

## Better characters (`looks.py`, `cloth.py`)
Both files are used by `people.py` on their own. The first render of a shot works out the shirt (5 seconds) and keeps it in the `cloth` folder.

| Part | Where | What it does |
|---|---|---|
| Hair | `locks()` in `looks.py` | about 440 solid locks that follow the head, instead of a flat see-through wig. `undercap()` gives the shorter hair under a helmet |
| Brows, lashes | `solid()` in `looks.py` | cuts them out of the picture as real geometry, so they stay sharp and move with the face |
| Skin | `blush()`, `innermouth()` | warmer cheeks and nose. Side teeth sink into the dark of the mouth, otherwise they look like fangs |
| Light | `castlight()` | one soft light for faces and hands, one edge light from behind. Neither touches the scenery |
| Shirt | `dress()` in `cloth.py` | real folds that swing with the movement. `loose` = how baggy. Blender's own cloth slid off the arm, so this is a small solver of its own |
| Hands | `HAND` in `human.py` | every finger bends around its own axis. With one shared axis the fists looked like claws |

Traps: a strong sunset burns a bright red shirt to one flat colour, so shots 4 and 5 use a deeper red (`TEE` in `cast.py`).
`off_camera()` in `world.py` leaves out scenery that a frame neither shows nor gets a shadow from. That pays for the new characters.

## The guard's face (`sgt()` in `cast.py`, plus `looks.py`)

| Part | Where | What it does |
|---|---|---|
| Moustache | `tash()` in `looks.py` | solid locks laid on the skin and tied to the upper lip, so it moves with every word. `reach` = width, `droop` = how far the ends hang |
| Stubble, creases | `stubble()`, `creases()` | painted into the skin colour, no extra geometry |
| Helmet strap | `webstrap()` in `people.py` | flat webbing laid over the cheeks and under the chin of whoever wears it. The modelled strap had one end floating behind the neck |
| Stronger acting | `face_gain` in `cast.py` | 1.2 = every expression 20 % stronger. A thick brow and moustache need it to read on a phone |
| Close-up test | `zoom.py` | `--arg zoom=sgt` or `zoom=kid` keeps the camera where it is and zooms on that face. Check faces this way before a long render |

Trap: a happy face needs `browInnerUp` high (.75 or more). With the boy's low brows he looked annoyed while smiling.
