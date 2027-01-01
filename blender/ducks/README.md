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

Everything goes through the one command of the skill `one-take-story-shorts` (`S` = `python3 .claude/skills/one-take-story-shorts/scripts/story3d.py`), always with `--film blender/ducks`:

| Want | Command |
|---|---|
| Repair a moment of the finished film | `.claude/skills/one-take-story-shorts/fixing.md`. Needs only the finished film plus the folders `voice` and `sounds` in `work/duck-raft/` |
| Look at test pictures | `S stills s8:30,78,136 --size 540x960 --arg cloth=0 --film blender/ducks` |
| Render everything again | `S render --film blender/ducks`, then `S film`, `S check`. 7 to 18 seconds a picture without a graphics card, 4.5 to 8 hours for everything |

- `film.json`: scenes, lengths, joins, files. `effects.py`: what the lens does in `s6` (foam, dark water). `sound.py`: every sound on its picture. `words_full.json`: captions.
- Shared things: `base.py` (camera, people, sea, splashes, light), `models.py`, `room.py` (container), `raft.py` (duck island, sail, bed, throne), `leak.py` (jet of water). `../checkpoint` holds people, clothes and `kit3d.py` (picture size, text, sky, glow).
- `s3` shows a saved water simulation: first `water/` and `storm.py`, folder `sim/fb` in the work folder (6.4 GB).
- `s6` reads where the camera leaves the water from `tracks_s6.json`. Changed the camera there? Write it again with `--arg tracks=1` and copy it from `work/duck-raft/cache/s6/`.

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

Also used: jet (water under pressure), rip (cardboard), whoosh (camera swing).

Below: the first 10-second preview, which `s6.py` still uses.

## Duck shot: "So you hug a box of ducks, and it shoots you to the top like a rocket"
Ten seconds of `stories/duck-raft.md` (script lines "So you hug a box..." to "...float away from you"). One camera, no cuts, 300 pictures at 30 per second, 1080x1920.
The boy, his poses, hair and shirt come from `../checkpoint` (set `MHDATA` as described in its README).

| File | What it does |
|---|---|
| `sea.py` | the numbers: waves, rings from the splashes, the boy's path, places of 10,000 ducks, splash drops, bubbles. The moments (`F0`, `OUT`, `APEX`, `IN`, `OPEN`) are at the top |
| `props.py` | duck model in three levels of detail, folding cardboard box, container, cargo net, sea material, water haze, light rays |
| `scene_ducks.py` | camera, acting, light, and everything put together |
| `duckview.py` | one duck from all sides, to check the model |

Traps
- The sea sheet must not cast a shadow (`SEA.visible_shadow = False`). With it, one picture takes 60 seconds instead of 5.
- Haze added after the render paints over bubbles and light rays, because see-through things have no depth there. Under water the haze is therefore part of every material (`hazed()`).
- Ducks outside the picture are not drawn. After a change to the camera the flock is worked out again by itself (cache folder `duck_cache`, or `DUCKCACHE`).
- `--arg prof=60` is a stopwatch: it switches parts off one by one and writes the times to `duck_cache/times.txt`.

## Older programs
`film.py`, `finish_ducks.py`, `sound_real.py`, `words_full.py`, `sound_ducks.py`, `poses.sh` and the scripts in `work/` made versions 1 to 3e. The command above replaces them (compared picture by picture and sound by sound: the same result). They stay only as a reference and expect the folders of that time.
