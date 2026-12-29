# Checkpoint shot
Original test scene in the look described in `../STYLE-CARD.md`. Copy this folder to `shots/checkpoint/` in the Blender Kit, then:
1. `mkdir mesh`, then run `sculpt.py` with a Python that has numpy, scipy and scikit-image. It builds the characters into `mesh/`.
2. Render `checkpoint.py` with the kit's `render_blender.py` (`--size 1080x1920 --frames 90`, or `--size 2160x3840 --stills 60`).
3. `overlay.py` adds the caption and emojis to a still, `finish.py` to a clip.

Font and emoji paths are Linux ones (Montserrat, Comic Neue, Noto Color Emoji); change them on Windows or Mac.
