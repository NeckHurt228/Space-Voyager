"""raft.py: the duck island: ducks in two layers on a dome, a net that holds them, and what he builds on top."""
from base import *
import models as md
R0, H0 = 2.2, .80; SZ = .150
Ry = lambda d: Matrix.Rotation(rad(d), 4, "Y"); Rz = lambda d: Matrix.Rotation(rad(d), 4, "Z"); Rx = lambda d: Matrix.Rotation(rad(d), 4, "X"); Tr = lambda *p: Matrix.Translation(p)
def dome(r): r = np.asarray(r, float) / R0; return H0 * (1 - np.abs(r) ** 2.6) - .14 * np.abs(r) ** 4
def relax(P, want, it=70, rmax=None):
    """pushes points apart until none overlap"""
    from scipy.spatial import cKDTree
    for _ in range(it):
        pr_ = cKDTree(P).query_pairs(want, output_type="ndarray")
        if len(pr_) == 0: break
        d = P[pr_[:, 0]] - P[pr_[:, 1]]; l = np.linalg.norm(d, axis=1); s = d / np.maximum(l, 1e-5)[:, None] * ((want - l) * .42)[:, None]; np.add.at(P, pr_[:, 0], s); np.add.at(P, pr_[:, 1], -s)
        if rmax: r = np.linalg.norm(P, axis=1); P *= np.minimum(1, rmax / np.maximum(r, 1e-6))[:, None]
    return P
def layout(n1=1040, n2=700, seed=3):
    """places of all ducks on the island: xy, height under the surface, turn. The first n1 are the top layer"""
    r = np.random.default_rng(seed)
    def disc(n, R): u = (np.arange(n) + .5) / n; th = np.arange(n) * 2.399963; q = R * np.sqrt(u); return np.stack([q * np.cos(th), q * np.sin(th)], 1) + r.normal(0, .02, (n, 2))
    a_ = relax(disc(n1, R0 + .02), .128, 60, R0 + .06); b = relax(disc(n2, R0 - .10), .135, 30, R0 - .06); P = np.concatenate([a_, b]); low = np.r_[np.zeros(n1), np.full(n2, .105)] + r.uniform(-.012, .012, n1 + n2); return P, low, r.uniform(0, 6.28, n1 + n2)
def slope(P, e=.02):
    q = np.linalg.norm(P, axis=1); d = (dome(q + e) - dome(q - e)) / (2 * e); n = np.stack([-d * P[:, 0] / np.maximum(q, 1e-6), -d * P[:, 1] / np.maximum(q, 1e-6), np.ones(len(P))], 1); return n / np.linalg.norm(n, axis=1, keepdims=True)
class Island:
    def __init__(s, seed=3, sea_=None, bob=1.): s.P, s.low, s.yaw = layout(seed=seed); s.n = len(s.P); s.N = slope(s.P); r = np.random.default_rng(seed + 1); s.tilt = r.normal(0, .13, (s.n, 2)); s.size = SZ * r.uniform(.95, 1.07, s.n); s.ph = r.uniform(0, 6.28, (s.n, 3)); s.sea, s.bob = sea_, bob
    def M(s, f):
        """how the island swims: rides the waves"""
        if s.sea is None: return Matrix()
        z = float(np.mean([s.sea.z(x, y, f) for x, y in ((0, 0), (1.4, 0), (-1.4, 0), (0, 1.4), (0, -1.4))])); n = np.mean([s.sea.n(np.array(x), np.array(y), f, .8) for x, y in ((0, 0), (1., 0), (-1., 0), (0, 1.), (0, -1.))], 0); return Tr(0, 0, z * .9 * s.bob) @ Rx(-math.degrees(n[1]) * .6 * s.bob) @ Ry(math.degrees(n[0]) * .6 * s.bob)
    def local(s, f, press=()):
        """place, forward, up of every duck in island space. press = [(x, y, radius, depth)]: where somebody stands or lies"""
        q = np.linalg.norm(s.P, axis=1); z = dome(q) - s.low - .02 + .006 * np.sin(f * .15 + s.ph[:, 0])
        up = s.N + np.c_[s.tilt + .03 * np.stack([np.sin(f * .14 + s.ph[:, 1]), np.cos(f * .12 + s.ph[:, 2])], 1), np.zeros(s.n)]
        for x, y, rd, dp in press: d = s.P - (x, y); l = np.linalg.norm(d, axis=1); k = np.exp(-(l / rd) ** 2); z = z - dp * k; up = up + np.c_[-d * (k * dp * 5)[:, None], np.zeros(s.n)]
        fw = np.stack([np.cos(s.yaw), np.sin(s.yaw), np.zeros(s.n)], 1); fw, up = frame3(fw, up); return np.c_[s.P, z], fw, up
def moved(M, P, fw, up): m = np.array(M); return P @ m[:3, :3].T + m[:3, 3], fw @ m[:3, :3].T, up @ m[:3, :3].T
def tri(f, P, fw, up, size):
    """triads with the right model for the distance"""
    assert CAM.get("axes"), "call fly() before the ducks: without a camera every duck gets the most detailed model and a picture takes a minute"; lod = sea.view(P, CAM["axes"](f), size); return sea.triads(P, fw, up, np.where(lod < 0, 0, size), np.maximum(lod, 0))
def skirt(u, v, M=None, wob=0.):
    """the net around the island: u = around, v = from under water up to the inner edge"""
    th = -math.pi / 2 + u * 2 * math.pi; r = R0 + .10 - .72 * v; z = dome(np.minimum(r, R0 + .06)) + .075 + .012 * np.sin(th * 23) - .22 * np.clip(.18 - v, 0, 1); P = np.stack([r * np.cos(th), r * np.sin(th), z], -1)
    if M is not None: m = np.array(M); P = P @ m[:3, :3].T + m[:3, 3]
    return P
def seabright(seed=0., rings=(), amp=1., extra=None, **k): S = Sea(amp, rings, extra, seed); return S
# ---------------------------------------------------------------- mast, sail, bed and throne: the same in s9 and s10
MAST = (.0, .62); ML_, YZ, SW_, SH_ = 2.36, 1.92, .66, 1.46; mz = float(dome(math.hypot(*MAST))) - .25; YARD = Tr(MAST[0], MAST[1] - .05, mz + YZ); topz = float(dome(.3)); F_ = -math.pi / 2; rf = np.random.default_rng(6)
def brick(a_, b_, s_, l): return np.arange(a_ + (s_ / 2 if l % 2 else 0), b_ + 1e-6, s_)
def furniture(rows): return np.array([(x + rf.normal(0, .005), y + rf.normal(0, .006), z + rf.normal(0, .004), F_ + rf.normal(0, .13)) for x, y, z in rows])
bed = lambda: furniture([(x, y, .05 + .095 * l) for l in range(3) for y in np.arange(-.40, .41, .115) for x in brick(-.88, .88, .092, l)] + [(-.90 - .09 * k, y, .30 + .088 * l) for k in range(2) for l in range(5) for y in brick(-.40, .40, .115, l + k)] + [(.92, y, .30 + .088 * l) for l in range(2) for y in brick(-.40, .40, .115, l)])
throne = lambda: furniture([(x, y, .05 + .092 * l) for l in range(5) for y in np.arange(-.30, .31, .115) for x in brick(-.35, .35, .090, l)] + [(sx * (.44 + .085 * k), y, .06 + .088 * l) for sx in (-1, 1) for k in range(2) for l in range(8) for y in brick(-.34, .28, .115, l + k)] + [(x, .38 + .115 * k, .08 + .088 * l) for k in range(2) for l in range(17) for x in brick(-.50 + max(0, l - 12) * .075, .50 - max(0, l - 12) * .075, .090, l + k)] + [(sx * .50, .42, 1.17 + .10 * l) for sx in (-1, 1) for l in range(3)])
def armrest(H, q, sd):
    """the palm lies on top of the duck armrest (he sits at throne place + (0, -.12, .06))"""
    return H.grab({**q, "e" + sd: (.85, -.75, .05)}, sd, np.array([(1 if sd == "L" else -1) * .475, -.15, .748]), .075)
SPOTS[(.28, .40, -.42)] = armrest
def heap(name, pts, span, M0, IM, pop=6):
    """ducks that make furniture: they pop up from the island, the lowest first"""
    r = np.random.default_rng(len(pts)); n = len(pts); X = np.zeros((NF, n * 3, 3), "f4"); sz = SZ * r.uniform(.96, 1.05, n); ti_ = r.normal(0, .06, (n, 2)); ph = r.uniform(0, 6.28, n); o_ = pts[:, 2].argsort().argsort() / n
    for f in range(max(1, span[0]), min(span[1], NF) + 1):
        k = np.clip((f - span[0] + 1 - o_ * pop) / 5, 0, 1) if pop else np.ones(n); k = 1 - (1 - k) ** 2; P = pts[:, :3] * (1, 1, 0) + np.c_[np.zeros((n, 2)), pts[:, 2] * k - .25 * (1 - k) + .004 * np.sin(f * .2 + ph)]; fw = np.stack([np.cos(pts[:, 3]), np.sin(pts[:, 3]), np.zeros(n)], 1); fw, up = frame3(fw, np.c_[ti_ + .03 * np.sin(f * .15 + ph)[:, None], np.ones(n)]); X[f - 1] = tri(f, *moved(IM(f) @ M0, P, fw, up), sz * (k > .01))
    return flock(name, X)
def sheet(u, v, f, dn=1., wi=1., flap=0.):
    """the sail: u across, v from the yard down. dn = how far it hangs down, wi = wind in it (belly to the front, -Y)"""
    vv = v * dn; x = (u - .5) * 2 * SW_ * (1 + .16 * vv * wi); fl = (1 - min(1, wi)) * (.045 * np.sin(u * 13 + f * .35 + v * 4) + .03 * np.sin(u * 23 - f * .5)) * np.minimum(1, vv * 3) + (wi * .012 + flap) * np.sin(u * 40 + v * 9 + f * 1.3); be = .58 * wi * np.sin(np.pi * np.clip(.10 + .84 * vv, 0, 1)) * (1 - (2 * u - 1) ** 2 * .72); be = -be * (1 + (be / .52) ** 4) ** -.25; return np.stack([x, be + fl - .02, -vv * SH_ + .10 * wi * vv * (1 - np.abs(2 * u - 1))], -1)
def rig(IM, fn, name, t_yard=1, t_sheet=1, t_ties=1, nu=44, nv=44):
    """yard, plastic sheet and ropes. fn(f) -> (dn, wi, flap)"""
    Y = md.board(long=1.35, wide=.075, thick=.026); move(Y, lambda f: IM(f) @ Tr(-.675, MAST[1] - .035, mz + YZ) @ Ry(90)); show([Y], (t_yard, NF)); U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); X = np.zeros((NF, nu * nv, 3), "f4")
    for f in range(1, NF + 1): m = np.array(IM(f) @ YARD); X[f - 1] = (sheet(U, V, f, *fn(f)) @ m[:3, :3].T + m[:3, 3]).reshape(-1, 3)
    fm = md.plastic("Sail", "#E9F4FA", .52); fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .22; SL = pr.mesh("SailSheet", X[0], [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], fm); p = os.path.join(CACHE, f"Sail_{name}.pc2"); sea.pc2(p, X); pr.cache_mod(SL, p); show([SL], (t_sheet, NF)); rp = md.rope_mat("Rope2")
    def ties(v, u, f): s = np.round(v * 3).astype(int); c = np.stack([sheet(np.array(x_), np.array(y_), f, *fn(f)) for x_, y_ in ((0., 1.), (1., 1.), (.02, 0.), (.98, 0.))]); e = np.array([(-1.25, -.40, .30), (1.25, -.40, .30), (-.95, 1.45, .25), (.95, 1.45, .25)]) - np.array((MAST[0], MAST[1] - .05, mz + YZ)); P = c[s] + (e[s] - c[s]) * u[..., None]; P[..., 2] -= .05 * np.sin(np.pi * u); m = np.array(IM(f) @ YARD); return P @ m[:3, :3].T + m[:3, 3]
    T_ = md.ropes("Ties", ties, 3, 1, NF, CACHE, sea, rp, .010, 20, name); show([T_], (t_ties, NF)); b = md.Bld()
    for k in range(5): b.tube([(.075 * math.cos(t) * 1.05, -.012 + .05 * math.sin(t), -.05 + .024 * k + .008 * math.sin(t * 2)) for t in np.linspace(0, 2 * math.pi, 17)], .012, 6, 0, False)
    KN = b.obj("Knot", rp, None, 0, True); move(KN, lambda f: IM(f) @ Tr(MAST[0], MAST[1] - .012, mz + YZ)); show([KN], (t_yard + 2, NF)); return Y, SL
def crowned(B, KING, on, where):
    """the little king duck on his head"""
    def m(f):
        if not on(f): return Tr(0, 0, -30)
        D, X_ = B.solve(B.Q[f]); hd = where(f) @ Matrix.Translation(Vector(X_["head"].tolist())) @ Matrix(D["head"].tolist()).to_4x4(); return hd @ Tr(0, -.068, B.height - float(B.h["head"][2]) + .022) @ Rx(6) @ Rz(-90)          # deep in the hair, over the middle of the skull: seen from the side it floated behind his head
    move(KING, m); KING.scale = [.185] * 3
