# From the approved script to the finished file

One command does everything mechanical: `python scripts/story3d.py <command>` (in this skill's folder, `python3` on Mac and Linux). `--help` lists all commands.
Your work is the scene programs, the looking and the judging.

| Step | Command | Who looks |
|---|---|---|
| 0. Is the computer ready? | `doctor`, `data`, `speed` | |
| 1. Film folder | `new "Name"` | |
| 2. Voice, then word times | (ElevenLabs), `words` | |
| 3. Write one program per scene | `stills s1:1,40,80` | you, after every change |
| 4. Rough draft of the whole film | `draft` | **the user.** Stop here until they have answered |
| 5. Checks before the long render | `stills`, `hands`, `clothes` | you, all rows of [detail-and-checks.md](detail-and-checks.md) |
| 6. Long render | `render`, `status` | you, the first ten pictures |
| 7. Sound | `sound` | |
| 8. Film | `film`, `check` | you, then the user |
| 9. Every correction afterwards | `where`, `fix`, `undo` | [fixing.md](fixing.md) |

Steps 4 and 5 come before 6 because the long render is the only step that takes hours. On the duck film the order was the other way round, and the user waited six hours for mistakes that one cheap look would have shown.

## 0. The computer
- `doctor` says what is missing. **Ask before installing anything**, one question for the whole list. On Windows: `winget install BlenderFoundation.Blender`, `winget install Gyan.FFmpeg`, `python -m pip install numpy opencv-python pillow`.
- It can also find programs in unusual places: `doctor --set blender=PATH --set ffmpeg=PATH`. Another place for the character data (another drive): `doctor --set data=FOLDER`.
- `data` once per computer: fetches the people (MakeHuman, free for every use, checked against a fixed fingerprint) and paints the surface pictures.
- `speed` once per computer: renders a few pictures of a real scene and says how long a minute of film takes. Tell the user that measured time, not a guess.
- Where to render: `CLAUDE.md`. On a cloud machine without a graphics card one picture takes 7 to 18 seconds, a one-minute film about six hours or more.
- With one graphics card keep `--lanes 1` and measure before trying 2. Without one, `--lanes 2` nearly halves the time if the memory is enough (two heavy scenes need more than 16 GB).

## 1. The film folder
`new "Name"` makes `films/name/` with a small scene that already renders. Everything heavy goes into `films/name/work/`, which never goes into the repository.
`film.json` is the list everything follows:

| Entry | Meaning |
|---|---|
| `scenes` | `id`, `file`, `pictures`, `note` (the words spoken there), sometimes `args` or `env` for the program |
| `joins` | where two scenes meet: `{"after": "s2", "kind": "whip", "dir": 1}`. `whip` = sideways swing (dir 1 right, -1 left), `foam` = water rushes over the lens, `deep` = dark water and bubbles, `cut` = only no motion blur. `"s9:59"` = a jump inside a scene after picture 59 |
| `words`, `voice`, `sounds`, `sound` | caption times, voice file, folder with recordings, list of cues |
| `base` | an already finished film. Pictures nobody rendered again are taken from it |
| `samples` | how often every point is calculated. 1 is what the duck film uses. With a graphics card 16 may cost little and gives calmer edges and softer shadows: `speed` shows both side by side with their times. Decide before the first full picture and keep it for the whole film. Repairs of the duck film stay at 1 |
| `end_dark` | the last five pictures go dark, for a loop that starts again |

Pictures are counted from 1, in the film and in each scene. 30 pictures are one second.

## 2. The voice comes first
The voice decides how long every scene is, so record it before building. House voice and settings: [what-the-user-taught.md](what-the-user-taught.md), section 6. One recording for the whole script.
- Never repeat a generation because it seems slow: it costs again. Ask for its status.
- No ElevenLabs in this session? Say so, and let the user record it in their account with the same settings. A draft can be made without a voice.
- `words script.txt` listens to the voice file (package `faster-whisper`, ask before installing) and writes `words.json`: the spelling of the script, the time of the voice. With a transcript that has a time for every word, for example from ElevenLabs: `words transcript.json script.txt`. It names every place where script and voice differ: listen there. On the duck voice the times were 0.04 seconds from the ones in the finished film on average.
- Then cut the script into scenes at natural swings (1 to 18 seconds each) and write `pictures` and `note` into `film.json`. A scene ends where the camera may swing, not in the middle of an action.

## 3. The scene programs
Copy the nearest existing scene and change it. `story3d.py parts` lists every building block with one line of explanation, `parts hand` only those about hands.

| Need | Look at |
|---|---|
| Outdoors on concrete, two people, hands on hips, a shout | `blender/ducks/s1.py` |
| Pounding on a door, both fists, shouting | `s2.py` |
| Ship, storm, simulated wave | `s3.py` (needs a simulation first: `storm.py`, `water/`) |
| Inside a room, boxes, a jet of water, things in the hands | `s4.py` |
| Under water, up through the surface, thousands of things | `s6.py` |
| Swimming, rope, climbing | `s7.py` |
| An animal with a body that bends, jaws, fear, swimming away | `s8.py` |
| Building: pulling, lifting, tying, sitting | `s9.py` |
| A harbor, someone hidden in a can, two faces | `s10.py` |
| Forest, huts, tents, tank, a guard with a moustache | `blender/checkpoint/` (older, for another film: read its README first and test one picture) |

The order inside a scene program, and why:
1. **Set** first: nothing may be placed by guessing later.
2. **Things that move by themselves** (wave, animal, rope, box): they get a path.
3. **People**: `perform(person, beats, fix=...)`. A beat is (first picture, last picture, list of (picture, how many pictures the move takes, pose), place). Poses are written with `PO(...)`, faces with `FC["scream"]`. `fix(pose, picture)` puts a hand on a real thing, so the hand follows the thing and never the other way round.
4. **Camera**: `fly(...)` with `spline(KEYS, f)`. One way through the scene that never stops for long. The first and last pictures already move in the direction of the join.
5. **Light and air**: `sky`, `sun`, `wrap_up`. Numbers in [look-and-camera.md](look-and-camera.md).

- New surface (snow, sand, asphalt, brick)? Paint it in `surfaces.py` first. A flat colour is never finished.
- New topic, new objects: build them with `models.Bld` from real parts in metres, look at them alone with `show.py`, only then put them in the set.
- Test small: `stills s3:1,30,60 --size 540x960 --arg cloth=0`. The clothes cost most of the building time.
- Two scenes show the same place? Put the shared set into one file both import, otherwise it changes at the join.

## 4. The rough draft
`draft` makes a small, choppy version of the whole film with voice, sounds and captions. It leaves out the clothes and most pictures, so it is quick.
Send it with these words: what it is (rough, jerky, stiff shirts, hard cuts where the finished film will swing), what to look at (story, order, what people do, speed, camera), and that hands, water and surfaces come later. Then wait for the answer. Say which of their points changes how much.
Repeat only the scenes that changed: `draft s4 s8`. Everything else in the draft stays.

## 5. Checks before the long render
- Every scene: `stills` with one picture every 12 to 14, width 540 or more. Go through **every** row of section 2 in [detail-and-checks.md](detail-and-checks.md).
- `hands`: broken wrists, arms through the body, sudden jumps, measured in every picture. Fix the pose, never the limit.
- `clothes`: trousers through the shirt, skin through the collar.
- Everywhere somebody touches, holds or passes something: `stills s4:200-212 --crop .3,.4,.7,.6 --width 640`.
- One mistake found means looking for the same one in all scenes.

## 6. The long render
- Tell the user the hours as a clock time ("finished at about 21:00"), from `speed` or from `status`.
- `render` continues where it stopped, also after a crash or a switched-off computer. Every picture is saved at once. Start it in the background and look at the first ten pictures of every scene.
- Free space: 30 GB for a one-minute film. Switch off sleep mode for the night, with the user's yes.
- No extra wishes of your own once it runs. Put ideas into the next film.

## 7. Sound
- `sound.py` is the list of cues. Its tools are explained at the top of `scripts/soundkit.py`, a full example is `blender/ducks/sound.py`.
- Recordings go into the `sounds` folder. Sources: the 28 of the duck film (table in `blender/ducks/README.md`), new ones from ElevenLabs sound effects or a free library. Say what the licence allows before the channel earns money with it.
- First the picture, then the cue: open the sheet, read off the picture where the fist lands, write that number.

## 8. The finished file
- `film` builds only the stretches that changed and then writes the file the user can post (1080x1920, at most 16 Mb/s, -14 LUFS).
- `check` measures length, size, repeated pictures, jumps, loudness and silence. It cannot see a wrong hand: look at every contact once more, 540 wide.
- Play it once from start to end in a real player before sending it.
- Deliver: the file, what is still not perfect (say it first), title, pinned comment, and that single moments can be fixed by naming the second.

## Traps
- **Blender stops with "memory"**: harmless, `render` starts again by itself. Three stops at the same picture are a real error: the log is in `work/logs/`.
- **The same scene looks different after a change you did not make**: an old cache. `work/cache/<scene>` can be deleted, it is calculated again.
- **See-through things look like gravel**: `props.blend(material)`, see detail-and-checks, section 6.
- **A sheet of water casts a shadow** and one picture takes a minute: `visible_shadow = False`.
- **Windows**: paths with Russian letters work. If a path is longer than 250 characters, put the project nearer to the drive letter.
