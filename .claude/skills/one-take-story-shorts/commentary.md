# The commentary: how he talks

From ten word-for-word transcripts (2,320 words). Four were transcribed twice, by the claude-transcribe plugin and by YouTube, and differed in about ten small places.
Delivery numbers come from those four videos. Music plays under the voice, so pitch is approximate.

## How it is written
| Habit | Measured | Do this |
|---|---|---|
| Talks to you, about you | "you" or "your" is 6 to 13% of all words | You are the hero. Never "I", "we" or "this kid" |
| Always now | three past verbs in ten scripts, all for something older ("the room he stole") | "He smashes it", never "he smashed it" |
| Baby words | 72 to 82% of words have one syllable, 1 to 6% have three or more | If a six-year-old would ask what it means, change it |
| Starts in the middle | first word at 0.00 s, no greeting, no question, no "wait for it" | First line = the unfair thing happening |
| Only two hinges | most sentences start with BUT or SO | No "then", "meanwhile", "suddenly", "after that" |
| Cause, action, result in one breath | 15 to 20 words per sentence in "becomes", 10 to 18 in "hide" | One sentence = one shot that changes twice |
| Says what you see | no thoughts, no lessons, no explanations | If the camera cannot show it, cut it |

## The five sentence engines
1. **The tail.** Build first, then an -ing verb shows what it does to people: "..., letting everyone zipline past his window". One to three per script. Verbs he likes: letting, launching, leaving, turning, washing.
2. **So X that Y.** A feeling or a size becomes a physical event: "so tall that he can see everything". About one per script, usually where the rival snaps.
3. **The shopping list.** Three things, each sillier than the last, no explanation: "a pizza oven, a hot tub and a cannon that shoots pillows".
4. **The double insult.** You fall AND someone enjoys it: "... while the whole base films you".
5. **The flat short line.** After long sentences, one tiny one: "He's laughing while you sit in the mud." Once or twice, before the biggest build or at the very end.

## Why it is funny
- **Childish logic, serious voice.** Adults obey it: whoever cries loudest gets a mansion. Never wink, never say that it is crazy.
- **Exact silly things** beat adjectives. "A cannon that shoots pillows", not "an amazing cannon". In ten scripts "crazy" appears three times and "insane" or "amazing" never.
- **Bodies, not words:** face first, into mud, trash or water. No insults, no jokes that need explaining.
- **The last line is cruel and calm.** Five of seven build stories open the ending with "Now". Best version: he gets exactly what you had at the start. Then the video stops.
- Comparisons ("like a straw") are rare: three in ten scripts. One per script is plenty.

## How it is spoken
| | Measured | For our voiceover |
|---|---|---|
| Speed | 210 to 235 words per minute, steady: every 10 seconds stays between 186 and 252 | Aim at 215 to 230. Do not slow down for the payoff |
| Gaps between words | about 0.01 s | None. Cut breaths out |
| Gap before BUT and SO | 0.06 to 0.21 s | 0.1 to 0.2 s. This is the only pause |
| Longest gap in a whole video | 0.26 to 0.48 s | Never over 0.4 s |
| Voice fills | 91 to 97% of the video | At least 90% |
| Pitch | about 230 to 240 Hz in "becomes", about 165 Hz in "hide" | Light and young for "becomes", deeper for "hide" |
| Melody | swings about 14 to 16 semitones | Lively. A flat reading kills it |
| End | the last word lands 0 to 0.5 s before the video ends. Both hideout videos even stop in the middle of the last word, so the replay starts at once | No outro, no "follow for more" |

**Our own preview voice compared:** 258 words per minute, 81% filled, 0.23 to 0.26 s before BUT and SO. So ours rushed the words and then waited. Next time: slower words, shorter gaps.
Use a voice we are allowed to use. Do not clone his.

## Turn a boring line into his line
| Boring | His way |
|---|---|
| Your base was destroyed by the rain. | But it starts raining and the box melts on your head. |
| You decide to build something better. | So you stack a thousand sandbags into a giant bunker. |
| The guard is really angry and jealous. | But he gets so mad that he drives his tank through your fence. |
| Everyone thinks your base is amazing. | Even his own cook climbs over the fence. |
| In the end he learned his lesson. | So you give him your old cardboard box. And it starts raining. |

(All examples above are ours, apart from the short patterns.)

## New transcripts
`"$HOME"/.claude/plugins/cache/alicicek-marketplace/claude-transcribe/*/bin/transcribe-url video.mp4` prints the path of the text. On a new cloud machine run `bash tools/setup_claude_transcribe.sh` first.
For the timing of every word: `python3 tools/whisper_cli.py video.mp4 --output_format json --output_dir out`.
