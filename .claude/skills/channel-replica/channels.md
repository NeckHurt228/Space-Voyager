# Channel specs (measured Dec 8, 2026)

Sources:
- the last ~50 Shorts per channel (titles, views, lengths) from vidIQ `channel_videos`
- the last 10 covers per channel (`vidiq_get_images`), with 3 at full 720×1280 resolution used for measurement
- 12 second-by-second vidIQ watches (`breakdowns.md`)

Pixel sizes are given for the 1080×1920 canvas.

**Trust order when sources disagree:** cover pixels beat the vidIQ text. The vidIQ write-ups for War Hub and one In Action
Crime video describe "white boxes with black text", but every one of their covers shows **white text on black boxes**.
The renderer follows the covers.

---

## UrgentPOVs (`UC9b1DMWI8jy9dGVn9kOayIA`)

**Numbers:** posts about once a day. Shorts run 7–28s, with a median of about 14s over the last 10.
- Recent hits: Drill Instructors TROLL Recruit 28.0M (18s), Steak Breakfast 27.8M, Really Bad Landing 18.0M (17s),
  He Thinks This is Warzone 17.3M, Army Vet CALLS OUT "Navy Seal" 17.2M, Stuck in a Tree 14.5M, Bored Soldiers
  Around a Campfire 13.1M, Deployed Life 11.2M, Classic Drill Sergeant Punishment 10.0M.
- Floor is about 46K–140K.
- Comedy and dialogue clips win. Pure spectacle (flybys, airdrops) does 0.4–5M.

**Frame**
- Full-frame 9:16 when the source is vertical (most are TikTok reposts).
- When the source is letterboxed: a sharp centre band of about 0.73 aspect with a blurred copy of the frame above and
  below (as in _Hu8Re6biW0).
- No grade, no header, no watermark.
- Punch-ins: a slow 1.3× push for the "watch this" stretch, and a fast 1.8× snap on the key moment.
- One slow-motion + 1.2× punch-in on a fumble (the tank-loader video). The user dislikes slow-mo, so skip that part.

**Caption boxes** (preset `urgentpovs`)

| Element | Font | Size | Colour | Box |
|---|---|---|---|---|
| Main line | Open Sans Regular | 81 (≈52% width for 18 chars) | white | black at ~69% opacity, tight |
| Action line `*…*` | Open Sans Italic | 81 | white | same |
| Role tag | Open Sans Regular | 47 | one colour per speaker | same box, sits directly on top |
| Reaction sub-line | Open Sans Italic | 40 | yellow `#E3E36B` (sometimes light grey) | same box, directly under |

- **Tag colours seen:** lavender `#C98BF7` (Drill Sergeant #1–4, Soldier #2), teal `#4FE3B8` (Random Soldier),
  red `#FF4D4D` (always `Narrator:`), cyan `#5AC8FA` (Loader, Sergeant), green `#6EE37A` (Soldier, Gunner),
  pink `#FF7AB6` (Sergeant), gold `#F2D14B` (Context, Recorder).
- **Positions vary per box.** The speaker's box sits mid-frame (y ≈ 900–1000). The reacting person's box sits
  higher, over their head (y ≈ 330–400). `Context:` sits lower (y ≈ 1200–1300). There are often 2 boxes at once.

**Caption grammar (verbatim examples)**
- **Spoken lines** are 1–4 words, about 1s each, in sentence case as heard: `Sit down!` → `There we go.` → `Woooo!`
  - Shouting in caps with a counter: `PHOTOSYNTHESIS! x2` → `PHOTOSYNTH-` → `PHOTOSYNTHESIS! x4`, `EVERYONE NEEDS TO RUN! x2`.
  - Cut-offs and censoring: `Get him the f-` / `out of my office.`, `LOOK AT HIS F- FEET!`, `To f- with him.`
  - Trailing two dots: `in my whole life..`, `because I got told..`
- **Tags** are role + number, and the numbering is inconsistent: `Drill Sergeant #1:`, `Soldier #2:`, `Soldier 3:`,
  `Random Soldier:`, `Recorder:`, `Uploader:`, `Lookout:`, `Everyone:`, `Paused Soldier:`, or a real name heard in
  the clip (`Banks:`).
- **Actions and reactions** are italic with asterisks, about 2–4 words: `*Giggles*`, `*Trying to not laugh..*`,
  `*Losing his bearing*`, `*Committed to the bit*`, `*Straining*`, `*Hasn't moved an inch*`, `*Dead weight*`,
  `*Drags him out*`, `*Paused mid-drag*`, `*Unpauses him*`, `*Still paused*`, `*Zero shame*`, `*Going with it*`,
  `*Standing by*`, `*Grabs a round*`, `*Loses grip*`, `*Laughing it off*`.
- **Reaction sub-lines** are the editor's aside, in round or square brackets. They appear under roughly a third of
  dialogue boxes: `(Committed!)`, `(Stutters)`, `(Won't stop)`, `(Genuinely curious!)`, `[His theory]`,
  `[It really is]`, `(Had enough)`, `[Not helping]`, `(Couldn't resist)`, `(Impressed)`, `(Loving it)`,
  `(Concerned)`, `(Genuinely impressed)`, `(Very strict)`, `(Trying not to get in trouble)`, `(Too fast!)`.
- **The `Context:` box** shows at seconds ~1–3 for 1–3s and sets up the rule or situation:
  `*Drill sergeants were bored*`, `*Punished for talking in formation*`, `*Playing the pause challenge*`,
  `*Inside an M1 Abrams*`, `*120mm tank round, 40-50 lbs*`. One can return near the end as the "why":
  `*Knows how close that was..*`.
- **The payoff word** can drop the box entirely: `*FUMBLES ROUND*` in red, extra bold, uppercase, with a black
  outline, near the top, for 1s.
- **The end CTA** is comment bait in the uploader's voice: `Uploader:` `*Would you have sat in it?*` for the last 2s.

**Narrator:** one TTS line per video in about half of them. It's a TikTok/CapCut-style male TTS or a deep AI
"documentary" voice, captioned in 2–4 word chunks under a red `Narrator:` tag. Placement varies:
- before the payoff as setup: `This loader was about to make an unexpected mistake.` (2–4s of 11.5s)
- mid-video as a question: `Why do drill sergeants make them do this?` (5–7s of 14s)
- early as an attitude line: `The best thing to do is just play along.` (3–5s of 14.5s)
- after the payoff as the "why": `It's moments like this that make the Army look fun..` (11.5–14.5s of 18.5s)

**Audio:** original audio, usually with no music. Occasionally there's a low suspense drone under the narrator, plus a
bass hit on the payoff.

**Structure:**
- Starts mid-action at 0.0s with no setup trim.
- One continuous take is common, with no cuts. The captions supply all the pace.
- Payoff at 50–80% of the runtime.
- Hard cut on the reaction or mid-sentence. No outro.

**Title:** `<Setup, Title Case, one word CAPS>! <emoji> (TT: @creator)`
- Emoji by type: 😂 comedy, 😳 danger, 😭 absurd, 🤣 wholesome-funny.
- Examples: `When Drill Sergeants Get BORED! 😂 (TT: @mvodaniel)`, `Caught By The DUTY! 😳`,
  `Classic Drill Sergeant Punishment! 😂`, `What Is This Doctor Doing? 😭`, `Pause Challenge In The Army! 😂`.

---

## In Action Crime (`UCHdFfB5jSPJs16Tep1OCqQA`)

**Numbers:**
- **Airsoft era, Sep–Oct 2026:** 6–13s "When…" clips at 5–50K, with one 15.2M outlier
  (When You Forgot To Bring a Gun).
- **Aviation era, from Nov 27, 2026:** posts daily at about 18:30–19:00 UTC, 13–37s long.
  - Recent results: Pilot Cockpit Canopy Opens Mid Flight 13.6M (24s), What Fighter Jet Pilots Talk About 10.1M
    (37s), Rookie Almost K!lled Professional Pilot 9.4M (13s), Student Accidentally Opened Plane Door 8.3M (26s).
  - Floor is about 20–200K.

**Frame**
- A centre band of about **1.03 aspect**: the 16:9 source is cropped nearly square, filling 1080 wide × ~1047 tall,
  centred.
- A heavily blurred copy of the frame fills above and below.
- No grade, no header, no watermark.
- Compiled clips use hard jump cuts every ~1.5–3.5s. Dialogue clips are one take.

**Caption boxes** (preset `inactioncrime`)

| Element | Font | Size | Colour | Box |
|---|---|---|---|---|
| Main line | Arial-like (Liberation Sans) Regular | 79 (≈52% width) | white | solid black |
| Role tag | same | 52 | lime `#5CE02A` (people), cyan `#36C5F0` (instructor, boom operator), red `#FF3B30` (objects: canopy, door, plane), yellow `#FFD60A` (engine), magenta `#FF4FD8` (stewardess) | solid black, on top |
| State sub-line | same | 46 | yellow `#FFE14D` | solid black, under |

Default position: the main box's top edge is at y ≈ 1120, which is the lower part of the band. A second box for a
second person goes higher (y ≈ 600–700).

**Caption grammar**
- **Every visible action is narrated** in lowercase present progressive with asterisks, one every 1–2s, even with no
  speech: `*closing the canopy*` → `*locks the canopy*` → `*preparing for takeoff*` → `*picking up speed*` →
  `*taking off*` → `*flying sideways*` → `*opens mid-air*` → `*glass shatters*` → `*reaches to close it*` →
  `*starts panicking*` → `*turning back*` → `*preparing for landing*` → `*landing*` → `*slowing down*`.
  Grammar slips stay in: `*preparing to landing*`.
- **Tags are lowercase roles, and objects get tags too:** `pilot:`, `student pilot:`, `professional pilot:`,
  `instructor:`, `boom operator:`, `door:`, `canopy:`, `engine:`, `plane:`. Some are capitalised: `Man:`,
  `Stewardess:`.
- **The yellow sub-line** gives the inner state or a foreshadow: `*didn't lock it properly*`,
  `*unaware what's coming*`, `*stunned*`, `*mid training*`, `*sensors are going crazy*`, `*shaken up*`,
  `*still processing...*`, `*plane crash*`, `*fearing the worst*`, `*slows down*`.
- **Dialogue** is lowercase chunks of 1–4 words, 1s each (`come to our room` → `or whatever afterwards` →
  `I bought a box of them` → `from Chick-fil-A`). Swears are censored with `*`: `Holy f*ck! (X2)`.
- **At the payoff,** a boxless white word with a black outline sits at the top: `*shocked*`.

**Audio:** original audio plus a low-volume suspense bed on incident clips. No narrator, no meme SFX.

**Title:** a plain news headline in Title Case, past tense, no emoji, no credit. Censoring uses `!`.
Examples: `Pilot Cockpit Canopy Opens Mid Flight`, `Rookie Almost K!lled Professional Pilot`,
`What Fighter Jet Pilots Talk About In Free Time`. Airsoft-era titles started with "When": `When Enemy Walks Right Into It`.

---

## War Hub (`UC6_RAeSUycjlCaZi6CQEiiw`)

**Numbers:** posts daily at about 18:00 UTC, 6–28s long.
- Most videos get 5K–120K. A few hits: Even Drill Sergeant Started To Laugh 10.9M, Strange Reaction To Taser
  Training 8.7M, The Worst Mistake A Trainee Can Make 3.9M.
- **It reposts the clips UrgentPOVs already used**, 1–4 weeks later, and does far worse on the same footage:

| Clip | UrgentPOVs | War Hub |
|---|---|---|
| Deployed life rant | 11.2M | 882K |
| Bored soldiers at campfire | 13.1M | 12K |
| Drill sergeant "mimimi" | 5.9M | 70 (day 1) |
| Fake Navy SEAL callout | 17.2M | 44K |

  This is confounded by who posted first and by channel size, but it's the best evidence available that
  UrgentPOVs' style is worth copying over War Hub's.

**Frame**
- A centre band of about **0.96 aspect** with blurred, darkened bars.
- Heavy sharpening plus contrast and saturation (preset grade `sharp`).
- A WB-shaped "WAR HUB" logo at the top right of the band (don't copy it; use the user's handle).

**Header**
- Two lines in uppercase Montserrat ExtraBold, size 99, centred at y ≈ 295 and 362, for the whole video.
- Line 1 is white. Line 2 is orange-red `#F44B2F`. Soft black shadow.
- Usually it's the title split in two: `DEPLOYED LIFE` / `BE LIKE IN MILITARY`, `MARINE BLEW UP` / `THE ENEMIES`.

**Caption boxes** (preset `warhub`)

| Element | Font | Size | Colour |
|---|---|---|---|
| Main line | Montserrat SemiBold | 84 | white on solid black box |
| Tag | Montserrat SemiBold | 56 | pale green `#DBFDD5` (also pale pink for women) |

- Lowercase dialogue, 1s chunks: `what's happening?`, `this is exactly`, `to f-ing sleep.`, `knock x2`,
  `mother f-ers!`, `go! x3`, `cool man!`.
- Actions: `*blast off*`, `*reloading*`, `*firing* x4`, `*Introduces him*`, `*struggling to open the eyes*`,
  `*hits the salsa*`, `*laughing*`.
- Typos everywhere and kept: `I belive in you`, `Navi Seal`, `Teammmate`, `Piked`.

**Audio:** original audio. Sometimes a music cue at the payoff (a distorted "La Bomba" salsa when the soldier starts
dancing) or an ambient pad under speech. No narrator.

**Title:** the header text in Title Case, no emoji, no credit, often ungrammatical: `Sergeants Make Funny Of Soldier`.

---

## 18+ red flags (check before rendering any of these formats)

- **Real combat:** enemies being hit, casualties, bodies, blood. War Hub's "Marine Blew Up The Enemies" is real
  combat footage.
- **Crash aftermath** with injured people.
- **Sexual jokes or slang** as the joke (see the booty-prank skip in `CLIP_CHECKLIST.md`).
- **Firearms content that YouTube age-restricts:** automatic or homemade guns, bump stocks, high-capacity magazines,
  homemade suppressors.
- **Heavy unbleeped swearing in the first seconds or in the title.** All three channels censor swears in captions and
  titles (`f-`, `f*ck`, `K!lled`).
