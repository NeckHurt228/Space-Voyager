---
name: channel-replica
description: Edit a military / aviation POV Short so it looks exactly like UrgentPOVs, In Action Crime or War Hub - their caption boxes, tag colours, fonts, sizes, reaction sub-lines, centre band, header, grade, pacing and title format. Use when the user asks to "make it look like UrgentPOVs / In Action Crime / War Hub", to copy or replicate a competitor channel's style, or to caption a clip in one of these formats.
---

# Channel replica: UrgentPOVs / In Action Crime / War Hub

The measured specs for each channel are in `channels.md`, and the verbatim second-by-second timelines of 12
of their recent Shorts are in `breakdowns.md`. Read both before writing captions. The renderer reproduces the
look through `style.preset` in `tools/render_edit.py`. Sizes and colours were calibrated against the channels'
own cover frames (rendered text widths are within about 4% of the real ones).

House rules from `CLAUDE.md` still apply on top of any preset: 1080×1920 export, ONE transformative voiceover
line (`voiceover.md` section 0), no slow motion on the payoff, brutal honesty about the clip itself.

## 1. Pick the preset

| Clip | Preset | Why |
|---|---|---|
| Military comedy, dialogue, drill sergeants, barracks, reactions | `urgentpovs` | The format with the biggest numbers (5–28M hits); it's also what the user's own edits already look like |
| Aviation / vehicle / incident clip that is mostly action, little speech | `inactioncrime` | Every beat is narrated in `*lowercase action*` boxes, so it works with no dialogue |
| Only when the user asks for it | `warhub` | It reposts the same clips as UrgentPOVs, later, and gets 10–100× fewer views on identical footage (see `channels.md`) |

Say which one you'd pick and why in one line. Don't mix presets in one video.

## 2. Build the captions (the part that makes it look right)

1. Transcribe with word timings: `python3 tools/transcribe.py <clip> --out reports`.
2. Give every speaker a role tag (`channels.md` has each channel's tag grammar) and ONE colour that stays fixed for the whole video.
3. Cut speech into **1–4 word chunks, about 1s each**. Each chunk starts on its first word and ends where the next chunk starts.
   On UrgentPOVs and War Hub something changes on screen every ~1s. On In Action Crime, every 1–2s.
4. Add the channel's extra layers. These are what separate a replica from plain subtitles:
   - **UrgentPOVs:** a yellow italic **reaction sub-line** under ~1 in 3 dialogue boxes (`(Won't stop)`, `[Not helping]`);
     a second box for **another person's reaction** in italics (`*Trying to not laugh..*`) placed over that person;
     a lower **`Context:`** box in seconds 1–3; often a **CTA box** at the end (`Uploader: *Would you have sat in it?*`).
   - **In Action Crime:** narrate every visible action in `*lowercase present tense*`, add a yellow sub-line with the
     inner state or a foreshadow (`*unaware what's coming*`), and give objects a red tag (`canopy:`, `door:`).
   - **War Hub:** a two-line uppercase title header for the whole video (line 2 is orange-red), plus lowercase captions.
5. Keep their writing habits: CAPS when shouting, counters (`x2`, `x4`), cut-off words (`PHOTOSYNTH-`),
   censored swears (`f-`, `f*ck`, `sh-`), trailing `..`. Don't fix their imperfections into polished copy.

## 3. Write the plan and render

```json
{
  "source": "clips/<clip>.mp4",
  "segments": [{"in": 0.0, "out": 13.9}],
  "style": {"preset": "urgentpovs"},
  "captions": [
    {"start": 0.0, "end": 1.0, "text": "PHOTOSYNTHESIS!", "tag": "Random Soldier:", "tag_color": "#4FE3B8"},
    {"start": 1.0, "end": 2.0, "text": "PHOTOSYNTHESIS! x2", "tag": "Random Soldier:", "tag_color": "#4FE3B8", "sub": "(Committed!)"},
    {"start": 1.0, "end": 3.0, "text": "*Punished for talking in formation*", "tag": "Context:", "tag_color": "#F2D14B", "y": 1240},
    {"start": 3.0, "end": 4.0, "text": "*Trying to not laugh..*", "tag": "Soldier #2:", "tag_color": "#C98BF7", "x": 350, "y": 350}
  ],
  "zooms": [], "sfx": []
}
```

```bash
python3 tools/render_edit.py reports/<clip>/edit_plan.json
```

Caption fields: `text`, `tag`, `tag_color` (`#RRGGBB`), `sub` (+ optional `sub_color`), `x`/`y` (top edge of the main
box, 1080×1920 canvas), `italic` (forces it on or off), `color`, `size`. Text starting with `*` is italic automatically on
`urgentpovs`. War Hub needs `"title": ["LINE ONE", "LINE TWO"]`, and `"watermark": "@handle"` puts the user's handle
where War Hub puts its logo. Each preset sets the band (`band_aspect`) and grade; you can override them in `style`.

Placement: put each box **next to the person who is talking**, not at one fixed height. UrgentPOVs captions move
around the frame (an upper box over the reacting person, a middle box for the speaker, a lower box for context). Keep
everything out of the bottom ~15% and the right-side button column.

## 4. Check it

- Pull the channel's covers for free (`vidiq_get_images`, `resolution: "full"`) and put a frame of the render next to one.
  Check font, box opacity, tag colour, size and position. Fix anything that differs.
- Then look at frames for the hook, each beat, the payoff and the end, and run
  `python3 tools/clip_analyzer.py <render> --mode edited --out reports`.
- Known small gap: libass draws boxes a few px taller than UrgentPOVs' very tight boxes. It isn't visible at phone size.

## 5. Title (in the channel's own format)

- **UrgentPOVs:** `<Setup in Title Case, one word in CAPS>! <😂|😳|😭|🤣> (TT: @original_creator)`. The credit is part
  of the title. Examples: `When Drill Sergeants Get BORED! 😂 (TT: @…)`, `The WORST Mistake a Loader Can Make! 😳`.
- **In Action Crime:** a plain news headline, no emoji, no credit: `Pilot Cockpit Canopy Opens Mid Flight`.
- **War Hub:** the header text in Title Case, no emoji: `Soldier Dancing During Hard Training`.

## 6. Risks to tell the user about every time

- All three channels repost other people's clips. UrgentPOVs at least credits the creator (`TT: @…`) in the title. Do the
  same, and expect some clips to get claimed.
- Never copy War Hub's WB-shaped logo or anyone's watermark. Use the user's own handle.
- Real combat with enemy casualties (War Hub's "Marine Blew Up The Enemies") and crash aftermath are 18+ risks. Run the
  age-restriction check (see `CLIP_CHECKLIST.md`) before rendering.
- Swearing goes in captions censored (`f-`, `f*ck`), as all three do. Unbleeped audio swearing is what they ship, but it
  limits ads.
