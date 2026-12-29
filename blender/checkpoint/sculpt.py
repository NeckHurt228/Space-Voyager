"""Sculpts the two characters as signed-distance fields -> meshes (npz: v, f, c). Run with the Blender venv python.
Character space: metres, feet at z=0, facing -Y, character's right = -X."""
import os, sys, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mesh")
A = np.array
# ---------------------------------------------------------------- sdf tools
def ln(v): return np.sqrt((v * v).sum(-1))
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def sph(P, c, r): return ln(P - A(c)) - r
def ell(P, c, r):
    r = A(r, float); q = P - A(c); k0 = ln(q / r); k1 = ln(q / (r * r)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(P, a, b, r0, r1=None):
    r1 = r0 if r1 is None else r1; a, b = A(a, float), A(b, float); ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return ln(P - a - t[..., None] * ab) - (r0 + (r1 - r0) * t)
def chain(P, pts, rs, k=.01):
    d = None
    for i in range(len(pts) - 1):
        e = cap(P, pts[i], pts[i + 1], rs[i], rs[i + 1]); d = e if d is None else smin(d, e, k)
    return d
def rbox(P, c, h, r, R=None):
    q = P - A(c)
    if R is not None: q = q @ R
    q = np.abs(q) - (A(h) - r); return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def loft(P, zs, rx, ry, cy, e=2.3):
    z = P[..., 2]; X = np.interp(z, zs, rx); Y = np.interp(z, zs, ry); C = np.interp(z, zs, cy)
    k = (np.abs(P[..., 0] / X) ** e + np.abs((P[..., 1] - C) / Y) ** e) ** (1 / e)
    return (k - 1) * np.minimum(X, Y)
def plane(P, p, n): n = A(n, float); n /= np.linalg.norm(n); return (P - A(p)) @ n
def rotm(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return {"x": A([[1,0,0],[0,c,-s],[0,s,c]]), "y": A([[c,0,s],[0,1,0],[-s,0,c]]), "z": A([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
_G = np.random.default_rng(5).random((32, 32, 32))
def noise(P, s=(1, 1, 1), o=0.):
    q = (P * A(s, float) + o); return map_coordinates(_G, q.reshape(-1, 3).T, order=1 if len(q) > 4e6 else 3, mode="grid-wrap", prefilter=False).reshape(P.shape[:-1]) if False else _vn(q)
def _vn(q):
    i = np.floor(q).astype(int); f = q - i; f = f * f * f * (f * (f * 6 - 15) + 10); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                r = r + w * _G[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32]
    return r
def folds(P, s, amp, o=0.):
    """cloth creases: ridged, domain-warped, stretched noise at two scales (sharp valleys, round tops)"""
    s = A(s, float); w = _vn(P * 6 + o) * 1.3; q = P * s + o + w[..., None]; r = np.abs(2 * _vn(q) - 1); w2 = _vn(P * 13 + o + 5); r2 = np.abs(2 * _vn(P * s * 2.3 + o + 9 + w2[..., None]) - 1)
    return amp * (1.0 * (.32 - np.minimum(r, .55) ** .75) + .34 * (.35 - np.minimum(r2, .6)))
def mesh(fn, lo, hi, h, name, color=None):
    lo, hi = A(lo, float), A(hi, float); H = h * 4
    # coarse pass, then only evaluate the fine voxels near the surface
    ax = [np.arange(lo[i], hi[i] + H, H) for i in range(3)]; C = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    dc = fn(C.reshape(-1, 3)).reshape(C.shape[:3])
    n = [(len(a) - 1) * 4 + 1 for a in ax]; fx = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    idx = np.stack(np.meshgrid(*[np.arange(m) / 4 for m in n], indexing="ij"), 0)
    D = map_coordinates(dc, idx.reshape(3, -1), order=1).reshape(n); near = np.abs(D) < H * 1.9
    I = np.argwhere(near); D[near] = fn(np.stack([fx[k][I[:, k]] for k in range(3)], -1))
    D = np.pad(D, 1, constant_values=1.0)
    v, f, _, _ = marching_cubes(D, 0, spacing=(h, h, h)); v = v + lo - h; f = f[:, ::-1]
    save(name, v, f, color(v) if color else None)
def save(name, v, f, c=None):
    c = np.ones((len(v), 3)) if c is None else np.clip(c, 0, 1)
    np.savez(os.path.join(OUT, name + ".npz"), v=v.astype("f4"), f=np.asarray(f).astype("i4"), c=c.astype("f4")); print(name, len(v), flush=True)
def hexc(h):
    c = A([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]
def g(P, c, r): return np.exp(-(((P - A(c)) / A(r)) ** 2).sum(-1))
# ---------------------------------------------------------------- head
def lipline(c, n=9):
    u = np.linspace(-1, 1, n); w = c["mw"]
    return np.stack([u * w, -.0915 + .0125 * u * u + c.get("jy", 0), c["mz"] + c["mc"] * u * u + c.get("smirk", 0) * u], -1)
def head_sdf(P, c, neck=True):
    es, ey, ez, R = c["ex"], c["ey"], c["ez"], c["er"]
    d = ell(P, (0, .018, .045), (.077, .097, .089)); d = smin(d, ell(P, (0, -.022, -.02), c["face"]), .03)
    for s in (-1, 1):
        d = smin(d, cap(P, (s * c["jaw"], .006, -.056), (s * .013, -.060, -.100), .018, .016), .03)
        d = smin(d, sph(P, (s * .040, -.056, -.028), c["cheek"]), .022)
    d = smin(d, sph(P, (0, -.073, -.099), c["chin"]), .018); d = smin(d, ell(P, (0, -.071, -.060), (.032, .0195, .026)), .014)
    for s in (-1, 1):
        d = smax(d, -ell(P, (s * es, -.102, ez + .001), (.021, .017, .0145)), .012)
        d = smin(d, cap(P, (s * .013, -.083, .028 + c["bi"] * .6), (s * .052, -.066, .030 + c["bo"] * .6), c["ridge"], .007), .012)
    nl = c["nose"]
    d = smin(d, cap(P, (0, -.083, .020), (0, -.104 - nl, -.018), .0072, .0095), .010); d = smin(d, sph(P, (0, -.108 - nl, -.0215), c["ntip"]), .007)
    for s in (-1, 1):
        d = smin(d, sph(P, (s * c["ala"], -.0965 - nl * .6, -.0265), .0082), .006)
        d = smax(d, -ell(P, (s * .0062, -.106 - nl, -.0335), (.0034, .006, .0042)), .003)
        e = (s * es, ey, ez); d = smin(d, sph(P, e, R + .0021), .0045)
        u = (P[..., 0] - s * es) / c["ew"]; a = np.clip(1 - u * u, 0, None); slant = s * u * c.get("slant", 0)
        top = c["eu"] * a ** .6 + slant; bot = -c["el"] * a ** .8 + slant
        al = np.maximum(np.maximum(P[..., 2] - ez - top, bot - P[..., 2] + ez), (np.abs(u) - 1) * c["ew"])
        d = smax(d, -np.maximum(al, np.maximum(sph(P, e, R + .008), P[..., 1] - ey + .001)), .0009)
        # upper-lid crease
        d = smax(d, -np.maximum(np.abs(P[..., 2] - ez - top - .0045) - .0007, np.maximum(sph(P, e, R + .006), (np.abs(u) - .9) * c["ew"])), .002)
        if c.get("fold"): d = smax(d, -cap(P, (s * .019, -.093, -.030), (s * .031, -.080, -.058), .0012, .0008), .006)
        ex = s * c["earx"]; q = (P - A((ex, .012, -.001))) @ rotm("z", s * -22)
        ear = ell(q, (0, 0, 0), (.0075, .0185, .031)); ear = smax(ear, -ell(q, (s * .0085, -.003, .003), (.0065, .0105, .0185)), .004)
        d = smin(d, ear, .006)
    L = lipline(c); op = c.get("open", 0)
    up, lo = L + A((0, -.0005, .0034)), L + A((0, .0012, -.0046 - op)); env = 1 - np.linspace(-1, 1, len(L)) ** 2
    d = smin(d, chain(P, up, .0016 + .0028 * env ** .6 * c["lip"], .003), .004); d = smin(d, chain(P, lo, .0016 + .0040 * env ** .6 * c["lip"], .003), .004)
    if op: d = smax(d, -ell(P, (0, -.090, c["mz"] - op / 2), (c["mw"] * .80, .017, op * .62 + .0015)), .002)
    else: d = smax(d, -chain(P, L + A((0, -.0055, -.0003)), np.full(len(L), .0011), .001), .002)
    if neck: d = smin(d, cap(P, (0, .018, -.05), (0, .034, -.19), c["nr"], c["nr"] * 1.08), .02)
    return d
def head_col(V, c):
    base, red, dk = hexc(c["skin"]), hexc(c["red"]), hexc(c["dark"]); C = np.repeat(base[None], len(V), 0)
    C = mix(C, red, .10 + .16 * (_vn(V * 60) - .3)); bl = c.get("blush", 1)
    for s in (-1, 1):
        C = mix(C, red, .62 * bl * g(V, (s * .044, -.070, -.028), (.020, .03, .017))); C = mix(C, red, .55 * bl * g(V, (s * c["earx"], .012, .004), (.016, .03, .032)))
        C = mix(C, dk, .42 * g(V, (s * c["ex"], -.085, c["ez"]), (.022, .02, .013)))
        u = (V[:, 0] - s * c["ex"]) / c["ew"]; a = np.clip(1 - u * u, 0, None); top = c["eu"] * a ** .6 + s * u * c.get("slant", 0)
        lash = np.exp(-((V[:, 2] - c["ez"] - top - .0006) / .0013) ** 2) * (np.abs(u) < 1.12) * (V[:, 1] < -.070)
        C = mix(C, hexc("#1a0f0a"), .95 * lash)
        C = mix(C, hexc("#2a120c"), .9 * g(V, (s * .0062, -.103 - c["nose"], -.0325), (.0036, .008, .004)))
    C = mix(C, red, .5 * bl * g(V, (0, -.11, -.022), (.013, .02, .012))); C = mix(C, red, .25 * bl * g(V, (0, -.08, -.1), (.02, .02, .012)))
    L = lipline(c); op = c.get("open", 0); du = ln(V[:, None] - (L + A((0, 0, .003)))[None]).min(1); dl = ln(V[:, None] - (L + A((0, 0, -.0045 - op)))[None]).min(1)
    C = mix(C, hexc(c["lipc"]), .85 * np.clip(1.25 - np.minimum(du / .0062, dl / .0072), 0, 1) * 1.6)
    if op: C = mix(C, hexc("#3a0f0c"), 1.6 * np.clip(1.2 - ln((V - A((0, -.082, c["mz"] - op / 2))) / A((c["mw"] * .8, .010, op * .7 + .001))), 0, 1))
    else: C = mix(C, hexc("#5a2018"), .8 * np.clip(1.3 - ln(V[:, None] - (L + A((0, -.003, 0)))[None]).min(1) / .0022, 0, 1))
    if c.get("stubble"):
        st = np.clip((-.036 - V[:, 2]) / .016, 0, 1) * np.clip((-.012 - V[:, 1]) / .02, 0, 1); C = mix(C, dk, c["stubble"] * st * (.7 + .6 * _vn(V * 900)))
    return C
def eyes(name, c, gaze):
    vs, fs, cs, o = [], [], [], 0; n, m = 64, 48; gz = A(gaze, float); gz /= np.linalg.norm(gz)
    iris, pup, wh = hexc(c["iris"]), A((.004, .004, .005)), hexc("#f1ece6")
    for s in (-1, 1):
        th = np.linspace(0, np.pi, m); ph = np.linspace(0, 2 * np.pi, n, endpoint=False); T, H = np.meshgrid(th, ph, indexing="ij")
        a = np.cross(gz, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(a, gz)
        N = np.cos(T)[..., None] * gz + np.sin(T)[..., None] * (np.cos(H)[..., None] * a + np.sin(H)[..., None] * b)
        v = (N * c["er"] + A((s * c["ex"], c["ey"], c["ez"]))).reshape(-1, 3); ang = (T * c["er"]).reshape(-1); H = H.reshape(-1); ir = c["ir"]
        col = np.repeat(wh[None], len(v), 0); col = mix(col, iris, (ir - ang) / .0006 + .5); col = mix(col, iris * .25, 1.0 * np.exp(-((ang - ir) / .0009) ** 2))
        col = mix(col, iris * 1.9, (ang < ir * .8) * (.35 + .4 * np.sin(H * 23) ** 2) * (ang > ir * .45)); col = mix(col, pup, (ir * .46 - ang) / .0004 + .5)
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n) for i in range(m - 1) for j in range(n)] + [(i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
        vs.append(v); fs.append(A(f)[:, ::-1] + o); cs.append(col); o += len(v)
    save(name, np.concatenate(vs), np.concatenate(fs), np.concatenate(cs))
def tubes(name, paths, rad, col, flat=.55, sides=7):
    """hair clumps: tapered flattened tubes. paths: [n,3] arrays with an outward normal per point"""
    vs, fs, cs, o = [], [], [], 0
    for (p, nrm), r, cc in zip(paths, rad, col):
        n = len(p); t = np.gradient(p, axis=0); t /= ln(t)[:, None] + 1e-9; b = np.cross(t, nrm); b /= ln(b)[:, None] + 1e-9; nn = np.cross(b, t); u = np.linspace(0, 1, n)
        w = r * np.clip(np.minimum(u / .12 + .5, 1) * (1 - u ** 2.6) + .02, 0, 1); a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        ring = p[:, None] + (np.cos(a)[None, :, None] * b[:, None] + flat * np.sin(a)[None, :, None] * nn[:, None]) * w[:, None, None]
        vs.append(ring.reshape(-1, 3)); f = [(o + i * sides + j, o + i * sides + (j + 1) % sides, o + (i + 1) * sides + (j + 1) % sides, o + (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
        q = A(f); fs.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])[:, ::-1]); shade = (.55 + .6 * u)[:, None] * cc; cs.append(np.repeat(shade, sides, 0)); o += n * sides
    save(name, np.concatenate(vs), np.concatenate(fs), np.concatenate(cs))
def push(P, c, lift, it=5):
    """move points outward so they sit `lift` above the head surface"""
    P = P.copy(); e = 1e-3
    for _ in range(it):
        d = head_sdf(P, c, False); G = np.stack([head_sdf(P + e * np.eye(3)[k], c, False) - d for k in range(3)], -1); G /= ln(G)[:, None] + 1e-9; P += G * np.clip(lift - d, 0, None)[:, None]
    return P, G
def hair(name, c, color, seed=2, n=560):
    rng = np.random.default_rng(seed); cen = A((0, .020, .040)); r = A((.079, .099, .094)); cr = A((-.10, .42, .90)); cr /= np.linalg.norm(cr); base = hexc(color)
    e1 = np.cross(cr, (1, 0, 0)); e1 /= np.linalg.norm(e1); e1 = -e1 if e1[1] > 0 else e1; e2 = np.cross(cr, e1); allp, rad, col, m = [], [], [], 13
    def pos(t, az): return np.cos(t)[:, None] * cr + np.sin(t)[:, None] * (np.cos(az)[:, None] * e1 + np.sin(az)[:, None] * e2)
    tt = np.linspace(.05, 2.7, 200)
    def tmax(az):
        p = cen + pos(tt, np.full(200, az)) * r; fr = -p[:, 1]; ax = np.abs(p[:, 0]); zl = np.where(fr > .035, .066 - .010 * ax / .05, np.where(fr > -.004, -.004, np.where(fr > -.045, .028, -.062))); k = np.argmax(p[:, 2] < zl); return tt[k] if k else 2.2
    for i in range(n):
        az = rng.uniform(-np.pi, np.pi); T = tmax(az); front = np.cos(az) > .35; L = rng.uniform(.80, 1.10) * (1.12 if front else 1.); t1 = T * (rng.uniform(.35, 1.) ** .55) + (.20 if front else .06) * rng.uniform(.2, 1.); t0 = max(.02, t1 - L); u = np.linspace(0, 1, m); t = t0 + (t1 - t0) * u
        sw = (.42 if front else .20) * np.sin(az * 3 + 1.1) * .4 + (.55 if front else .15); az_ = az + sw * (u ** 1.5) * .7 + rng.normal(0, .07) * u
        p = cen + pos(t, az_) * r; nn = pos(t, az_) / r; nn /= ln(nn)[:, None]; lift = (.007 + .012 * np.sin(np.pi * np.clip(u * .9, 0, 1)) + .006 * (1 - t1 / T if t1 < T else 0)) + rng.uniform(-.002, .004); allp.append(p + nn * lift[:, None]); rad.append(rng.uniform(.0068, .0112)); col.append(base * rng.uniform(.60, 1.35))
    X = np.concatenate(allp); X, G = push(X, dict(c, earx=.02), .0045); X = X.reshape(n, m, 3); G = G.reshape(n, m, 3); tubes(name, [(X[i], G[i]) for i in range(n)], rad, col, .5, 8)
def skullcap(name, color, zf=.062, zs=-.035):
    f = lambda P: smax(smax(ell(P, (0, .018, .045), (.0805, .1005, .0925)), -plane(P, (0, -.060, zf), (0, .62, .78)), .006), -plane(P, (0, .0, zs), (0, .75, 1)), .006)
    mesh(f, (-.1, -.1, -.08), (.1, .14, .16), .003, name, lambda V: np.repeat(hexc(color)[None] * .5, len(V), 0))
def snap(p, c):
    """y of the face surface in front of each point (x, z)"""
    ys = np.linspace(-.13, -.03, 201); Q = np.stack([np.repeat(p[:, None, 0], 201, 1), np.repeat(ys[None], len(p), 0), np.repeat(p[:, None, 2], 201, 1)], -1); return ys[np.argmax(head_sdf(Q, c, False) < 0, 1)]
def brows(name, c, color, n=46, w=.0021, bushy=1.0, seed=4):
    rng = np.random.default_rng(seed); P, R, C = [], [], []; base = hexc(color)
    for s in (-1, 1):
        for i in range(n):
            u = rng.uniform(0, 1); x = .013 + .040 * u; z = .0295 + c["bi"] * (1 - u) + c["bo"] * u + .004 * np.sin(np.pi * u) + rng.normal(0, .0016 * bushy); y = -.0925 + .024 * u ** 1.9 - c.get("by", 0)
            d = A((1, .30 + .9 * u, .30 - .7 * u)); L = .012 * bushy; t = np.linspace(0, 1, 5)[:, None]
            p = (A((x, y + .004, z)) + d * L * t) * A((s, 1, 1)); p[:, 1] = snap(p, c) - .0012; P.append((p, np.repeat([[0, -1., 0]], 5, 0))); R.append(w * bushy); C.append(base * rng.uniform(.7, 1.3))
    tubes(name, P, R, C, sides=5)
def stache(name, c, color, seed=8, n=150):
    rng = np.random.default_rng(seed); P, R, C = [], [], []; base = hexc(color)
    for i in range(n):
        s = rng.choice((-1, 1)); u = rng.uniform(0, 1) ** .8; x = .002 + .024 * u; z = -.0400 - .004 * u + rng.uniform(-.004, .004); y = -.1005 + .012 * u * u + rng.uniform(-.004, .001)
        d = A((.55 + .5 * u, .12 + .5 * u, -.75)); L = .019 + .010 * u; t = np.linspace(0, 1, 6)[:, None]; p = A((x, y, z)) + d * L * t - A((0, .004, 0)) * np.sin(np.pi * t)
        P.append((p * A((s, 1, 1)), np.repeat([[0, -1., 0]], 6, 0))); R.append(.0026); C.append(base * rng.uniform(.6, 1.35))
    tubes(name, P, R, C, sides=5)
# ---------------------------------------------------------------- hand (wrist at 0, fingers +Z, palm faces -Y, thumb +X)
def hand_sdf(P, curl, spread=5., thumb=(38, 10), sc=1.0, side=1):
    P = P / sc * A((side, 1, 1)); d = rbox(P, (0, .001, .050), (.040, .0135, .046), .0125)
    d = smin(d, ell(P, (.024, -.010, .032), (.018, .013, .028)), .012); d = smin(d, ell(P, (-.026, -.008, .036), (.012, .011, .030)), .010); d = smin(d, cap(P, (0, 0, -.03), (0, 0, .02), .024, .027), .016)
    fing = [(.030, .092, .0088, (.040, .025, .021)), (.0105, .097, .0091, (.045, .029, .022)), (-.0095, .094, .0087, (.041, .027, .021)), (-.0285, .086, .0077, (.032, .021, .018))]; F = None
    for i, (x, z, r, L) in enumerate(fing):
        c = curl[i] if hasattr(curl, "__len__") else curl; p = A((x, .001, z - .012)); a = np.radians(spread * (1.2 - i * .8)); ang = np.radians(4); pts = [p]
        for j, l in enumerate(L):
            ang += np.radians(c * (1.0, 1.15, .8)[j]); p = p + l * A((np.sin(a) * np.cos(ang), -np.sin(ang), np.cos(a) * np.cos(ang))) + (0 if j else A((0, 0, .012))); pts.append(p)
        e = chain(P, pts, (r * 1.06, r, r * .93, r * .80), .003); F = e if F is None else smin(F, e, .0016)
    d = smin(d, F, .007); a, b = np.radians(thumb[0]), np.radians(thumb[1]); p0 = A((.022, -.008, .018)); dirn = A((np.sin(a), -np.sin(b), np.cos(a)))
    p1 = p0 + .040 * dirn; d2 = A((np.sin(a * .72), -np.sin(b * 1.5), np.cos(a * .72))); p2 = p1 + .030 * d2; p3 = p2 + .024 * A((np.sin(a * .5), -np.sin(b * 1.7), np.cos(a * .5)))
    return smin(d, chain(P, (p0, p1, p2, p3), (.0135, .0108, .0098, .0082), .004), .009) * sc
def frame(z, y):
    """rotation whose columns are the hand's x, y, z axes: z = finger direction, palm looks along -y"""
    z = A(z, float); z /= np.linalg.norm(z); y = A(y, float); y = y - z * (y @ z); y /= np.linalg.norm(y); return np.stack([np.cross(y, z), y, z], 1)
def limb(fn_hand, W, M, arm):
    return lambda P: smin(arm(P), fn_hand((P - A(W)) @ M), .014)
def skincol(c, tips=None):
    b, r = hexc(c["skin"]), hexc(c["red"])
    def f(V):
        C = np.repeat(b[None], len(V), 0); C = mix(C, r, .12 + .25 * (_vn(V * 38) - .3))
        return C if tips is None else mix(C, r, .55 * np.clip((tips(V) - .055) / .10, 0, 1))
    return f
# ---------------------------------------------------------------- shoe (foot points -Y, ankle above origin)
def shoe(P, k=1.0, boot=False):
    P = P / k; y = P[..., 1]; w = np.interp(y, (-.19, -.15, -.09, 0, .05, .075), (.024, .040, .046, .036, .034, .022)); q = P.copy(); q[..., 0] = P[..., 0] / w * .04
    sole = np.maximum(rbox(q, (0, -.058, .014), (.040, .132, .014), .010), -1); up = ell(P, (0, -.120, .030), (.043, .072, .044)); up = smin(up, cap(P, (0, -.060, .046), (0, .030, .056), .042, .040), .035); up = smin(up, ell(P, (0, .030, .045), (.037, .044, .050)), .02)
    if boot: up = smin(up, cap(P, (0, .012, .07), (0, .022, .25), .046, .054), .03)
    else: up = smax(up, -cap(P, (0, .004, .085), (0, .012, .16), .032, .05), .006)
    up = smax(up, -(P[..., 2] - .016), .004); lace = None
    for i in range(7 if boot else 5):
        t = i / (6 if boot else 4); a = (A((0, -.105, .070)) * (1 - t) + A((0, -.044 if not boot else -.030, .092 if not boot else .115)) * t); 
        for s in (-1, 1):
            e = cap(P, a + A((s * .019, .004, -.007)), a + A((-s * .019, .013, -.001)), .0030); lace = e if lace is None else np.minimum(lace, e)
    return sole * k, up * k, lace * k
# ================================================================ KID
KID = dict(ex=.0315, ey=-.0720, ez=.004, er=.0178, ew=.0172, eu=.0096, el=.0076, ir=.0084, face=(.067, .068, .083), jaw=.043, cheek=.028, chin=.0145, bi=.010, bo=.001, ridge=.0075, nose=.000, ntip=.0100, ala=.0105,
           earx=.0745, mw=.0225, mz=-.0610, mc=-.0050, lip=1.0, open=.0075, nr=.043, skin="#E9B592", red="#D9705A", dark="#B98468", lipc="#C9695C", iris="#4A7FA8")
KH = A((0, -.012, 1.285)); KS = 1.06
kp = dict(shR=(-.150, .005, 1.085), elR=(-.325, -.075, 1.135), wrR=(-.203, -.135, 1.275), shL=(.150, .005, 1.085), elL=(.205, .045, .890), wrL=(.232, -.030, .700))
def kid(part):
    c = KID
    if part == "head": mesh(lambda P: head_sdf(P, c), (-.1, -.135, -.2), (.1, .13, .15), .0019, "kid_head", lambda V: head_col(V, c))
    if part == "hair": hair("kid_hair", c, "#7A3E1C"); skullcap("kid_cap", "#5E2F16", .058, .030); brows("kid_brow", c, "#5E2F16"); eyes("kid_eyes", c, (-.10, -1, .10))
    if part == "teeth": mesh(lambda P: np.maximum(ell(P, (0, -.066, c["mz"] + .0005), (.018, .020, .0052)), 0 * P[..., 0] - 1), (-.03, -.1, -.08), (.03, -.04, -.04), .001, "kid_teeth", lambda V: np.repeat(hexc("#F4EFE6")[None], len(V), 0))
    if part == "shirt":
        def f(P):
            d = loft(P, (.66, .72, .82, .95, 1.05, 1.10, 1.135, 1.16), (.166, .163, .150, .147, .150, .128, .085, .055), (.130, .127, .112, .105, .100, .085, .066, .052), (.0, .0, -.004, .0, .006, .010, .014, .016)) 
            d = smin(d, ell(P, (0, -.045, .80), (.115, .078, .12)), .04)
            for s, S, E in ((-1, kp["shR"], kp["elR"]), (1, kp["shL"], kp["elL"])):
                S, E = A(S), A(E); n = (E - S) / np.linalg.norm(E - S); q = S + n * .148; sl = cap(P, S - n * .03, E, .050, .068); sl = smax(sl, plane(P, q, n), .004)
                cf = smax(cap(P, S - n * .03, E, .0525, .0705), np.maximum(plane(P, q + n * .002, n), -plane(P, q - n * .016, n)), .003); d = smin(d, np.minimum(sl, cf), .034)
            d = d + folds(P, (8, 8, 4.0), .0165, 3.1) * (1 - .55 * np.clip((P[..., 2] - 1.03) / .06, 0, 1) * (np.abs(P[..., 0]) > .10)) + folds(P + A((0, 0, .3)), (5, 5, 15), .010, 8.) * np.clip((.86 - P[..., 2]) / .1, 0, 1)
            d = smax(d, -(P[..., 2] - .672), .006); return smax(d, -cap(P, (0, .012, 1.10), (0, .0, 1.25), .046, .066), .005)
        def col(V):
            r, w = hexc("#D8281F"), hexc("#F6F3EC"); C = np.repeat(r[None], len(V), 0); m = np.zeros(len(V))
            for S, E in ((kp["shR"], kp["elR"]), (kp["shL"], kp["elL"])):
                S, E = A(S), A(E); n = (E - S) / np.linalg.norm(E - S); t = (V - S) @ n; m = np.maximum(m, (ln(V - S - t[:, None] * n) < .078) * (np.abs(V[:, 0]) > .13) * np.clip((t - .129) / .0025, 0, 1) * (t < .17))
            z = V[:, 2]; m = np.maximum(m, np.clip((.030 - np.abs(z - .925)) / .002, 0, 1) * (np.abs(V[:, 0]) < .158)); m = np.maximum(m, np.clip((.013 - np.abs(ln(V - A((0, .008, 1.142))) - .070)) / .002, 0, 1) * (z > 1.098) * (np.abs(V[:, 0]) < .08))
            return mix(C, w, m)
        mesh(f, (-.33, -.19, .64), (.28, .16, 1.2), .0029, "kid_shirt", col)
    if part == "shorts":
        def f(P):
            d = ell(P, (0, .0, .685), (.140, .106, .100))
            for s in (-1, 1):
                l = cap(P, (s * .075, .0, .70), (s * .088, -.006, .40), .088, .088); l = smax(l, -(P[..., 2] - .425), .004); hem = smax(cap(P, (s * .075, 0, .70), (s * .088, -.006, .40), .091, .091), np.maximum(-(P[..., 2] - .423), P[..., 2] - .447), .003); d = smin(d, np.minimum(l, hem), .022)
            return d + folds(P, (9, 9, 5), .012, 1.7) + .0022 * np.sin(P[..., 2] * 150 + 9 * _vn(P * 14)) * np.clip((.62 - P[..., 2]) / .05, 0, 1) * np.clip((P[..., 2] - .47) / .05, 0, 1)
        mesh(f, (-.21, -.16, .40), (.21, .16, .84), .0036, "kid_shorts", lambda V: mix(np.repeat(hexc("#2F5E9E")[None], len(V), 0), hexc("#6F9BD0"), .55 * _vn(V * 9) * (V[:, 1] < 0) + .8 * np.exp(-((V[:, 2] - .4475) / .0016) ** 2)))
    if part == "legs":
        def f(P):
            d = None
            for s in (-1, 1):
                e = chain(P, ((s * .080, 0, .60), (s * .085, -.012, .375), (s * .086, .004, .235), (s * .087, .010, .10)), (.066, .046, .044, .031), .03); e = smin(e, ell(P, (s * .086, .026, .275), (.040, .038, .085)), .025); e = smin(e, sph(P, (s * .085, -.036, .378), .026), .02); d = e if d is None else np.minimum(d, e)
            return d
        mesh(f, (-.16, -.1, .06), (.16, .1, .62), .0032, "kid_legs", lambda V: mix(skincol(c)(V), hexc(c["red"]), .5 * g(V * A((0, 1, 1)), (0, -.05, .378), (1, .04, .03))))
        def sk(P):
            d = None
            for s in (-1, 1): e = chain(P, ((s * .087, .010, .06), (s * .087, .009, .13), (s * .086, .006, .215)), (.038, .038, .049), .02); d = e if d is None else np.minimum(d, e)
            d = d + .0012 * np.sin(np.arctan2(P[..., 1], np.abs(P[..., 0]) - .087) * 34) * (P[..., 2] > .10) + .0022 * np.sin(P[..., 2] * 210) * (P[..., 2] < .13); return smax(d, P[..., 2] - .212, .006)
        mesh(sk, (-.16, -.07, .04), (.16, .08, .23), .0026, "kid_socks", lambda V: mix(np.repeat(hexc("#F3F1EC")[None], len(V), 0), hexc("#E8261E"), np.clip((.0065 - np.minimum(np.abs(V[:, 2] - .188), np.abs(V[:, 2] - .168))) / .0012, 0, 1)))
    if part == "shoes": shoes("kid", ((-.087, 0, 0, -14), (.087, 0, 0, 14)), .92)
    if part == "armR":
        S, E, W = kp["shR"], kp["elR"], kp["wrR"]; M = frame(A((-.078, -.098, 1.348)) - A(W), (-.10, .35, .95)); h = lambda Q: hand_sdf(Q, 4, 1.0, (14, 12), .80, 1)
        arm = lambda P: chain(P, (S, E, A(W) * .55 + A(E) * .45, W), (.042, .033, .034, .0215), .02); fn = limb(h, W, M, arm); mesh(fn, (-.38, -.24, 1.03), (-.05, .06, 1.44), .0023, "kid_armR", skincol(c, lambda V: ((V - A(W)) @ M)[:, 2]))
    if part == "armL":
        S, E, W = kp["shL"], kp["elL"], kp["wrL"]; M = frame((.03, -.10, -1), (.95, .1, -.05)); h = lambda Q: hand_sdf(Q, 62, 1.0, (30, 62), .80, -1)
        arm = lambda P: chain(P, (S, E, A(W) * .55 + A(E) * .45, W), (.042, .033, .034, .0215), .02); fn = limb(h, W, M, arm); mesh(fn, (.09, -.16, .53), (.34, .11, 1.13), .0025, "kid_armL", skincol(c, lambda V: ((V - A(W)) @ M)[:, 2]))
def shoes(n, feet, k, boot=False):
    for i, nm in enumerate(("sole", "upper", "lace")):
        def f(P, i=i):
            d = None
            for x, y, z, r in feet: e = shoe((P - A((x, y, z))) @ rotm("z", -r * -1 if False else r), k, boot)[i]; d = e if d is None else np.minimum(d, e)
            return d
        mesh(f, (-.33, -.24, -.004), (.33, .13, .30 if boot else .17), .0030 if i != 2 else .0022, f"{n}_{nm}")
# ================================================================ SERGEANT
SGT = dict(ex=.0320, ey=-.0735, ez=.007, er=.0155, ew=.0158, eu=.0050, el=.0052, ir=.0066, slant=-.0008, face=(.069, .070, .088), jaw=.052, cheek=.0235, chin=.0185, bi=-.0085, bo=.0035, ridge=.0115, nose=.006, ntip=.0118, ala=.0135, by=.002, fold=1,
           earx=.0755, mw=.0250, mz=-.0640, mc=-.0065, lip=.8, nr=.057, skin="#B9774F", red="#A34A33", dark="#5E3524", lipc="#94503F", iris="#4B2A14", stubble=.45, blush=.7)
SH = A((0, -.012, 1.690)); SS = 1.04
sp = dict(shL=(.195, .0, 1.485), elL=(.290, -.235, 1.355), wrL=(.250, -.470, 1.465), shR=(-.195, .0, 1.485), elR=(-.330, .065, 1.235), wrR=(-.255, -.170, 1.125))
def sgt(part):
    c = SGT
    if part == "head": mesh(lambda P: head_sdf(P, c), (-.1, -.145, -.2), (.1, .13, .15), .0019, "sgt_head", lambda V: head_col(V, c))
    if part == "face": brows("sgt_brow", c, "#1E120C", 60, .0024, 1.25); stache("sgt_stache", c, "#22140D"); eyes("sgt_eyes", c, (.02, -1, -.24)); skullcap("sgt_cap", "#1A100B")
    if part == "helmet":
        def shell(P): return ell(P, (0, .012, .058), (.112, .134, .112))
        cut = lambda P: np.minimum.reduce([plane(P, (0, -.10, .046), (0, .06, 1)), plane(P, (0, .06, -.022), (0, -.10, 1))]) if False else P[..., 2] - np.interp(P[..., 1], (-.15, -.06, -.02, .03, .15), (.050, .046, .004, -.030, -.034))
        def f(P):
            d = shell(P) + .0016 * (_vn(P * 40) - .5); d = smax(d, -cut(P), .003); d = smax(d, -ell(P, (0, .012, .052), (.100, .122, .100)), .002)
            rim = np.maximum(np.abs(cut(P) - .004) - .005, np.abs(shell(P)) - .0045); return smin(d, rim, .003)
        mesh(f, (-.13, -.15, -.06), (.13, .17, .19), .0028, "sgt_helmet")
        def g2(P):
            band = np.maximum(np.abs(shell(P) - .001) - .0025, np.abs(P[..., 2] - np.interp(P[..., 1], (-.14, .14), (.074, .030))) - .011)
            nvg = rbox(P, (0, -.122, .100), (.021, .012, .021), .004, rotm("x", 22)); nvg = smin(nvg, rbox(P, (0, -.130, .098), (.012, .010, .012), .003, rotm("x", 22)), .003); d = np.minimum(band, nvg)
            for s in (-1, 1):
                for a, b in (((s * .098, -.030, .010), (s * .060, -.050, -.085)), ((s * .098, .045, -.028), (s * .062, -.040, -.085)), ((s * .060, -.050, -.085), (s * .014, -.082, -.116)), ((s * .014, -.082, -.116), (0, -.084, -.118))):
                    d = np.minimum(d, cap(P, a, b, .0042))
                d = np.minimum(d, rbox(P, (s * .108, .022, .030), (.007, .034, .012), .003))
            return d
        mesh(g2, (-.13, -.16, -.13), (.13, .17, .19), .0024, "sgt_strap")
    if part == "jacket":
        def f(P):
            d = loft(P, (.84, .92, 1.03, 1.18, 1.34, 1.45, 1.52, 1.565), (.176, .168, .154, .168, .184, .168, .108, .070), (.128, .124, .114, .122, .130, .114, .082, .066), (.004, .004, .0, -.004, .0, .008, .016, .018))
            for S, E, W in ((sp["shR"], sp["elR"], sp["wrR"]), (sp["shL"], sp["elL"], sp["wrL"])):
                S, E, W = A(S), A(E), A(W); n = (W - E) / np.linalg.norm(W - E); s = chain(P, (S, E, W), (.071, .058, .044), .03); s = s + .0036 * np.sin(((P - E) @ n) * 150 + 8 * _vn(P * 12)) * np.exp(-(ln(P - E) / .075) ** 2) ; s = smax(s, plane(P, W - n * .008, n), .004)
                cf = np.maximum(cap(P, E, W, .058, .0475), np.maximum(plane(P, W - n * .006, n), -plane(P, W - n * .040, n))); d = smin(d, np.minimum(s, cf), .035)
            d = d + folds(P, (7.5, 7.5, 4.6), .0185, 2.2); d = smax(d, -(P[..., 2] - .855), .006); col = np.maximum(np.abs(cap(P, (0, .022, 1.50), (0, .008, 1.60), .070, .076)) - .004, np.abs(P[..., 2] - 1.565) - .030); d = smin(d, col, .008)
            return smax(d, -cap(P, (0, .02, 1.53), (0, .0, 1.72), .058, .072), .004)
        mesh(f, (-.43, -.50, .83), (.39, .18, 1.62), .0045, "sgt_jacket")
    if part == "vest":
        def body(P, g=0.): return loft(P, (1.02, 1.12, 1.22, 1.34, 1.45, 1.53), (.186, .190, .198, .208, .180, .130), (.146, .148, .152, .158, .146, .116), (0, -.004, -.004, 0, .006, .012)) - g
        def f(P):
            z = P[..., 2]; d = smax(body(P), np.maximum(1.075 - z, z - np.interp(np.abs(P[..., 0]), (0, .07, .10, .15, .2), (1.425, 1.43, 1.45, 1.44, 1.34))), .012)
            for s in (-1, 1): d = smax(d, -cap(P, (s * .215, -.3, 1.44), (s * .215, .3, 1.44), .078), .010)
            for s in (-1, 1):
                q = np.sqrt((P[..., 1] / .152) ** 2 + ((z - 1.40) / .178) ** 2); st = np.maximum(np.maximum(np.abs(q - 1) * .15 - .010, np.abs(P[..., 0] - s * .108) - .029), 1.39 - z); d = smin(d, st, .006); d = np.minimum(d, np.maximum(np.maximum(np.abs(q - 1.05) * .15 - .006, np.abs(P[..., 0] - s * .108) - .012), 1.42 - z))
            for k in range(7): d = np.minimum(d, np.maximum(np.abs(body(P) - .003) - .0022, np.abs(z - (1.105 + k * .043)) - .0125) + 0.)
            d = smax(d, 1.075 - z, .004); 
            for x in (-.092, -.031, .031, .092):
                y0 = -.150 + abs(x) * .22; R = rotm("z", np.degrees(-x * 2.0)); d = np.minimum(d, rbox(P, (x, y0 - .012, 1.145), (.027, .021, .068), .008, R)); d = np.minimum(d, rbox(P, (x, y0 - .015, 1.196), (.029, .025, .022), .006, R)); d = np.minimum(d, rbox(P, (x, y0 - .037, 1.168), (.008, .0045, .016), .002, R))
            d = np.minimum(d, rbox(P, (-.075, -.158, 1.335), (.036, .018, .040), .008)); d = np.minimum(d, rbox(P, (-.075, -.163, 1.362), (.038, .020, .014), .005)); d = np.minimum(d, rbox(P, (.0, .165, 1.26), (.115, .045, .13), .022)); return np.maximum(d, -loft(P, (1.02, 1.55), (.12, .12), (.09, .09), (0, 0)))
        mesh(f, (-.25, -.24, 1.05), (.25, .24, 1.62), .0036, "sgt_vest")
        def r(P): return np.minimum.reduce([rbox(P, (.095, -.150, 1.365), (.022, .018, .050), .006), cap(P, (.108, -.150, 1.41), (.112, -.140, 1.62), .0038, .0028), cap(P, (.084, -.150, 1.41), (.084, -.150, 1.432), .0075)])
        mesh(r, (.05, -.19, 1.29), (.14, -.10, 1.64), .0022, "sgt_radio")
        def p(P): return rbox(P, (0.0, -.1595, 1.345), (.034, .006, .017), .003)
        mesh(p, (-.06, -.19, 1.31), (.06, -.13, 1.38), .0018, "sgt_patch")
    if part == "pants":
        def f(P):
            d = ell(P, (0, .004, .90), (.176, .132, .13))
            for s in (-1, 1):
                l = chain(P, ((s * .095, .0, .90), (s * .140, -.018, .52), (s * .166, .006, .24)), (.108, .084, .073), .05); l = smin(l, ell(P, (s * .166, .008, .262), (.086, .088, .044)), .03); l = smin(l, rbox(P, (s * .205, .004, .68), (.022, .062, .080), .012, rotm("y", s * -7)), .006); l = np.minimum(l, rbox(P, (s * .211, .004, .745), (.022, .066, .022), .008, rotm("y", s * -7)))
                l = l + .0040 * np.sin(P[..., 2] * 120 + 10 * _vn(P * 10)) * np.exp(-((P[..., 2] - .37) / .09) ** 2); d = smin(d, smax(l, -(P[..., 2] - .222), .008), .03)
            return d + folds(P, (7, 7, 4.2), .0200, 6.3)
        mesh(f, (-.29, -.18, .20), (.29, .17, 1.04), .0045, "sgt_pants")
        def kn(P):
            d = None
            for s in (-1, 1):
                e = smax(ell(P, (s * .140, -.055, .525), (.066, .062, .086)), -ell(P, (s * .140, -.01, .525), (.080, .074, .12)), .006); e = smin(e, rbox(P, (s * .140, -.112, .525), (.034, .010, .046), .010), .012)
                for z in (.485, .575): e = np.minimum(e, np.maximum(np.abs(cap(P, (s * .1335, -.014, .60), (s * .1455, -.014, .45), .092, .090)) - .003, np.abs(P[..., 2] - z) - .011))
                d = e if d is None else np.minimum(d, e)
            return d
        mesh(kn, (-.26, -.15, .42), (.26, .10, .64), .0034, "sgt_knee")
        def belt(P): return np.minimum(np.maximum(np.abs(loft(P, (.95, 1.08), (.178, .176), (.134, .134), (0, 0))) - .005, np.abs(P[..., 2] - 1.015) - .024), rbox(P, (0, -.140, 1.015), (.030, .008, .024), .004))
        mesh(belt, (-.21, -.17, .97), (.21, .16, 1.06), .003, "sgt_belt")
    if part == "shoes": shoes("sgt", ((-.166, 0, 0, -16), (.166, 0, 0, 16)), 1.10, True)
    if part == "armL":
        E, W = sp["elL"], sp["wrL"]; M = frame((.02, -.06, 1), (0, 1, .0)); fn = limb(lambda Q: hand_sdf(Q, (5, 3, 4, 7), 6.5, (46, 8), 1.02, -1), W, M, lambda P: cap(P, E, W, .040, .029)); mesh(fn, (.14, -.56, 1.38), (.36, -.38, 1.70), .0022, "sgt_armL", skincol(dict(c, skin="#C48A63"), lambda V: ((V - A(W)) @ M)[:, 2]))
    if part == "armR":
        E, W = sp["elR"], sp["wrR"]; M = frame((.55, -.62, -.22), (.25, .35, .9)); M2 = M; fn = limb(lambda Q: hand_sdf(Q, (50, 54, 58, 62), 1.5, (34, 40), 1.02, 1), W, M2, lambda P: cap(P, E, W, .040, .029)); mesh(fn, (-.36, -.34, .96), (-.08, -.08, 1.24), .0024, "sgt_armR", skincol(c, lambda V: ((V - A(W)) @ M2)[:, 2]))
def prop(part):
    if part == "bag":
        def f(P):
            x = P[..., 0]; t = np.clip(1 - (np.abs(x) / .265) ** 3.2, .02, 1) ** .5; q = P.copy(); q[..., 1] /= t * .35 + .65; q[..., 2] /= t * .8 + .2
            d = rbox(q, (0, 0, 0), (.255, .135, .062), .058); d = d + folds(P, (14, 7, 7), .007, 4.4) + .004 * np.sin(P[..., 1] * 95) * np.clip((np.abs(x) - .17) / .06, 0, 1); return np.minimum(d, np.maximum(np.abs(P[..., 2] - .012) - .003, np.maximum(np.abs(x) - .252, np.abs(P[..., 1]) - .085)))
        mesh(f, (-.30, -.17, -.09), (.30, .17, .09), .006, "bag")
JOBS = [(prop, "bag")] + [(kid, p) for p in ("head", "hair", "teeth", "shirt", "shorts", "legs", "shoes", "armR", "armL")] + [(sgt, p) for p in ("head", "face", "helmet", "jacket", "vest", "pants", "shoes", "armL", "armR")]
def run(j): j[0](j[1])
if __name__ == "__main__":
    only = sys.argv[1:]; jobs = [j for j in JOBS if not only or f"{j[0].__name__}_{j[1]}" in only]; t = time.time()
    with ProcessPoolExecutor(4) as ex: list(ex.map(run, jobs))
    print("total %.1fs" % (time.time() - t))
