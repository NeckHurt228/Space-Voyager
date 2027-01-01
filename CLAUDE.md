# Clip Coach workspace

This repo is an editing assistant for military / airsoft POV clip Shorts.

- When the user shares a clip (file in `clips/` or a URL) or asks about hooks, titles, pacing or
  whether a clip is worth posting, use the `clip-coach` skill (`.claude/skills/clip-coach/`).
- Measure clips with `python3 tools/clip_analyzer.py <clip> --mode raw|edited --out reports`
  and always look at the contact sheets it writes before judging content.
- Always transcribe the audio too: `python3 tools/transcribe.py <clip> --out reports`
  (first run: `bash tools/setup_asr.sh`). The joke is often spoken.
- Results tracking lives in `reports/history.csv`. Keep it up to date when the user reports views.
- **Brutal honesty, always.** The user's words: "If it's ass it's ass, don't lie." Give the real verdict on
  every clip, edit, title and idea, including their own requests, first and without cushioning. See
  "Brutal honesty" in the clip-coach skill.
- `CLIP_CHECKLIST.md` is the user's plain-language guide to picking clips. Keep it consistent with
  `scoring.md`, and add new clips to its examples table when they teach a clear lesson.
- The user **must** add ONE transformative voiceover line to every video (a rule line before the payoff, or a "why" line
  after it). See `voiceover.md` section 0. Always deliver it with exact placement in a quiet gap.
- **User preferences:** no slow motion on payoffs (the user disliked it on the Rangers flashbang). The user often edits
  videos themselves: then deliver a clean cut plus a step-by-step edit guide, not a rendered edit.
- **Export:** always 1080×1920 or higher (the user is testing whether 720p exports caused 3 posts to stall at
  1.5–3k). Note: the files the user uploads here are often shrunk copies, so never infer their posted resolution from them.
- **3D story Shorts, from topic to finished file, and every correction afterwards:** use the `one-take-story-shorts` skill
  (`.claude/skills/one-take-story-shorts/`, style of the Davee3D channel). Check every script with `python3 tools/story_check.py`, write in the voice of its `commentary.md`.
  Order: title + script + plan, the user's yes, voice, scenes, **rough draft the user corrects**, all checks, long render, film. One command for the mechanical part: its `scripts/story3d.py`.
- **"At 0:23 the hand looks weird" is enough:** the user names a second and what is wrong, in any 3D video. Repair only that moment with the loop in the skill's `fixing.md`
  (`where`, change the scene, `stills`, `fix`, `film`, `check`). Never render a whole film again for one mistake. The duck film is repaired the same way (`--film blender/ducks`).
- **Detail by default (the user's words: "learn how to make detailed textures instantly without me pointing it out to you"):** every 3D model gets
  real parts, seams, wear, print and layered textures from the first version on, and every hand, contact, size and exit is checked in stills
  before a full render. Lists: `.claude/skills/one-take-story-shorts/detail-and-checks.md`, texture painter: `blender/ducks/surfaces.py`.
- **Everything the user already corrected once** is in `.claude/skills/one-take-story-shorts/what-the-user-taught.md` (story, picture, hands, sound, voice, captions, way of working).
  Read it before every script and before every first test picture. A new correction gets its own row there in the same turn: the user must never have to say something twice.
- **Where 3D videos are rendered:** from the video after the duck raft on, on the user's own Windows PC (RTX 4060 Ti with 8 GB, 32 GB RAM), in a local session in the
  folder "3D animations", not on a cloud machine. Cloud sessions may write scripts, build and test single pictures. If a session is not on that PC, say so before any long render.
  First time there: follow `START-ON-PC.md` from top to bottom (`story3d.py doctor`, `data`, `speed`, one test repair), tell the user the measured time. Ask before installing anything.
  Two copies of this project exist then (PC and GitHub). Before work: `git pull`. After every correction: commit, and push if GitHub lets you, otherwise tell the user that the lesson is only on the PC so far.
- **Sound in 3D Shorts:** recorded, realistic effects on the exact picture. Never generated noise for wind or water: the user heard it as "a broken tv".
- **Transcripts of other videos:** the user wants the `claude-transcribe` plugin. On a new cloud machine run `bash tools/setup_claude_transcribe.sh` once.
