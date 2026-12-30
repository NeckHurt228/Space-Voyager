"""models.py: everything that is built for the full duck story: cut-open container, cargo, hammock, ship, harbor, crane, trash can, shark, raft parts."""
import math, random
import numpy as np, bpy
import blender_kit as kit, props as pr, cast
from cast import nodes, mix, rng, noise, bump, setp, plain
from mathutils import Matrix, Vector, Euler
rad = math.radians


class Bld:
    """collects many simple parts into one mesh, with material numbers"""
    def __init__(s): s.v, s.f, s.m = [], [], []
    def add(s, v, f, m=0): k = len(s.v); s.v += [tuple(map(float, p)) for p in v]; s.f += [tuple(int(i) + k for i in q) for q in f]; s.m += [m] * len(f)
    def box(s, c, h, m=0, rot=None):
        v = np.array([(x * h[0], y * h[1], z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); v = v if rot is None else v @ np.array(Euler([rad(q) for q in rot]).to_matrix()).T; s.add(v + np.array(c, float), [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5)], m)
    def beam(s, p, q, w, h, m=0, up=(0, 0, 1)):
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; x = np.cross(d, up); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-4 else np.array([1., 0, 0]); z = np.cross(x, d); s.add([p + x * a * w / 2 + z * b * h / 2 + d * c * L for a in (-1, 1) for b in (-1, 1) for c in (0, 1)], [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5)], m)
    def tube(s, pts, r, k=8, m=0, cap=True):
        P = np.array(pts, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = np.cross(T[0], (0, 0, 1.)); u = u if np.linalg.norm(u) > .05 else np.cross(T[0], (0, 1., 0)); v = []
        for i in range(n): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); v += [P[i] + r[i] * (math.cos(2 * math.pi * j / k) * u + math.sin(2 * math.pi * j / k) * w) for j in range(k)]
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]; f += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))] if cap else []; s.add(v, f, m)
    def ribbed(s, a, b, at, nrm, u, d=.045, m=0, per=.28, thick=.0):
        """wavy steel sheet: a = half length along u, b = half height"""
        prof = []; x = -a
        while x < a: prof += [(x, 0), (x + per * .30, 0), (x + per * .5, -d), (x + per * .80, -d)]; x += per
        prof.append((a, 0)); at, nrm, u = (np.array(q, float) for q in (at, nrm, u)); up = np.cross(nrm, u); v = []
        for x, q in prof: v += [at + u * min(x, a) + nrm * q - up * b, at + u * min(x, a) + nrm * q + up * b]
        s.add(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(prof) - 1)], m)
    def grid(s, fn, nu, nv, m=0, wrap=False):
        v = [fn(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]; s.add(v, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], m)
    def obj(s, name, mats, par=None, bev=0., smooth=False, seg=2):
        o = pr.mesh(name, s.v, s.f, mats, par, smooth or bool(bev), s.m)
        if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"; o.modifiers.new("wn", "WEIGHTED_NORMAL")
        return o


# ---------------------------------------------------------------- surfaces
def dark(c, k): c = c.lstrip("#"); return "#" + "".join(f"{max(0, min(255, round(int(c[i:i + 2], 16) * k))):02X}" for i in (0, 2, 4))
def paint(name, col, wear=.35, rough=.48, streak=.55, spec=.4, scale=1.):
    """painted steel: rain streaks that run down, small rust chips"""
    m, nt, b = nodes(name); co = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]; c = mix(nt, rng(nt, noise(nt, co, 1.6 * scale, 6, .62, (1, 1, .12)), .42, .72, 0, streak), col, dark(col, .55)); c = mix(nt, rng(nt, noise(nt, co, .8 * scale, 3), .35, .7, 0, .25), c, dark(col, 1.25)); ch = noise(nt, co, 5 * scale, 9, .74); c = mix(nt, rng(nt, ch, .665 - .03 * wear, .68 - .03 * wear, 0, wear), c, "#7C4323"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=rough, Specular_IOR_Level=spec); bump(nt, b, ch, .12, .004); return m
def wood(name="Plank", c1="#6B4526", c2="#A97B4A", rough=.7, axis=0, wet=0.):
    m, nt, b = nodes(name); co = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]; s = [9., 9., 9.]; s[axis] = .7; g = noise(nt, co, 2.2, 7, .62, tuple(s)); c = mix(nt, rng(nt, g, .30, .70), c1, c2); oi = nt.nodes.new("ShaderNodeObjectInfo"); c = mix(nt, rng(nt, noise(nt, co, .9, 2), .3, .7, 0, .30), c, dark(c1, .7)); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=rough, Specular_IOR_Level=.3); bump(nt, b, g, .35, .004); return m
def concrete(name="Concrete", col="#A9A69D"):
    m, nt, b = nodes(name); co = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]; n = noise(nt, co, .55, 9, .66); c = mix(nt, rng(nt, n, .35, .65), dark(col, .80), dark(col, 1.10)); c = mix(nt, rng(nt, noise(nt, co, 2.4, 6, .7), .56, .70, 0, .45), c, dark(col, .55)); c = mix(nt, rng(nt, noise(nt, co, 60, 2), .3, .7, 0, .18), c, dark(col, .7)); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.86, Specular_IOR_Level=.25); bump(nt, b, noise(nt, co, 24, 4), .18, .006); return m
def plastic(name="Wrap", col="#DCEBF2", alpha=.16):
    """clear film: nearly invisible from the front, bright on creases and edges"""
    m, nt, b = nodes(name); co = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]; b.inputs["Base Color"].default_value = kit.rgb(col); h = noise(nt, co, 5, 5, .62, (1, 1, 2.2)); bn = bump(nt, b, h, .9, .03); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; nt.links.new(bn, lw.inputs["Normal"]); nt.links.new(pr.mth(nt, "ADD", rng(nt, lw.outputs["Facing"], .15, .9, alpha, .62), rng(nt, h, .58, .66, 0, .22), clamp=True), b.inputs["Alpha"]); setp(b, Roughness=.14, Specular_IOR_Level=.7); pr.blend(m); m.show_transparent_back = True; return m
def glow(name, col, k): return kit.emission(col, k) if name is None else (lambda m: (setattr(m, "name", name), m)[1])(kit.emission(col, k))


# ---------------------------------------------------------------- the container he sleeps in: the side towards the camera is cut away
L, W, H = 3.0, 1.22, 2.6                                         # half length, half width, height; origin = middle of the floor
GREEN = "#22876C"
class CutBox:
    def __init__(s, par=None, hole=None, col=GREEN):
        """hole = (y, z, radius) in the left end wall"""
        s.root = pr.empty(par=par, name="CutBox"); out, frame, cut = paint("BoxPaint", col, .45), paint("BoxFrame", dark(col, .72), .5), paint("BoxCut", "#D9E4DC", .25, .6, .3); b = Bld()
        b.ribbed(L, H / 2, (0, W, H / 2), (0, 1, 0), (1, 0, 0), .05); b.ribbed(L, W, (0, 0, H), (0, 0, 1), (1, 0, 0), .03)
        if hole is None: b.ribbed(W, H / 2, (-L, 0, H / 2), (-1, 0, 0), (0, 1, 0), .05)
        o = b.obj("BoxSheet", out, s.root); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .022; q.offset = 0; s.sheet = o; b = Bld()
        for x in (-L, L): b.box((x, W, H / 2), (.07, .07, H / 2 + .04)); b.box((x, 0, H + .01), (.07, W, .06)); b.box((x, 0, -.06), (.07, W, .08))
        b.box((0, W, H + .01), (L, .06, .06)); b.box((0, W, -.06), (L, .06, .08)); s.frame = b.obj("BoxFrame", frame, s.root, .012); b = Bld()
        for x in (-L, L): b.box((x, -W, H / 2), (.07, .07, H / 2 + .04))
        b.box((0, -W, H + .01), (L, .06, .06)); b.box((0, -W, -.06), (L, .06, .08)); s.cut = b.obj("BoxCut", cut, s.root, .012); b = Bld(); pl = wood("FloorPlank", "#4E3420", "#8A6440", .72); n = 9
        for i in range(n): b.box((0, -W + (i + .5) * 2 * W / n, -.02), (L - .05, W / n - .006, .022))
        s.floor = b.obj("BoxFloor", pl, s.root, .006); pr.slab((0, 0, -.052), (L - .02, W - .02, .008), plain("UnderFloor", "#2A1D12", .9, .1), s.root, 0); s.wall = s.holewall(hole, out) if hole else None; s.doors = []; bar = paint("BoxBar", "#B9BFC0", .3, .35, .3, .6)
        for sg in (-1, 1):                                       # two door leaves at the right end, hinged at the outer edges
            e = pr.empty((L, sg * W, 0), par=s.root, name="Door"); b = Bld(); b.ribbed(W / 2 - .03, H / 2 - .06, (0, -sg * W / 2, H / 2), (1, 0, 0), (0, 1, 0), .035, 0, .30); d = b.obj("DoorSheet", out, e); q = d.modifiers.new("s", "SOLIDIFY"); q.thickness = .022; q.offset = 0; b = Bld()
            for y in (.04, W - .04): b.box((0, -sg * y, H / 2), (.035, .04, H / 2 - .02), 0)
            for z in (.05, H - .05): b.box((0, -sg * W / 2, z), (.035, W / 2 - .02, .05), 0)
            for y in (.33, .85): b.tube([(-.05, -sg * y, .08), (-.05, -sg * y, H - .08)], .022, 8, 1); b.box((-.06, -sg * y, 1.05), (.03, .05, .07), 1); b.beam((-.09, -sg * y, 1.05), (-.09, -sg * (y - .26), 1.05), .025, .045, 1)
            b.obj("DoorBars", [frame, bar], e, .006); s.doors.append(e)
    def holewall(s, h, mat):
        """left end wall with a torn hole; the steel is bent inwards around it"""
        y0, z0, r = h; ny, nz = 122, 130; Y, Z = np.meshgrid(np.linspace(-W, W, ny + 1), np.linspace(0, H, nz + 1), indexing="ij"); per = .28; u = ((Y + W) % per) / per; rib = -.05 * np.interp(u, (0, .30, .5, .80, 1.), (0, 0, 1, 1, 0)); th = np.arctan2(Z - z0, Y - y0); d = np.hypot(Y - y0, Z - z0); rn = np.random.default_rng(5); ph = rn.uniform(0, 6.28, 5); rr = r * (1 + .10 * np.sin(5 * th + ph[0]) + .07 * np.sin(9 * th + ph[1]) + .05 * np.sin(14 * th + ph[2])); near = np.clip(1 - (d - rr) / .12, 0, 1); X = -L - rib * (1 - near) + .10 * near ** 2 * (1 + .5 * np.sin(8 * th + ph[3])); V = np.stack([X, Y, Z], -1).reshape(-1, 3); ins = (d < rr).ravel(); idx = lambda i, j: i * (nz + 1) + j
        f = [q for i in range(ny) for j in range(nz) for q in [(idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1))] if not any(ins[list(q)])]; o = pr.mesh("HoleWall", V, f, mat, s.root, False); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .018; q.offset = 0; return o


def pallet(par=None, half=(.50, .40), broken=False, mat=None):
    """wooden pallet, bottom on 0, .14 high"""
    mat = mat or wood("PalletWood", "#7A5230", "#C39A66", .75); b = Bld(); hx, hy = half; n = 6
    for i in range(n):
        y = -hy + (i + .5) * 2 * hy / n; lx = hx if not (broken and i in (1, 4)) else hx * (.55 if i == 1 else .35); b.box((-(hx - lx), y, .130), (lx, hy / n - .014, .010))
    for y in (-hy + .05, 0, hy - .05):
        for x in (-hx + .06, 0, hx - .06): b.box((x, y, .065), (.055, .045, .045))
        b.box((0, y, .010), (hx, .045, .010))
    for x in (-hx + .06, 0, hx - .06): b.box((x, 0, .115), (.055, hy, .008))
    return b.obj("Pallet", mat, par, .004)
def stamp(hinge, hz, word="TOYS"):
    m = bpy.data.materials.get("Stamp") or plain("Stamp", "#2B1A0E", .7, .2); t = kit.text(word, font="Anton-Regular", size=.115, extrude=.0004, loc=(.0014, 0, hz * .62), material=m); t.rotation_euler = (rad(90), 0, rad(90)); t.parent = hinge


# ---------------------------------------------------------------- rope things
def ropes(name, fn, nu, nv, frames, folder, sea, mat, w=.011, seg=34, tag="", smooth=True):
    """a rope net on a moving surface: fn(u, v, f) takes whole arrays and gives places. Saved as a point cache"""
    U, V, F_ = [], [], []; k = 0
    for i in range(nu + 1): U.append(np.full(seg + 1, i / nu)); V.append(np.linspace(0, 1, seg + 1))
    for j in range(nv + 1): U.append(np.linspace(0, 1, seg + 1)); V.append(np.full(seg + 1, j / nv))
    U, V = np.array(U), np.array(V); S = len(U)
    def solid(f):
        P = fn(U, V, f); T = np.gradient(P, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9); a = np.cross(T, np.array([.13, .21, .97])); a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-9); b = np.cross(T, a); return np.stack([P + w * (math.cos(t) * a + math.sin(t) * b) for t in (0, 1.0472, 2.0944, 3.1416, 4.1888, 5.236)], 2).reshape(-1, 3)
    f = [(s * (seg + 1) * 6 + i * 6 + j, s * (seg + 1) * 6 + i * 6 + (j + 1) % 6, s * (seg + 1) * 6 + (i + 1) * 6 + (j + 1) % 6, s * (seg + 1) * 6 + (i + 1) * 6 + j) for s in range(S) for i in range(seg) for j in range(6)]; o = pr.mesh(name, solid(1), f, mat)
    if frames > 1: import os; p = os.path.join(folder, f"{name}_{tag}.pc2"); sea.pc2(p, np.stack([solid(q) for q in range(1, frames + 1)])); pr.cache_mod(o, p)
    return o
def rope_mat(name="Rope", col="#D8C08A"):
    m, nt, b = nodes(name); co = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]; g = noise(nt, co, 60, 3); nt.links.new(mix(nt, rng(nt, g, .3, .7), dark(col, .62), dark(col, 1.1)), b.inputs["Base Color"]); setp(b, Roughness=.85, Specular_IOR_Level=.2); bump(nt, b, g, .5, .004); return m


# ---------------------------------------------------------------- freight boxes, ship, harbor
COLS = ("#C2452D", "#2C62A8", "#D9A12B", "#7B8794", "#A33A5B", "#3E8E9E", "#D9722B", "#E4E1D8")
_FB = {}
def freight(loc, col, yaw=0., par=None, long=1.):
    """a closed freight box, 6 m (or 12 m) long along X, bottom on loc"""
    k = (col, long)
    if k not in _FB:
        b = Bld(); l = L * long
        for sg in (-1, 1): b.ribbed(l, H / 2, (0, sg * W, H / 2), (0, sg, 0), (1, 0, 0), .045, 0, .30); b.ribbed(W, H / 2, (sg * l, 0, H / 2), (sg, 0, 0), (0, 1, 0), .045, 0, .30); b.box((sg * l, -W, H / 2), (.07, .07, H / 2 + .03), 1); b.box((sg * l, W, H / 2), (.07, .07, H / 2 + .03), 1); b.box((sg * l, 0, H), (.07, W, .06), 1); b.box((sg * l, 0, .04), (.07, W, .07), 1); b.box((0, sg * W, H), (l, .06, .06), 1); b.box((0, sg * W, .04), (l, .06, .07), 1)
        b.ribbed(l, W, (0, 0, H), (0, 0, 1), (1, 0, 0), .025, 0, .30); o = b.obj("Freight", [paint("F" + col, col, .4), paint("FF" + col, dark(col, .72), .4)]); _FB[k] = o.data; bpy.data.objects.remove(o)
    o = pr.link(bpy.data.objects.new("Freight", _FB[k]), par); o.location = loc; o.rotation_euler[2] = rad(yaw); return o
def ship(par=None, seed=3, decky=(-3.2, 62.), hw=8.6, free=6.6):
    """freight ship seen from its stern (it points to +Y). Deck = z 0, water about free metres below"""
    r = random.Random(seed); root = pr.empty(par=par, name="Ship"); hull = paint("Hull", "#23324A", .4, .5, .7); red = paint("HullRed", "#8E2F24", .5, .6, .6); deck = paint("Deck", "#5E6E63", .5, .7, .3, .3); white = paint("ShipWhite", "#E9E8E2", .25, .45, .5); yellow = paint("ShipYellow", "#E2A92A", .3); b = Bld(); y0, y1 = decky; prof = [(0., 0), (-1.2, .05), (-free + .4, .25), (-free - .6, .5), (-free - 4, 2.6)]; ys = np.r_[np.linspace(y0, y1 - 14, 8), np.linspace(y1 - 12, y1, 8)]
    def half(y): return hw * (1 if y < y1 - 14 else math.sqrt(max(.004, 1 - ((y - (y1 - 14)) / 14.2) ** 2)))
    for k in range(len(prof) - 1):
        for sg in (-1, 1):
            v = [(sg * max(.05, half(y) - prof[k + j][1]), y, prof[k + j][0]) for y in ys for j in (0, 1)]; f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(ys) - 1)]; b.add(v, f if sg > 0 else [q[::-1] for q in f], 0 if k < 2 else 1)
        w0, w1 = half(y0) - prof[k][1], half(y0) - prof[k + 1][1]; b.add([(-w0, y0, prof[k][0]), (w0, y0, prof[k][0]), (w1, y0, prof[k + 1][0]), (-w1, y0, prof[k + 1][0])], [(0, 1, 2, 3)][:1] if k >= 0 else [], 0 if k < 2 else 1)
    v = [(sg * half(y), y, 0) for y in ys for sg in (-1, 1)]; b.add(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ys) - 1)], 2); b.obj("ShipHull", [hull, red, deck], root); b = Bld()
    for sg in (-1, 1):                                            # railing, open where the box will slide off
        for y in np.arange(y0 + .1, y1 - 15, 1.5):
            if sg > 0 and y < 2.4: continue
            b.box((sg * (hw - .15), y, .55), (.035, .035, .55))
        for z in (.55, 1.08): b.beam((sg * (hw - .15), y0 + .1 if sg < 0 else 2.6, z), (sg * (hw - .15), y1 - 15, z), .05, .05)
    for x in np.arange(-hw + .2, hw - 1.9 if False else 2.2, 1.5): b.box((x, y0 + .12, .55), (.035, .035, .55))
    for z in (.55, 1.08): b.beam((-hw + .15, y0 + .12, z), (2.0, y0 + .12, z), .05, .05)
    b.obj("ShipRail", white, root); n = pr.empty(par=root, name="Cargo"); k = 0
    for row, y in enumerate(np.arange(3.2, y1 - 22, 2.85)):
        for x in (-5.6, 0.55, 6.6 if False else -99):
            if x < -90: continue
            for z in range(1 if row == 0 else r.choice((2, 2, 3))): freight((x - .2, y, .02 + z * 2.68), COLS[(k * 5 + row * 3 + z) % len(COLS)], 0, n); k += 1
    b = Bld(); yb = y1 - 16; b.box((0, yb, 4.6), (hw * .82, 2.6, 4.6), 0); b.box((0, yb - .4, 10.4), (hw * .95, 2.3, 1.25), 0); b.box((0, yb, 12.3), (3.2, 1.6, .7), 0); b.box((0, yb - 2.75, 10.6), (hw * .9, .05, .55), 1)
    for z in (2.2, 4.4, 6.6): [b.box((x, yb - 2.65, z + .6), (.42, .04, .42), 1) for x in np.arange(-6, 6.1, 1.5)]
    b.tube([(2.2, yb + 1, 12), (2.2, yb + 1, 16.2)], .95, 16, 2); b.tube([(2.2, yb + 1, 14.4), (2.2, yb + 1, 15.3)], .97, 16, 3); b.tube([(-1.6, yb, 12.8), (-1.6, yb, 18)], .12, 8, 0); b.beam((-3.2, yb, 16.4), (0, yb, 16.4), .12, .12, 0); b.obj("ShipBridge", [white, plain("ShipGlass", "#16242F", .12, .6), hull, yellow], root, .03); s = Bld()
    for x, y in ((-7.4, -1.9), (-7.4, 1.0)): s.tube([(x, y, 0), (x, y, .55)], .22, 12); s.tube([(x, y, .50), (x, y, .62)], .30, 12)      # bollards on deck
    s.obj("ShipBits", yellow, root, 0, True); return root


def crane(loc, col="#2F78C4", par=None, reach=26., high=22., yaw=0.):
    """gantry crane for containers: four legs, long boom towards -Y"""
    e = pr.empty(loc, (0, 0, yaw), par, "Crane"); b = Bld(); w, d = 5.4, 6.0
    for x in (-w, w):
        for y in (-d, d): b.beam((x, y, .9), (x, y, high), 1.05, 1.05, 0, (0, 1, 0)); b.box((x, y, .55), (1.2, 1.9, .55), 1)
        b.beam((x, -d, 6.4), (x, d, 6.4), .9, 1.1); b.beam((x, -d, 6.6), (x, d, high - 1), .55, .55); b.beam((x, -d, high), (x, d, high), 1.1, 1.4)
        b.beam((x * .36, -d - reach, high + 1.1), (x * .36, d + 9, high + 1.1), .75, 1.35); b.beam((x * .36, 0, high + 1), (0, 0, high + 13), .6, .6)
    for y in (-d, d): b.beam((-w, y, high), (w, y, high), 1.1, 1.4); b.beam((-w, y, 6.4), (w, y, 6.4), .9, 1.1)
    for y in np.arange(-d - reach, d + 9.1, 3.4): b.beam((-w * .36, y, high + 1.1), (w * .36, y, high + 1.1), .35, .5)
    for y in (-d - reach * .9, -d - reach * .45, d + 7): b.tube([(0, 0, high + 13), (0, y, high + 1.7)], .11, 6, 2)
    b.box((0, d + 3, high + 3.2), (2.3, 3.2, 1.7), 3); b.box((0, -d - 6, high - .6), (1.3, 1.5, 1.2), 3); b.box((0, -d - 7.2, high - .7), (1.15, .4, .85), 4); ty = -d - 3
    b.box((0, ty, high + .1), (2., 1.4, .4), 1)
    for sx in (-1, 1): b.tube([(sx * 1.2, ty, high), (sx * 1.2, ty, high - 7)], .06, 5, 2)
    b.box((0, ty, high - 7.2), (3., .5, .25), 1); b.obj("Crane", [paint(f"Crane{col}", col, .3, .45, .5, .4, .2), plain("CraneYellow", "#F0B428", .45), plain("CraneRope", "#2A2C30", .6), paint("CraneCab", "#EDECE6", .2, .4, .4), plain("CraneGlass", "#17242E", .12, .6)], e, .03); return e
def trashcan(loc, par=None, col="#8C969C"):
    """old dented metal can with ribs and handles, open on top; the lid lies next to it"""
    e = pr.empty(loc, par=par, name="TrashCan"); m = paint("CanZinc", col, .5, .36, .6, .6, 3.); b = Bld(); r = .33; h = .92; n = 48; Z = np.linspace(0, h, 47)
    def wall(k): return lambda u, v: ((r * (.86 + .14 * v) + .010 * max(0, math.sin(v * math.pi * 2 * 6)) ** 2 - k + .006 * math.sin(3 * u * 6.283 + 4 * v)) * math.cos(u * 6.28318), (r * (.86 + .14 * v) + .010 * max(0, math.sin(v * math.pi * 2 * 6)) ** 2 - k + .006 * math.sin(3 * u * 6.283 + 4 * v)) * math.sin(u * 6.28318), v * h)
    b.grid(wall(0), n, 46, 0); b.grid(wall(.010), n, 46, 1); b.tube([((r + .004) * math.cos(t), (r + .004) * math.sin(t), h) for t in np.linspace(0, 2 * math.pi, 49)], .014, 8, 0, False); b.add([(r * .86 * math.cos(t), r * .86 * math.sin(t), .02) for t in np.linspace(0, 2 * math.pi, 33)[:-1]], [tuple(range(32))], 1)
    for s in (-1, 1): b.tube([(s * (r + .01), -.07, h * .74), (s * (r + .06), -.06, h * .73), (s * (r + .07), 0, h * .71), (s * (r + .06), .06, h * .73), (s * (r + .01), .07, h * .74)], .010, 8, 0)
    b.obj("TrashCan", [m, plain("CanInside", "#33383B", .7, .3)], e, 0, True); q = pr.empty((-.62, -.30, .03), (6, 4, 20), e, "Lid"); b = Bld(); b.grid(lambda u, v: (v * (r + .03) * math.cos(u * 6.28318), v * (r + .03) * math.sin(u * 6.28318), .055 * (1 - v ** 4) - (.03 if v > .97 else 0)), 40, 14, 0); b.tube([(-.07, 0, .05), (-.05, 0, .095), (.05, 0, .095), (.07, 0, .05)], .010, 8, 0); b.obj("Lid", m, q, 0, True); return e
def junk(loc, par=None, seed=4, n=12):
    """what he threw out of the can: paper balls, cans, banana peel"""
    r = random.Random(seed); e = pr.empty(loc, par=par, name="Junk"); paper = plain("Paper", "#EDEAE0", .85, .2); tin = [plain("TinA", "#D8372C", .3, .6), plain("TinB", "#2D73C9", .3, .6)]; peel = plain("Peel", "#F2CC2E", .5, .4)
    for i in range(n):
        x, y = r.uniform(-.75, .75), r.uniform(-.55, .45)
        if math.hypot(x, y) < .42: x += .5 * (1 if x > 0 else -1)
        if i % 3: rr = r.uniform(.035, .06); v, f = pr.ball((0, 0, 0), (rr, rr, rr * .85), seg=12, ring=8); v = [Vector(q) * r.uniform(.82, 1.12) for q in v]; o = pr.mesh("PaperBall", v, f, paper, e, False); o.location = (x, y, rr * .8)
        else: b = Bld(); b.tube([(-.055, 0, 0), (-.05, 0, 0), (.05, 0, 0), (.055, 0, 0)], [.026, .031, .031, .026], 16); o = b.obj("DrinkCan", tin[i % 2], e, 0, True); o.location = (x, y, .031); o.rotation_euler[2] = r.uniform(0, 6.28)
    b = Bld()
    for k in range(4): t = k * 1.57 + .3; b.tube([(.0, 0, .055), (.05 * math.cos(t), .05 * math.sin(t), .045), (.10 * math.cos(t), .10 * math.sin(t), .014), (.15 * math.cos(t), .15 * math.sin(t), .010)], [.012, .020, .020, .006], 8)
    o = b.obj("BananaPeel", peel, e, 0, True); o.location = (.55, -.42, 0); return e
def bollard(loc, par=None): b = Bld(); b.tube([(0, 0, 0), (0, 0, .42), (0, 0, .46), (0, 0, .58), (0, 0, .62)], [.17, .15, .25, .25, .20], 20); o = b.obj("Bollard", bpy.data.materials.get("BollardP") or paint("BollardP", "#E0A424", .5), par, 0, True); o.location = loc; return o


# ---------------------------------------------------------------- the shark: he swims towards +X, about 4.4 long, mouth opens around its own hinge
def shark(par=None, scale=1.):
    """returns root, jaw hinge, tail joints, eyes (whites, pupils, lids), place of the mouth"""
    root = pr.empty(par=par, name="Shark"); root.scale = [scale] * 3; m, nt, b_ = nodes("SharkSkin"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "belly"; co = nt.nodes.new("ShaderNodeAttribute"); co.attribute_name = "rest"; n = noise(nt, co.outputs["Vector"], 3.2, 5, .6); k = rng(nt, pr.mth(nt, "ADD", at.outputs["Fac"], pr.mth(nt, "MULTIPLY", pr.mth(nt, "SUBTRACT", n, .5), .35)), .42, .58); c = mix(nt, rng(nt, n, .3, .7), "#33536B", "#4F7590"); c = mix(nt, k, c, "#E6ECEC"); nt.links.new(c, b_.inputs["Base Color"]); setp(b_, Roughness=.32, Specular_IOR_Level=.5); bump(nt, b_, noise(nt, co.outputs["Vector"], 90, 2), .08, .003); red = plain("Mouth", "#8E1F28", .35, .5); tooth = plain("SharkTooth", "#F7F3E6", .25, .5); gum = plain("SharkGum", "#C24A55", .35, .5)
    # stations: x, half width, top height, bottom depth, height of the middle line
    ST = [(-2.35, .035, .05, .05, .16), (-2.0, .07, .10, .09, .12), (-1.5, .16, .19, .17, .06), (-.9, .30, .33, .30, .02), (-.2, .43, .47, .43, 0), (.4, .50, .55, .48, 0), (.85, .515, .56, .46, 0), (1.2, .505, .52, .42, .01), (1.5, .465, .45, .36, .03), (1.75, .40, .36, .29, .05), (1.95, .30, .26, .20, .08), (2.08, .17, .15, .10, .10), (2.13, .04, .04, .03, .11)]; A = np.array(ST); xs = np.concatenate([np.linspace(-2.35, .85, 34), np.linspace(.90, 2.0, 24), np.linspace(2.02, 2.13, 7)])
    def st(x): return [np.interp(x, A[:, 0], np.convolve(np.pad(A[:, i], 1, mode="edge"), (.0, 1, .0), "valid")) for i in range(1, 5)]
    def cub(x, i):
        from bisect import bisect; X = A[:, 0]; j = min(max(bisect(X.tolist(), x) - 1, 0), len(X) - 2); h = X[j + 1] - X[j]; u = (x - X[j]) / h; s = np.gradient(A[:, i], X); return float(A[j, i] * (2 * u ** 3 - 3 * u * u + 1) + h * s[j] * (u ** 3 - 2 * u * u + u) + A[j + 1, i] * (3 * u * u - 2 * u ** 3) + h * s[j + 1] * (u ** 3 - u * u))
    tip = lambda x: math.sqrt(max(.0009, 1 - (max(0., x - 1.62) / .385) ** 2))          # the lower jaw ends in a round chin
    HX = .92; K = 72                                              # hinge of the jaw, points around
    def ring(x, part):
        """part 0 = whole body, 1 = upper head with a palate, 2 = lower jaw with a floor"""
        w, t, d, z = (max(.012, cub(x, i)) if i < 4 else cub(x, 4) for i in (1, 2, 3, 4)); P = []; B = []; hm = -.10 * min(1, max(0, (x - HX) / .3)); C_ = []; w = w * tip(x) if part == 2 else w; d = d * (.25 + .75 * tip(x)) if part == 2 else d
        for i in range(K):
            th = 2 * math.pi * i / K; y = math.cos(th); s = math.sin(th); sx = math.copysign(abs(y) ** .86, y); zz = (t if s > 0 else d) * math.copysign(abs(s) ** .92, s); yy = w * sx * (1 - .10 * max(0, -s))
            cutp = (part == 1 and zz < hm) or (part == 2 and zz > hm); C_.append(cutp)
            if part == 1 and cutp: zz = hm + .16 * w * (1 - (yy / w) ** 2) * min(1., (x - HX) / .2) * 1.2
            if part == 2:
                yy *= .90
                if cutp: zz = hm - .02 - .20 * d * (1 - (yy / (w * .9)) ** 2) * 1.1
            P.append((x, yy, z + zz)); B.append(1. if s < -.05 else max(0., .5 - s * 2.2))
        return P, B, C_
    def loft(name, X, part, mats, front, back):
        v, bl, ct = [], [], []
        for x in X: p, b, c_ = ring(x, part); v += p; bl += b; ct += c_
        f = [(i * K + j, (i + 1) * K + j, (i + 1) * K + (j + 1) % K, i * K + (j + 1) % K) for i in range(len(X) - 1) for j in range(K)]; mi = []
        for q in f:
            mi.append(1 if part and sum(ct[i] for i in q) >= 3 else 0)
        f += ([tuple(range(K))] if back else []) + ([tuple((len(X) - 1) * K + j for j in range(K))[::-1]] if front else []); mi += [1] * back + [0] * front; o = pr.mesh(name, v, f, mats, root, True, mi); o.data.attributes.new("belly", "FLOAT", "POINT").data.foreach_set("value", np.array(bl, "f4")); o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(v, "f4").ravel()); return o
    body = loft("SharkBody", [x for x in xs if x <= HX + .001] + [HX], 0, [m, red], False, True); head = loft("SharkHead", [HX] + [x for x in xs if x > HX], 1, [m, red], True, False); jaw = pr.empty((HX, 0, -.10), par=root, name="Jaw"); lo = loft("SharkJaw", [HX - .10] + [x for x in xs if HX - .10 < x < 1.99] + [1.995, 2.004], 2, [m, red], True, True); lo.parent = jaw; lo.location = (-HX, 0, .10)
    v, f = pr.ball((HX - .05, 0, -.10), (.34, .44, .30), seg=24, ring=16); pr.mesh("Throat", v, f, red, root)
    def teeth(par_, off, up, X1, n, wk, size):
        """a row of triangles along the edge of the mouth"""
        b = Bld(); g = Bld(); X = X1 - (X1 - HX - .10) * np.linspace(1, 0, 60) ** 1.6; ed = [];
        for x in X: w = cub(x, 1) * (1 if up else .90 * tip(x)); z = cub(x, 4) - .10 * min(1, (x - HX) / .3); ed.append((x, w * wk, z))
        ed = np.array(ed); ed = np.concatenate([ed, [(X1 + .012, 0, ed[-1][2])]]); full = np.concatenate([ed, (ed * np.array([1, -1, 1]))[::-1][1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(full, axis=0), axis=1))]; g.tube([p + np.array([0, 0, -.012 if up else .0]) for p in full], .026, 8)
        for i in range(n):
            t = (i + .5) / n * s[-1]; p = np.array([np.interp(t, s, full[:, j]) for j in range(3)]); q = np.array([np.interp(min(s[-1], t + .01), s, full[:, j]) for j in range(3)]) - p; q /= max(np.linalg.norm(q), 1e-6); nr = np.array([q[1], -q[0], 0]); h = size * (1 + .25 * math.sin(i * 2.4)); sg = -1 if up else 1; a_ = p - q * h * .36; c_ = p + q * h * .36; tp = p + np.array([0, 0, sg * h]) - np.array([.12, 0, 0]) * h; b.add([a_ + nr * .012, c_ + nr * .012, c_ - nr * .014, a_ - nr * .014, tp], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
        for bb, mt, nm in ((b, tooth, "SharkTeeth"), (g, gum, "SharkGum")): o = bb.obj(nm, mt, par_, 0, nm == "SharkGum"); o.location = off
    teeth(root, (0, 0, 0), True, 2.085, 24, .955, .13); teeth(jaw, (-HX, 0, .10), False, 1.985, 22, .95, .11); tn, tf = pr.ball((.42, 0, -.09), (.40, .20, .055), (0, 4, 0), 20, 12); pr.mesh("SharkTongue", tn, tf, plain("SharkTongue", "#D9707A", .4, .4), jaw)
    fin = lambda pts, th, nm, par_=root: _fin(pts, th, nm, m, par_)
    fin([(.35, 0, .50), (.05, 0, .84), (-.28, 0, 1.16), (-.42, 0, 1.18), (-.38, 0, .86), (-.45, 0, .42)], .07, "Dorsal"); tail = [pr.empty((-1.35, 0, .07), par=root, name="Tail")]; joint = pr.empty((-.85, 0, .06), par=tail[0], name="Tail2"); tail.append(joint)
    fin([(.10, 0, .08), (-.28, 0, .62), (-.52, 0, .92), (-.62, 0, .90), (-.42, 0, .40), (-.30, 0, .04), (-.42, 0, -.30), (-.44, 0, -.52), (-.34, 0, -.52), (-.02, 0, -.12)], .045, "TailFin", joint)
    for s in (-1, 1): e = pr.empty((.45, s * .44, -.22), (s * -24, 0, s * -14), root, "Pec"); fin([(.22, 0, 0), (.02, s * .42, 0), (-.34, s * .88, 0), (-.46, s * .88, 0), (-.34, s * .42, 0), (-.24, 0, 0)], .05, "Pectoral", e)
    # the tail bends: body points behind the joints follow them
    E = dict(white=[], pupil=[], lid=[]); wh, pu = plain("SharkEye", "#FBFBF6", .10, .6), plain("SharkPupil", "#0B0D10", .06, .7); ir = plain("SharkIris", "#E3B21C", .15, .6)
    for s in (-1, 1):
        x = 1.40; w, t, z = cub(x, 1), cub(x, 2), cub(x, 4); e = pr.empty((x, s * w * .74, z + t * .62), (0, 0, s * 62), root, "Eye"); v, f = pr.ball((0, 0, 0), (.115, .115, .125), seg=24, ring=16); o = pr.mesh("SharkEye", v, f, wh, e); E["white"].append(e); p = pr.empty((0, 0, 0), par=e, name="Pupil"); v, f = pr.ball((.080, 0, 0), (.045, .066, .072), seg=20, ring=14); pr.mesh("SharkIris", v, f, ir, p); v, f = pr.ball((.100, 0, 0), (.032, .040, .046), seg=18, ring=12); pr.mesh("SharkPupil", v, f, pu, p); v, f = pr.ball((.128, s * -.012, .020), (.008, .012, .012), seg=8, ring=6); pr.mesh("SharkGlint", v, f, wh, p); E["pupil"].append(p); l = pr.empty((0, 0, 0), par=e, name="Lid"); b = Bld(); b.grid(lambda u, v: (.128 * math.sin(v * 1.5708) * math.cos(u * 6.28318), .128 * math.sin(v * 1.5708) * math.sin(u * 6.28318), .138 * math.cos(v * 1.5708)), 24, 8); o = b.obj("SharkLid", m, l, 0, True); o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array([v_.co[:] for v_ in o.data.vertices], "f4").ravel() + 3); E["lid"].append(l)
    for s in (-1, 1):                                             # gill slits
        for i in range(4): x = .42 + i * .10; w = cub(x, 1); b = Bld(); b.tube([(x - .02 * k_ * k_, s * (w * math.sqrt(max(0, 1 - (.30 * k_) ** 2)) + .001), .10 + k_ * .11) for k_ in np.linspace(-1.6, 1, 9)], [.002, .008, .011, .012, .012, .012, .011, .008, .002], 6); b.obj("Gill", plain("Gill", "#1C3040", .6, .2), root, 0, True)
    return dict(root=root, jaw=jaw, tail=tail, eyes=E, body=body, mouth=(1.45, 0, -.10), hinge=HX, width=lambda x: cub(x, 1))
def _fin(pts, th, nm, m, par):
    """thin blade from its outline (smooth), thick in the middle, sharp at the rim"""
    P = np.array(pts, float); n = len(P); t = np.linspace(0, n, 72, endpoint=False); Q = []
    for u in t:
        i = int(u); q = u - i; p0, p1, p2, p3 = (P[(i + j) % n] for j in (-1, 0, 1, 2)); Q.append(.5 * ((2 * p1) + (p2 - p0) * q + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q * q + (3 * p1 - p0 - 3 * p2 + p3) * q ** 3))
    Q = np.array(Q); c = Q.mean(0); a, b = P[1] - P[0], P[2] - P[0]; nr = np.cross(a, b); nr = nr / np.linalg.norm(nr); v, f = [], []; Rn = (1., .97, .85, .62, .32); N = len(Q)
    for sd in (1, -1):
        o = len(v)
        for k in Rn: v += [c + (q - c) * k + nr * sd * th * (1 - k ** 3) for q in Q]
        v.append(c + nr * sd * th); f += [((o + r * N + i, o + r * N + (i + 1) % N, o + (r + 1) * N + (i + 1) % N, o + (r + 1) * N + i))[::sd] for r in range(len(Rn) - 1) for i in range(N)]; f += [((o + (len(Rn) - 1) * N + i, o + (len(Rn) - 1) * N + (i + 1) % N, o + len(Rn) * N))[::sd] for i in range(N)]
    o = pr.mesh(nm, v, f, m, par); o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(v, "f4").ravel()); return o


# ---------------------------------------------------------------- raft parts
def board(par=None, long=2.3, wide=.12, thick=.028): b = Bld(); b.box((0, 0, long / 2), (wide / 2, thick / 2, long / 2)); return b.obj("Board", wood("MastWood", "#7A5230", "#C9A06B", .7, 2), par, .004)
def cup(par=None):
    """a duck cut open like a cup for rain water, simply a small bowl"""
    b = Bld(); b.grid(lambda u, v: (.07 * math.sin(v * 1.6) * math.cos(u * 6.28318), .07 * math.sin(v * 1.6) * math.sin(u * 6.28318), .07 * (1 - math.cos(v * 1.6))), 20, 8); return b.obj("Cup", plain("CupY", "#FFC60A", .3), par, 0, True)
