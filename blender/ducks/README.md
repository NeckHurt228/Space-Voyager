# The duck story: "Never Fall Asleep In A Shipping Container"
The whole Short of `stories/duck-raft.md`: 2191 pictures, 73.0 seconds, 30 per second, 1080x1920, nine scenes joined so that no cut shows.

| Scene | Voice | Pictures |
|---|---|---|
| `s1.py` | asleep in the container, hide and seek | 88 |
| `s2.py` | wakes up at sea, bangs on the door | 157 |
| `s3.py` | the giant wave, the container slides off | 142 |
| `s4.py` | hole, ducks, plug, the doors burst, down | 546 |
| `s6.py` | the rocket, ten thousand ducks float away (the preview scene on the clock of the real voice) | 238 |
| `s7.py` | net, circle, pull tight, duck island | 183 |
| `s8.py` | shark, forty screaming ducks, he swims away | 240 |
| `s9.py` | pallet, mast, sail, duck bed, duck throne | 278 |
| `s10.py` | the wind, the harbor, the trash can, his turn to hide | 319 |

1. Put this folder and `checkpoint` next to each other in the `shots` folder of the Blender Kit. Shared things: `base.py` (camera, people, sea, splashes, light), `models.py`, `room.py` (container), `raft.py` (duck island, sail, bed, throne).
2. Check pictures first: `render_blender.py shots/duck/s8.py --frames 204 --size 540x960 --stills 30,78,136 --arg cloth=0 --arg name=s8`.
3. Full pictures: the same with `--size 1080x1920 --time-ok --arg name=s8` and without `cloth=0`. About 7 to 9 seconds a picture on 4 cores, 4.5 to 5.5 hours for everything. `s6.py` needs `--arg tracks=1` once: `film.py` reads where the camera leaves the water from `duck_cache/s6/tracks.json`.
   Blender's memory grows with every full-size picture. With 16 GB the system stops it ("exited with code -9") after 100 to 200 pictures. Nothing is lost: run the same command again until the log says `"ok": true`. The shirt is stored per picture, so there is no jump.
4. `words_full.py transcript.json words_full.json`: one caption per word of the recorded voice.
5. `film.py folder silent.mp4`: motion blur, joins (whip pan, foam, dark water), edge smoothing, captions. About 9 minutes at full size. Never at the same time as Blender: together they run out of memory. It also takes a range (`1080x1920 246 387`), so a scene can be replaced without doing the rest again; end a piece only at a join (245, 387, 933, 1171, 1354, 1594, 1872) and join the pieces with `ffmpeg -f concat -c copy`.
6. `sound_real.py mix.wav voice.wav folder --keep` (use the voice with the new "drift" line, not the first recording): the sound from recordings, each on its picture, lowered under the voice (list below). Then join picture and sound with ffmpeg at -14 LUFS.

0. Before all this, once: `surfaces.py ../surfaces` paints the textures (hull, deck, rust, cardboard, concrete, foam and so on) that `models.py` reads. `show.py` shows one model alone (`--arg what=ship|shark|box|harbor|can|pal`).

## The sounds
Made with ElevenLabs sound effects (`eleven_text_to_sound_v3`, prompt influence 0.6), not in the repo. The free plan is not for commercial use: a channel that earns money needs a paid plan or other recordings with the same names.
| Name | Seconds | Name | Seconds | Name | Seconds |
|---|---|---|---|---|---|
| harbor | 10 | crash (wave on the hull) | 4 | flee (big fish swims off) | 3 |
| snore | 4 | scrape (steel on steel) | 2.5 | wood (board, knock) | 2 |
| ocean (calm) | 12 | swim (strokes, drips) | 3 | gust (wind fills a sail) | 3 |
| creak (hull) | 6 | flood (water runs in) | 4 | sail (cloth snaps) | 5 |
| knock (fists on steel) | 3.5 | card (wet cardboard tears) | 3 | trash (metal can, rummaging) | 4 |
| wave (big one builds up) | 5 | plug (rubber into a hole) | 2 | steps (concrete, steel) | 3 |
| burst (out of the water) | 3 | pop (plug shoots out) | 2 | doors (container shuts) | 3 |
| under (under water) | 7 | shark (big splash) | 3 | duck1, ducks40 (squeaks) | 4, 3.5 |

Below: the first 10-second preview, which `s6.py` still uses.

## Duck shot: "So you hug a box of ducks, and it shoots you to the top like a rocket"
Ten seconds of `stories/duck-raft.md` (script lines "So you hug a box..." to "...float away from you"). One camera, no cuts, 300 pictures at 30 per second, 1080x1920.
The boy, his poses, hair and shirt come from `../checkpoint` (set `MHDATA` as described in its README).

1. Put this folder and `checkpoint` next to each other in the `shots` folder of the Blender Kit.
2. Stills first: `render_blender.py shots/ducks/scene_ducks.py --frames 300 --size 540x960 --stills 12,98,112,150,167,245 --arg cloth=0`.
3. Full render: `--frames 300 --size 1080x1920 --time-ok --arg tracks=1` (about 6 to 13 seconds a picture on 4 cores, 45 to 60 minutes in all). `tracks=1` writes `tracks.json`, which step 4 needs.
4. `finish_ducks.py clip.mp4 silent.mp4`: smooth edges, motion blur, the foam wipe when the camera leaves the water, captions from `words.json` (second, word).
5. `sound_ducks.py fx.wav [voice.wav]`: all sounds are made from scratch, so nothing needs a licence. Then join both with ffmpeg at -14 LUFS.

| File | What it does |
|---|---|
| `sea.py` | the numbers: waves, rings from the splashes, the boy's path, places of 10,000 ducks, splash drops, bubbles. The moments (`F0`, `OUT`, `APEX`, `IN`, `OPEN`) are at the top |
| `props.py` | duck model in three levels of detail, folding cardboard box, container, cargo net, sea material, water haze, light rays |
| `scene_ducks.py` | camera, acting, light, and everything put together |
| `duckview.py` | one duck from all sides, to check the model |

To repair a few pictures, render only those with `--stills 146,147,...`, then swap them into the clip before step 4. Nothing else has to be rendered again as long as `sea.py` and the camera stay the same.

Traps
- The sea sheet must not cast a shadow (`SEA.visible_shadow = False`). With it, one picture takes 60 seconds instead of 5.
- Haze added after the render paints over bubbles and light rays, because see-through things have no depth there. Under water the haze is therefore part of every material (`hazed()`).
- Ducks outside the picture are not drawn. After a change to the camera the flock is worked out again by itself (cache folder `duck_cache`, or `DUCKCACHE`).
- `--arg prof=60` is a stopwatch: it switches parts off one by one and writes the times to `duck_cache/times.txt`.
