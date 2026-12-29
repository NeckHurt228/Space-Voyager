"""finish.py clip.mp4 out.mp4 : lays captions + emojis over every frame"""
import sys, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from overlay import compose
W, H, FPS = 1080, 1920, 30
r = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
F = np.frombuffer(r, "u1").reshape(-1, H, W, 3)
w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for im in ex.map(lambda i: compose(Image.fromarray(F[i]), i / FPS).tobytes(), range(len(F))): w.stdin.write(im)
w.stdin.close(); sys.exit(w.wait())
