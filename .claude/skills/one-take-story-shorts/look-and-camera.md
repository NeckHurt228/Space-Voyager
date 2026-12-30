# Look and camera

## Camera (measured on every frame of four videos)
- **No cuts at all** in any of the four. Even fast swings can be followed frame by frame. An AI video description claimed "35 cuts" for a fifth one. Do not trust that kind of source for cuts.
- "Becomes" videos: the camera almost never rests (moving 92 to 98% of the time), typical drift about 40% of the picture width per second. Fast swings of 0.2 to 0.8 s: roughly 19 to 44 per minute (counted by software, one long swing can count twice).
- Hideout videos: calmer. The camera slides up, down and sideways along one wall, with a fast swing about every 5 seconds (leaf pile video).
- A swing follows something: a thrown person, a car, a falling tree, a look. It lands exactly when the next noun is spoken.
- Close on a face for the emotion (about half the picture height), then fly up and back for the build.
- Every finished build is shown once from high up with all older builds still in view.
- Wide lens. Camera at chest height for people, bird's-eye for builds.
- 60 pictures per second in the source files. The Spartan video repeats about 1 in 6 pictures.

## Captions
| | "Becomes" (December) | Hideout (November) |
|---|---|---|
| Words at once | **One**, as spoken, normal case | **Two or three**, all capitals |
| Colour | White, thin dark edge and soft shadow | First word white, second coloured with a glow of the same colour |
| Colours seen | none | red `#FC0200`, yellow `#FCFE00`, green `#05FD30`, blue `#009BFF`, also magenta and cyan |
| Position | Centre of the picture (about 50 to 52% down) | Same, about 51% down |
| Size on 1080x1920 | tall letters 35 to 50 px | capitals about 46 px |
| Font | plain bold sans, like Verdana Bold | rounded geometric capitals |

Small captions in the exact centre: the eye never leaves the action. Spelling mistakes appear in theirs. Do not copy those.

**Emojis:** the cart video puts one 3D emoji over the head of whoever feels something. The water park video uses none. Optional.

## People
- December: vinyl-toy people. Head about a quarter of the body height, big round eyes with large irises, hair in fat sculpted clumps, tube arms, short legs, one plain outfit per person that never changes.
- November: realistic adult proportions, hero always in the same blue shirt and grey trousers.
- Emotion is readable without sound: tears fly out in arcs, steam comes out of ears, arms go up.
- The crowd is part of the story: dozens of simple people in the water park video, who laugh over the fence, then run to whoever has the better thing.
- The hero carries the damage: soot, mud and wet hair stay on him until the next build.

## World
- December: clean, saturated, sunny. Average brightness 129 to 155 out of 255. Blue sky, fat white clouds, green hills. The rival owns one colour pair (purple and gold), you own another (red and white), so every build shows whose it is.
- November: dark, earthy. Average brightness 103 to 111. The ground is sliced open: action above, hole below, a warm lamp in the dark.
- Weather and time change with the story: rain when you lose, rainbow when you win, night in the hideout.
- Builds assemble in about one to two seconds (judged by eye): parts fly in and snap on, with sparks or dust.

## Sound
- Loudness: December -14 LUFS, November -18 LUFS, almost no quiet moments (range 1.1 to 1.5 LU).
- Voice: 208 to 239 words per minute, longest pause under half a second. Everything about the delivery is in [commentary.md](commentary.md).
- By an AI description of the 9.2M video only, not checked by ear: young male voice, playful and dramatic, bouncy music all the way through, a sound for every action.

## What our Blender kit can and cannot do today
| Need | Status |
|---|---|
| Army set, forest, hut, tower, tents, sandbags, tank | Ready (`blender/checkpoint/world.py`) |
| Boy and guard with faces, hands, cloth | Ready, realistic proportions (closer to the November look) |
| Things dropping in and assembling | Ready for simple objects |
| One camera for the whole minute | New. Render it in pieces of the same camera path, then join them. The joins are invisible |
| Crowd of 20 to 50 | New. Few simple bodies, copied, two or three moves |
| Mud, wet and soot on the hero | New |
| Toy-style people | New characters needed |
| Render time | About 9.5 s per picture on this machine: one minute is about 5 hours at 30 pictures per second, 10 hours at 60 |
