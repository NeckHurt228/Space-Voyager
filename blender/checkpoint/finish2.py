"""finish2.py clip.mp4 out.mp4 [frame out.png]: whip blur, dust, burst, sparkles, debris, emojis, captions for checkpoint2"""
import sys, os, json, math, random, subprocess
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from overlay import emoji
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(os.path.join(HERE, "tracks.json"))); FR = {t["f"]: t for t in T["frames"]}; HIT = T["hit"]; CUTS = T["cuts"]; FPS = 30
FONT = os.environ.get("CAPFONT", os.path.join(HERE, "Poppins-Bold.ttf"))
COL = dict(w="#FFFFFF", y="#FFD527", r="#FF5145", c="#51DBFF", g="#6FE75D", p="#FF81C9")
WORDS = [(0, "YOU", "w", 0.765), (0.16, "BUILD", "w", 0.765), (0.36, "YOUR", "w", 0.765), (0.49, "OWN", "w", 0.765), (0.62, "ARMY", "g", 0.765), (0.83, "BASE", "g", 0.765), (1.2, "BUT", "w", 0.765), (1.29, "THE", "w", 0.765), (1.38, "GUARD", "w", 0.765), (1.62, "SAYS", "w", 0.765), (1.95, "NO", "r", 0.765), (2.19, "KIDS", "r", 0.105)]
EMO = [(.27, .84, "\U0001FAE1", "kid", (.105, -.030), .150), (1.40, 1.86, "\U0001F624", "sgt", (.150, -.030), .150), (2.30, 2.95, "\U0001F631", "kid", (-.125, -.020), .165)]
rnd = random.Random(5)
def ease_pop(x): return 0 if x <= 0 else 1 if x >= 1 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
def blob(sz, seed):
    r = np.random.default_rng(seed); g = np.mgrid[0:sz, 0:sz].astype("f4") / sz * 2 - 1; d = np.zeros((sz, sz), "f4")
    for _ in range(9): cx, cy = r.uniform(-.42, .42, 2); q = r.uniform(.28, .50); d = np.maximum(d, np.clip(1 - np.hypot(g[1] - cx, g[0] - cy) / q, 0, 1) ** .8)
    n = cv2.resize(r.random((7, 7)).astype("f4"), (sz, sz), interpolation=cv2.INTER_CUBIC); return cv2.GaussianBlur(np.clip(d * (.65 + .6 * n), 0, 1), (0, 0), sz * .035)
BL = [blob(256, i) for i in range(6)]
def over(im, a, col, cx, cy):
    h, w = a.shape; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2)); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(im.shape[1], x0 + w), min(im.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    m = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; c = col if isinstance(col, np.ndarray) and col.ndim == 1 else np.array(col, "f4"); im[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1] * (1 - m) + c * m
def star(d, cx, cy, n, R, r, rot, fill): d.polygon([(cx + (R if i % 2 == 0 else r) * (1 + (.16 if i % 4 == 0 else 0)) * math.cos(rot + math.pi * i / n), cy + (R if i % 2 == 0 else r) * (1 + (.16 if i % 4 == 0 else 0)) * math.sin(rot + math.pi * i / n)) for i in range(2 * n)], fill=fill)
def sparkle(d, x, y, s, a): d.polygon([(x + (s if i % 4 == 0 else s * .62 if i % 4 == 2 else s * .11) * math.sin(math.pi * i / 4), y - (s if i % 4 == 0 else s * .62 if i % 4 == 2 else s * .11) * math.cos(math.pi * i / 4)) for i in range(8)], fill=(255, 255, 255, a))
PUFF = [dict(u=rnd.random(), dx=rnd.uniform(.4, 1.), up=rnd.uniform(-.2, .9), s=rnd.uniform(.17, .34), k=rnd.randrange(6), sg=rnd.choice((-1, 1)), dl=rnd.uniform(0, 2.5)) for _ in range(34)]
CHIP = [dict(vx=rnd.uniform(-.052, .052), vy=rnd.uniform(-.050, -.022), r=rnd.uniform(0, 6), w=rnd.uniform(-.7, .7), s=rnd.uniform(.012, .028), c=rnd.choice(("#C98F50", "#A9713A", "#E0AE74", "#8A5A2E"))) for _ in range(20)]
SPK = [(9, "kid", (-.10, .00), 44), (HIT + 3, "bar", (-.30, -.08), 60), (HIT + 6, "bar", (.17, -.10), 46), (HIT + 9, "bar", (-.05, -.13), 38)]
def frame(i, src):
    f = i + 1; t = i / FPS; H, W = src.shape[:2]; u = W / 1080; q = FR[f]; im = src.astype("f4"); fpx = T["fx"] * H
    # whip blur from the real camera speed
    g = lambda a, b: math.radians(FR[b]["yaw"] - FR[a]["yaw"]); v = g(f - 1, f) if f > 1 and f not in CUTS else g(f, f + 1); Lb = int(abs(math.tan(v)) * fpx * .60) if f < HIT else 0
    if Lb > 3: im = cv2.blur(im, (min(Lb, W) | 1, 1), borderType=cv2.BORDER_REPLICATE)
    # falling prop blur, only where the prop is
    if CUTS[1] <= f < HIT:
        ys = [c[1] for c in q["bar"]]; xs = [c[0] for c in q["bar"]]; dy = (np.mean(ys) - np.mean([c[1] for c in FR[max(CUTS[1], f - 1)]["bar"]])) * H * .55
        if dy > 6: m = np.zeros((H, W), "f4"); cv2.rectangle(m, (int(min(xs) * W - 20), int(min(ys) * H - dy)), (int(max(xs) * W + 20), int(max(ys) * H + dy * .3)), 1., -1); m = cv2.GaussianBlur(m, (0, 0), 18 * u)[..., None]; im = im * (1 - m) + cv2.blur(im, (1, int(dy) | 1)) * m
    k = f - HIT
    if k >= 0:
        for p in PUFF:
            a = k - p["dl"]
            if a < 0 or a > 24: continue
            e = 1 - math.exp(-a * .28); gx = q["gl"][0] + (q["gr"][0] - q["gl"][0]) * p["u"]; x = (gx + p["sg"] * p["dx"] * .20 * e) * W; y = (q["gl"][1] - .035 - p["up"] * .085 * e) * H; s = max(8, int(p["s"] * (.45 + 1.15 * e) * W)); al = .70 * min(1, a / 1.5 + .35) * max(0, 1 - a / 24) ** 1.2; over(im, cv2.resize(BL[p["k"]], (s, s)) * al, np.array(((222, 200, 168), (206, 180, 145), (190, 164, 130))[p["k"] % 3], "f4"), x, y)
    base = Image.fromarray(np.clip(im, 0, 255).astype("u1")).convert("RGBA"); SS = 2; lay = Image.new("RGBA", (W * SS, H * SS)); d = ImageDraw.Draw(lay)
    if 0 <= k <= 17:
        x0, y0 = q["land"][0], q["land"][1] - .09
        for c in CHIP:
            x, y = x0 + c["vx"] * k * 1.05, y0 + c["vy"] * k + .0034 * k * k; s = c["s"] * W * SS; r = c["r"] + c["w"] * k; cs, sn = math.cos(r), math.sin(r); d.polygon([(x * W * SS + (a_ * cs - b_ * sn) * s, y * H * SS + (a_ * sn + b_ * cs) * s * abs(math.cos(r * 1.7)) + b_ * 2) for a_, b_ in ((-.6, -.4), (.6, -.5), (.5, .4), (-.5, .5))], fill=c["c"])
    if 0 <= k <= 6:
        z = ease_pop((k + 1.6) / 3.2) * (1 if k < 5 else 1 - (k - 4) / 3.2); cx, cy = (q["land"][0] - .235) * W * SS, (q["land"][1] - .085) * H * SS; R = 128 * u * SS * z
        for col, m in (("#D9480F", 1.07), ("#FFB81F", 1.), ("#FFF7E0", .62)): star(d, cx, cy, 10, R * m, R * m * .56, .22, col)
        for j in range(9): an = .35 + j * 2 * math.pi / 9; r1, r2 = R * (1.28 + .05 * k), R * (1.56 + .06 * k); d.line([(cx + r1 * math.cos(an), cy + r1 * math.sin(an)), (cx + r2 * math.cos(an), cy + r2 * math.sin(an))], fill="#FFFFFF", width=int(11 * u * SS))
    for f0, who, off, s in SPK:
        a = f - f0
        if 0 <= a <= 8: b = q["kid"] if who == "kid" else q["land"]; z = math.sin(math.pi * (a + 1) / 10); sparkle(d, (b[0] + off[0]) * W * SS, (b[1] + off[1]) * H * SS, s * 1.5 * u * SS * z, int(255 * min(1, z * 1.4)))
    base.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    for a, b, ch, who, off, s in EMO:
        if a <= t <= b:
            z = ease_pop((t - a) / .15) * min(1, (b - t) / .13); sz = int(W * s * z)
            if sz > 5: e = emoji(ch, sz); p = q[who]; sh = Image.new("RGBA", base.size); x, y = int((p[0] + off[0]) * W - e.width / 2), int((p[1] + off[1]) * H - e.height / 2 - 8 * u * math.sin(t * 9)); base.alpha_composite(e, (max(0, min(W - e.width, x)), max(0, y)))
    wd = [w for w in WORDS if w[0] <= t + 1e-6][-1]
    if not wd[1]: return np.asarray(base.convert("RGB"))
    z = 1 + .13 * max(0, 1 - (t - wd[0]) / .12); fs = 80 * u * z; ft = ImageFont.truetype(FONT, round(fs * SS)); st = round(9.5 * u * SS); cp = Image.new("RGBA", (W * SS, int(200 * u * SS))); dc = ImageDraw.Draw(cp); c0 = (W * SS / 2, cp.height / 2)
    dc.text((c0[0] + 6 * u * SS, c0[1] + 7 * u * SS), wd[1], font=ft, anchor="mm", fill=(10, 10, 12, 150), stroke_width=st, stroke_fill=(10, 10, 12, 150)); cp = cp.filter(ImageFilter.GaussianBlur(2.5 * u * SS)); dc = ImageDraw.Draw(cp); dc.text(c0, wd[1], font=ft, anchor="mm", fill=(12, 12, 14), stroke_width=st, stroke_fill=(12, 12, 14)); dc.text(c0, wd[1], font=ft, anchor="mm", fill=COL[wd[2]])
    cp = cp.resize((W, cp.height // SS), Image.LANCZOS); base.alpha_composite(cp, (0, int(wd[3] * H - cp.height / 2))); return np.asarray(base.convert("RGB"))
if __name__ == "__main__":
    if sys.argv[1].endswith(".png"): i = int(sys.argv[3]) - 1; Image.fromarray(frame(i, np.asarray(Image.open(sys.argv[1]).convert("RGB")))).save(sys.argv[2]); sys.exit()
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", sys.argv[1]], capture_output=True, text=True).stdout.strip().split(","); W, H = int(pr[0]), int(pr[1])
    F = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, "u1").reshape(-1, H, W, 3)
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for im in ex.map(lambda i: frame(i, F[i]).tobytes(), range(len(F))): w.stdin.write(im)
    w.stdin.close(); sys.exit(w.wait())
