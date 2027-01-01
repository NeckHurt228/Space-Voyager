---
name: one-take-story-shorts
description: Writes and plans 3D story Shorts in the style of the Davee3D channel, for any topic the user gives. Two formats, "How X becomes Y" (rival, escalation, revenge) and "How to hide from X" (cutaway hideout), with beat-by-beat word budgets, camera, captions, look and a script checker. Use when the user gives a topic for a 3D animated Short, asks for a script, title or shot plan in this style, or mentions Davee, "becomes" videos or hideout videos.
---

# One-take 3D story Shorts

Input: a topic. Output: title, checked script, shot plan, then (after the user's yes) the render with `blender/checkpoint/`.
Numbers and what was *not* verified: `evidence.md`. Camera, captions and look: `look-and-camera.md`. A finished example: `example-army-base.md`.
**Read first:** [what-the-user-taught.md](what-the-user-taught.md): every correction the user ever gave, as rules, plus the house settings (voice, captions, file).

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
4. **Check it:** `python3 tools/story_check.py script.txt` (add `--format hide` for hideouts). Fix every FAIL. A WARN needs a reason.
   **Source check, the user insists on it:** list every person, animal, tool and food in the script and write down where it comes from. It must be shown earlier, be bent out of something you already have, or naturally live there. Nobody and nothing appears just because the story needs it. Example table: `stories/shipwreck-storm.md`.
   **Step check, the user insists on this too:** never jump from a tool to its result. Every problem goes need, make it, use it, result (hook, vine, worm, wait, bite, pull out, cook). One action per picture. If the steps do not fit in 275 words, drop a whole problem instead of skipping steps.
5. **Title:** `How A [worthless thing] Becomes A [huge thing]` plus one emoji. Both nouns must be things a child can picture.
6. **Shot plan:** one row per 1.5 to 2 seconds: words / what appears / where the camera flies next. Draw the set as one map first, so the camera can get from each beat to the next.
7. Show the user title + script + plan. **Render only after a yes.** Say what it costs in hours.

## Rules
- Copy the structure, never their sentences, characters, builds in the same order, logo or watermark.
- Our hero is the boy in the red shirt with the white band, and our rival can be the moustache guard. They are ours.
- The rival is mean to *you*, never about looks, origin or body. Nobody gets hurt: people land in mud, water, trash or snow.
- Follow the user's standing rules in `CLAUDE.md`: brutal honesty, 1080x1920 or higher, no slow motion on payoffs.
- **Detail without being asked.** Every model, hand, contact and sound goes through [detail-and-checks.md](detail-and-checks.md) before the first full render. The user should never have to point at a flat surface or a wrong hand.
- Never promise views. The same channel had a 9.2M video and a 67K video a few weeks apart.
