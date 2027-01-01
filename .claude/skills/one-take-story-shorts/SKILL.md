---
name: one-take-story-shorts
description: Makes 3D animated story Shorts with Blender in the user's Davee3D-like style, from a bare topic to the finished 1080x1920 file with voice, captions and sound, and repairs single moments afterwards. Use it whenever the user gives a topic, title or idea for a 3D Short, asks for a script, storyboard, draft or render, says things like "make the next video", "becomes" or "how to hide" videos, "you got stuck in ...", or mentions Davee. Use it just as much when they want something changed in a 3D video that already exists ("at 0:23 the hand looks weird", "fix the shark", "make the wave bigger", "the sound is off"), also for the duck raft film.
---

# One-take 3D story Shorts

From a topic to a finished Short, and back into it for every correction.

## Which way in?
| The user ... | Go to |
|---|---|
| gives a topic or wants a script, title, ideas | Part 1 below |
| has said yes to a script, or wants a draft, render, video | Part 2 below, details in [making-the-film.md](making-the-film.md) |
| wants something changed in a video that exists | [fixing.md](fixing.md). Do not start over: one wrong hand costs minutes, a new render costs hours |

**Read first, every time:** [what-the-user-taught.md](what-the-user-taught.md): every correction the user ever gave, as rules, plus the house settings (voice, captions, file). They should never have to say something twice, so a new correction gets its own row there in the same turn.

| Other file | What for |
|---|---|
| [commentary.md](commentary.md) | how the voice talks, before writing a script |
| [look-and-camera.md](look-and-camera.md) | light, colours, camera, captions in numbers |
| [detail-and-checks.md](detail-and-checks.md) | what makes a model detailed, and every mistake to look for before a long render |
| `evidence.md` | where the numbers come from and what was *not* verified |
| `example-army-base.md` | a finished script with shot plan |
| `scripts/story3d.py` | the one command for everything mechanical, `--help` lists it |

Paths like `blender/ducks`, `tools/` and `stories/` mean the project this skill belongs to. Used without that project, the same files lie in this skill's `engine/` folder (`engine/ducks`, `engine/tools`, `engine/stories`).

# Part 1: from the topic to a script the user says yes to

## The five things that make this style
1. **One camera, zero cuts.** The camera flies through one set for the whole minute. Everything built stays standing behind the later builds.
2. **BUT / SO on repeat.** Every BUT is an attack by the same rival. Every SO is your bigger answer.
3. **"You" are the hero, in the present tense.** One viewer, one rival, one crowd that changes sides.
4. **A worthless object becomes something absurdly big**, and that object (or the first humiliation) comes back in the last line.
5. **Something new on screen about every second**, always the thing the voice is naming.

## Pick the format
| | "How X becomes Y" | "How to hide from X" |
|---|---|---|
| Channel record | All six measured are above 1M | First three 2 to 6M, next three below 170K |
| Set | Wide outdoor world, crowd, many big builds | One cutaway: room on top, hole below |
| Work for us | Heavy | Light |
| Use it when | Default. The topic has a rival and something to build | The topic has a scary enemy and a silly hiding place |

Tell the user this trade-off honestly. On Davee3D the hideouts lost views with almost every upload, but on other channels they did very well in December 2026 (26.5M, 4.8M, 3.3M, 2.1M, 1.5M, see `stories/topics.md`). But two channels that only make "how to hide in X" have a median of 9K and 28K with one hit each, so a hideout alone is a lottery ticket. Breaking a rule under a teacher's or parent's nose repeats far better (9 of 12 over 1M). Numbers: `stories/channel-idea.md`.

## Format 1: "How X Becomes Y" (200 to 275 words, 59 to 73 s)
| Beat | Starts at (four timed videos) | Words | Job | Pattern |
|---|---|---|---|---|
| Hook | 0 s | 18 to 29 | A rival humiliates you in public, in the first picture | "Your [rival] [has the great thing], but he [throws you out] and everyone laughs at you." |
| SO 1 | 5 to 6 s | 9 to 23 | The sad home-made version from the worthless object | "So you [tape / fill / drag] a [object] and make your own [thing]." |
| BUT 1 | 8 to 11 s | 15 to 22 | It fails as slapstick. Mud, trash, water. They laugh again | "But [it breaks], and you land face first in [mess]." |
| SO 2 | 13 to 15 s | 17 to 26 | First real build, one size word, one fun feature. The crowd comes over | "So you build a giant [thing] with [feature], and everyone comes back." |
| BUT 2 | 18 to 21 s | 13 to 28 | The rival shows something bigger. The crowd runs back | "But he [gets / opens] a [bigger thing], and everyone runs back." |
| SO 3 | 22 to 29 s | 17 to 32 | Twice as big, with a list of three | "So you build one twice as big, with [A], [B] and [C]." |
| BUT 3 | 27 to 35 s | 12 to 24 | His third try, a new kind of thing | "But he cries even louder and gets [thing]." |
| SO 4 | 32 to 40 s | 20 to 25 | The sideways idea: above him, under him, around him | "So you build [thing] right over his head, where he can't reach it." |
| BUT 4 | 39 to 46 s | 14 to 24 | Jealousy. He destroys everything with one tool | "But he gets so jealous that he [smashes it], and everything comes crashing down." |
| SO 5 | 43 to 50 s | 20 to 38 | Ten times bigger, list of three, payoff line | "So you rebuild it ten times bigger with [A], [B] and [C], turning your [object] into [Y]." |
| Backfire | 51 to 59 s | 12 to 21 | He repeats the same attack and it hits him | "He [swings] again, but it falls the wrong way and crushes his own [thing]." |
| Last line | 57 to 62 s | 6 to 24 | He ends up in your place, best of all in YOUR worthless object | "Now [he] is stuck in your old [object]." |

## Format 3: "You are suddenly stuck in ..." (about 280 words, 70 to 75 s)
The user's favourite, and the format of our first finished film (`stories/duck-raft.md`). Nature is the rival, and it attacks in a new way each time. Ideas: `stories/stuck-ideas.md`.
| Beat | Starts at | Job | In the duck film |
|---|---|---|---|
| Hook | 0 s | an everyday silly thing goes wrong in one breath | you fall asleep in a container and wake up in the ocean |
| SO 1, BUT 1 | 5 s, 8 s | the obvious try, then something far bigger | bang on the door, a giant wave |
| The silly find | 13 to 24 s | a new problem, and the only thing around is ridiculous | a hole, every box is full of rubber ducks, one fits |
| BUT 2, SO 2 | 25 s, 31 s | worst moment, and the silly thing saves you | the container sinks, a box of ducks shoots you up |
| BUT 3, SO 3 | 35 s, 39 s | you lose it, you build something out of it, step by step | ducks drift apart, net, circle, duck island |
| BUT 4 | 45 s | a living enemy, beaten by the silly thing | the shark and forty screaming ducks |
| SO 4 | 52 s | the biggest build, then the list of three | sail, duck bed, duck throne |
| Back home | 62 s | luck brings you back to the first place | the harbor, your friend still looks for you |
| Last line | 69 s | the first situation again, with somebody else in it | now he climbs into a container |

## Format 2: "How to Hide From X" (about 200 to 230 words, 51 to 60 s)
| Beat | Job | Pattern |
|---|---|---|
| Hook, 0 to 5 s | Silly hiding place plus a funny name for it | "If you hide in a [place] from [enemy], you have a [silly name]." |
| 4 to 5 rounds | Each attack is physical and different: stab, burn, listen, search. Each fix uses one cheap item | "But they [attack]. So you [cheap fix]." |
| The odd clue, about 37 to 46 s (two of three) | One thing that looks random turns out to be the trick | "And that [thing] is not there by mistake." |
| The search | Three places in quick succession, never yours | "They search the [A], the [B] and the [C], but nobody looks [here]." |
| Cosy ending | Two comforts and a cheeky animal, then the title said back | "Add a [thing], a [thing] and a [animal] who keeps [doing something rude]. You have built a secret [name]." |

On the last words the camera pulls back and shows the whole cutaway.

## Steps for a new topic
1. **Verdict first.** Say in one line whether the topic fits, and which format. A topic without a rival, an object or a visible build is weak: say so and offer the closest strong version.
2. **Fill this sheet:** worthless object / rival and why he is unfair / crowd / three rival builds / four of your builds / his weapon / how it backfires / where the object returns.
3. **Write it in his way of talking.** Read [commentary.md](commentary.md) first: "you", present tense, small words, cause and result in one breath, one flat short line.
4. **Check it:** `python3 tools/story_check.py script.txt` (add `--format hide` for hideouts, `--format stuck` for "you are stuck" stories). Fix every FAIL. A WARN needs a reason.
   **Source check, the user insists on it:** list every person, animal, tool and food in the script and write down where it comes from. It must be shown earlier, be bent out of something you already have, or naturally live there. Nobody and nothing appears just because the story needs it. Example table: `stories/shipwreck-storm.md`.
   **Step check, the user insists on this too:** never jump from a tool to its result. Every problem goes need, make it, use it, result (hook, vine, worm, wait, bite, pull out, cook). One action per picture. If the steps do not fit in 275 words, drop a whole problem instead of skipping steps.
5. **Title:** `How A [worthless thing] Becomes A [huge thing]` plus one emoji. Both nouns must be things a child can picture. Stuck stories: a warning that hides the twist ("Never Fall Asleep In A Shipping Container 🦆").
6. **Shot plan:** one row per 1.5 to 2 seconds: words / what appears / where the camera flies next. Draw the set as one map first, so the camera can get from each beat to the next.
7. Show the user title + script + plan. **Build and render only after a yes.** Say what it costs in hours, and say honestly what will be hard.

# Part 2: from the yes to the finished file
Commands and details: [making-the-film.md](making-the-film.md). The short version, in this order:
1. **Which computer?** `CLAUDE.md` says where films are rendered. Wrong place? Say so before any long work. First time there: `doctor`, ask before installing, `data`, `speed`, and tell the user the measured time.
2. **Voice** for the whole script in one recording, then `words`: it fixes how long every scene is.
3. **Scenes**, one program each, built from the finished ones (`parts` lists the building blocks). Detail from the first version on, small stills after every change.
4. **Rough draft** of the whole film with voice and captions: `draft`. Small, jerky, stiff shirts. Send it and **wait for the user's corrections**. This is the cheapest moment for them to change anything.
5. **All checks** in [detail-and-checks.md](detail-and-checks.md), for every scene, before the long render. This is where hours are won or lost.
6. **Long render**: `render`. It continues after every stop. Say when it will be finished.
7. **Sound, film, checks**: `sound`, `film`, `check`, then look at the contacts once more and play the file to the end.
8. **Deliver**: the file itself, first what is still not perfect, then title, pinned comment, and that they can simply name a second and say what is wrong with it.

# Part 3: corrections
"At 0:23 the hand looks weird" is all the user has to say. `where 0:23` finds the scene, the program is changed, `stills` shows old beside new, `fix s4:296-330` renders only those pictures and refuses a repair that would jump, `film` rebuilds only that stretch, `undo` takes it back. The whole loop with its limits: [fixing.md](fixing.md).

## Rules
- Copy the structure, never their sentences, characters, builds in the same order, logo or watermark.
- Our hero is the boy in the red shirt with the white band, and our rival can be the moustache guard. They are ours.
- The rival is mean to *you*, never about looks, origin or body. Nobody gets hurt: people land in mud, water, trash or snow.
- Follow the user's standing rules in `CLAUDE.md`: brutal honesty, 1080x1920 or higher, no slow motion on payoffs.
- **Detail without being asked.** Every model, hand, contact and sound goes through [detail-and-checks.md](detail-and-checks.md) before the first full render. The user should never have to point at a flat surface or a wrong hand.
- Never promise views. The same channel had a 9.2M video and a 67K video a few weeks apart.
