# What the user taught us, in their words

Every correction from the first videos. Each one is a rule for **all** later videos, not only for the scene it was said about.
Read this before writing a script and again before the first test picture. When the user corrects something new, add a row in the same turn.

## 1. Story and script
| The user said | Rule |
|---|---|
| "where did the fish come from? Same about captain" | Every person, animal, tool and food has a source that is seen first or naturally lives there. Make the source table before showing the script |
| "let's make it more step by step, you often skip the actions too quick ... you just made a hook and already grill with a fish without even catching it" | Need, make it, use it, result. One action per picture. Too long? Drop a whole problem, never a step |
| "Make the script more realistic but still keep its initial plot twists" | Fix the logic, keep the twists |
| "i want an island to be big" / "why river, let's do ocean" | Big places. The big sea, not a small river |
| "the rival is rather weather or some nature factors rather than a human" | For survival stories nature attacks, one different way each time. He builds, it breaks, he builds better |
| "let's make a build up where he makes his way through different stages of his self built house" | The story climbs in stages. Every stage is bigger than the last one and is built out of what went wrong before |
| "you got stuck somewhere" / "your car flew off a bridge straight into the river" | Their favourite kind of topic: "you" are suddenly stuck in a mad place, with a twist (stuck in a container, and the cargo is rubber ducks) |
| "when he drifts for 3 days he seems not to be exhausted at all, make the duration smaller, don't make him tired, it will ruin the end" | The time in the story fits how he looks. Shorten the time, do not make him look bad |
| "explain what his friend is doing in the beginning, I don't quite understand" | Everybody in the picture does something a stranger understands without sound. If it needs an explanation, show it differently |
| "the opening shows friend counting looking at the container where our character hides" / "Show him counting" | Check what every person can see and know. The seeker counts with his back to the hiding place, the numbers are readable, and one picture shows both |
| "i like the first version better, let's keep it but fix mistakes" (after "Make a stronger opening") | The story starts at once. No extra opening in front of a version they like. Keep what works and repair it |

## 2. Picture
| The user said | Rule |
|---|---|
| "analyze every detail, every shadow, light and texture ... replicate this style as close as you possibly can" | Light, shadow and colour values are measured, not guessed: `blender/STYLE-CARD.md` and [look-and-camera.md](look-and-camera.md) |
| "learn how to make detailed textures instantly without me pointing it out to you" | Parts, seams, wear, print and layers from the first version on ([detail-and-checks.md](detail-and-checks.md), section 1) |
| "Add more details to the ship" / "i want it to be a little bit more detailed" (shark) | Big things that stay long in the picture get the most work: the ship, the animal, the vehicle |
| "you got a roof sitting incorrectly on the watching tower in the background, also you can add more details to the trees" | The background is checked like the front: roofs sit on their posts, nothing hovers, trees have real branches, leaves and bark |
| "improve the overall quality of the characters" / "Fix the characters" | Real people (`blender/checkpoint/human.py`, `cast.py`, `looks.py`, `cloth.py`): skin, hair in strands, cloth with folds, fingers, a face that moves. Never the first clay dolls again |
| "the hole in a container is too big and the duck doesn't seem to block it" / "make the wave and splashes, also when character blocks the water spray with duck" | Sizes fit, and the effect is visible: the plug is wider than the hole, and the water really stops |
| "Make the wave physics more realistic and make collision between wave and ship more realistic and detailed" | Water that hits something is simulated against the moving thing. Never a shape that only moves |
| no slow motion on payoffs | Payoffs run at full speed |

## 3. Bodies and movement
| The user said | Rule |
|---|---|
| "instead of knuckles he bangs with his fingers" / "not with knuckles themselves but with a side of knuckle" | Pounding for help = the SIDE of the fist, little finger edge, really touching |
| "fix these type of mistakes throughout the whole video if there are more" | One mistake found = look for the same mistake in every scene and on every person |
| "fix the way he holds ducks when he is in container, it seems like ducks float" | Fingers close around the real shape. The hands follow the object, and there is no gap |
| "sometimes his hands seem to be moving unrealistic, almost like breaking" | Measure wrists, elbows and turns in every picture (`joints.py`). Never judge it by eye alone |
| "for some reason it jumps on the water instead of swimming away" (shark) | Animals leave the way they move in nature: turn, swim, wake, sink, gone |

Found by ourselves in the same video, same kind of mistake: he walked through the hammock, the rope ended in the air, the king duck floated behind his head, the shark's chin hovered above the sea, arms went through legs, trousers showed through the shirt. All of them are rows in [detail-and-checks.md](detail-and-checks.md), section 2.

## 4. Sound
| The user said | Rule |
|---|---|
| "this strange noise like a broken tv" | No generated noise, ever. Recorded sounds only |
| "make each sound as relevant as you can and as realistic as you can" | Every sound has a cause in the picture and starts on that exact picture |
| "Why is there no sound after 54th second?" | Check the finished file to the last second and play it once in a real player. At most 16 Mb/s |

## 5. Working together
| The user said | Rule |
|---|---|
| "If it's ass it's ass, don't lie" | The honest verdict first, also about our own work |
| "Before fixing the problem, explain" | When they ask why something is the way it is, answer that first, then fix |
| "how come that it's been already like 5-7 hours?" / "so now you are basically fixing your own mistakes along the way?" | Find the mistakes BEFORE the long render. Small, choppy draft of the whole video first, the user corrects it, all scenes pass the checks, only then the long render |
| "just keep on rendering, fixing mistakes along the way" / "send me the full video when it's done" | Once they said yes: no more questions, no extra ideas, fix what is broken, send the finished file itself |
| "keep the ability for me to improve and fix the video details" / "I want to be able to tweak it if there is something to fix in the video" | They name a second and say what is wrong, nothing more. Only those pictures are rendered again, by [fixing.md](fixing.md). Say which seconds change and how long it takes |
| "make sure my next video will be rendered on my pc, not on cloud pc" | See `CLAUDE.md`. In a cloud session, say so before any long render |
| "Right now I speak to you through phone" | Short, plain English, times as a clock time, no technical words |

## 6. House settings (the duck film, the version they liked)
| | |
|---|---|
| Picture | 1080x1920, 30 pictures per second, motion blur added afterwards, one camera, joins hidden in whip pans, foam or dark water |
| Length | 73 s, 280 words, about 230 words per minute |
| Voice | ElevenLabs "Liam", `TX3LPaxmHKxFdv7VOQHJ`, model `eleven_v4`, the text starts with `[excited, fast playful storytelling]`. One recording for the whole script. Never repeat a generation as a retry, it costs again |
| Captions | one word at a time, as spoken, white Poppins Bold 76 px with a soft dark edge, pops in from 112% in 0.1 s, at 70% of the height so the action stays free |
| Loudness | -14 LUFS, peaks below -1.2 dB, effects lowered under the voice |
| File | H.264, at most 16 Mb/s, AAC 192k, sound exactly as long as the picture |
| Hero | the boy: brown hair, red shirt with a white band, blue trousers, yellow and white shoes. Same look in every video |
| Tools | `scripts/story3d.py` of this skill: draft, render, repair of single moments, film, all checks |
| Title | keeps the twist a surprise, only the emoji hints at it |
