"""sea.py: everything that moves in the water, worked out in numpy: waves, the boy's path, ducks, splash drops, bubbles.
Every function takes the picture number f (30 per second). z = 0 is the calm surface, the camera side is -Y."""
import math, struct
import numpy as np

FPS = 30; F0, OUT, APEX, IN, OPEN = 22, 93, 113, 133, 162      # pull starts, breaks the surface, highest point, back in, box falls apart
NF = 300
W = [(.075, 6.1, 20, 0.), (.055, 4.3, 65, 1.7), (.045, 3.1, -25, 4.1), (.026, 1.9, 100, 2.2), (.020, 1.35, 10, 5.0), (.012, .95, -60, .7)]      # height, length, direction, phase
HITS = [(OUT, .16), (IN, .20)]                                  # rings that run outwards from a splash


def height(x, y, f):
    t = f / FPS; z = np.zeros(np.broadcast(x, y).shape)
    for a, l, d, p in W:
        k = 2 * math.pi / l; w = math.sqrt(9.81 * k) * .8; d = math.radians(d)
        z = z + a * np.sin(k * (x * math.cos(d) + y * math.sin(d)) - w * t + p)
    r = np.sqrt(np.asarray(x) ** 2 + np.asarray(y) ** 2)
    for f0, a in HITS:
        q = (f - f0) / FPS
        if q > 0:
            front = 1.9 * q; env = np.exp(-((r - front) / (.35 + .35 * q)) ** 2) * math.exp(-q * .9)
            z = z + a * env * np.cos((r - front) * 2 * math.pi / .75) * np.minimum(1, r / .25)
    return z


def normal(x, y, f, e=.05):
    dx = (height(x + e, y, f) - height(x - e, y, f)) / (2 * e); dy = (height(x, y + e, f) - height(x, y - e, f)) / (2 * e)
    n = np.stack([-dx, -dy, np.ones_like(dx)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)


def smooth(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


DEPTH, POW = 6.4, 2.35
VOUT = POW * DEPTH / ((OUT - F0) / FPS)


def chest(f):
    """height of the boy's chest: hangs, is pulled up faster and faster, flies, falls, bobs"""
    if f <= F0: return -DEPTH + .05 * math.sin(f * .22) - .10 * math.exp(-((f - F0 + 3) / 3.) ** 2)
    if f <= OUT: return -DEPTH * (1 - ((f - F0) / (OUT - F0)) ** POW)
    q = (f - OUT) / FPS; g = 2 * VOUT / ((IN - OUT) / FPS)
    if f <= IN: return VOUT * q - .5 * g * q * q
    q = (f - IN) / FPS; low = .08 - .20 * float(smooth(OPEN + 4, OPEN + 20, f)); rest = low + (float(height(0, 0, f)) if f > IN + 8 else 0.)          # the box carries him; without it he sinks lower
    return rest + -VOUT / 7.4 * math.exp(-2.6 * q) * math.sin(7.4 * q) * .82


# ---------------------------------------------------------------- caches Blender can read (point cache 2)
def pc2(path, X):
    """X = pictures x points x 3; picture i of the file is Blender frame i + 1"""
    X = np.asarray(X, "<f4")
    with open(path, "wb") as h:
        h.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, X.shape[1], 1., 1., X.shape[0])); X.tofile(h)


def triads(P, fwd, up, scale, lod):
    """one little frame per thing: place, forward (length = size), up (length = 1 + which model)"""
    o = np.empty((len(P) * 3, 3), "f4"); o[0::3] = P; o[1::3] = P + fwd * scale[:, None]; o[2::3] = P + up * (1. + lod[:, None]); return o


# ---------------------------------------------------------------- the ducks
N = 10000


def layout(seed=5):
    """where every duck ends up: close together near the boy, thinner outside, never overlapping"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); n = N; u = (np.arange(n) + .5) / n
    rad = np.where(u < .62, 7.4 * np.sqrt(u / .62), 7.4 + 7.5 * ((u - .62) / .38) ** 1.25); th = r.uniform(0, 2 * math.pi, n)
    P = np.stack([rad * np.cos(th), rad * np.sin(th)], 1); want = np.where(rad < 7.4, .158, .19)
    for it in range(60):
        t = cKDTree(P); pr = t.query_pairs(.19, output_type="ndarray"); d = P[pr[:, 0]] - P[pr[:, 1]]; L = np.linalg.norm(d, axis=1); w = (want[pr[:, 0]] + want[pr[:, 1]]) / 2; m = L < w; pr, d, L, w = pr[m], d[m], L[m], w[m]
        if len(pr) == 0: break
        s = d / np.maximum(L, 1e-5)[:, None] * ((w - L) * .42)[:, None]; np.add.at(P, pr[:, 0], s); np.add.at(P, pr[:, 1], -s)
    return P


def spread(f):
    """how far apart the flock is: packed while it comes up, then it drifts away from him"""
    return .80 + .26 * smooth(185, 330, f) + .05 * smooth(230, 320, f)


def ducks(cam, inside=None):
    """triads for all ducks in all pictures. cam(f) -> place, forward, right, up, tan(half width), tan(half height)"""
    P = layout(); n = len(P); r = np.random.default_rng(9); rad = np.linalg.norm(P, axis=1); dirn = P / np.maximum(rad, 1e-6)[:, None]
    t0 = 158 + 46 * (np.clip(rad / 13., 0, 1)) ** .8 + r.normal(0, 7, n); near = rad < 2.2; t0[near] = 160 + r.uniform(0, 26, near.sum()); t0 = np.maximum(t0, 150)
    hop = r.uniform(.9, 2.4, n) * np.where(rad < 5, 1., .8); yaw0 = r.uniform(0, 2 * math.pi, n); spin = r.normal(0, .35, n); ph = r.uniform(0, 6.28, (n, 3)); size = .150 * r.uniform(.94, 1.06, n)
    tilt = r.normal(0, 1., (n, 2)); swirl = r.normal(0, .05, (n, 2)); out = np.zeros((NF, n * 3, 3), "f4"); g = 9.81
    for f in range(1, NF + 1):
        q = (f - t0) / FPS; t = f / FPS; hole = .55 + 1.75 * smooth(196, 320, f); rr = np.sqrt((rad * spread(f)) ** 2 + hole ** 2)      # nobody sits where the boy is
        xy = dirn * rr[:, None] + swirl * np.sin(t * .9 + ph[:, :2]) + .012 * np.sin(t * 2.3 + ph[:, 1:]); x, y = xy[:, 0], xy[:, 1]; surf = height(x, y, f)
        T = 2 * hop / g; up_ = hop * q - .5 * g * q * q; k = q - T; bob = -.055 * hop * np.exp(-3.2 * np.maximum(k, 0)) * np.sin(9 * np.maximum(k, 0)); z = np.where(q < 0, 2.3 * q, np.where(q < T, up_, bob)); wild = np.where(q < 0, 1., np.exp(-2.4 * np.maximum(q - .15, 0)))
        nr = normal(x, y, f); rock = np.stack([.09 * np.sin(t * 5.1 + ph[:, 0]), .09 * np.sin(t * 4.3 + ph[:, 2]), np.zeros(n)], 1); up = nr + rock + np.c_[tilt, np.zeros(n)] * (wild * 1.3)[:, None]; up /= np.linalg.norm(up, axis=1, keepdims=True)
        ya = yaw0 + spin * t + wild * 2.; fw = np.stack([np.cos(ya), np.sin(ya), np.zeros(n)], 1); fw -= up * (fw * up).sum(1, keepdims=True); fw /= np.linalg.norm(fw, axis=1, keepdims=True); pos = np.stack([x, y, surf + z - .030], 1)
        s = np.where(q > -.55, size, 0.); lod = view(pos, cam(f), s); out[f - 1] = triads(pos, fw, up, np.where(lod < 0, 0, s), np.maximum(lod, 0))
    return out


def view(pos, c, s):
    """which model a duck needs: 0 close, 1 middle, 2 far, -1 not in the picture"""
    e, fw, ri, up, tw, th = c; d = pos - e; z = d @ fw; x = np.abs(d @ ri); y = np.abs(d @ up); m = .35; ok = (z > .1) & (x < z * tw + m) & (y < z * th + m)
    return np.where(~ok, -1, np.where(z < 2.6, 0, np.where(z < 6.5, 1, 2)))


# ---------------------------------------------------------------- splash: drops that melt together into one skin
def splash(seed=3, rows=False):
    """the water that is thrown up. Returns sheets (pairs of points that melt together) and single drops (triads, stretched along their flight)"""
    r = np.random.default_rng(seed); A, B = [], []
    def ring(L, n, f0, r0, out_, up_, size, late=4., lobes=.30):
        """a crown: every lobe throws higher; what flies towards the camera (-Y) is slowed so that it does not hit the lens"""
        th = r.uniform(0, 2 * math.pi, n); lob = 1 + lobes * np.sin(th * 6 + r.uniform(0, 6)) + lobes * .6 * np.sin(th * 13 + 1.3); k = r.beta(1.2, 1.1, n); q = r0 * (1 + r.normal(0, .05, n)); up = (up_[0] + (up_[1] - up_[0]) * k) * lob; ou = (out_[0] + (out_[1] - out_[0]) * r.uniform(0, 1, n)) * (1 - .45 * np.clip(-np.sin(th), 0, 1))
        L.append(np.stack([f0 + r.uniform(0, late, n), q * np.cos(th), q * np.sin(th), np.zeros(n), ou * np.cos(th) + r.normal(0, .10, n), ou * np.sin(th) + r.normal(0, .10, n), up, r.uniform(*size, n)], 1))
    def column(L, n, f0, r0, up_, size, late=8., side=.35):
        th = r.uniform(0, 2 * math.pi, n); q = r0 * np.sqrt(r.uniform(0, 1, n)); up = up_[0] + (up_[1] - up_[0]) * r.beta(1.2, 1.7, n)
        L.append(np.stack([f0 + r.uniform(0, late, n), q * np.cos(th), q * np.sin(th), np.zeros(n), r.normal(0, side, n) + .4 * np.cos(th), r.normal(0, side, n) + .4 * np.sin(th), up, r.uniform(*size, n)], 1))
    ring(A, 5200, OUT - 2, .40, (.55, 1.15), (1.2, 4.2), (.019, .030), 5., .36); column(A, 2600, OUT - 1, .26, (1.6, 5.6), (.018, .029), 7., .16); ring(A, 3000, IN - 1, .44, (1.0, 1.9), (.9, 2.8), (.018, .029), 4., .36)
    ring(B, 7000, OUT - 2, .42, (.6, 2.6), (1.4, 5.2), (.004, .013), 6., .2); column(B, 8000, OUT - 1, .34, (1.8, 6.9), (.0035, .012), 10.); ring(B, 6000, IN - 1, .48, (1.2, 3.2), (1.0, 3.6), (.004, .013), 6., .2)
    if rows: return np.concatenate(A), np.concatenate(B)          # only where every drop starts and how fast: the shot lets them fly itself
    def fly(L, life):
        L = np.concatenate(L)
        for f in range(1, NF + 1):
            q = (f - L[:, 0]) / FPS; dr = np.exp(-.55 * np.maximum(q, 0)); p = L[:, 1:3] + L[:, 4:6] * ((1 - dr) / .55)[:, None]; z = L[:, 6] * q - 4.905 * q * q; live = (q > 0) & (z > -.05) & (q < life); yield f, q, np.c_[p, height(p[:, 0], p[:, 1], f) + z], np.c_[L[:, 4:6] * dr[:, None], L[:, 6] - 9.81 * q], live, L[:, 7], len(L)
    sheet = drop = None
    lag, thick = np.array([0., .010, .021, .034, .049]), np.array([1., .92, .78, .60, .42])          # each blob drags a thinning thread of water behind it
    for f, q, pos, v, live, rad, n in fly(A, .72):
        if sheet is None: sheet = np.zeros((NF, n * 10, 3), "f4")
        rad = np.where(live, rad * np.clip(q * 12 + .4, 0, 1) * np.clip(1.15 - q / .62, 0, 1), 0.); pos = np.where(live[:, None], pos, (0, 0, -40.)); P = (pos[:, None] - v[:, None] * lag[None, :, None]).reshape(-1, 3); Q = (rad[:, None] * thick[None]).ravel(); sheet[f - 1, 0::2] = P; sheet[f - 1, 1::2] = P + np.c_[Q, np.zeros((n * 5, 2))]
    for f, q, pos, v, live, rad, n in fly(B, 1.6):
        if drop is None: drop = np.zeros((NF, n * 3, 3), "f4")
        sp = np.linalg.norm(v, axis=1); fw = v / np.maximum(sp, .01)[:, None]; up = np.cross(fw, np.c_[np.sin(rad * 900), np.cos(rad * 900), np.zeros(n)]); up /= np.maximum(np.linalg.norm(up, axis=1), .01)[:, None]; drop[f - 1] = triads(pos, fw, up, np.where(live, rad * (2 + .24 * sp), 0.), np.zeros(n))
    return sheet, drop


def bubbles(paths, seed=8, n=1500):
    """paths = [(share, first, last, function f -> place, spread)]; bubbles stay behind and wobble up"""
    r = np.random.default_rng(seed); out = np.zeros((NF, n * 3, 3), "f4"); who = r.choice(len(paths), n, p=[p[0] for p in paths]); f0 = np.zeros(n); P = np.zeros((n, 3))
    for i, (_, a, b, fn, sp) in enumerate(paths):
        m = who == i; f0[m] = r.uniform(a, b, m.sum()); P[m] = np.array([fn(q) for q in f0[m]]) + r.normal(0, 1, (m.sum(), 3)) * sp
    size = .016 + .060 * r.beta(1.1, 5., n); v = .55 + 9 * size; ph = r.uniform(0, 6.28, (n, 2)); dr = r.normal(0, .10, (n, 2)); fw, up = np.tile([1., 0, 0], (n, 1)), np.tile([0, 0, 1.], (n, 1))
    for f in range(1, OUT + 8):
        q = (f - f0) / FPS; p = P.copy(); p[:, 2] += v * np.maximum(q, 0); p[:, :2] += dr * np.maximum(q, 0)[:, None] + .03 * np.sin(q[:, None] * 7 + ph); s = np.where((q > 0) & (p[:, 2] < -.05), size * np.clip(q * 8, 0, 1), 0.); out[f - 1] = triads(p, fw, up, s, np.zeros(n))
    return out
