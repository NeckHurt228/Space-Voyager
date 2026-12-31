"""surfaces.py OUT_FOLDER : paints the surface pictures of the duck story once (about a minute), so that nothing in the film is one flat colour.
Every picture is built up like the real thing: base paint, bleaching, dents, chips with rust rims, rust that runs down from the chips and seams, grime, lettering that
wears off with the paint. Colour pictures carry the roughness in the alpha channel (0 = wet, 1 = dull). steel.png is a set of masks (chips, runs, fading, fine height)
that any painted metal can use in its own colour. Only numpy, OpenCV and Pillow; the brands are invented."""
import os, sys, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
OUT = sys.argv[1] if len(sys.argv) > 1 else "surfaces"; HERE = os.path.dirname(os.path.abspath(__file__))
FD = next((p for p in (os.environ.get("KITFONTS", ""), os.path.join(HERE, "..", "..", ".claude/skills/blender-shots/fonts"), "/tmp/claude-0/s/300322846217/scratchpad/blenderkit/Blender Kit/.claude/skills/blender-shots/fonts") if p and os.path.isdir(p)), None)
def font(n, s):
    try: return ImageFont.truetype(os.path.join(FD, n), int(s))
    except Exception: return ImageFont.load_default(int(s))
ANTON, BEBAS, MONT, MONO = "Anton-Regular.ttf", "BebasNeue-Regular.ttf", "Montserrat-Bold.ttf", "ShareTechMono-Regular.ttf"
hexc = lambda c: np.array([int(c.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], "f4")
cl = lambda x: np.clip(x, 0, 1)
def ss(a, b, x): u = cl((x - a) / (b - a)); return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- building blocks
def nz(h, w, cx, cy, seed, oc=5, gain=.55):
    """noise 0..1 that repeats without a seam: cx by cy lumps, oc finer layers"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), "f4"); a, t = 1., 0.
    for o in range(oc):
        nx, ny = max(1, int(cx * 2 ** o)), max(1, int(cy * 2 ** o))
        if nx > w or ny > h: break
        g = np.pad(r.random((ny, nx)).astype("f4"), 3, mode="wrap"); M = np.float32([[w / nx, 0, -2.5 * w / nx - .5], [0, h / ny, -2.5 * h / ny - .5]]); out += a * cv2.warpAffine(g, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); t += a; a *= gain
    out /= t; lo, hi = np.percentile(out, (1, 99)); return cl((out - lo) / (hi - lo))
def warp(im, dx, dy=0.):
    h, w = im.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype="f4"), np.arange(h, dtype="f4")); return cv2.remap(im, (X + dx).astype("f4") % w, (Y + dy).astype("f4") % h, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def chips(h, w, px, seed, amount=.5, edge=None):
    """places where paint is gone: small ragged flakes in clusters. px = pixels per metre, edge = map of where it is knocked most"""
    fl = nz(h, w, w / px * 9, h / px * 9, seed, 5, .72); sp = nz(h, w, w / px * 34, h / px * 34, seed + 1, 3, .7); cu = nz(h, w, w / px * .9, h / px * .9, seed + 2, 3); k = fl * .62 + sp * .38 + (cu - .5) * .42 + (0 if edge is None else edge * .34); th = np.quantile(k, 1 - .030 * amount * 2) if edge is None else np.quantile(k, 1 - .045 * amount * 2); return ss(th, th + .035, k)
def runs(src, px, seed, length=.55, wob=.012, wrap=True):
    """water carries rust and dirt down from the source: a streak under every spot, fading out, never quite straight"""
    h, w = src.shape; r = np.random.default_rng(seed); g = nz(1, w, w / px * 26, 1, seed, 3)[0]; dec = np.exp(-1 / (px * length * (.18 + 1.6 * g ** 1.6))).astype("f4"); keep = (.35 + .65 * nz(1, w, w / px * 60, 1, seed + 5, 2)[0]).astype("f4"); acc = np.zeros(w, "f4"); out = np.zeros_like(src)
    for ps in range(2 if wrap else 1):
        for y in range(h): acc = np.maximum(acc * dec, src[y] * keep); out[y] = np.maximum(out[y], acc)
    out = warp(out, (nz(h, w, w / px * 1.5, h / px * 2.2, seed + 6, 3) - .5) * px * wob * 2); return cv2.GaussianBlur(out, (0, 0), max(.6, px * .0018), sigmaY=max(.6, px * .004))
def scratches(h, w, px, n, seed, ang=(0, 180), length=(.04, .5)):
    r = random.Random(seed); m = np.zeros((h, w), "f4")
    for _ in range(n):
        x, y, a, l = r.uniform(0, w), r.uniform(0, h), math.radians(r.uniform(*ang)), r.uniform(*length) ** 1.0 * px; P = [(x + l * t * math.cos(a) + r.gauss(0, px * .003), y + l * t * math.sin(a) + r.gauss(0, px * .003)) for t in np.linspace(0, 1, 5)]; cv2.polylines(m, [np.int32(np.array(P) * 8)], False, r.uniform(.35, 1.), 1, cv2.LINE_AA, 3)
    return m
def over(c, m, col): m = np.asarray(m, "f4")[..., None]; return c * (1 - m) + (hexc(col) if isinstance(col, str) else col) * m
def shade(c, m, k): return c * (1 + np.asarray(m, "f4")[..., None] * (k - 1))
def save(name, c, rough=None):
    c = (cl(c) * 255 + .5).astype("u1"); c = c[..., ::-1] if c.ndim == 3 else c
    if rough is not None: c = np.dstack([c, (cl(rough) * 255 + .5).astype("u1")])
    cv2.imwrite(os.path.join(OUT, name), c, [cv2.IMWRITE_PNG_COMPRESSION, 3]); return name
def text(h, w, items):
    """lettering as a mask: (words, font, height in px, x, y, anchor)"""
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for q in items: d.text((q[3], q[4]), q[0], 255, font(q[1], q[2]), q[5] if len(q) > 5 else "lm")
    return np.asarray(im, "f4") / 255


# ---------------------------------------------------------------- painted steel in any colour
def painted(h, w, px, col, seed, wear=.5, seams=(), rails=True, lettering=None, letter="#F2F0E8", grime=.6, wrap=False):
    """one sheet of old painted steel. seams = heights in px where rust starts, lettering = mask"""
    base = hexc(col); H = np.linspace(0, 1, h, dtype="f4")[:, None] * np.ones((1, w), "f4"); c = np.ones((h, w, 3), "f4") * base; big = nz(h, w, w / px * .35, h / px * .5, seed, 4); mid = nz(h, w, w / px * 2.2, h / px * 1.6, seed + 1, 5); fine = nz(h, w, w / px * 30, h / px * 30, seed + 2, 3)
    pale = base * .55 + .45 * np.array((.86, .84, .80), "f4") * (.35 + .65 * base.mean() / max(base.max(), .01)); c = over(c, ss(.35, .95, big) * .38 * (1 - .4 * H), pale); c = shade(c, mid - .5, 1.30); c = shade(c, fine - .5, 1.12)
    e = np.zeros((h, w), "f4")
    if rails: k = .10 * px; Y, X = np.arange(h)[:, None], np.arange(w)[None]; e = np.maximum(np.exp(-np.minimum(Y, h - 1 - Y) / k), np.exp(-np.minimum(X, w - 1 - X) / k)).astype("f4")
    ch = chips(h, w, px, seed + 10, wear, e if rails else None); sc = scratches(h, w, px, int(w * h / px / px * 5 * wear), seed + 11) * .8
    if lettering is not None: wo = cl(lettering * (1 - ch * .9) * (1 - ss(.62, .9, mid * .6 + fine * .4) * .30) - sc * .5); c = over(c, wo * .93, letter)
    src = ch * ss(.35, .75, nz(h, w, w / px * 1.2, h / px * 1.2, seed + 12, 3))
    for y in seams: y = int(y); src[max(0, y - 2):y + 3] = np.maximum(src[max(0, y - 2):y + 3], ss(.55, .85, nz(1, w, w / px * 7, 1, seed + int(y), 4)) * .9)
    ru = runs(src, px, seed + 13, .5, wrap=wrap); gr = runs(ss(.45, .9, nz(h, w, w / px * 5, h / px * .8, seed + 14, 3)) * .8, px, seed + 15, 1.2, wrap=wrap)
    c = shade(c, gr * grime * .75, .48); c = over(c, ru * .62 * (.6 + .4 * fine), "#7A3F1B"); rim = cl(cv2.GaussianBlur(ch, (0, 0), px * .006) * 1.9); c = over(c, rim * .55, "#8A4A20"); c = over(c, ch, np.stack([.24 + .24 * fine, .12 + .13 * fine, .07 + .06 * fine], -1)); c = over(c, sc * .40, "#C9C6BC")
    if rails: c = over(c, ss(.80, 1.02, H + (mid - .5) * .22) * .55 * grime, "#4E4335"); c = shade(c, ss(.0, .05, .05 - H) * .5, .7)
    ro = .40 + .18 * mid + .35 * ch + .22 * ru + .12 * gr; return c, ro, ch, ru
def steel():
    n, px = 2048, 512; ch = chips(n, n, px, 3, .5); g = nz(n, n, 5, 5, 8, 4); sm = np.zeros((n, n), "f4")
    ru = runs(np.maximum(ch * ss(.4, .8, g), ss(.80, .95, nz(n, n, 30, 6, 21, 3)) * .5), px, 5, .55); fade = nz(n, n, 3, 4, 9, 6, .62); fine = cl(.5 + (nz(n, n, 90, 90, 11, 4, .7) - .5) * .5 - ch * .45 - scratches(n, n, px, 90, 7) * .35 + (nz(n, n, 9, 9, 12, 3) - .5) * .35)
    cv2.imwrite(os.path.join(OUT, "steel.png"), (np.dstack([fade, ru, ch, fine]) * 255).astype("u1"), [cv2.IMWRITE_PNG_COMPRESSION, 3])       # cv2 writes B, G, R, A: red = chips, green = runs, blue = fading, alpha = height


# ---------------------------------------------------------------- freight boxes: long side, door end, roof
BRANDS = {"#C2452D": ("SEAGOOSE", "SGSU", "#F4F1E8"), "#2C62A8": ("MOBY BOX", "MOBU", "#F4F1E8"), "#D9A12B": ("PUFFIN LINE", "PFNU", "#1E2C4A"), "#7B8794": ("OCTO FREIGHT", "OCTU", "#F0EEE6"), "#A33A5B": ("WOBBLE", "WBLU", "#F6E9D8"), "#3E8E9E": ("DRIFTER", "DRFU", "#F4F1E8"), "#D9722B": ("OLD WHALE", "OWHU", "#2A2320"), "#E4E1D8": ("CODFATHER", "CODU", "#1F3E6E")}
def icon(h, w, kind, x, y, s):
    """little company signs: goose, whale, waves, octopus ..."""
    m = np.zeros((h, w), "u1"); q = lambda *p: (int(x + p[0] * s), int(y + p[1] * s))
    if kind % 4 == 0: cv2.ellipse(m, q(0, .1), (int(.42 * s), int(.24 * s)), 0, 0, 360, 255, -1, cv2.LINE_AA); cv2.fillPoly(m, [np.int32([q(.25, .05), q(.42, -.42), q(.54, -.40), q(.42, .15)])], 255, cv2.LINE_AA); cv2.circle(m, q(.50, -.42), int(.11 * s), 255, -1, cv2.LINE_AA); cv2.fillPoly(m, [np.int32([q(.58, -.46), q(.80, -.38), q(.58, -.34)])], 255, cv2.LINE_AA); cv2.fillPoly(m, [np.int32([q(-.35, .0), q(-.66, -.16), q(-.38, .2)])], 255, cv2.LINE_AA)
    elif kind % 4 == 1: cv2.ellipse(m, q(0, 0), (int(.50 * s), int(.30 * s)), 0, 0, 360, 255, -1, cv2.LINE_AA); cv2.fillPoly(m, [np.int32([q(-.42, .05), q(-.72, -.30), q(-.60, -.02), q(-.80, .22)])], 255, cv2.LINE_AA); cv2.circle(m, q(.28, -.04), max(2, int(.035 * s)), 0, -1, cv2.LINE_AA); cv2.ellipse(m, q(.30, .16), (int(.24 * s), int(.10 * s)), 0, 0, 90, 0, max(2, int(.03 * s)), cv2.LINE_AA)
    elif kind % 4 == 2:
        for k in range(3): cv2.polylines(m, [np.int32([q(-.6 + 1.2 * t, -.28 + .28 * k + .09 * math.sin(t * 15.7)) for t in np.linspace(0, 1, 50)])], False, 255, max(3, int(.10 * s)), cv2.LINE_AA)
    else:
        cv2.circle(m, q(0, -.15), int(.30 * s), 255, -1, cv2.LINE_AA)
        for k in range(5): cv2.polylines(m, [np.int32([q((k - 2) * .13 + .06 * math.sin(t * 6 + k), .05 + .45 * t) for t in np.linspace(0, 1, 16)])], False, 255, max(3, int(.09 * s)), cv2.LINE_AA)
    return m.astype("f4") / 255
def box(k, col):
    name, code, ink = BRANDS[col]; sd = 100 + 37 * k; px = 380; w, h = int(6.0 * px), int(2.6 * px); num = f"{(48215 + 7919 * k) % 900000 + 100000}"; big = .98 * px if len(name) < 9 else .80 * px; tw = font(ANTON, big).getlength(name); x0 = w / 2 - tw / 2 + .30 * px
    t = text(h, w, [(name, ANTON, big, x0, h * .50), (f"{code} {num} {k % 10}", MONO, .17 * px, w - .25 * px, .27 * px, "rm"), ("22G1", MONO, .13 * px, w - .25 * px, .45 * px, "rm"), (f"{code} {num}", MONO, .12 * px, .25 * px, h - .30 * px, "lm")]); t = np.maximum(t, icon(h, w, k, x0 - .55 * px, h * .50, .62 * px))
    v = ((np.arange(w) / px) % .30) / .30; val = ss(.32, .5, v) * (1 - ss(.80, .98, v)); c, ro, ch, ru = painted(h, w, px, col, sd, .55, (.07 * px, h - .10 * px), True, t, ink); c = shade(c, np.ones((h, 1), "f4") * val[None], .80); c = over(c, ss(.75, .98, np.linspace(0, 1, h, dtype="f4")[:, None] * np.ones((1, w), "f4")) * val[None] * .35, "#3A3228"); save(f"box{k}_side.png", c, ro)
    w = int(2.44 * px); c, ro, ch, ru = painted(h, w, px, col, sd + 5, .55, (.10 * px, h - .12 * px, h * .5), True, np.maximum(text(h, w, [(f"{code} {num} {k % 10}", MONO, .115 * px, w - .14 * px, .30 * px, "rm"), ("22G1", MONO, .10 * px, w - .14 * px, .43 * px, "rm")] + [(s, MONO, .062 * px, w - .14 * px, (.62 + .085 * i) * px, "rm") for i, s in enumerate(("MAX.GR. 30480 KG", "TARE 2230 KG", "NET 28250 KG", "CU.CAP. 33.2 CUM"))] + [(name, ANTON, .25 * px, .16 * px, .36 * px)]), 0), ink)
    y = int(1.62 * px)                                            # yellow and black warning stripe, a stickers block, the dark gap between the two doors
    for i in range(-2, 40): cv2.fillPoly(c, [np.int32([(int(.12 * px) + i * 26, y), (int(.12 * px) + i * 26 + 13, y), (int(.12 * px) + i * 26 + 33, y + 38), (int(.12 * px) + i * 26 + 20, y + 38)])], (.10, .10, .10) if i % 2 else (.86, .66, .10), cv2.LINE_AA) if 0 <= i * 26 < .62 * px else None
    cv2.rectangle(c, (int(1.62 * px), int(1.72 * px)), (int(1.84 * px), int(1.86 * px)), (.83, .84, .80), -1); cv2.rectangle(c, (int(1.64 * px), int(1.74 * px)), (int(1.82 * px), int(1.77 * px)), (.20, .32, .55), -1); [cv2.line(c, (int(1.65 * px), int((1.79 + .02 * i) * px)), (int((1.80 - .03 * (i % 2)) * px), int((1.79 + .02 * i) * px)), (.3, .3, .3), 1) for i in range(3)]
    x = np.abs(np.arange(w) - w / 2); c = shade(c, np.ones((h, 1), "f4") * ss(.030 * px, .0, x)[None], .12); save(f"box{k}_end.png", c, ro)
    w, h = int(6.0 * 160), int(2.44 * 160); c, ro, ch, ru = painted(h, w, 160, col, sd + 9, .8, (), True); pud = ss(.52, .60, nz(h, w, 7, 3, sd + 3, 4)); c = over(c, ss(.35, .8, nz(h, w, 9, 4, sd + 4, 5)) * .5, "#6E6656"); c = shade(c, pud, .62); save(f"box{k}_roof.png", c, ro * (1 - pud) + .08 * pud)


# ---------------------------------------------------------------- the ship: long side, stern, deck, white superstructure
def plates(h, w, px, pw, ph, seed, z0=0):
    """weld lines of the plates (dark thin line, light bead) and a slightly different shade per plate"""
    r = random.Random(seed); ln = np.zeros((h, w), "f4"); sh = np.zeros((h, w), "f4"); row = 0; y = z0
    while y < h:
        y1 = int(y + ph * px); x = int(-r.uniform(0, pw) * px)
        while x < w: x1 = int(x + pw * px); sh[max(0, int(y)):y1, max(0, x):max(0, x1)] = r.uniform(-1, 1); cv2.line(ln, (x1, int(y)), (x1, y1), 1., max(1, int(px * .012)), cv2.LINE_AA); x = x1
        cv2.line(ln, (0, y1), (w, y1), 1., max(1, int(px * .012)), cv2.LINE_AA); y = y1; row += 1
    bow = np.zeros_like(ln)                                       # the steel sinks in a little between the frames ("hungry horse" look)
    X = np.arange(w) / px; bow[:] = (np.sin(X * 2 * math.pi / .8) * .5 + .5)[None]; return ln, sh, bow
def hull(stern):
    px = 116 if stern else 92; w = int((17.2 if stern else 64) * px); h = int(12. * px); boot = int(6.35 * px); sd = 900 if stern else 940; ln, sh, bow = plates(h, w, px, 5.2, 1.9, sd); Y = np.arange(h, dtype="f4")[:, None] / px * np.ones((1, w), "f4"); wl = Y + (nz(h, w, w / px * .5, 4, sd + 1, 4) - .5) * .10
    if stern: items = [("WOBBLE QUEEN", ANTON, 1.45 * px, w / 2, 1.95 * px, "mm"), ("PORT QUACKINGTON", MONT, .62 * px, w / 2, 3.45 * px, "mm")]
    else: items = [("WOBBLE LINE", ANTON, 4.0 * px, w * .50, 3.15 * px, "mm"), ("WOBBLE QUEEN", ANTON, 1.0 * px, w - 9.5 * px, 1.35 * px, "mm")]
    for xx in ((1.0, 16.2) if stern else (3.0, 32., 58.)):        # draft marks
        for i in range(14): items.append((f"{(18 - i) * 1 / 2:.0f}M" if i % 2 == 0 else "-", MONT, .26 * px, xx * px, (4.6 + .5 * i) * px, "mm"))
    t = text(h, w, items); c, ro, ch, ru = painted(h, w, px, "#22334E", sd + 2, .55, (.30 * px, 2.2 * px, 4.1 * px, boot), False, t, "#ECE9E0", .8); c = shade(c, sh, 1.13); c = shade(c, bow, .90)
    red = ss(6.30, 6.36, wl); c2, r2, *_ = painted(h, w, px, "#8E2F24", sd + 3, .9, (7.5 * px,), False, None, grime=.5); c = c * (1 - red[..., None]) + c2 * red[..., None]; c = over(c, ss(6.02, 6.05, wl) * (1 - ss(6.28, 6.31, wl)) * (1 - ch * .8) * .92, "#DEDBD0")
    alg = ss(6.2, 7.4, wl + (nz(h, w, w / px * 1.5, 14, sd + 4, 5) - .5) * 1.6) * (1 - ss(9, 12, Y)); c = over(c, alg * .42 * (.3 + .7 * nz(h, w, w / px * 1.1, 6, sd + 8, 5)), "#3C4A2A"); bar = ss(.74, .84, nz(h, w, w / px * 26, h / px * 26, sd + 5, 2, .6)) * ss(6.6, 8., Y) * ss(.52, .78, nz(h, w, w / px * .9, 7, sd + 9, 4)); c = over(c, bar * .5, "#B9B3A0"); c = shade(c, ln, .52); c = over(c, cv2.GaussianBlur(ln, (0, 0), 2.) * .25, "#7A3F1B")
    holes = (((2.2, 1.0), (15.0, 1.0), (4.9, 5.2), (12.4, 5.2)) if stern else tuple((x, y) for x in range(3, 62, 7) for y in (5.35,))); mk = np.zeros((h, w), "f4")
    for x, y in holes: cv2.circle(mk, (int(x * px), int(y * px)), int(.17 * px), 1., -1, cv2.LINE_AA)
    ru2 = runs(mk, px, sd + 7, 1.1, wrap=False); c = over(c, cl(ru2 - mk) * .55, "#6E3A1A"); c = over(c, cl(cv2.GaussianBlur(mk, (0, 0), px * .05) * 1.5 - mk) * .5, "#90A0B4"); c = over(c, mk, "#0A0D12"); save("hull_stern.png" if stern else "hull_side.png", c, cl(ro + .1 * red - .25 * ss(5.6, 6.6, wl) * (1 - ss(7, 8, wl))))
def deck():
    n, px = 2048, 340; c, ro, ch, ru = painted(n, n, px, "#4F6B58", 1200, .8, (), False, None, grime=0, wrap=True); pat = np.zeros((n, n), "f4")
    walk = ss(.45, .8, nz(n, n, 3, 2, 1203, 5)); c = over(c, walk * .20, "#7C8478"); ln, sh, bow = plates(n, n, px, 3.01, 1.5055, 1204); c = shade(c, ln, .55); c = shade(c, sh, 1.10); pud = ss(.56, .62, nz(n, n, 4, 4, 1205, 5)); c = shade(c, cl(cv2.GaussianBlur(pud, (0, 0), 6)), .74)
    for i in range(6):                                            # rubber marks and grease
        r = random.Random(i); m = np.zeros((n, n), "f4"); cv2.ellipse(m, (r.randrange(n), r.randrange(n)), (r.randrange(200, 700), r.randrange(100, 500)), r.randrange(180), 0, r.randrange(40, 160), 1., r.randrange(8, 22), cv2.LINE_AA); c = shade(c, m * nz(n, n, 40, 40, 1210 + i, 3) * .55, .35)
    grit = nz(n, n, 260, 260, 1206, 2); c = shade(c, grit - .5, 1.25); save("deck.png", c, (.62 + .2 * grit) * (1 - pud * .45))
def white():
    n, px = 2048, 340; c, ro, ch, ru = painted(n, n, px, "#E6E4DC", 1300, .25, (n * .25, n * .5, n * .75, n - 3), False, None, grime=.55, wrap=True); ln, sh, bow = plates(n, n, px, 3.01, 1.5055, 1304); c = shade(c, ln, .80); c = shade(c, sh, 1.04); save("white.png", c, ro)


# ---------------------------------------------------------------- quay, wood, trash can, shark
def concrete():
    n, px = 3072, 384; a, b, f = nz(n, n, 5, 5, 1, 7, .62), nz(n, n, 22, 22, 2, 5, .6), nz(n, n, 300, 300, 3, 3, .8); c = np.ones((n, n, 3), "f4") * hexc("#9C988D"); c = shade(c, a - .5, 1.36); c = shade(c, b - .5, 1.20); c = shade(c, f - .5, 1.22); peb = ss(.80, .88, nz(n, n, 190, 190, 4, 2, .6)); c = over(c, peb * .5, "#6D6A62"); peb = ss(.82, .90, nz(n, n, 170, 170, 14, 2, .6)); c = over(c, peb * .4, "#C9C4B4")
    st = np.zeros((n, n), "f4"); ln = np.zeros((n, n), "f4")
    for k in (0, 1): p = int((k + .5) * n / 2); cv2.line(ln, (p, 0), (p, n), 1., 8); cv2.line(ln, (0, p), (n, p), 1., 8)
    r = random.Random(3); cr = np.zeros((n, n), "f4")
    for i in range(9):                                            # cracks that branch
        x, y, an = r.uniform(0, n), r.uniform(0, n), r.uniform(0, 6.28); br = [(x, y, an, 90)]
        while br:
            x, y, an, l = br.pop()
            for s in range(l):
                x2, y2 = x + 13 * math.cos(an), y + 13 * math.sin(an); cv2.line(cr, (int(x) % n, int(y) % n), (int(x) % n + int(x2 - x), int(y) % n + int(y2 - y)), .9, r.choice((1, 2, 3)), cv2.LINE_AA); x, y = x2, y2; an += r.gauss(0, .32)
                if r.random() < .012 and l > 30: br.append((x, y, an + r.choice((-1, 1)) * .9, l // 3))
    for i in range(26): cv2.ellipse(st, (r.randrange(n), r.randrange(n)), (r.randrange(16, 170), r.randrange(16, 130)), r.randrange(180), 0, 360, r.uniform(.3, .9), -1, cv2.LINE_AA)
    st = cv2.GaussianBlur(st, (0, 0), 16) * ss(.25, .7, nz(n, n, 26, 26, 7, 5)); tr = np.zeros((n, n), "f4")
    for i in range(5):
        y = r.randrange(n); a0 = r.uniform(-.25, .25); [cv2.polylines(tr, [np.int32([(x, y + o + a0 * x + 40 * math.sin(x / 700 + i)) for x in range(-20, n + 40, 40)])], False, .6, 44, cv2.LINE_AA) for o in (0, 330)]
    tread = .5 + .5 * np.sign(np.sin((np.arange(n)[None] + .7 * (np.arange(n)[:, None] % 44)) * .28)); c = shade(c, cv2.GaussianBlur(tr, (0, 0), 3) * (.35 + .65 * tread) * ss(.30, .75, b) * .55, .45); c = shade(c, st, .42); c = shade(c, cr, .32); c = over(c, cl(cv2.GaussianBlur(cr, (0, 0), 5) * 1.4) * .2, "#D0CCBE"); c = shade(c, ln, .30); c = shade(c, cv2.GaussianBlur(ln, (0, 0), 14) * 1.6, .75); pud = ss(.60, .64, nz(n, n, 4, 4, 8, 5)); c = shade(c, cl(cv2.GaussianBlur(pud, (0, 0), 9) * 1.1), .62); gum = np.zeros((n, n), "f4"); [cv2.circle(gum, (r.randrange(n), r.randrange(n)), r.randrange(4, 9), 1., -1, cv2.LINE_AA) for _ in range(70)]; c = shade(c, gum, .5); save("concrete.png", c, (.86 - .1 * st) * (1 - pud) + .05 * pud)
def wood():
    """grain runs along the picture: 2 m long, 1 m of width. Light, so any wood colour can be multiplied on it"""
    w, h = 2048, 1024; ring = nz(h, w, 1.5, 9, 31, 4, .5); y = np.arange(h, dtype="f4")[:, None] / h; r = random.Random(8); d = np.zeros((h, w), "f4"); X, Y = np.meshgrid(np.arange(w, dtype="f4"), np.arange(h, dtype="f4")); kn = np.zeros((h, w), "f4")
    for i in range(15):
        kx, ky, s = r.uniform(60, w - 60), r.uniform(40, h - 40), r.uniform(9, 26); q = ((X - kx) / (s * 3.4)) ** 2 + ((Y - ky) / s) ** 2; d += np.exp(-q * .35) * np.sign(Y - ky) * s * 1.1; kn = np.maximum(kn, np.exp(-(((X - kx) / (s * 1.05)) ** 2 + ((Y - ky) / (s * .62)) ** 2) ** 1.6))
    g = .5 + .5 * np.sin((Y + d + (ring - .5) * 150) * .36 + 2.2 * nz(h, w, 3, 40, 32, 3)); fib = nz(h, w, 14, 420, 33, 3, .7); por = ss(.72, .95, nz(h, w, 60, 500, 34, 2)); v = .60 + .26 * g + .22 * (fib - .5) - .30 * por * g; v = v * (1 - .62 * kn); v -= .5 * ss(.86, .93, nz(h, w, 2.2, 150, 35, 3)) * .5; c = np.stack([v, v * .985, v * .96], -1); c = over(c, kn * .55, "#4A2B16"); sc = scratches(h, w, 1024, 60, 5, (-25, 25), (.03, .4)); c = over(c, sc * .35, "#F0E4CC"); st = ss(.62, .85, nz(h, w, 4, 3, 36, 5)); c = shade(c, st * .5, .55); save("wood.png", c, .62 + .22 * fib - .2 * st)
def can():
    w, h, px = 2048, 900, 980; n = np.random.default_rng(5); P = n.uniform(0, 1, (2600, 2)) * (w, h); lab = np.zeros((h, w), "f4"); sd = cv2.Subdiv2D((0, 0, w + 1, h + 1)); [sd.insert((float(a), float(b))) for a, b in P]; fc, _ = sd.getVoronoiFacetList([])
    for f in fc: cv2.fillConvexPoly(lab, np.int32(f), float(n.random()))
    lab = cv2.GaussianBlur(warp(lab, (nz(h, w, 40, 18, 2, 3) - .5) * 26, (nz(h, w, 40, 18, 3, 3) - .5) * 26), (0, 0), 1.6); c = np.ones((h, w, 3), "f4") * hexc("#8E979C"); c = shade(c, lab - .5, 1.12); c = shade(c, nz(h, w, 6, 3, 4, 5) - .5, 1.35); fine = nz(h, w, 90, 40, 6, 3); e = np.zeros((h, w), "f4"); Y = np.arange(h, dtype="f4")[:, None] / h * np.ones((1, w), "f4"); e = np.exp(-Y / .04) + np.exp(-(1 - Y) / .10); ch = chips(h, w, px, 9, .9, e); ru = runs(np.maximum(ch, ss(.72, .95, nz(h, w, 60, 5, 11, 3)) * .5), px, 8, .30, wrap=False); t = text(h, w, [("7", ANTON, 330, w * .75, h * .47, "mm"), ("KEEP HARBOR CLEAN", BEBAS, 86, w * .75, h * .76, "mm"), ("7", ANTON, 330, w * .25, h * .47, "mm")]); c = over(c, t * (1 - ch) * (.55 + .4 * fine), "#E9E6DA"); c = over(c, ru * .65, "#7D4523"); c = over(c, ch, np.stack([.34 + .2 * fine, .18 + .11 * fine, .10 + .05 * fine], -1)); c = over(c, scratches(h, w, px, 120, 4) * .5, "#DADFE0"); c = over(c, ss(.72, 1., Y + (fine - .5) * .3) * .6, "#4A4034"); save("can.png", c, .30 + .25 * lab + .4 * ch + .3 * ru)
def shark():
    """u = tail to nose, v = once around (0 = his left flank, .25 = back, .5 = right flank, .75 = belly)"""
    w, h = 3072, 1536; U, V = np.meshgrid(np.linspace(0, 1, w, dtype="f4"), np.linspace(0, 1, h, endpoint=False, dtype="f4")); up = np.sin(V * 2 * math.pi); big, mid, fine = nz(h, w, 7, 7, 51, 5, .6), nz(h, w, 26, 22, 52, 5, .62), nz(h, w, 220, 130, 53, 3, .75); jag = (nz(h, w, 34, 3, 54, 5, .66) - .5) * .30 + (mid - .5) * .10; line = up - (.02 + .10 * np.sin(U * 9 + 1.) * (1 - ss(.70, .82, U)) + .16 * ss(.86, .97, U)) + jag
    c = np.ones((h, w, 3), "f4") * hexc("#3E5A70"); c = over(c, ss(.1, .95, up) * .65, "#22384A"); c = shade(c, big - .5, 1.45); c = shade(c, mid - .5, 1.28); spots = ss(.70, .80, nz(h, w, 60, 34, 55, 3, .6)); c = shade(c, spots * .22, .75); pale = ss(.72, .84, nz(h, w, 48, 26, 56, 4, .6)); c = over(c, pale * .10, "#8FA9B8")
    bel = np.ones((h, w, 3), "f4") * hexc("#E3E6E2"); bel = shade(bel, mid - .5, 1.12); bel = over(bel, ss(.60, .85, big) * .25, "#C9B9A8"); wm = ss(.05, -.05, line)[..., None]; c = c * (1 - wm) + bel * wm; c = shade(c, np.exp(-(line / .05) ** 2) * .30, .62); hgt = .5 + (fine - .5) * .22
    r = random.Random(12); sc = np.zeros((h, w), "f4"); hi = np.zeros((h, w), "f4")                          # old bite marks and scratches from fights: pale lines, some with a pink heart
    for i in range(46):
        x, y = r.uniform(.12, .95) * w, r.uniform(0, 1) * h; a, l = r.gauss(0, .5), r.uniform(30, 320); P = np.int32([(x + l * t * math.cos(a), (y + l * t * math.sin(a) + 14 * math.sin(t * 3 + i))) for t in np.linspace(0, 1, 12)]); cv2.polylines(sc, [P], False, r.uniform(.4, 1.), r.choice((1, 2, 2, 3, 5)), cv2.LINE_AA)
        if i in (9, 27): [cv2.ellipse(sc, (int(x), int(y)), (70, 46), 20, 20 + 24 * k, 30 + 24 * k, 1., 9, cv2.LINE_AA) for k in range(7)]
    c = over(c, sc * .62, "#B9C6CB"); hgt -= sc * .20; X = U * 4.48 - 2.35
    for sgn in (0, 1):                                            # five gill slits on each flank, wrinkles behind the mouth, pores on the snout
        ph = lambda v: ((v + .25) % 1) - .25 if sgn == 0 else v - .5
        dv = ph(V) * (1 if sgn == 0 else -1)
        for k in range(5): xg = .30 + .115 * k + dv * .75 * (1 - .06 * k); g = np.exp(-((X - xg) / .013) ** 2) * ss(-.115, -.075, dv) * (1 - ss(.060, .100, dv)); c = over(c, cl(g * 1.3), "#1A2229"); lip = np.exp(-((X - xg - .034) / .018) ** 2) * ss(-.115, -.075, dv) * (1 - ss(.060, .100, dv)); hgt += lip * .30 - g * .45; c = shade(c, lip * .5, 1.18)
        for k in range(5): xw = .90 - .040 * k; g = np.exp(-((X - xw - .5 * (dv + .05) ** 2 * 8) / .006) ** 2) * ss(-.12, -.06, dv) * (1 - ss(-.02, .02, dv)); hgt -= g * .25; c = shade(c, g * .6, .60)
    por = np.zeros((h, w), "f4")
    for i in range(900): x = r.betavariate(5, 1.6); cv2.circle(por, (int((.80 + .19 * x) * w), int(r.uniform(.03, .47) * h)), r.choice((2, 2, 3, 4)), r.uniform(.5, 1), -1, cv2.LINE_AA)
    c = over(c, por * .55, "#14202A"); hgt -= por * .30; lat = np.exp(-((up - .16 - .02 * np.sin(U * 30)) / .008) ** 2) * (U < .82) * (U > .06); c = shade(c, lat * .5, .60); hgt -= lat * .12; save("shark.png", c, .24 + .16 * mid + .22 * sc); cv2.imwrite(os.path.join(OUT, "shark_h.png"), (cl(hgt) * 255).astype("u1"))
def card():
    """brown cardboard with flutes, scuffs, water edges: 1 m square, repeats"""
    n = 1536; f = .5 + .5 * np.sin(np.arange(n) * 2 * math.pi / n * 210); a, b, g = nz(n, n, 4, 4, 61, 5), nz(n, n, 120, 300, 62, 3, .7), nz(n, n, 30, 30, 63, 4); c = np.ones((n, n, 3), "f4") * hexc("#B98A56"); c = shade(c, np.ones((n, 1), "f4") * f[None] - .5, 1.07); c = shade(c, a - .5, 1.22); c = shade(c, b - .5, 1.16); c = over(c, ss(.80, .9, nz(n, n, 60, 200, 64, 3)) * .4, "#8A5F34"); sc = scratches(n, n, 1536, 70, 6, (0, 180), (.02, .25)); c = over(c, sc * .45, "#DDBB8B"); w_ = ss(.72, .80, a * .8 + g * .2); ed = cl(cv2.GaussianBlur(w_, (0, 0), 7) * (1 - w_) * 3); c = shade(c, cl(cv2.GaussianBlur(w_, (0, 0), 14)) * .5, .84); c = shade(c, ed * .30, .74); save("card.png", c, .82 - .2 * w_)

def worley(n, k, seed):
    """distance to the nearest and second nearest of k by k jittered points; repeats without a seam"""
    r = np.random.default_rng(seed); J = r.random((k, k, 2)) * .9 + .05; Y, X = np.mgrid[0:n, 0:n].astype("f4") * (k / n); ix, iy = X.astype(int), Y.astype(int); a = np.full((n, n), 9., "f4"); b = a.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): q = J[(iy + dy) % k, (ix + dx) % k]; d = np.hypot(ix + dx + q[..., 0] - X, iy + dy + q[..., 1] - Y).astype("f4"); b = np.where(d < a, a, np.minimum(b, d)); a = np.minimum(a, d)
    return a, b
def foam():
    """sea foam as heights: the more foam there is, the lower the level it is cut at. R = lace on open water, G = streaks torn along the picture's height, B = fine bubbles"""
    n = 1536; wx, wy = (nz(n, n, 5, 5, 71, 5) - .5) * 190, (nz(n, n, 5, 5, 72, 5) - .5) * 190; out = np.zeros((n, n), "f4")
    for k, g, wd, q in ((7, 1., .20, 1), (15, .82, .24, 2), (34, .60, .30, 3)): a, b = worley(n, k, 70 + q); e = np.exp(-((b - a) / wd) ** 2) * (.55 + .45 * ss(.2, .8, a)); out = np.maximum(out, g * warp(e, wx, wy) * (.45 + .75 * nz(n, n, 4 * q, 4 * q, 75 + q, 4)))
    bub = warp(np.clip(1 - worley(n, 110, 79)[0] * 1.6, 0, 1), wx, wy); lace = out + .16 * bub + .10 * (nz(n, n, 60, 60, 80, 3, .7) - .5); rank = lambda z: np.interp(z.ravel()[::1], np.quantile(z, np.linspace(0, 1, 512)), np.linspace(0, 1, 512)).reshape(z.shape); rg = np.exp(-(np.abs(nz(n, n, 26, 4, 81, 4, .6) - .5) / .06) ** 2); st = warp(.45 * nz(n, n, 44, 5, 83, 5, .7) + .30 * rg + .25 * nz(n, n, 130, 14, 84, 3, .7), (nz(n, n, 9, 3, 82, 5) - .5) * 120, (nz(n, n, 7, 5, 86, 4) - .5) * 160)
    cv2.imwrite(os.path.join(OUT, "cloud.png"), (cv2.resize(nz(1024, 1024, 5, 5, 90, 7, .62), (768, 768), interpolation=cv2.INTER_AREA) * 255).astype("u1")); save("foam.png", np.stack([rank(lace), rank(st), rank(bub + .4 * nz(n, n, 40, 40, 85, 3))], -1))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); cv2.setNumThreads(1); only = sys.argv[2:]
    J = {"steel": (steel,), "hull_side": (hull, False), "hull_stern": (hull, True), "deck": (deck,), "white": (white,), "concrete": (concrete,), "wood": (wood,), "can": (can,), "shark": (shark,), "card": (card,), "foam": (foam,), **{f"box{i}": (box, i, c) for i, c in enumerate(BRANDS)}}
    with ProcessPoolExecutor(3) as ex:
        for n, q in [(n, ex.submit(*j)) for n, j in J.items() if not only or n in only]: q.result(); print("painted", n, flush=True)
