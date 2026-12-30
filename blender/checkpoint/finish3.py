"""finish3.py out.mp4 : joins the four clips of the 10 s preview and draws whips, dust, bursts, confetti, emojis, captions.
finish3.py --still SHOT FRAME in.png out.png : the same on one still"""
import sys, os, json, math, random, subprocess
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import finish2 as F2
from finish2 import ease_pop, BL, over, star, sparkle, FONT, COL
from overlay import emoji
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; SHOTS = {1: (0, 84, "beat2.mp4"), 2: (84, 63, "p2.mp4"), 3: (147, 54, "p3.mp4"), 4: (201, 41, "p4.mp4"), 5: (242, 58, "p5.mp4")}; NF = 300
TK = {s: json.load(open(os.path.join(HERE, f"tracks3_{s}.json"))) for s in (2, 3, 4, 5) if os.path.exists(os.path.join(HERE, f"tracks3_{s}.json"))}
# tank shot: the swings drop one frame each and the guard close-up holds two longer, so you can see who attacks (still 54 frames)
MAP = {3: [1, 3, 4, 5, 6, 7, 7, 8, 8, 9, 10, 12] + list(range(13, 55))}
for _s, _m in MAP.items():
    if _s in TK: TK[_s]["frames"] = [TK[_s]["frames"][i - 1] for i in _m] + TK[_s]["frames"][len(_m):]
WORDS = json.load(open(os.path.join(HERE, "words3.json")))      # [t, word, colour, height]
F2.WORDS = [(0, "", "w", .765)]; F2.EMO = [e if i < 2 else (e[0], 2.70, *e[2:]) for i, e in enumerate(F2.EMO)]
# shot, first s, last s (inside the shot), emoji, track, offset, size
EMO = [(2, .07, .55, "\U0001F4A1", "kid", (.0, -.105), .165), (2, 1.52, 2.02, "\U0001F60E", "kid", (-.165, -.020), .150), (3, .06, .40, "\U0001F60F", "sgt", (.150, -.045), .160), (3, .55, 1.05, "\U0001F631", "kid", (-.02, -.105), .155), (3, 1.16, 1.66, "\U0001F62D", "kid", (.0, -.105), .150),
       (4, .48, 1.05, "\U0001F929", "kid", (.170, -.035), .160), (5, .30, .86, "\U0001F633", "sgt", (.0, -.098), .150), (5, 1.18, 1.76, "\U0001F62D", "sgt", (.0, -.098), .165)]
# shot, frame, track or (track, track), kind, strength
FX = [(2, 11, ("bl", "br"), "dust", .8), (2, 11, "bar", "burst", .75), (2, 18, "bl", "dust", .45), (2, 24, "br", "dust", .45), (2, 37, "roof", "dust", .5), (2, 43, "top", "spark", 1.), (2, 46, "roof", "spark", .8), (2, 48, "br", "spark", .7),
      (3, 27, ("gl", "gr"), "dust", 1.7), (3, 27, "gm", "burst", 1.35), (3, 27, "gm", "chips", 1.4), (3, 32, "ttop", "spark", .8),
      (4, 11, "hatch", "dust", .35), (4, 13, "hatch", "spark", 1.), (4, 26, "muz", "burst", .85), (4, 26, "muz", "confetti", 1.), (5, 34, "stop", "spark", 1.), (5, 42, "stop", "spark", .7)]
RNDS = {}
def rset(key, n, seed):
    if key not in RNDS: r = random.Random(seed); RNDS[key] = [[r.random() for _ in range(9)] for _ in range(n)]
    return RNDS[key]
def pan(im, dx, L):
    """slide sideways over a mirrored copy of itself, then smear along the slide"""
    H, W = im.shape[:2]; d = np.concatenate([im, im[:, ::-1]], 1); x = (np.arange(W) - int(dx)) % (2 * W); o = d[:, x]
    return cv2.blur(cv2.blur(o, (int(L * .6) | 1, 1), borderType=cv2.BORDER_REPLICATE), (int(L * .6) | 1, 1), borderType=cv2.BORDER_REPLICATE) if L > 4 else o
def whip(im, g):
    """clip 1 was rendered without a swing at its end, so that one is slid sideways here; the other clips swing for real"""
    W = im.shape[1]
    if 80 <= g < 84: s = lambda k: -.95 * W * (k / 4.3) ** 2.4; k = g - 79; return pan(im, s(k), max(60 * k, abs(s(k) - s(k - 1)) * 1.7))
    return im
def swing(im, s, f):
    T = TK[s]; F = T["frames"]; y = lambda n: F[n - 1]["yaw"]; a, b = (f, f + 1) if f == 1 or f in T["starts"] else (f - 1, f)
    if b > len(F): return im
    L = min(int(abs(math.tan(math.radians(min(60, abs(y(b) - y(a)))))) * T["fx"] * im.shape[0] * .55), im.shape[1])
    L = int(L * min(1, max(0, (L - 15) / 80)))      # slow start and end of a swing stay readable
    return cv2.blur(cv2.blur(im, (int(L * .7) | 1, 1), borderType=cv2.BORDER_REPLICATE), (int(L * .5) | 1, 1), borderType=cv2.BORDER_REPLICATE) if L > 4 else im
def fall(im, q):
    """smear each falling thing along its own path, only where it is"""
    H, W = im.shape[:2]
    for x0, y0, x1, y1, dx, dy in q.get("mv", []):
        vx, vy = dx * W * .5, dy * H * .5; n = math.hypot(vx, vy)
        if n < 5 or n > 900: continue
        X0, Y0, X1, Y1 = [int(v) for v in (max(0, x0 * W - abs(vx) - 12), max(0, y0 * H - abs(vy) - 12), min(W, x1 * W + abs(vx) + 12), min(H, y1 * H + 14))]
        if X1 - X0 < 6 or Y1 - Y0 < 6: continue
        k = int(n) | 1; K = np.zeros((k, k), "f4"); c = k // 2; cv2.line(K, (int(c - vx / 2), int(c - vy / 2)), (int(c + vx / 2), int(c + vy / 2)), 1., 1); K /= K.sum(); P = im[Y0:Y1, X0:X1]; m = np.zeros(P.shape[:2], "f4"); b = max(4, min(14, min(P.shape[:2]) // 5)); m[b:-b, b:-b] = 1; m = cv2.GaussianBlur(m, (0, 0), b * .6)[..., None]
        im[Y0:Y1, X0:X1] = P * (1 - m) + cv2.filter2D(P, -1, K, borderType=cv2.BORDER_REPLICATE) * m
    return im
def pt(q, n): return ((q[n[0]][0] + q[n[1]][0]) / 2, (q[n[0]][1] + q[n[1]][1]) / 2, q[n[0]][0], q[n[1]][0]) if isinstance(n, (tuple, list)) else (q[n][0], q[n][1], q[n][0] - .09, q[n][0] + .09)
def fx_soft(im, s, f):
    H, W = im.shape[:2]; q = TK[s]["frames"][f - 1]; cut = [c for c in TK[s].get("cuts", []) if c <= f]
    for j, (s_, f0, n, kind, k) in enumerate(FX):
        if s_ != s or kind != "dust" or f < f0 or any(c > f0 for c in cut): continue
        c = pt(q, n)
        for r in rset(j, int(16 + 16 * k), 50 + j):
            a = f - f0 - r[0] * 2.5; life = 15 + 9 * k
            if a < 0 or a > life: continue
            e = 1 - math.exp(-a * .28); sd = 1 if r[1] > .5 else -1; x = (c[2] + (c[3] - c[2]) * r[2] + sd * (.3 + .7 * r[3]) * .17 * k * e) * W; y = (c[1] - .008 - (r[4] * 1.1 - .2) * .075 * k * e) * H; sz = max(8, int((.10 + .15 * r[5]) * k ** .6 * (.45 + 1.15 * e) * W)); al = .72 * min(1, a / 1.5 + .35) * max(0, 1 - a / life) ** 1.2
            over(im, cv2.resize(BL[int(r[6] * 5.99)], (sz, sz)) * al, np.array(((226, 205, 174), (208, 184, 150), (192, 168, 136))[int(r[7] * 2.99)], "f4"), x, y)
    return im
CONF = ("#FF5145", "#FFD527", "#51DBFF", "#6FE75D", "#FF81C9", "#FFFFFF", "#FF9E29")
def fx_hard(base, s, f):
    W, H = base.size; u = W / 1080; SS = 2; q = TK[s]["frames"][f - 1]; cut = [c for c in TK[s].get("cuts", []) if c <= f]; lay = Image.new("RGBA", (W * SS, H * SS)); d = ImageDraw.Draw(lay); used = False
    for j, (s_, f0, n, kind, k) in enumerate(FX):
        a = f - f0
        if s_ != s or a < 0 or any(c > f0 for c in cut): continue
        c = pt(q, n); X, Y = c[0] * W * SS, c[1] * H * SS
        if kind == "burst" and a <= 6:
            used = True; z = ease_pop((a + 1.6) / 3.2) * (1 if a < 5 else 1 - (a - 4) / 3.2); R = 128 * u * SS * z * k; Y -= .03 * H * SS * k
            for col, m in (("#D9480F", 1.07), ("#FFB81F", 1.), ("#FFF7E0", .62)): star(d, X, Y, 10, R * m, R * m * .56, .22, col)
            for i in range(9): an = .35 + i * 2 * math.pi / 9; r1, r2 = R * (1.28 + .05 * a), R * (1.56 + .06 * a); d.line([(X + r1 * math.cos(an), Y + r1 * math.sin(an)), (X + r2 * math.cos(an), Y + r2 * math.sin(an))], fill="#FFFFFF", width=int(11 * u * SS * k))
        if kind == "spark" and a <= 10:
            used = True
            for i, r in enumerate(rset(j, 3, 90 + j)):
                b = a - i * 1.4
                if 0 <= b <= 8: z = math.sin(math.pi * (b + 1) / 10); sparkle(d, X + (r[0] - .5) * .42 * W * SS, Y + (r[1] - .6) * .10 * H * SS, (44 + 30 * r[2]) * 1.5 * u * SS * z * k, int(255 * min(1, z * 1.4)))
        if kind in ("chips", "confetti") and a <= (18 if kind == "chips" else 34):
            used = True; cf = kind == "confetti"
            for i, r in enumerate(rset(j, 70 if cf else 24, 130 + j)):
                if cf: t = 1 - math.exp(-a * .16); x = c[0] + (-.55 + 1.15 * r[0]) * t; y = c[1] + (-.62 * (.25 + .75 * r[1])) * t + .00055 * a * a; sz = (.010 + .010 * r[2]) * W * SS; col = CONF[int(r[3] * 6.99)]
                else: x = c[0] + (r[0] - .5) * .115 * a * k; y = c[1] - .05 - (.022 + .030 * r[1]) * a * k + .0036 * a * a; sz = (.012 + .016 * r[2]) * W * SS; col = ("#C98F50", "#A9713A", "#E0AE74", "#8A5A2E", "#C2A574")[int(r[3] * 4.99)]
                ro = r[4] * 6 + (r[5] - .5) * 1.3 * a; cs, sn = math.cos(ro), math.sin(ro); fl = abs(math.cos(ro * 1.7 + r[6] * 3)); d.polygon([(x * W * SS + (p * cs - v * sn) * sz, y * H * SS + (p * sn + v * cs) * sz * (.25 + .75 * fl)) for p, v in ((-.6, -.4), (.6, -.4), (.6, .4), (-.6, .4))], fill=col)
    if used: base.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    t = (f - 1) / FPS
    for s_, a, b, ch, who, off, sz_ in EMO:
        if s_ == s and a <= t <= b:
            z = ease_pop((t - a) / .15) * min(1, (b - t) / .13); sz = int(W * sz_ * z)
            if sz > 5: e = emoji(ch, sz); p = q[who]; x, y = int((p[0] + off[0]) * W - e.width / 2), int((p[1] + off[1]) * H - e.height / 2 - 8 * u * math.sin(t * 9)); base.alpha_composite(e, (max(0, min(W - e.width, x)), max(0, min(H - e.height, y))))
def caption(base, t):
    W, H = base.size; u = W / 1080; SS = 2; wd = [w for w in WORDS if w[0] <= t + 1e-6][-1]
    if not wd[1]: return
    z = 1 + .13 * max(0, 1 - (t - wd[0]) / .12); ft = ImageFont.truetype(FONT, round(80 * u * z * SS)); st = round(9.5 * u * SS); cp = Image.new("RGBA", (W * SS, int(200 * u * SS))); dc = ImageDraw.Draw(cp); c0 = (W * SS / 2, cp.height / 2)
    dc.text((c0[0] + 6 * u * SS, c0[1] + 7 * u * SS), wd[1], font=ft, anchor="mm", fill=(10, 10, 12, 190), stroke_width=st, stroke_fill=(10, 10, 12, 190)); cp = cp.filter(ImageFilter.GaussianBlur(1.2 * u * SS)); dc = ImageDraw.Draw(cp); dc.text(c0, wd[1], font=ft, anchor="mm", fill=(12, 12, 14), stroke_width=st, stroke_fill=(12, 12, 14)); dc.text(c0, wd[1], font=ft, anchor="mm", fill=COL[wd[2]])
    cp = cp.resize((W, cp.height // SS), Image.LANCZOS); base.alpha_composite(cp, (0, int(wd[3] * H - cp.height / 2)))
def smooth(im):
    """edge smoothing on the finished picture (FXAA idea): finds stair-steps by brightness and blends along the edge, leaves flat areas and texture alone"""
    m = cv2.medianBlur(im, 3).astype("i4"); d = m.sum(2) - im.astype("i4").sum(2); lone = (d > 100) & (m.sum(2) > 380) & (m[..., 2] > m[..., 1] - 12)      # single dark specks of needle tips in front of the sky (blue or pink)
    if lone.any(): im = np.where(lone[..., None], m, im).astype("u1")
    g = im.astype("f4"); Y = g @ np.array((.299, .587, .114), "f4"); p = cv2.copyMakeBorder(Y, 1, 1, 1, 1, cv2.BORDER_REPLICATE); N_, S_, W_, E_, C_ = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:], Y; hi = np.maximum.reduce([N_, S_, W_, E_, C_]); lo = np.minimum.reduce([N_, S_, W_, E_, C_]); rng_ = hi - lo; on = rng_ > np.maximum(10, hi * .11)
    nw, ne, sw, se = p[:-2, :-2], p[:-2, 2:], p[2:, :-2], p[2:, 2:]; dx = -((nw + ne) - (sw + se)); dy = (nw + sw) - (ne + se); red = np.maximum((nw + ne + sw + se) * .03125, 1.); k = 1 / (np.minimum(abs(dx), abs(dy)) + red); dx = np.clip(dx * k, -6, 6); dy = np.clip(dy * k, -6, 6)
    H, W = Y.shape; ys, xs = np.nonzero(on); dx, dy = dx[ys, xs], dy[ys, xs]; tap = lambda t: cv2.remap(g, (xs + dx * t).astype("f4")[None], (ys + dy * t).astype("f4")[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] if len(xs) < 32000 else np.concatenate([cv2.remap(g, (xs[i:i + 32000] + dx[i:i + 32000] * t).astype("f4")[None], (ys[i:i + 32000] + dy[i:i + 32000] * t).astype("f4")[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] for i in range(0, len(xs), 32000)])
    a_ = .5 * (tap(-1 / 6) + tap(1 / 6)); b_ = .5 * a_ + .25 * (tap(-.5) + tap(.5)); yb = b_ @ np.array((.299, .587, .114), "f4"); bad = (yb < lo[ys, xs]) | (yb > hi[ys, xs]); b_[bad] = a_[bad]; o = im.copy(); o[ys, xs] = np.clip(b_ + .5, 0, 255).astype("u1"); return o
def frame(s, f, src):
    """s = shot 1..4, f = frame inside the shot from 1, src = uint8 RGB"""
    g = SHOTS[s][0] + f - 1
    src = smooth(src)
    if s == 1: im = F2.frame(f - 1, whip(src, g)); base = Image.fromarray(im).convert("RGBA")
    else: im = swing(fx_soft(fall(src.astype("f4").copy(), TK[s]["frames"][f - 1]), s, f), s, f); base = Image.fromarray(np.clip(im, 0, 255).astype("u1")).convert("RGBA"); fx_hard(base, s, f)
    caption(base, g / FPS); return np.asarray(base.convert("RGB"))
def pick(s, f): return MAP[s][f - 1] if s in MAP else f      # which rendered frame plays at this moment
def read(p, W, H): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, "u1").reshape(-1, H, W, 3)
if __name__ == "__main__":
    if sys.argv[1] == "--still": Image.fromarray(frame(int(sys.argv[2]), int(sys.argv[3]), np.asarray(Image.open(sys.argv[4]).convert("RGB")))).save(sys.argv[5]); sys.exit()
    W, H = 1080, 1920; w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
    for s, (o, n, p) in SHOTS.items():
        F = read(os.path.join(HERE, p), W, H); assert len(F) == n, (p, len(F), n)
        with ThreadPoolExecutor(4) as ex:
            for b in ex.map(lambda i: frame(s, i + 1, F[pick(s, i + 1) - 1]).tobytes(), range(n)): w.stdin.write(b)
        del F
    w.stdin.close(); sys.exit(w.wait())
