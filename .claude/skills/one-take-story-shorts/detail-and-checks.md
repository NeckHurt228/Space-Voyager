# Detail by default, and the mistakes to look for before the user does

The user should never have to ask for detail or point at a wrong hand. Both lists below belong to every scene, without a request.

## 1. Every model that fills more than a tenth of the picture
| Layer | What it means | Example from the duck film |
|---|---|---|
| Real build | the parts the real thing is made of, in the real size | ship: plate seams, porthole rows, railings, ladders, hatch covers, mooring rings, anchor, bridge windows, funnel, radar |
| Joints | where parts meet: seams, bolts, hinges, welds, rubber edges | container: corner castings, lock bars, hinges, door seal |
| Base surface | painted map with colour change over metres, not one flat colour | hull plates each a little lighter or darker |
| Wear where it happens | rust under bolts and drains, scratches at hand height, faded top, wet and green at the waterline | rust streaks below the anchor and the scuppers |
| Print | numbers, warnings, names, arrows, always our own invented ones | container number, load lines, "TOYS" stamp |
| Small things around it | rope, buckets, cones, crumpled paper | what the friend throws out of the trash can |

- `blender/ducks/surfaces.py` paints these maps (hull, deck, rust, card, concrete, foam and more): `python3 surfaces.py out_folder [names]`. Add a new map there for every new material.
- Test: render the model alone (`show.py`). If one flat colour covers more than a hand's width in the picture, it is not finished.
- Water is never white balls: many small stretched drops, soft mist, foam lace on the surface, a ring wave where something hits.

## 2. Look at these in still pictures before any full render
| Check | Wrong | Right |
|---|---|---|
| Hands | flat or pointing fingers, or the knuckles, on a door he pounds for help | the SIDE of the fist (little finger edge) hits, palm edge flat on the surface, forearm standing up, elbow bent, one arm after the other (`s2.py`, `fix`). Land it on a ridge of corrugated steel, not over a groove, and measure the gap (`touch`, `--arg dbg=file`, 0 to 5 mm). Shh = one finger. Shouting = a funnel: hands beside the mouth, fingers up and back, mouth and eyes stay free (`callout()` in `base.py`) |
| Wrists and elbows | a hand bent further than a real wrist, or turned over in one picture: it looks broken, even if nobody can say why | no eye finds all of these, so measure: `blender/ducks/poses.sh` scenes, then `python3 blender/ducks/joints.py <scene>.pkl`. Limits: bend -60..65, side -35..20, forearm twist -85..85, no more than 45 degrees per picture. `settle()` in `human.py` corrects every beat by itself (first the elbow, then the wrist). What stays wrong is a pose or a standing place that no arm can do: change that, never the limit. The same script also reports an arm that runs through his own chest: the thing he holds is then too close beside him, so he steps back and turns to it (the mast board in `s9.py`: 39 cm behind it, 25 degrees towards it) |
| Something in his hands | the object flies next to the hand, the fingers are open or go through it | the object gets the path, the HANDS are put on it, never the other way round. The grip comes from the real shape: palm against the surface, each finger closes until it touches (`holds.py`). Taking, changing the grip and letting go each need their own pictures. He must stand close enough to reach |
| Shirt | skin comes through the collar or sleeve for 2 or 3 pictures in a fast turn | `B.cloth_kw = dict(ease=.0105)` before `perform`, and give the turn 9 pictures instead of 6 |
| Arms and legs | a forearm goes through his own thigh when he squats and lifts: 5 pictures are enough to look broken | `joints.py` measures arm against leg, body and the other arm in every picture. Wide things are gripped outside the knees |
| Shirt over trousers | a blue spot in the red shirt when a thigh lifts, or the hem vanishes between the legs when he sits | `over()` and `pants()` in `base.py` do this for everybody. Measure with a step of 5 pictures |
| Looking into a sleeve | arm up, and the white band shows from the inside: the shirt is empty, because hidden skin is left out | `lining()` in `base.py` gives every shirt an inside without the band. Measure with `work/inside.sh` |
| Fist | the thumb hangs down like a hook | the thumb lies across the first two fingers (`human.py` does this for every "fist") |
| Hands on the hips, on an armrest | fists hang in the air next to the body | write the hand value `HIP` or the armrest value, `base.py` (`SPOTS`) puts the hand on the real place |
| Cloth and sails | a gust blows the sail through the chair in front of it | look at the picture with the strongest wind, from behind |
| Clothes and shoes | one flat colour | toe cap, seams, stitches, dirt above the sole (`sneakers()` in `base.py`) |
| Something that cuts the water | ends in a ruler-straight line | foam trail plus small spray along the waterline |
| Contact | hand, foot or tool floats or goes through | print the distance between palm and object, it must be under 1 cm |
| Cause and size | a small duck in front of a big hole | the plug is wider than the hole, the water visibly stops |
| Water that hits someone | the jet comes out again behind his back, or a loose piece pops up later | whatever stops the water stops it for good: `stream(..., dead=)` in `base.py`. Spray starts where the jet really hits |
| Water on a floor | the whole floor turns blue in one picture | a puddle that starts under the splash and spreads |
| Open mouth | side teeth nearly black, looks rotten | side teeth a little darker than the front ones, never dark (`cast.tooth`) |
| Leaving | an animal turns on the spot or hops away | a path with speed: turn, swim, wake behind it, sink, gone |
| Who can see what | the friend counts facing the very container you hide in | walk through the scene as each person: what is in front of their eyes, what do they know? The seeker counts with his back to you, against another wall, and the picture shows both of them at once |
| Time | three days at sea and still fresh | choose a time that fits how the person looks |
| Same object later | a board longer than the pallet it came from | measure it, and leave the gap where it was taken out |
| Gravity and light | white lines at wall edges, things hanging in the air | close the gaps, put things on the ground |
| Walking past things | he walks straight through a hammock, a table, a rope | measure the whole path: no point of the body nearer than 2 cm to anything he is not touching. A hammock nobody lies in hangs narrow |
| Loose ends | a rope or net ends in the air | every end is tied to something you can see: knot, rope, hook |
| Things on heads | from the front fine, from the side it floats behind the head | look from the front AND the side, and where the camera turns around him |
| Big body in the sea | the chin hangs above the waves, no foam where skin meets water | `waterline()` + `collar()` in `base.py`: he rides on the wave in front of him, his lowest point always about 10 cm deep |

**Look at the finished scene too, big enough.** Small contact sheets hide mistakes: at 270 pixels wide the jet through his chest looked fine. Look at every contact and every water scene at 540 pixels wide or more, every 6 to 10 pictures, and every 2 where something hits something.

**Be your own worst viewer before the user is.** Watch the finished film once more, scene by scene, only to find the ugliest thing in it. The jet in the container was a smooth white pipe with cut ends for four versions, and nobody had said it out loud.

## 3. Sound
- Real or recorded effects on the exact picture. A sound needs a visible cause.
- Never fill a scene with generated noise as "wind" or "water": on a phone it sounds like a broken TV. A quiet place recording 20 dB under the voice is enough.
- Look at the spectrogram: a solid block that lasts longer than its cause is a mistake.

## 4. The finished file
- At most 16 Mb/s of picture data (`-crf 17 -maxrate 16M -bufsize 16M -level 4.1`). Thousands of ducks pushed version 3 up to 64 Mb/s, more than its label (level 4.0, 25 Mb/s) allows, and the user lost the sound after second 54.
- Make the sound track as one finished WAV first, exactly as long as the film, then encode it. `loudnorm` straight into the MP4 left a gap in the time stamps.
- Before sending: loudness for every second to the end, no gaps between sound packets, and one real playback of the last 25 seconds.

## 5. Big water (a wave that hits something)
- A wave that is only a moving shape looks fake the moment it touches anything. For a hit, simulate the water against the moving object: `blender/ducks/water/wave.cpp` (solver), `storm.py` (motion of ship and container, settings, quick viewer), `stormsea.py` (shows the result in Blender).
- Order of work: coarse runs first (about 80 seconds for the whole scene), look at them with `python3 storm.py look`, and only then the fine run (20 to 30 minutes) and the render.
- The ship reacts to the water: it heaves up with the wave, rolls, and comes back. Things that float follow the simulated water level (`storm.py float`), not a number somebody typed in.
- The wave must be higher than the thing it hits, but the hero and the container stay visible: check the slam, the slide and the landing in stills before the render.
- Sound cues follow the picture: read the moment of contact from the simulation and put the hit there.
- Only really thin water may be see-through, and behind it there must be deep blue, never the sky: otherwise a wave gets a pale hole.
- Something that falls into water needs its own splash (`storm.splash`): separate jets along its walls, strongest away from the camera. One even white cloud hides the hero and looks like a blob.
- Look at the first ten pictures of a long render before letting it run on. Three mistakes in the storm scene were found that way.

## 6. A jet, a leak, water running down a person
- Never a tube with a water material: it looks like a plastic pipe, goes through legs and ends in the air. Water is thousands of parts that fly, hit, run down and fall: `blender/ducks/leak.py` (calculation, about 40 seconds for 18 seconds of film) and `leakview.py` (shows it in Blender).
- Body, arms and the thing in his hands go in as simple capsules per picture. Then the water bursts sideways at the first hit, runs down the legs and drips, without drawing any of that by hand.
- Judge it first without Blender: a side view and a top view of the parts, 16 moments on one sheet. This shows stair steps, knitted patterns and water that passes through someone in one minute instead of one hour.
- Every drop falls for its own age. If a whole time step falls together, the jet gets grooves like a screw.
- One drop = one thin streak in the direction it flies. Short chains of balls look like snow.
- We render with one sample per pixel: see-through things need the mode "BLENDED" (`props.blend`). "DITHERED" turns water into grey gravel.
- The jet pulses only a little (1 to 2 percent). More than that piles up into steps on the way down.
- The floor fills like a real one: a puddle under the splash, a ragged edge that creeps, then a level that rises. Foam where it lands, rings around moving legs, and floating things ride on those waves.

## 7. The order of work (this is where the hours go)
One full pass takes more than six hours on a computer without a graphics card. So the long render starts only when every scene has passed:
1. Every scene: one small picture every 12 to 14 frames on one sheet. Look at **all** rows of the table in section 2, not only at what was asked for.
2. Every place where somebody touches, holds, passes or stands in something: enlarge it, measure it.
3. Fix everything, in all scenes, and repeat 1 and 2 for what changed.
4. Only then the long render, all scenes in one go. Say beforehand how long it takes, and say so before adding work nobody asked for.

On the duck video the render was started first and the scenes were looked at while it ran: about 170 finished pictures had to be made again, and the user waited hours longer.

## 8. Long renders that do not get lost
- Disk: one scene's water calculation is about 1 GB and every test name writes its own caches. Delete the caches of old tests before a long render and keep at least 10 GB free. A full disk stops every program at once.
- After a full disk: check every picture (a PNG ends with `IEND`) and every cache (size in the header against the file size) before using them.
- Memory: Blender grows with every picture. Render in portions of 30 to 110 pictures, and run at most one check beside a render.
- Speed without losing quality: on a computer without a graphics card one Blender used only 2.2 of 4 cores. Two scenes side by side (`blender/ducks/work/two_lanes.sh`) gave the same pictures in nearly half the time. Watch the memory: two scenes of 8 GB each on 16 GB stopped each other five times and lost 20 minutes, so heavy scenes (full of water, spray or thousands of things) run alone. With a graphics card, measure first: there it is one render at a time.
- Put finished parts of the film together while the last scenes render (`early.sh`). Look at each part at once, with its captions.
- Save every picture the moment it is finished. Otherwise a stop at picture 52 of 55 throws away all 52.
- If a fix changes a person's clothes, render the whole scene again. Old and new pictures side by side make the hem jump.
