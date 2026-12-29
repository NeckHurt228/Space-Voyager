# Checkpoint shot
Original test scene in the look described in `../STYLE-CARD.md`. Copy this folder to `shots/checkpoint/` in the Blender Kit, then:
1. `mkdir mesh`, then run `sculpt.py` with a Python that has numpy, scipy and scikit-image. It builds the characters into `mesh/`.
2. Render `checkpoint.py` with the kit's `render_blender.py` (`--size 1080x1920 --frames 90`, or `--size 2160x3840 --stills 60`).
3. `overlay.py` adds the caption and emojis to a still, `finish.py` to a clip.

Font and emoji paths are Linux ones (Montserrat, Comic Neue, Noto Color Emoji); change them on Windows or Mac.

## Beat 2: the same scene in motion (`checkpoint2.py`)
Salute, whip-pan, the guard says no, whip back, a concrete barrier flattens the cardboard base. 84 frames at 30 fps, 1080x1920.
1. Build the base meshes with `sculpt.py` (above), then `poses.py` for the in-between arm poses and the shocked face.
2. Test stills first, then render with the kit's `render_blender.py`: `--frames 84 --size 1080x1920 --arg tracks=1`.
   `tracks=1` writes `tracks.json`, the screen positions the effects need. 90 frames goes over the kit's 15-minute limit here.
3. `finish2.py clip.mp4 out.mp4` adds whip blur, falling blur, dust, burst, sparkles, debris, emojis and captions.
   Put `Poppins-Bold.ttf` (free, SIL Open Font License) next to it, or set `CAPFONT`. Needs opencv-python-headless and Pillow.
4. `sound2.py out.mp4 voice.wav final.mp4` adds made-from-scratch whooshes, pops and the slam under a voice line, at -14 LUFS.

Caption times in `finish2.py` (`WORDS`) are matched to one voice recording. Change them when the voice changes.

## 10 second preview: "How a cardboard box becomes an army base"
Five clips: `checkpoint2.py` (84 frames), then `preview3.py` with `--arg shot=2` (63), `3` (54), `4` (41), `5` (58). Render each on its own
with `--size 1080x1920 --arg tracks=1` and save them as `beat2.mp4`, `p2.mp4`, `p3.mp4`, `p4.mp4`, `p5.mp4` in this folder.
1. `poses.py`, then `poses3.py`, for the extra arm poses and faces.
2. `finish3.py silent.mp4` joins the clips and draws the effects. Caption times are in `words3.json` (seconds, word, colour, height).
3. `sound3.py silent.mp4 voice.wav final.mp4` adds the sound effects (needs scipy).
