#!/usr/bin/env python3
"""
track_objects.py - segment + track objects through a clip (SAM 2), then bake mask effects.

  track  CLIP --start S --end E --obj name:x1,y1,x2,y2 [--obj ...] [--out DIR] [--model sam2.1_t.pt]
         Boxes are in SOURCE pixels on the frame at --start (pull a grid frame first to read them).
         Writes DIR/tracks.json (per-frame bbox/centre/area per object, normalised 0-1, SOURCE seconds)
         and DIR/masks.npz (bool masks, one array per object, shape [frames, h, w]).

  fx     CLIP TRACKDIR --fx FX.json --out OUT.mp4 [--upscale 2]
         Bakes mask effects into a new source clip (upscaled so outlines stay sharp after the 4K render).
         FX.json: [{"obj": "jumper", "start": 5.0, "end": 6.6, "style": "outline", "color": "#FFFFFF",
                    "width": 5, "glow": 14},
                   {"obj": "canopy", "start": 7.2, "end": 8.4, "style": "tint", "color": "#FF4D4D", "alpha": 0.35},
                   {"obj": "jumper", "start": 5.0, "end": 6.0, "style": "spotlight", "dim": 0.45}]
         Times are SOURCE seconds. Effects fade in/out over "fade" seconds (default 0.15).

SAM 2 can swap identities when objects overlap or merge: check tracks.json for a frame where an object's centre
jumps (> ~0.15) or its area changes > ~3x, and end mask effects before it. render_edit.py's tracked captions
detect this automatically and hold the last good position.

Then reference tracks.json from a render_edit.py caption ("track": {...}) so the text box follows the object.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np


def die(msg: str) -> None:
    sys.exit(f"track_objects: {msg}")


def hex_bgr(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)


def probe(clip: str) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate", "-of", "json", clip],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return {"w": s["width"], "h": s["height"], "fps": float(n) / float(d)}


# --------------------------------------------------------------------------
def cmd_track(a: argparse.Namespace) -> None:
    from ultralytics.models.sam import SAM2VideoPredictor

    info = probe(a.clip)
    names, boxes = [], []
    for o in a.obj:
        name, b = o.split(":")
        names.append(name)
        boxes.append([float(v) for v in b.split(",")])
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        sub = Path(td) / "sub.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.start), "-i", a.clip, "-t",
                        str(a.end - a.start), "-an", "-c:v", "libx264", "-crf", "12", "-preset", "fast",
                        str(sub)], check=True)
        pred = SAM2VideoPredictor(overrides=dict(conf=0.25, task="segment", mode="predict",
                                                 imgsz=a.imgsz, model=a.model, verbose=False, save=False))
        masks = {n: [] for n in names}
        frames = []
        for i, r in enumerate(pred(source=str(sub), bboxes=boxes, stream=True)):
            t = a.start + i / info["fps"]
            h, w = r.orig_shape
            data = r.masks.data.cpu().numpy().astype(bool) if r.masks is not None else np.zeros((0, h, w), bool)
            if len(data) != len(names) and i == 0:
                print(f"  warning: {len(data)} masks for {len(names)} prompts on frame 0", flush=True)
            rec = {"t": round(t, 4), "objs": {}}
            for k, n in enumerate(names):
                # SAM 2 returns one mask per prompted object, in prompt order (empty when the object is lost)
                m = data[k] if k < len(data) and data[k].shape == (h, w) else np.zeros((h, w), bool)
                masks[n].append(m)
                ys, xs = np.nonzero(m)
                if len(xs):
                    rec["objs"][n] = {"bbox": [round(xs.min() / w, 4), round(ys.min() / h, 4),
                                               round(xs.max() / w, 4), round(ys.max() / h, 4)],
                                      "cx": round(xs.mean() / w, 4), "cy": round(ys.mean() / h, 4),
                                      "area": round(len(xs) / (w * h), 5)}
            frames.append(rec)
            if i % 30 == 0:
                print(f"  frame {i}  t={t:.2f}s  " + ", ".join(
                    f"{n}={'ok' if n in rec['objs'] else 'lost'}" for n in names), flush=True)
    np.savez_compressed(out / "masks.npz", **{n: np.stack(v) for n, v in masks.items()})
    (out / "tracks.json").write_text(json.dumps({"clip": a.clip, "fps": info["fps"], "start": a.start,
                                                 "end": a.end, "objects": names, "frames": frames}))
    print(f"Wrote {out / 'tracks.json'} and masks.npz ({len(frames)} frames)")


# --------------------------------------------------------------------------
def cmd_fx(a: argparse.Namespace) -> None:
    import cv2

    tr = json.loads((Path(a.trackdir) / "tracks.json").read_text())
    mk = np.load(Path(a.trackdir) / "masks.npz")
    fx = json.loads(Path(a.fx).read_text())
    info = probe(a.clip)
    k = a.upscale
    W, H = info["w"] * k, info["h"] * k
    W, H = W - W % 2, H - H % 2
    t0, fps = tr["start"], tr["fps"]

    cap = cv2.VideoCapture(a.clip)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s",
                            f"{W}x{H}", "-r", str(info["fps"]), "-i", "-", "-i", a.clip, "-map", "0:v",
                            "-map", "1:a?", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", a.out], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t = i / info["fps"]
        img = cv2.resize(frame, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        ti = int(round((t - t0) * fps))
        for e in fx:
            if not (e["start"] <= t <= e["end"]) or not (0 <= ti < len(mk[e["obj"]])):
                continue
            fade = e.get("fade", 0.15)
            amt = min(1.0, (t - e["start"]) / fade if fade else 1, (e["end"] - t) / fade if fade else 1)
            m = cv2.resize(mk[e["obj"]][ti].astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_LINEAR)
            m = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255.0
            if m.max() < 0.5:
                continue
            style = e.get("style", "outline")
            if style == "outline":
                wpx = e.get("width", 5)
                mb = (m > 0.5).astype(np.uint8)
                ring = cv2.dilate(mb, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * wpx + 1, 2 * wpx + 1))) - mb
                ring = cv2.GaussianBlur(ring.astype(np.float32), (0, 0), 0.8)
                col = np.array(hex_bgr(e.get("color", "#FFFFFF")), np.float32)
                g = e.get("glow", 0)
                if g:
                    glow = cv2.GaussianBlur(ring, (0, 0), g) * 1.6 * (1 - mb)
                    img = img * (1 - glow[..., None] * amt * 0.6) + col * glow[..., None] * amt * 0.6
                img = img * (1 - ring[..., None] * amt) + col * ring[..., None] * amt
            elif style == "tint":
                col = np.array(hex_bgr(e.get("color", "#FF4D4D")), np.float32)
                al = e.get("alpha", 0.35) * amt
                img = img * (1 - m[..., None] * al) + col * m[..., None] * al
            elif style == "spotlight":
                dim = e.get("dim", 0.45) * amt
                soft = cv2.GaussianBlur(m, (0, 0), 10)
                img = img * (1 - dim * (1 - np.clip(soft * 1.5, 0, 1))[..., None])
            else:
                die(f"unknown fx style {style}")
        enc.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    print(f"Wrote {a.out} ({W}x{H}, {i} frames)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    t = sp.add_parser("track")
    t.add_argument("clip")
    t.add_argument("--start", type=float, required=True)
    t.add_argument("--end", type=float, required=True)
    t.add_argument("--obj", action="append", required=True, help="name:x1,y1,x2,y2 (source px at --start)")
    t.add_argument("--out", default="reports/tracks")
    t.add_argument("--model", default="sam2.1_t.pt")
    t.add_argument("--imgsz", type=int, default=1024)
    f = sp.add_parser("fx")
    f.add_argument("clip")
    f.add_argument("trackdir")
    f.add_argument("--fx", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--upscale", type=int, default=2)
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        die("ffmpeg not found")
    {"track": cmd_track, "fx": cmd_fx}[a.cmd](a)


if __name__ == "__main__":
    main()
