"""storm.py: how ship and container move in the giant wave (scene 3), in plain numbers, used by the water simulation (water/wave.cpp) and by s3.py.
python3 storm.py setup out.txt cargo.json [key=value ...]   writes the input of the simulation
python3 storm.py look folder out.jpg [pictures]             quick look at the simulated water without Blender"""
import math, json, sys, os, struct
import numpy as np
rad = math.radians; WL = -6.9; HIT, S0, EDGE = 33, 64, 93; NF = 142; LEE = 3.6           # wave at the hull, box starts to slide, middle of the box over the edge
# LEE = how high the sea stands beside the ship when the container falls (metres above sea level)
def sm(p, q, x): u = min(1., max(0., (x - p) / (q - p))); return u * u * (3 - 2 * u)
def path(keys, f):
    if f <= keys[0][0]: return float(keys[0][1])
    for (a0, v0), (a1, v1) in zip(keys, keys[1:]):
        if f <= a1: return v0 + (v1 - v0) * sm(a0, a1, f)
    return float(keys[-1][1])
def mat(R, t): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M
def Tr(*p): return mat(np.eye(3), p)
def Ry(d): c, s = math.cos(rad(d)), math.sin(rad(d)); return mat([[c, 0, s], [0, 1, 0], [-s, 0, c]], (0, 0, 0))
def Rz(d): c, s = math.cos(rad(d)), math.sin(rad(d)); return mat([[c, -s, 0], [s, c, 0], [0, 0, 1]], (0, 0, 0))
# the sea pulls back first (ship leans towards the wave and sinks), then the wave lifts it, throws it over and pushes it sideways
roll = lambda f: path([(-10, 1.), (22, -8.), (32, -6.), (60, 33.), (78, 36.), (92, 33.), (124, 10.), (142, 12.)], f)
heave = lambda f: path([(-10, 0.), (24, -1.1), (34, -.6), (54, 2.1), (74, 4.1), (96, 3.9), (142, 2.0)], f)
sway = lambda f: path([(30, 0.), (72, 2.6), (142, 3.2)], f)
SHIPM = lambda f: Tr(-2.6 + sway(f), 0, WL + heave(f)) @ Ry(roll(f)) @ Tr(2.6, 0, -WL)
slide = lambda f: 6.1 * (max(0, f - S0) / (EDGE - S0)) ** 2
_m = lambda f: SHIPM(f) @ Tr(slide(f), 0, 0); _c = np.array([0, 0, 1.3, 1]); c0, c1 = (_m(EDGE) @ _c)[:3], (_m(EDGE - 1) @ _c)[:3]; v0 = (c0 - c1) * 30 * .92
def fall(t): return c0 + v0 * t + np.array([0, 0, -4.905 * t * t])
ti = next(t for t in np.arange(0, 3, .005) if fall(t)[2] < WL + LEE + 1.5); FI = EDGE + ti * 30; vi = v0[2] - 9.81 * ti; XI = fall(ti)
FLOAT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "water", "float.json")           # how the container floats after the fall, worked out from a first run of the simulation (storm.py float)
_F = json.load(open(FLOAT)) if os.path.exists(FLOAT) else None
def boxm(f):
    if f <= EDGE: return _m(f)
    t = (f - EDGE) / 30; ang = roll(EDGE) + 62. * min(t, ti)
    if t <= ti: p = fall(t)
    elif _F: i = np.interp(f, _F["f"], np.arange(len(_F["f"]))); k = int(min(i, len(_F["f"]) - 2)); q = i - k; p, ang = [np.array(_F[n][k]) * (1 - q) + np.array(_F[n][k + 1]) * q for n in ("p", "a")]
    else: q = t - ti; e = math.exp(-2.3 * q); p = fall(ti) + np.array([v0[0] * (1 - math.exp(-3 * q)) / 3, 0, 0]); p[2] = WL + LEE + .95 + e * ((fall(ti)[2] - WL - LEE - .95) * math.cos(4.2 * q) + (vi * .55) / 4.2 * math.sin(4.2 * q)); ang = 4 + (ang - 4) * math.exp(-1.5 * q) * math.cos(2.6 * q)
    return Tr(*p) @ Ry(ang) @ Rz(5 * min(1, t)) @ Tr(0, 0, -1.3)
_SP = None
def splash(f, n=90000):
    """the container hits the sea: water shoots up along its walls where they meet the surface. Every drop has its own start, speed and flight, so it stays the same drop in all pictures. Rows like the drops of the simulation"""
    global _SP
    if _SP is None:
        r = np.random.default_rng(11); te = FI - 3. + 8.5 * r.beta(1.2, 2.6, n * 3); ax = r.choice(3, n * 3, p=[.30, .62, .08]); sg = r.choice([-1., 1.], n * 3); q = np.stack([r.uniform(-3.03, 3.03, n * 3), r.uniform(-1.22, 1.22, n * 3), r.uniform(0, 2.6, n * 3)], 1); hit = np.array([3.05, 1.24, 1.3]); q[np.arange(n * 3), ax] = sg * hit[ax] + (ax == 2) * 1.3; nr = np.zeros((n * 3, 3)); nr[np.arange(n * 3), ax] = sg; X, N, V = np.zeros_like(q), np.zeros_like(q), np.zeros_like(q)
        for k in np.unique(np.round(te * 4) / 4): m = np.round(te * 4) / 4 == k; M, M0 = boxm(k), boxm(k - .5); X[m] = q[m] @ M[:3, :3].T + M[:3, 3]; V[m] = (X[m] - (q[m] @ M0[:3, :3].T + M0[:3, 3])) * 60; N[m] = nr[m] @ M[:3, :3].T
        zw = np.interp(te, [95, 98, 104, 110], [-4.6, -4.2, -3.2, -2.4]); w = q[:, 0] * (ax != 0) + q[:, 1] * 1.7 * (ax == 0) + sg * 2.1; jet = .5 + .5 * np.sin(w * 4.3 + te * .55 + 1.3 * np.sin(w * 1.9 + te * .31)); jet = jet ** 1.6; keep = r.random(n * 3) < (.16 + .84 * jet) * np.where((ax == 1) & (sg < 0), .16, 1.);   # the water leaves in separate jets, and little of it in front of the open side, where he stands
        ok = np.nonzero((np.abs(X[:, 2] - zw) < .75) & (N[:, 2] < .75) & keep)[0][:n]; X, N, V, te, zw, jet = X[ok], N[ok], V[ok], te[ok], zw[ok], jet[ok]; k = len(ok); N[:, 2] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-6; s = np.clip(-V[:, 2] / 8., .55, 1.2) * (.35 + .75 * r.random(k) ** .8) * (.45 + .85 * jet); v = N * (8.5 * s * r.uniform(.3, 1.2, k))[:, None] + np.c_[V[:, :2] * .35, np.minimum(14.5, 15. * s)] + r.normal(0, .55, (k, 3)); _SP = X, v, te, zw, np.where(r.random(k) < .022, r.uniform(.35, .95, k), .016 + .030 * np.minimum(3., r.random(k) ** -.45 - 1)), r.random(k)
    X, v, te, zw, rr, sd = _SP; t = (f - te) / 30.; m = (t > 0) & (t < 1.9); X, v, zw, rr, sd, t = X[m], v[m], zw[m], rr[m], sd[m], t[m]; kd = np.where(rr > .3, 1.3, .35 + .5 * sd); e = np.exp(-kd * t)[:, None]; vt = -9.81 / kd; P = X + (v - np.c_[0 * vt, 0 * vt, vt]) * (1 - e) / kd[:, None]; P[:, 2] += vt * t; U = (v - np.c_[0 * vt, 0 * vt, vt]) * e; U[:, 2] += vt; ok = P[:, 2] > zw - .3; return np.c_[P, U, rr, np.where(rr > .3, .3, t / 1.9), np.where(rr > .3, 3., 0.), sd][ok].astype("f4")
def floating(d):
    """the container after the fall: a light box on the simulated water. Lift grows with the depth, water resistance brakes it, the slope of the water tips it, the current takes it along"""
    fr = sorted(int(q[1:5]) for q in os.listdir(d) if q[0] == "w" and q.endswith("bin") and int(q[1:5]) >= int(FI) - 8); H = []
    for f in fr:
        V = read(f"{d}/w{f:04d}.bin")[0]; x0 = boxm(f)[0, 3]; lv = []
        for s in (-1, 1): m = (np.abs(V[:, 0] - x0 - s * 4.3) < 1.3) & (np.abs(V[:, 1]) < 4.5) & (V[:, 2] < WL + 7.5); q = V[m]; cell = {}; [cell.__setitem__((int(x * 2), int(y * 2)), max(z, cell.get((int(x * 2), int(y * 2)), -99))) for x, y, z in q]; lv.append(np.median(list(cell.values())) if cell else WL)
        H.append(lv)
    H = np.array(H); k = np.array([1, 2, 3, 2, 1.]) / 9; P = np.pad(H, ((2, 2), (0, 0)), "edge"); H = sum(P[i:len(H) + i] * k[i] for i in range(5)); dt = 1 / 240.; p, v, a, w = fall(ti).copy(), np.array([v0[0] * .75, 0, vi]), roll(EDGE) + 62. * ti, 62.; f = FI; out = dict(f=[FI], p=[p.tolist()], a=[a]); n = 0
    while f < NF + 3:
        hl, hr = [np.interp(f, fr, H[:, i]) for i in (0, 1)]; hz = (hl + hr) / 2; hz1 = sum(np.interp(f + 1, fr, H[:, i]) for i in (0, 1)) / 2; vh = (hz1 - hz) * 30; sub = np.clip((hz - (p[2] - 1.5)) / 3., 0, 1); m, full = 12., 52.; az = (-9.81 * m + 9.81 * full * 1.025 * sub - 48. * sub * (v[2] - vh) - 8. * sub * (v[2] - vh) * abs(v[2] - vh)) / (m + 22. * sub); ax = -1.1 * sub * (v[0] - 1.6); tgt = -math.degrees(math.atan2(hr - hl, 8.6)) * .8; aw = max(sub, .25) * (16. * (tgt + 3 - a) - 9. * w)
        v += np.array([ax, 0, az]) * dt; p += v * dt; w += aw * dt; a += w * dt; f += dt * 30; n += 1
        if n % 8 == 0: out["f"].append(f); out["p"].append(p.tolist()); out["a"].append(a)
    json.dump({k: np.round(v, 4).tolist() for k, v in out.items()}, open(FLOAT, "w")); return H, fr, out
SHIPAT = (-2.6, .6, -.2)
SWELL = [(2.4 * h, l, d, p) for h, l, d, p in [(.075, 6.1, 20, 0.), (.055, 4.3, 65, 1.7), (.045, 3.1, -25, 4.1), (.026, 1.9, 100, 2.2), (.16, 17., 8, .3), (.10, 11., -22, 2.)]]; SEED = 157 / 30.
SIM = dict(dx=.5, first=-14, last=142, H=16.5, front=13., back=12., dip=4.5, shear=2.2, base=.30, sexp=5, speed=1., x0=-41., bend=.004, lo=(-60, -24, -15.4), hi=(32, 44, 20.6), low=.05, near=-12., full=0., npow=1.1)
def swell(x, y, f):
    """the sea without the giant wave, metres above the water level"""
    t = f / 30 + SEED; z = 0.
    for h, l, d, p in SWELL: k = 2 * math.pi / l; z = z + h * np.sin(k * (np.asarray(x, float) * math.cos(rad(d)) + np.asarray(y, float) * math.sin(rad(d))) - math.sqrt(9.81 * k) * .8 * t + p)
    return z
def along(y, p=SIM): y = np.asarray(y, float); return p["low"] + (1 - p["low"]) * np.clip((y - p["near"]) / (p["full"] - p["near"]), 0, 1) ** p["npow"] * (1 - .62 * np.clip((y - 20) / 26., 0, 1) ** 1.5)       # height of the crest along its length
def crest(y, p): return p["x0"] + p["bend"] * (np.asarray(y, float) - 6) ** 2 * np.where(np.asarray(y) < 6, -1., 1.) * 1.
def setup(out, cargo, **kw):
    p = {**SIM, **{k: float(v) for k, v in kw.items()}}; L = [f"{k} {' '.join(map(str, v)) if isinstance(v, tuple) else v}" for k, v in p.items()] + [f"level {WL}", f"slam {FI}", f"time0 {p['first'] / 30 + SEED}", "herobox 0 0 1.3 3.10 1.28 1.36"]; ys = np.linspace(p["lo"][1], p["hi"][1], 80); L += ["along " + " ".join(f"{v:.4f}" for v in along(ys, p)), "crest " + " ".join(f"{v:.4f}" for v in crest(ys, p))]
    for h, l, d, ph in SWELL: k = 2 * math.pi / l; L.append(f"swell {h} {k} {math.sqrt(9.81 * k) * .8} {math.cos(rad(d))} {math.sin(rad(d))} {ph}")
    for c, h in json.load(open(cargo)): L.append("box " + " ".join(f"{v:.4f}" for v in (*c, *h)))
    for f in np.arange(p["first"] - 1, p["last"] + 2, .25): L += [n + f" {f} " + " ".join(f"{v:.7f}" for v in M[:3].ravel()) for n, M in (("ship", SHIPM(f) @ Tr(*SHIPAT)), ("hero", boxm(f)))]
    open(out, "w").write("\n".join(L) + "\n")
def read(fn):
    """one picture of the simulation: points, (foam, thickness, texture places a and b), quads, drops (place, speed, radius, age, kind, a number of its own)"""
    d = open(fn, "rb").read(); nv, nf, nd, _ = struct.unpack("<4i", d[:16]); o = 16; V = np.frombuffer(d, "<f4", nv * 3, o).reshape(-1, 3); o += nv * 12; A = np.frombuffer(d, "<f4", nv * 6, o).reshape(-1, 6); o += nv * 24; F = np.frombuffer(d, "<i4", nf * 4, o).reshape(-1, 4); o += nf * 16; return V, A, F, np.frombuffer(d, "<f4", nd * 10, o).reshape(-1, 10)
def spline(keys, f):
    T = [k[0] for k in keys]; V = [np.array(k[1], float) for k in keys]
    if f <= T[0]: return V[0]
    if f >= T[-1]: return V[-1]
    i = next(i for i in range(len(T) - 1) if f <= T[i + 1]); h = T[i + 1] - T[i]; u = (f - T[i]) / h
    def tan(j):
        if j in (0, len(T) - 1): return np.zeros_like(V[0])
        l, r = (V[j] - V[j - 1]) / (T[j] - T[j - 1]), (V[j + 1] - V[j]) / (T[j + 1] - T[j]); return np.where(l * r > 0, 2 * l * r / np.where(np.abs(l + r) < 1e-9, 1, l + r), 0.)
    m0, m1 = tan(i) * h, tan(i + 1) * h; return V[i] * (2 * u ** 3 - 3 * u * u + 1) + m0 * (u ** 3 - 2 * u * u + u) + V[i + 1] * (3 * u * u - 2 * u ** 3) + m1 * (u ** 3 - u * u)
# the camera: place, aim, roll in degrees. From picture 92 on it looks at the container
_bc = lambda f: tuple((boxm(f) @ np.array([0, 0, 1.3, 1]))[:3])
CK = [(1, (5, -35, -.6, -20, 14, 3.6, 0)), (18, (4.5, -35, -.8, -17.5, 6, 3.4, -2)), (36, (2, -34.5, .6, -4.8, 0, 2.6, 4)), (50, (7.5, -33.5, 5.0, 0, 0, 2.2, 6)), (62, (16, -29, 9.0, 4.2, 0, 1.6, 6)), (76, (22, -23, 11.0, 7.6, 0, 0., 4)), (92, (24, -18, 10.0, 11.6, 0, -1.8, 2)), (106, (23.2, -15, 8.4, *_bc(106), -1)), (124, (22.6, -13.5, 7.0, *_bc(124), 0)), (142, (_bc(142)[0] + .2, -12.4, 5.0, *_bc(142), 1))]
def look(job):
    """a rough picture of one simulated moment from the film camera: water by light and foam, ship and box in flat colours"""
    from PIL import Image, ImageDraw
    fn, f, W, cam = job; H = W * 16 // 9; q = np.array(cam(f) if cam else spline(CK, f)); e, t, r = q[:3], q[3:6], rad(q[6]); fw = (t - e) / np.linalg.norm(t - e); ri = np.cross(fw, (0, 0, 1)); ri /= np.linalg.norm(ri); up = np.cross(ri, fw); ri, up = ri * math.cos(r) + up * math.sin(r), up * math.cos(r) - ri * math.sin(r); foc = H / 2 * 30 / 18.; zb = np.full(W * H, 1e9); im = np.zeros((W * H, 3)); im[:] = (165, 184, 197)
    def put(P, C, s=1):
        d = P - e; z = d @ fw; x = (W / 2 + foc * (d @ ri) / np.maximum(z, .1)); y = (H / 2 - foc * (d @ up) / np.maximum(z, .1)); ok = (z > .5) & (x >= 0) & (x < W - s) & (y >= 0) & (y < H - s)
        for a in range(s):
            for b in range(s): k = (y[ok].astype(int) + b) * W + x[ok].astype(int) + a; o = np.argsort(-z[ok]); k, zz, cc = k[o], z[ok][o], C[ok][o]; m = zz < zb[k]; im[k[m]] = cc[m]; zb[k[m]] = np.minimum(zb[k[m]], zz[m])
    V, A, F, D = read(fn); D = np.concatenate([D, splash(f)]); c = V[F]; n = np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 1]); Bi = np.linalg.inv(boxm(f)); qb = c.mean(1) @ Bi[:3, :3].T + Bi[:3, 3]; cut = ((np.abs(qb - (0, 0, 1.3)) < (3.0, 1.25, 1.35)).all(1) | (A[F][:, :, 1].mean(1) < float(os.environ.get("THIN", 0)))); c, n, F = c[~cut], n[~cut], F[~cut]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; ctr = c.mean(1); d = ctr - e; z = d @ fw; vis = (z > .5) & (np.abs(d @ ri) < z * .36) & (np.abs(d @ up) < z * .63); c, n, z, At = c[vis], n[vis], z[vis], A[F[vis]].mean(1); size = np.linalg.norm(c[:, 2] - c[:, 0], axis=1) * foc / z; li = np.clip(n @ np.array((-.35, -.45, .82)), 0, 1)[:, None]; thin = np.clip(1.15 - At[:, 1:2] * 1.6, 0, 1); col = (np.array((16, 62, 92)) * (1 - thin) + np.array((48, 160, 165)) * thin) * (.45 + .75 * li); fo = np.clip(At[:, :1] * 1.5 - .15, 0, 1); col = col * (1 - fo) + np.array((232, 240, 244)) * (.55 + .45 * li) * fo
    for lo, hi in ((0, 2), (2, 5), (5, 11), (11, 24), (24, 70)):
        m = (size > lo) & (size <= hi)
        if m.any(): g = (np.arange(hi) + .5) / hi; u, v = [q.ravel() for q in np.meshgrid(g, g)]; w = np.stack([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v]); put(np.einsum("nkc,ks->nsc", c[m], w).reshape(-1, 3), np.repeat(col[m], hi * hi, 0), 2)
    if len(D): dd = D[D[:, 8] == 0]; put(dd[:, :3], np.tile((225., 235, 240), (len(dd), 1)))
    g = np.linspace(-1, 1, 110); a_, b_ = [q.ravel() for q in np.meshgrid(g, g)]
    def box(M, c, h, col):
        for ax in range(3):
            for s in (-1, 1): p = np.zeros((len(a_), 3)); p[:, ax] = s; p[:, (ax + 1) % 3] = a_; p[:, (ax + 2) % 3] = b_; w = (p * h + c) @ M[:3, :3].T + M[:3, 3]; put(w, np.tile(np.array(col, float) * (.75 + .25 * (ax == 2) - .15 * (ax == 0)), (len(w), 1)), 2)
    M = SHIPM(f) @ Tr(*SHIPAT); box(M, (0, 20, -3.5), (8.6, 23, 3.5), (38, 42, 78)); cg = json.load(open(os.path.join(os.path.dirname(fn), "../cargo.json"))) if os.path.exists(os.path.join(os.path.dirname(fn), "../cargo.json")) else []
    for i, (cc, hh) in enumerate(cg): box(M, cc, hh, [(150, 60, 90), (200, 110, 40), (60, 130, 145), (180, 60, 50), (190, 190, 190)][i % 5])
    box(boxm(f), (0, 0, 1.3), (3.05, 1.22, 1.3), (70, 150, 90)); o = Image.fromarray(np.clip(im, 0, 255).astype("u1").reshape(H, W, 3)); ImageDraw.Draw(o).text((6, 6), str(f), fill="yellow"); return np.array(o)
if __name__ == "__main__" and sys.argv[1] == "side":             # cross sections of several runs: storm.py side out.jpg y run run ...
    from PIL import Image, ImageDraw
    R = []
    for d in sys.argv[4:]:
        im = Image.new("RGB", (2000, 560), "white"); g = ImageDraw.Draw(im); fr = sorted(int(q[1:5]) for q in os.listdir(d) if q[0] == "w" and q.endswith("bin")); k = 2000 / 62.
        for n, f in enumerate([q for q in fr if q <= 40]):
            V, A, F, D = read(f"{d}/w{f:04d}.bin"); m = np.abs(V[:, 1] - float(sys.argv[3])) < .3; c = [(200, 40, 40), (30, 120, 200), (40, 150, 60), (160, 90, 200), (230, 140, 30)][n % 5]
            for x, z in V[m][:, [0, 2]]: X, Z = (x + 50) * k, 400 - (z - WL) * k * .7; g.rectangle((X, Z, X + 2, Z + 2), fill=c)
            j = V[m][:, 2].argmax(); g.text(((V[m][j, 0] + 50) * k, 385 - (V[m][j, 2] - WL) * k * .7), str(f), fill=c)
        for f in (33,): P = np.array([(-8.6, 0, 0, 1), (-8.6, 0, -6, 1), (8.6, 0, -6, 1), (8.6, 0, 0, 1)]) @ (SHIPM(f) @ Tr(*SHIPAT)).T; g.polygon([((x + 50) * k, 400 - (z - WL) * k * .7) for x, z in P[:, [0, 2]]], outline="black")
        for z in range(0, 20, 5): g.line((0, 400 - z * k * .7, 2000, 400 - z * k * .7), fill=(215, 215, 215)); g.text((4, 400 - z * k * .7), f"{z} m", fill="gray")
        g.text((40, 8), d.split("/")[-1] + "  " + " ".join(l.strip() for l in open(d + "/setup.txt").read().split("\n")[:12]), fill="black"); R.append(np.array(im))
    Image.fromarray(np.concatenate(R)).save(sys.argv[2], quality=90)
if __name__ == "__main__" and sys.argv[1] == "look":
    from multiprocessing import Pool; from PIL import Image
    fr = [int(q) for q in sys.argv[4].split(",")] if len(sys.argv) > 4 else [1, 8, 15, 21, 26, 30, 33, 36, 40, 45, 50, 56, 64, 74, 90, 104]; cw = int(sys.argv[5]) if len(sys.argv) > 5 else 300
    with Pool(4) as p: I = p.map(look, [(f"{sys.argv[2]}/w{f:04d}.bin", f, cw, None) for f in fr])
    n = min(8, len(I)); I += [I[0] * 0] * (-len(I) % n); Image.fromarray(np.concatenate([np.concatenate(I[i:i + n], 1) for i in range(0, len(I), n)])).save(sys.argv[3], quality=90)
if __name__ == "__main__" and sys.argv[1] == "setup": setup(sys.argv[2], sys.argv[3], **dict(q.split("=") for q in sys.argv[4:]))
if __name__ == "__main__" and sys.argv[1] == "float":
    H, fr, o = floating(sys.argv[2]); print("water left/right of the box above sea level:", {f: (H[i] - WL).round(1).tolist() for i, f in enumerate(fr) if i % 3 == 0}); print("box:", {round(f): [round(q, 1) for q in p] + [round(a)] for f, p, a in list(zip(o["f"], o["p"], o["a"]))[::4]})
