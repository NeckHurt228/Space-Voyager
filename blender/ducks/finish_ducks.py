"""finish_ducks.py clip.mp4 out.mp4 [folder] : light falls off with depth, motion blur, the foam wipe when the camera leaves the water, edge smoothing, one-word captions.
A folder with repaired pictures (name-still-0146.png ...) replaces those pictures of the clip.
finish_ducks.py --still FRAME in.png out.png : the same on one still (without motion blur)"""
import sys, os, json, math, subprocess
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); CK = next(p for p in (os.path.join(UP, "ck3"), os.path.join(UP, "checkpoint")) if os.path.exists(os.path.join(p, "finish3.py")))
CACHE = os.environ.get("DUCKCACHE", os.path.join(UP, "duck_cache")); FPS = 30; NF = 300
TK = json.load(open(os.path.join(CACHE, "tracks.json"))); CROSS = TK["cross"]
FONT = next(p for p in (os.environ.get("CAPFONT", ""), os.path.join(HERE, "Poppins-Bold.ttf"), os.path.join(CK, "Poppins-Bold.ttf")) if p and os.path.exists(p))
WORDS = json.load(open(os.path.join(HERE, "words.json")))        # [second, word]
src = open(os.path.join(CK, "finish3.py")).read(); i = src.index("def smooth(im):"); exec(compile(src[i:src.index("def frame(s, f, src):")], "smooth", "exec"))      # edge smoothing from the army scene


def fbm(h, w, seed, base=5, octaves=5):
    r = np.random.default_rng(seed); o = np.zeros((h, w), "f4"); k = 1.
    for i in range(octaves): n = base * 2 ** i; o += k * cv2.resize(r.random((int(n * h / w) + 2, n + 2), "f4"), (w, h), interpolation=cv2.INTER_CUBIC); k *= .55
    return (o - o.min()) / (o.max() - o.min())


FO = {}
def depth_light(im, f):
    """under water it is bright at the top of the picture and dark at the bottom"""
    if f >= CROSS: return im
    H, W = im.shape[:2]; z = min(1., max(0., (TK["frames"][f - 1]["z"] + 7) / 7)); y = np.linspace(0, 1, H, dtype="f4")[:, None, None]; top = np.array((1.06, 1.12, 1.10), "f4") + .06 * z; bot = np.array((.70, .78, .84), "f4") + .14 * z; u = y ** 1.25; return im * (top * (1 - u) + bot * u)


def foam(im, f):
    """the lens goes through the surface: a sheet of bubbles and foam rushes down over the picture and is thick enough to hide the water line"""
    a = f - (CROSS - 3)
    if not 0 <= a <= 6: return im
    H, W = im.shape[:2]
    if W not in FO: FO[W] = (fbm(int(H * 2), W, 3), fbm(int(H * 2), W, 8, 16, 4), fbm(int(H * 2), W, 21, 40, 3))
    o = int(H * (.96 - .155 * a)); n, d, e = (q[o:o + H] for q in FO[W]); y = np.linspace(0, 1, H, dtype="f4")[:, None]; edge = (.05, .75, 2., 2., 2., 2., 2.)[a]; back = (-1.5, -1.5, -1.5, -.15, .30, .72, 1.12)[a]
    m = np.clip((edge - y + (n - .5) * 1.0) / .14, 0, 1) * np.clip((y - back + (n - .5) * 1.0) / .20, 0, 1); full = np.clip((d - .30) / .25, 0, 1); k = m * (1. if a == 2 else .62 + .38 * full); cell = np.clip(1 - np.abs(e - .5) / .05, 0, 1) * .5
    col = np.array((150, 208, 230), "f4") + (np.clip((d - .32) / .42, 0, 1)[..., None] ** .8) * np.array((95, 45, 25), "f4") + cell[..., None] * 34; k = k[..., None]; return im * (1 - k) + np.clip(col, 0, 255) * k


DIS = lambda: cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
def blur(im, nxt, f, shutter=.45, n=9):
    """motion blur from the real movement between two pictures; everything that hardly moves stays sharp"""
    if nxt is None or CROSS - 2 <= f <= CROSS - 1: return im
    H, W = im.shape[:2]; s = 540 / W; g = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), (540, int(H * s)), interpolation=cv2.INTER_AREA) for x in (im, nxt)]; fl = DIS().calc(g[0], g[1], None); fl = cv2.GaussianBlur(fl, (0, 0), 3) / s; mag = np.hypot(fl[..., 0], fl[..., 1]); k = np.clip((mag - 5) / 12, 0, 1) * np.minimum(1, 95 / np.maximum(mag, 1)); fl = cv2.resize(fl * k[..., None], (W, H)) * shutter
    if np.abs(fl).max() < 1.: return im
    yy, xx = np.mgrid[0:H, 0:W].astype("f4"); o = np.zeros(im.shape, "f4")
    for i in range(n): t = i / (n - 1) - .5; o += cv2.remap(im, xx + fl[..., 0] * t, yy + fl[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(o / n + .5, 0, 255).astype("u1")


def grade(im):
    """a little more contrast and colour"""
    x = im / 255.; x = np.clip(x, 0, 1.2); x = x + .10 * (x - .5) * (1 - np.abs(2 * np.clip(x, 0, 1) - 1)); l = (x @ np.array((.299, .587, .114), "f4"))[..., None]; return np.clip(l + (x - l) * 1.10, 0, 1) * 255


def caption(base, t):
    W, H = base.size; u = W / 1080; SS = 2; w = [w for w in WORDS if w[0] <= t + 1e-6]
    if not w or not w[-1][1]: return
    w = w[-1]; z = 1 + .12 * max(0, 1 - (t - w[0]) / .10); ft = ImageFont.truetype(FONT, round(76 * u * z * SS)); st = round(5 * u * SS); cp = Image.new("RGBA", (W * SS, int(200 * u * SS))); c = (W * SS / 2, cp.height / 2); d = ImageDraw.Draw(cp); d.text((c[0], c[1] + 5 * u * SS), w[1], font=ft, anchor="mm", fill=(0, 0, 0, 170), stroke_width=st, stroke_fill=(0, 0, 0, 170)); cp = cp.filter(ImageFilter.GaussianBlur(7 * u * SS)); d = ImageDraw.Draw(cp); d.text(c, w[1], font=ft, anchor="mm", fill="#FFFFFF", stroke_width=st, stroke_fill=(16, 20, 28)); cp = cp.resize((W, cp.height // SS), Image.LANCZOS); base.alpha_composite(cp, (0, int((.70 + (w[2] if len(w) > 2 else 0)) * H - cp.height / 2)))     # a third value moves one word down


def frame(im, nxt, f):
    im = blur(smooth(im), nxt, f); im = grade(foam(depth_light(im.astype("f4"), f), f)); base = Image.fromarray(np.clip(im + .5, 0, 255).astype("u1")).convert("RGBA"); caption(base, (f - 1) / FPS); return np.asarray(base.convert("RGB"))


if __name__ == "__main__":
    if sys.argv[1] == "--still": Image.fromarray(frame(np.asarray(Image.open(sys.argv[3]).convert("RGB")), None, int(sys.argv[2]))).save(sys.argv[4]); sys.exit()
    W, H = 1080, 1920; rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
    fix = {int(q[-8:-4]): os.path.join(sys.argv[3], q) for q in os.listdir(sys.argv[3]) if q.endswith(".png")} if len(sys.argv) > 3 else {}; seen = [0]; print("repaired pictures", len(fix))
    def get():
        b = rd.stdout.read(W * H * 3); seen[0] += 1
        if len(b) < W * H * 3: return None
        return np.asarray(Image.open(fix[seen[0]]).convert("RGB")) if seen[0] in fix else np.frombuffer(b, "u1").reshape(H, W, 3)
    n = 0; cur = last = get()
    with ThreadPoolExecutor(4) as ex:
        while cur is not None:
            job = []
            while cur is not None and len(job) < 8: nx = get(); n += 1; job.append((last if n == CROSS - 1 else cur, nx, n)); last, cur = cur, nx          # in picture CROSS - 1 the camera sits in the water line: the one before is shown under the foam
            for b in ex.map(lambda q: frame(*q).tobytes(), job): wr.stdin.write(b)
    wr.stdin.close(); print("pictures", n); sys.exit(wr.wait())
