"""finish.py: from raw Blender pictures to film pictures: edge smoothing, motion blur, hidden joins between scenes, a little colour, one-word captions.
Used by story3d.py. Every number here was tuned on the duck raft film; the look is explained in look-and-camera.md.

A picture of the film is looked for in this order, the first that exists wins:
  1. work/pictures/<scene>/00300.png   freshly rendered pictures (this is how a repair gets into the film)
  2. work/scenes/<scene>.mp4           a whole scene that was rendered earlier
  3. the "base" film of film.json      an already finished film; its pictures are taken as they are, captions included
effects.py next to film.json may change pictures: see Film.fx."""
import importlib.util, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FFMPEG, FONT = "ffmpeg", ""          # story3d.py fills these in


# ---------------------------------------------------------------- one picture
def smooth(im):
    """takes the stair-steps off edges (Blender calculates only one sample per point, that is why it is fast); flat areas and textures stay as they are"""
    m = cv2.medianBlur(im, 3).astype("i4"); d = m.sum(2) - im.astype("i4").sum(2); lone = (d > 100) & (m.sum(2) > 380) & (m[..., 2] > m[..., 1] - 12)          # single dark specks in front of a bright sky
    if lone.any(): im = np.where(lone[..., None], m, im).astype("u1")
    g = im.astype("f4"); L = np.array((.299, .587, .114), "f4"); Y = g @ L; p = cv2.copyMakeBorder(Y, 1, 1, 1, 1, cv2.BORDER_REPLICATE); five = (p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:], Y); hi, lo = np.maximum.reduce(five), np.minimum.reduce(five); ys, xs = np.nonzero(hi - lo > np.maximum(10, hi * .11))
    if not len(xs): return im
    nw, ne, sw, se = p[:-2, :-2], p[:-2, 2:], p[2:, :-2], p[2:, 2:]; dx = -((nw + ne) - (sw + se)); dy = (nw + sw) - (ne + se); red = np.maximum((nw + ne + sw + se) * .03125, 1.); k = 1 / (np.minimum(abs(dx), abs(dy)) + red); dx, dy = (np.clip(v * k, -6, 6)[ys, xs] for v in (dx, dy))
    def tap(t): return np.concatenate([cv2.remap(g, (xs[i:i + 32000] + dx[i:i + 32000] * t).astype("f4")[None], (ys[i:i + 32000] + dy[i:i + 32000] * t).astype("f4")[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] for i in range(0, len(xs), 32000)])
    a = .5 * (tap(-1 / 6) + tap(1 / 6)); b = .5 * a + .25 * (tap(-.5) + tap(.5)); y = b @ L; bad = (y < lo[ys, xs]) | (y > hi[ys, xs]); b[bad] = a[bad]; o = im.copy(); o[ys, xs] = np.clip(b + .5, 0, 255).astype("u1"); return o


def blur(im, nxt, shutter=.45, n=9):
    """motion blur from the real movement between this picture and the next one; whatever hardly moves stays sharp"""
    if nxt is None: return im
    H, W = im.shape[:2]; s = 540 / W; g = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), (540, int(H * s)), interpolation=cv2.INTER_AREA) for x in (im, nxt)]; fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST).calc(g[0], g[1], None)
    fl = cv2.GaussianBlur(fl, (0, 0), 3) / s; mag = np.hypot(fl[..., 0], fl[..., 1]); k = np.clip((mag - 5) / 12, 0, 1) * np.minimum(1, 95 / np.maximum(mag, 1)); fl = cv2.resize(fl * k[..., None], (W, H)) * shutter
    if np.abs(fl).max() < 1.: return im
    yy, xx = np.mgrid[0:H, 0:W].astype("f4"); o = np.zeros(im.shape, "f4")
    for i in range(n): t = i / (n - 1) - .5; o += cv2.remap(im, xx + fl[..., 0] * t, yy + fl[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(o / n + .5, 0, 255).astype("u1")


def grade(im):
    """a little more contrast and colour"""
    x = np.clip(im / 255., 0, 1.2); x = x + .10 * (x - .5) * (1 - np.abs(2 * np.clip(x, 0, 1) - 1)); l = (x @ np.array((.299, .587, .114), "f4"))[..., None]; return np.clip(l + (x - l) * 1.10, 0, 1) * 255


def caption(base, t, words, font):
    """the word that is being said: white, thick dark edge, soft shadow, pops in 12 % too big for a tenth of a second. words = [[second, word, (how much lower)], ...]"""
    w = [w for w in words if w[0] <= t + 1e-6]
    if not w or not w[-1][1]: return
    W, H = base.size; u = W / 1080; S = 2; w = w[-1]; z = 1 + .12 * max(0, 1 - (t - w[0]) / .10); size = round(76 * u * z * S); ft = ImageFont.truetype(font, size)
    while ft.getlength(w[1]) > W * S * .90: size = int(size * .94); ft = ImageFont.truetype(font, size)          # a very long word gets smaller instead of leaving the picture
    st = round(5 * u * S); cp = Image.new("RGBA", (W * S, int(200 * u * S))); c = (W * S / 2, cp.height / 2); d = ImageDraw.Draw(cp); d.text((c[0], c[1] + 5 * u * S), w[1], font=ft, anchor="mm", fill=(0, 0, 0, 170), stroke_width=st, stroke_fill=(0, 0, 0, 170)); cp = cp.filter(ImageFilter.GaussianBlur(7 * u * S))
    ImageDraw.Draw(cp).text(c, w[1], font=ft, anchor="mm", fill="#FFFFFF", stroke_width=st, stroke_fill=(16, 20, 28)); cp = cp.resize((W, cp.height // S), Image.LANCZOS); base.alpha_composite(cp, (0, int((.70 + (w[2] if len(w) > 2 else 0)) * H - cp.height / 2)))


# ---------------------------------------------------------------- hidden joins
def fbm(h, w, seed, base=5, octaves=5):
    r = np.random.default_rng(seed); o = np.zeros((h, w), "f4"); k = 1.
    for i in range(octaves): n = base * 2 ** i; o += k * cv2.resize(r.random((int(n * h / w) + 2, n + 2), "f4"), (w, h), interpolation=cv2.INTER_CUBIC); k *= .55
    return (o - o.min()) / (o.max() - o.min())
_F = {}
def bubbles(H, W):
    if W not in _F: _F[W] = (fbm(int(H * 2), W, 3), fbm(int(H * 2), W, 8, 16, 4), fbm(int(H * 2), W, 21, 40, 3))
    return _F[W]


def whip(im, k, d, before):
    """k = pictures away from the join: the picture slides sideways, faster and faster, and the new one arrives the same way. d = 1 right, -1 left"""
    H, W = im.shape[:2]; dx, sm = ((.46, .50), (.17, .26), (.045, .09))[k]; dx = dx * W * d * (1 if before else -1); m = int(sm * W) | 1; pad = int(W * .75); x = cv2.copyMakeBorder(im, 0, 0, pad, pad, cv2.BORDER_REFLECT_101); x = cv2.blur(x, (m, 1)) if m > 2 else x; o = pad + int(dx); return x[:, o:o + W]


def deep(im, k, before):
    """dark water with a cloud of bubbles closes over the picture and opens again"""
    H, W = im.shape[:2]; u = (.97, .80, .46, .18)[k]; r = np.random.default_rng(5); y = np.linspace(0, 1, H, dtype="f4")[:, None, None]; out = im * (1 - u) + (np.array((22, 92, 128), "f4") * (1 - y) + np.array((6, 34, 62), "f4") * y) * u; lay, hi = np.zeros((H, W), "f4"), np.zeros((H, W), "f4"); sh = (k if not before else -k) * .16
    for _ in range(170): cx, cy, q = r.uniform(0, W), (r.uniform(-.3, 1.3) - sh * r.uniform(.6, 1.3)) * H, W * (.010 + .075 * r.beta(1., 4.5)); c = (int(cx), int(cy)); cv2.circle(lay, c, int(q), .16, -1, cv2.LINE_AA); cv2.circle(lay, c, int(q), .75, max(1, int(q * .10)), cv2.LINE_AA); cv2.circle(hi, (int(cx - q * .35), int(cy - q * .4)), max(1, int(q * .16)), 1., -1, cv2.LINE_AA)
    a = min(1, u * 1.15); lay = cv2.GaussianBlur(lay, (0, 0), W / 700.)[..., None] * a; hi = hi[..., None] * a; out = out * (1 - lay * .7) + np.array((150, 214, 232), "f4") * lay * .7; return out * (1 - hi) + 245 * hi


def foam(im, a, down=False):
    """a = -3 .. 3 around the join: a sheet of foam rushes over the picture from below and is thrown off upwards (down: the other way round, for a lens that comes up through the surface)"""
    H, W = im.shape[:2]; F = bubbles(H, W); i = a + 3; y = np.linspace(0, 1, H, dtype="f4")[:, None]
    if down: o = int(H * (.96 - .155 * i)); edge = (.05, .75, 2., 2., 2., 2., 2.)[i]; back = (-1.5, -1.5, -1.5, -.15, .30, .72, 1.12)[i]; full = (-1,)
    else: o = int(H * (.10 + .14 * i)); y = 1 - y; edge = (.10, .62, 2., 2., 2., 2., 2.)[i]; back = (-1.5, -1.5, -1.5, -1.5, .05, .50, .95)[i]; full = (-1, 0)
    n, d, e = (q[o:o + H] for q in F); m = np.clip((edge - y + (n - .5)) / .14, 0, 1) * np.clip((y - back + (n - .5)) / .20, 0, 1); k = (m * (1. if a in full else .62 + .38 * np.clip((d - .30) / .25, 0, 1)))[..., None]; cell = np.clip(1 - np.abs(e - .5) / .05, 0, 1) * .5
    return im * (1 - k) + np.clip(np.array((150, 208, 230), "f4") + (np.clip((d - .32) / .42, 0, 1)[..., None] ** .8) * np.array((95, 45, 25), "f4") + cell[..., None] * 34, 0, 255) * k


# ---------------------------------------------------------------- the film
class Film:
    """film.json: name, fps, size, scenes [{id, file, pictures, env, args}], joins [{after: "s1" or "s9:59", kind: whip / foam / deep / cut, dir}], end_dark, words, voice, sound, base, work
    Pictures of the film are counted from 1 (g), pictures of a scene too (f)."""
    def __init__(s, folder):
        s.dir = os.path.abspath(folder); s.dir = os.path.dirname(s.dir) if s.dir.endswith(".json") else s.dir; s.cfg = c = json.load(open(os.path.join(s.dir, "film.json"), encoding="utf-8")); s.name, s.fps, s.size = c["name"], c.get("fps", 30), tuple(c.get("size", (1080, 1920)))
        s.work = os.path.abspath(os.environ.get("STORY3D_WORK") or os.path.join(s.dir, c.get("work", "work"))); s.scenes = c["scenes"]; s.ids = [q["id"] for q in s.scenes]; s.n = {q["id"]: q["pictures"] for q in s.scenes}; s.start = {}; t = 0
        for q in s.scenes: s.start[q["id"]] = t; t += q["pictures"]
        s.total = t; s.joins = [(s.place(q["after"]), q.get("kind", "whip"), q.get("dir", 1)) for q in c.get("joins", [])]; s.cut = {j for j, *_ in s.joins} | {s.start[i] for i in s.ids[1:]}
        w = s.path(c.get("words", "words.json")); s.words = json.load(open(w, encoding="utf-8")) if os.path.exists(w) else []; s.fx = None; p = os.path.join(s.dir, "effects.py")
        if os.path.exists(p): q = importlib.util.spec_from_file_location("effects", p); s.fx = importlib.util.module_from_spec(q); q.loader.exec_module(s.fx)
    def path(s, p): return p if os.path.isabs(p) else next((q for q in (os.path.join(s.work, p), os.path.join(s.dir, p)) if os.path.exists(q)), os.path.join(s.dir, p))
    def place(s, t):
        """'s4' -> last picture of scene s4 in the film, 's4:300' -> picture 300 of it"""
        i, _, f = str(t).partition(":"); return s.start[i] + int(f or s.n[i])
    def scene(s, g):
        for i in reversed(s.ids):
            if g > s.start[i]: return i, g - s.start[i]
    def png(s, i, f): return os.path.join(s.work, "pictures", i, f"{f:05d}.png")
    def source(s, g):
        i, f = s.scene(g)
        if os.path.exists(s.png(i, f)): return "png"
        if os.path.exists(os.path.join(s.work, "scenes", i + ".mp4")): return "scene"
        return "base" if s.cfg.get("base") and os.path.exists(s.path(s.cfg["base"])) else None
    def pieces(s, n=120):
        """the film in short stretches, so that a repair only rebuilds the one it touches"""
        R = []
        for i in s.ids:
            k = max(1, round(s.n[i] / n)); e = [s.start[i] + round(s.n[i] * q / k) for q in range(k + 1)]; R += [(a + 1, b) for a, b in zip(e, e[1:])]
        return R


class Reader:
    """hands out raw pictures of the film one after the other, no matter where they lie"""
    def __init__(s, film, W, H): s.film, s.W, s.H, s.p, s.key = film, W, H, None, None
    def stream(s, file, g0, off):
        """reads on from picture off. It jumps to a quarter of a picture before it: exactly on it, rounding sometimes skips a picture, and half a picture before it ffmpeg shows the first one twice"""
        if s.key != (file, g0):
            s.close(); s.p = subprocess.Popen([FFMPEG, "-v", "error", "-ss", f"{max(0, off - 1.25) / s.film.fps:.5f}", "-i", file, "-vf", f"scale={s.W}:{s.H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        b = s.p.stdout.read(s.W * s.H * 3); s.key = (file, g0 + 1); return np.frombuffer(b, "u1").reshape(s.H, s.W, 3) if len(b) == s.W * s.H * 3 else None
    def raw(s, g, kind):
        i, f = s.film.scene(g)
        if kind == "png":
            b = np.fromfile(s.film.png(i, f), "u1"); im = cv2.imdecode(b, 1)
            if im is None: return None
            if im.shape[:2] != (s.H, s.W): im = cv2.resize(im, (s.W, s.H), interpolation=cv2.INTER_AREA)
            return im[..., ::-1].copy()
        if kind == "scene": return s.stream(os.path.join(s.film.work, "scenes", i + ".mp4"), g, f)
        if kind == "base": return s.stream(s.film.path(s.film.cfg["base"]), g, g)
    def close(s):
        if s.p: s.p.stdout.close(); s.p.kill(); s.p.wait(); s.p = None
        s.key = None


def frame(film, im, nxt, g, captions=True):
    """one finished picture"""
    i, f = film.scene(g); fx = film.fx; im = blur(smooth(im), None if g in film.cut or (fx and getattr(fx, "no_blur", lambda *_: False)(i, f)) else nxt); x = im.astype("f4")
    if fx and hasattr(fx, "picture"): x = fx.picture(x, i, f)
    x = grade(x)
    for j, kind, d in film.joins:
        k = j - g if g <= j else g - j - 1
        if kind == "whip" and k < 3: x = whip(x, k, d, g <= j)
        if kind == "deep" and k < 4: x = deep(x, k, g <= j)
        if kind == "foam" and -3 <= g - j - 1 <= 3: x = foam(x, g - j - 1)
    if film.cfg.get("end_dark") and g > film.total - 5: x = x * (1, .8, .5, .22, .04)[g - film.total + 4]
    im = np.clip(x + .5, 0, 255).astype("u1")
    if not (captions and film.words): return im
    b = Image.fromarray(im).convert("RGBA"); caption(b, (g - 1) / film.fps, film.words, FONT); return np.asarray(b.convert("RGB"))


def encoder(out, W, H, fps, draft=False):
    """every piece is written with the settings of the finished file, so that the pieces only have to be joined: no second loss of quality, and a repair does not pack the whole film again.
    At most 16 Mb/s and level 4.1: with more, a phone stopped playing the sound after 54 seconds"""
    q = ["-crf", "20", "-preset", "veryfast"] if draft else ["-crf", "17", "-preset", "slow", "-maxrate", "15500k", "-bufsize", "8M", "-x264-params", "vbv-init=0.5", "-profile:v", "high", "-level:v", "4.1" if W * H <= 1080 * 1920 else "5.2", "-g", str(fps * 2)]
    return subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", *q, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", str(fps * 512), "-movflags", "+faststart", out], stdin=subprocess.PIPE)


def build(film, lo, hi, out, size=None, draft=False, workers=None):
    """pictures lo..hi of the film as a silent clip. draft = a missing picture is replaced by the one before it and only captions are added. Returns the pictures that were missing"""
    W, H = size or film.size; cv2.setNumThreads(1); rd = Reader(film, W, H); missing = []; fx = film.fx; prev = getattr(fx, "show_previous", lambda *_: False) if fx else (lambda *_: False); first = lo - 1 if lo > 1 and prev(*film.scene(lo)) else lo
    def kind(g):
        k = film.source(g)
        if k == "png" and not draft and g not in film.cut and g < film.total and film.source(g + 1) == "base": return "base"          # the last repaired picture has no raw neighbour for its motion blur: the finished film keeps that one
        return k
    def pictures():
        last = None
        for g in range(first, min(hi + 1, film.total) + 1):
            k = kind(g); im = rd.raw(g, k) if k else None
            if im is None:
                if g <= hi: missing.append(g)
                if last is None: q = next((h for h in range(g, film.total + 1) if film.source(h) in ("png", "scene")), None); last = rd.raw(q, film.source(q)) if q else np.zeros((H, W, 3), "u1"); rd.close()
                im = last; k = k or "png"
            show = last if k != "base" and last is not None and prev(*film.scene(g)) else im; last = im; yield g, show, k
    def work(q):
        g, im, k, nx = q
        if k == "base": return im.tobytes()
        if draft: b = Image.fromarray(im).convert("RGBA"); caption(b, (g - 1) / film.fps, film.words, FONT); return np.asarray(b.convert("RGB")).tobytes()
        return frame(film, im, nx, g).tobytes()
    part = out[:-4] + ".part.mp4"; wr = encoder(part, W, H, film.fps, draft); it = pictures(); cur = next(it); workers = workers or min(8, max(2, os.cpu_count() or 4))
    with ThreadPoolExecutor(workers) as ex:
        while cur and cur[0] <= hi:
            job = []
            while cur and cur[0] <= hi and len(job) < workers * 3:
                nx = next(it, None)
                if cur[0] >= lo: job.append((*cur, nx[1] if nx and nx[2] != "base" else None))
                cur = nx
            for b in ex.map(work, job): wr.stdin.write(b)
    wr.stdin.close(); rd.close()
    if wr.wait(): raise SystemExit("ffmpeg could not write " + part)
    os.replace(part, out); return missing
