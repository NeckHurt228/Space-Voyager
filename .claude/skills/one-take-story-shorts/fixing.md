# Fixing something in a finished (or half finished) film

The user says what is wrong in their own words, usually with a second: "at 0:23 the hand looks weird". They never have to know scenes, picture numbers or files. One wrong hand must not cost a new render of the whole film.

## The loop
1. **Find it.** `where 0:23` says the scene, the picture, the spoken words and the program, and makes a sheet of the pictures around it. Look at the sheet. No second given? Find it by the words or the action, and tell them which moment you mean.
2. **Understand it.** Say in one sentence what is really wrong ("the fist stops 4 cm in front of the door"). Something they ask "why" about gets an answer first, then a repair.
3. **Look for its family.** The same mistake in other scenes, on other people? Repair all of them at once.
4. **Change the scene program.** Change as little as possible: one pose, one path, one size. Keep the numbers of the pictures, otherwise voice and captions no longer fit.
5. **Test.** `stills s4:300,306,312 --crop .3,.4,.7,.6` shows old and new side by side. People moved? `hands s4`. Repeat until it is right from the front *and* in motion.
6. **Say what it costs, then do it.** `fix s4:296-330` renders only these pictures in full quality and compares the pictures beside them with the film. Under 9 they are the same, 9 to 15 nearly the same (it says where to look), above that it refuses, because there would be a jump: take the wider range it names.
7. **Put it together.** `film`, then `check`. Only the changed stretch is built again. The version before stays as `<name>-before.mp4`.
8. **Look** at the repaired seconds in the finished film once more, then send the whole film and name the seconds that changed.
9. **Write it down.** A new kind of correction becomes a row in [what-the-user-taught.md](what-the-user-taught.md), and a check in [detail-and-checks.md](detail-and-checks.md) if it can be looked for. Same turn.

"I liked it better before": `undo s4:296-330`, then `film`. This brings the pictures back. Change the program back too, with git.

## How far does a change reach?
| Changed | Render again |
|---|---|
| a pose, a hand, a face | from the picture where that move starts to where the next pose is reached, often 15 to 60 pictures |
| something about the shirt or trousers | the whole scene: cloth remembers everything that happened before |
| the path of a thing that leaves rings, foam or drops | from the change to the end of the scene |
| the camera | every picture on which it differs |
| light, sky, a surface | the whole scene, and every scene that shows the same place |
| a model (ship, duck, shark) | every scene in which it is visible. Ask whether the user wants that for the hours it costs |
| a caption | nothing: change `words.json`, then `film` |
| a sound, its loudness or moment | nothing: change `sound.py`, then `film` |
| one spoken line | record that line alone with the same voice. Same length? Put it into the voice file. Longer or shorter? The scene needs more or fewer pictures, and every later caption and sound moves: tell the user first |
| length or order of a scene | the scene, plus all times after it |

Joins hide three pictures on each side. A change that ends inside a join does not have to match.

## Repairing a film that was rendered somewhere else
The finished file is enough. Put its name into `"base"` of `film.json` and the file into the work folder: every picture nobody rendered again is taken from it, as it is. That is how the duck film gets repaired on the user's own computer:

1. Put these into `work/duck-raft/` at the top of the project: `duck-raft-full-v3e.mp4`, and the unzipped `voice` and `sounds` folders (the zip sent with the film).
2. `story3d.py status --film blender/ducks` must say that every picture is there.
3. Then the loop above, with `--film blender/ducks`.

| Limit | Why |
|---|---|
| Scene s3 (the wave, 0:08 to 0:13) | its water is a saved simulation of 6.4 GB that only existed on the cloud machine. Calculate it first with `blender/ducks/storm.py` (needs a C++ compiler). Captions and sounds of s3 can be changed without it, its pictures cannot. Say so honestly when they want the wave changed |
| A repair beside untouched pictures of a finished file | the finished file is compressed, the new pictures are not. The difference is too small to see, `fix` measures it every time |
| The start of the duck film, s1:1-54 (0:00 to 0:01.8) | the hammock got its knots after this was rendered, so the program is a little better than the film there. A repair in this stretch takes all of s1:1-54 |
| Another graphics card | light edges and hair can differ a little. `fix` shows before and after in one sheet: look at it before `film` |

## Small things worth knowing
- Several repairs: do all `fix` calls first, `film` once at the end. The first `film` builds every stretch (4 minutes on the cloud machine), after that only the changed ones (half a minute).
- `where` and `stills` accept `0:23`, `23.5`, `g690` (picture of the whole film) and `s4:300`. `--step 1` shows every single picture.
- The jump is behind a whip or foam anyway: `fix ... --anyway`.
- A wish without a place ("make it better", "more realistic"): show the three worst places you see yourself, with pictures, and ask which one first.
