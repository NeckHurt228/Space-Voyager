# Duck shot: "So you hug a box of ducks, and it shoots you to the top like a rocket"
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
