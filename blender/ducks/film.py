"""film.py folder out.mp4 [WIDTHxHEIGHT] [only first last] : puts the finished scenes (folder/s1.mp4 ...) together: motion blur, light falling off under water,
hidden joins between the scenes (whip pans, a sheet of foam, dark water), edge smoothing, a little colour, one-word captions."""
import sys, os, json, math, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); os.environ.setdefault("DUCKCACHE", os.path.join(UP, "duck_cache", "s6"))
import finish_ducks as fd
from PIL import Image
fd.WORDS = json.load(open(os.path.join(HERE, "words_full.json"))); FPS = 30
SHOTS = [("s1", 88), ("s2", 157), ("s3", 142), ("s4", 546), ("s6", 238), ("s7", 183), ("s8", 204), ("s9", 260), ("s10", 319)]; HOOK = 35; START = {"s0": -HOOK}; n = 0          # s0 = the opening: the fall from close by. Its pictures count -34 .. 0, so every time in the story stays as it is
for s_, k in SHOTS: START[s_] = n; n += k
TOTAL = n; SHOTS.insert(0, ("s0", HOOK)); g_ = lambda s, f: START[s] + f                            # picture f of a scene -> picture of the film
# joins: last picture before the join, kind, direction
JOIN = [(0, "foam", 1), (g_("s2", 0), "whip", -1), (g_("s3", 0), "whip", 1), (g_("s4", 0), "foam", 1), (g_("s6", 0), "deep", 1), (g_("s7", 0), "whip", 1), (g_("s8", 0), "whip", -1), (g_("s9", 0), "whip", 1), (g_("s9", 59), "whip", -1), (g_("s9", 195), "whip", 1), (g_("s9", 225), "whip", -1), (g_("s10", 0), "whip", 1)]
CUT = {j for j, *_ in JOIN}; BAND = 3


def whip(im, k, d, before):
    """k = pictures away from the join (0 = right at it): slides and smears sideways, faster and faster, and arrives the same way"""
    H, W = im.shape[:2]; dx, sm_ = ((.46, .50), (.17, .26), (.045, .09))[k]; dx = dx * W * d * (1 if before else -1); m = int(sm_ * W) | 1; pad = int(W * .75); x = cv2.copyMakeBorder(im, 0, 0, pad, pad, cv2.BORDER_REFLECT_101); x = cv2.blur(x, (m, 1)) if m > 2 else x; o = pad + int(dx); return x[:, o:o + W]


def deep(im, k, before, seed=0):
    """dark water with a cloud of bubbles closes over the picture and opens again"""
    H, W = im.shape[:2]; u = (.97, .80, .46, .18)[k]; r = np.random.default_rng(5); o = np.zeros((H, W, 4), "f4"); y = np.linspace(0, 1, H, dtype="f4")[:, None, None]; base = np.array((22, 92, 128), "f4") * (1 - y) + np.array((6, 34, 62), "f4") * y; out = im * (1 - u) + base * u
    lay = np.zeros((H, W), "f4"); hi = np.zeros((H, W), "f4"); sh = (k if not before else -k) * .16
    for _ in range(170): cx, cy, q = r.uniform(0, W), (r.uniform(-.3, 1.3) - sh * r.uniform(.6, 1.3)) * H, W * (.010 + .075 * r.beta(1., 4.5)); c = (int(cx), int(cy)); cv2.circle(lay, c, int(q), .16, -1, cv2.LINE_AA); cv2.circle(lay, c, int(q), .75, max(1, int(q * .10)), cv2.LINE_AA); cv2.circle(hi, (int(cx - q * .35), int(cy - q * .4)), max(1, int(q * .16)), 1., -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), W / 700.)[..., None] * min(1, u * 1.15); hi = hi[..., None] * min(1, u * 1.15); out = out * (1 - lay * .7) + np.array((150, 214, 232), "f4") * lay * .7; return out * (1 - hi) + 245 * hi


def foam(im, a):
    """a = -3 .. 3 around the join: foam rushes over the picture from below and is thrown off upwards"""
    H, W = im.shape[:2]
    if ("f", W) not in fd.FO: fd.FO["f", W] = (fd.fbm(int(H * 2), W, 3), fd.fbm(int(H * 2), W, 8, 16, 4), fd.fbm(int(H * 2), W, 21, 40, 3))
    o = int(H * (.10 + .14 * (a + 3))); n, d, e = (q[o:o + H] for q in fd.FO["f", W]); y = 1 - np.linspace(0, 1, H, dtype="f4")[:, None]; i = a + 3; edge = (.10, .62, 2., 2., 2., 2., 2.)[i]; back = (-1.5, -1.5, -1.5, -1.5, .05, .50, .95)[i]
    m = np.clip((edge - y + (n - .5) * 1.0) / .14, 0, 1) * np.clip((y - back + (n - .5) * 1.0) / .20, 0, 1); k = m * (1. if a in (-1, 0) else .62 + .38 * np.clip((d - .30) / .25, 0, 1)); cell = np.clip(1 - np.abs(e - .5) / .05, 0, 1) * .5; col = np.array((150, 208, 230), "f4") + (np.clip((d - .32) / .42, 0, 1)[..., None] ** .8) * np.array((95, 45, 25), "f4") + cell[..., None] * 34; k = k[..., None]; return im * (1 - k) + np.clip(col, 0, 255) * k


def shot(g):
    for s, k in reversed(SHOTS):
        if g > START[s]: return s, g - START[s]
def frame(im, nxt, g):
    """g = picture of the film, counted from 1"""
    s, f = shot(g)
    im = fd.smooth(im); im = im if g in CUT or nxt is None else fd.blur(im, nxt, f if s == "s6" else 10 ** 6)
    x = im.astype("f4")
    if s == "s6": x = fd.foam(fd.depth_light(x, f), f)
    x = fd.grade(x)
    for j, kind, d in JOIN:
        k = j - g if g <= j else g - j - 1
        if kind == "whip" and k < 3: x = whip(x, k, d, g <= j)
        if kind == "deep" and k < 4: x = deep(x, k, g <= j)
        if kind == "foam" and -3 <= g - j - 1 <= 3: x = foam(x, g - j - 1)
    if g > TOTAL - 5: x = x * (1, .8, .5, .22, .04)[g - TOTAL + 4]          # the door is shut: dark, and the video starts again
    base = Image.fromarray(np.clip(x + .5, 0, 255).astype("u1")).convert("RGBA"); fd.caption(base, (g - 1) / FPS); return np.asarray(base.convert("RGB"))


if __name__ == "__main__":
    src, out = sys.argv[1:3]; W, H = (int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else "1080x1920").split("x")); lo, hi = (int(v) for v in sys.argv[4:6]) if len(sys.argv) > 5 else (1 - HOOK, TOTAL); cv2.setNumThreads(1)
    def pictures():
        for s, k in SHOTS:
            a_, b_ = max(1, lo - START[s]), min(k, hi - START[s])
            if a_ > b_: continue
            p = os.path.join(src, s + ".mp4"); q = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{(a_ - 1) / FPS:.4f}", "-i", p, "-frames:v", str(b_ - a_ + 1), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); last = show_ = None
            for f in range(a_, b_ + 1):
                b = q.stdout.read(W * H * 3)
                if len(b) == W * H * 3: last = np.frombuffer(b, "u1").reshape(H, W, 3)
                else: print("missing picture", s, f)
                if s == "s6" and f == fd.CROSS - 1: pass                 # the camera sits in the water line: the picture before is shown under the foam
                else: show_ = last
                yield START[s] + f, show_
            q.stdout.close(); q.wait()
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15" if W >= 1080 else "20", "-preset", "medium", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out], stdin=subprocess.PIPE); it = pictures(); cur = next(it); n = 0
    with ThreadPoolExecutor(4) as ex:
        while cur:
            job = []
            while cur and len(job) < 12: nx = next(it, None); job.append((cur[1], nx[1] if nx and cur[0] not in CUT else None, cur[0])); cur = nx
            for b in ex.map(lambda q: frame(*q).tobytes(), job): wr.stdin.write(b); n += 1
    wr.stdin.close(); print("pictures", n); sys.exit(wr.wait())
