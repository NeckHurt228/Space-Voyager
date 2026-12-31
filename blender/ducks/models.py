"""models.py: everything that is built for the full duck story: cut-open container, cargo, hammock, ship, harbor, crane, trash can, shark, raft parts."""
import math, os, random
import numpy as np, bpy
import blender_kit as kit, props as pr, cast
from cast import nodes, mix, rng, noise, bump, setp, plain
from mathutils import Matrix, Vector, Euler
rad = math.radians


class Bld:
    """collects many simple parts into one mesh, with material numbers. Every part gets its own number ("part"), so no two planks show the same piece of wood"""
    def __init__(s): s.v, s.f, s.m, s.p, s.uv, s.n = [], [], [], [], [], 0
    def add(s, v, f, m=0, uv=None):
        k = len(s.v); s.v += [tuple(map(float, p)) for p in v]; s.f += [tuple(int(i) + k for i in q) for q in f]; s.m += [m] * len(f); s.n += 1; s.p += [(s.n * .61803) % 1.] * (len(s.v) - k); s.uv += [tuple(map(float, q)) for q in uv] if uv is not None else [(0., 0.)] * (len(s.v) - k)
    def box(s, c, h, m=0, rot=None):
        v = np.array([(x * h[0], y * h[1], z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); v = v if rot is None else v @ np.array(Euler([rad(q) for q in rot]).to_matrix()).T; s.add(v + np.array(c, float), [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5)], m)
    def beam(s, p, q, w, h, m=0, up=(0, 0, 1)):
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; x = np.cross(d, up); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-4 else np.array([1., 0, 0]); z = np.cross(x, d); s.add([p + x * a * w / 2 + z * b * h / 2 + d * c * L for a in (-1, 1) for b in (-1, 1) for c in (0, 1)], [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5)], m)
    def tube(s, pts, r, k=8, m=0, cap=True):
        P = np.array(pts, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = np.cross(T[0], (0, 0, 1.)); u = u if np.linalg.norm(u) > .05 else np.cross(T[0], (0, 1., 0)); v = []
        for i in range(n): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); v += [P[i] + r[i] * (math.cos(2 * math.pi * j / k) * u + math.sin(2 * math.pi * j / k) * w) for j in range(k)]
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]; f += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))] if cap else []; s.add(v, f, m)
    def ribbed(s, a, b, at, nrm, u, d=.045, m=0, per=.28, thick=.0, uv=0):
        """wavy steel sheet: a = half length along u, b = half height. uv = 1 or -1 lays a whole picture over it, from left to right or mirrored"""
        prof = []; x = -a
        while x < a: prof += [(x, 0), (x + per * .30, 0), (x + per * .5, -d), (x + per * .80, -d)]; x += per
        prof.append((a, 0)); at, nrm, u = (np.array(q, float) for q in (at, nrm, u)); up = np.cross(nrm, u); up = up if up[2] >= -.5 else -up; v = []; w = []
        for x, q in prof: x = min(x, a); v += [at + u * x + nrm * q - up * b, at + u * x + nrm * q + up * b]; k = .5 + uv * .5 * x / a; w += [(k, 0), (k, 1)]
        s.add(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(prof) - 1)], m, w)
    def grid(s, fn, nu, nv, m=0, wrap=False):
        v = [fn(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]; s.add(v, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], m)
    def obj(s, name, mats, par=None, bev=0., smooth=False, seg=2):
        o = pr.mesh(name, s.v, s.f, mats, par, smooth or bool(bev), s.m); me = o.data; me.attributes.new("part", "FLOAT", "POINT").data.foreach_set("value", np.array(s.p, "f4"))
        if any(q != (0., 0.) for q in s.uv): ix = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", ix); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(s.uv, "f4")[ix].ravel())
        if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"; o.modifiers.new("wn", "WEIGHTED_NORMAL")
        return o


# ---------------------------------------------------------------- surfaces
def dark(c, k): c = c.lstrip("#"); return "#" + "".join(f"{max(0, min(255, round(int(c[i:i + 2], 16) * k))):02X}" for i in (0, 2, 4))
SURF = next((q for q in (os.environ.get("DUCKSURF", ""), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "surfaces"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "surfaces")) if q and os.path.isdir(q)), None)
def pic(nt, name, vec=None, data=False, box=False):
    """a picture painted by surfaces.py: colour in RGB, roughness (or height) in alpha. box = wrapped around the object from all sides"""
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(SURF, name), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"
    if data: t.image.colorspace_settings.name = "Non-Color"
    if box: t.projection = "BOX"; t.projection_blend = .15
    if vec is not None: nt.links.new(vec, t.inputs[0])
    return t
def place(nt, co, size, part=True, axis=None):
    """object coordinates -> picture coordinates, one picture = size metres; every part of a model reads another place of it"""
    m = nt.nodes.new("ShaderNodeVectorMath"); m.operation = "SCALE"; nt.links.new(co, m.inputs[0]); m.inputs[3].default_value = 1. / size; o = m.outputs[0]
    if part: q = nt.nodes.new("ShaderNodeAttribute"); q.attribute_name = "part"; k = nt.nodes.new("ShaderNodeVectorMath"); k.operation = "SCALE"; k.inputs[0].default_value = (3.7, 5.3, 7.9); nt.links.new(q.outputs["Fac"], k.inputs[3]); d = nt.nodes.new("ShaderNodeVectorMath"); nt.links.new(o, d.inputs[0]); nt.links.new(k.outputs[0], d.inputs[1]); o = d.outputs[0]
    return o
def objco(nt): return nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
def rgb3(nt, s): q = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(s, q.inputs[0]); return q.outputs
def pale(c, k=.45): c = c.lstrip("#"); v = [int(c[i:i + 2], 16) for i in (0, 2, 4)]; return "#" + "".join(f"{int(a + (g - a) * k):02X}" for a, g in zip(v, (214, 210, 200)))
def paint(name, col, wear=.35, rough=.48, streak=.55, spec=.4, scale=1., part=True):
    """painted steel: bleached areas, chips down to the rust, rust and dirt that run down, scratches and small dents"""
    m, nt, b = nodes(name); t = pic(nt, "steel.png", place(nt, objco(nt), 4. / scale, part), True, True); q = rgb3(nt, t.outputs[0]); A = t.outputs[1]; L = nt.links.new
    c = mix(nt, rng(nt, q[2], .45, 1., 0, .50), col, pale(col)); c = mix(nt, rng(nt, q[2], .42, .0, 0, .55), c, dark(col, .62)); c = mix(nt, rng(nt, A, .52, .75, 0, .22), c, pale(col, .7)); c = mix(nt, rng(nt, q[1], .08, .85, 0, min(1., streak * 1.15)), c, "#6B3A1D"); ch = rng(nt, q[0], .55 - .45 * wear, .95 - .35 * wear, 0, min(1., .35 + wear * 1.2)); c = mix(nt, ch, c, mix(nt, rng(nt, A, .0, .4), "#3A1B0D", "#8A4A22")); L(c, b.inputs["Base Color"]); setp(b, Specular_IOR_Level=spec); L(pr.mth(nt, "ADD", rng(nt, q[2], 0, 1, rough - .08, rough + .08), pr.mth(nt, "MULTIPLY", ch, .30), clamp=True), b.inputs["Roughness"]); bump(nt, b, A, .35, .010 / scale); return m
def printed(name, img, spec=.4, k=.35, dist=.006, box=None, part=False, coat=0.):
    """a finished picture (colour + roughness) as surface: over the UV map, or wrapped around the object with box = size in metres"""
    m, nt, b = nodes(name); vec = nt.nodes.new("ShaderNodeUVMap").outputs[0] if box is None else place(nt, objco(nt), box, part); t = pic(nt, img, vec, False, box is not None); L = nt.links.new; L(t.outputs[0], b.inputs["Base Color"]); L(t.outputs[1], b.inputs["Roughness"]); setp(b, Specular_IOR_Level=spec, Coat_Weight=coat); g = nt.nodes.new("ShaderNodeRGBToBW"); L(t.outputs[0], g.inputs[0])
    if k: bump(nt, b, g.outputs[0], k, dist)
    return m
def wood(name="Plank", c1="#6B4526", c2="#A97B4A", rough=.7, axis=0, wet=0.):
    """real grain with knots; axis = the way the planks run"""
    m, nt, b = nodes(name); L = nt.links.new; sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(objco(nt), sp.inputs[0]); q = nt.nodes.new("ShaderNodeAttribute"); q.attribute_name = "part"; o1, o2 = [i for i in range(3) if i != axis]; u = pr.mth(nt, "ADD", pr.mth(nt, "MULTIPLY", sp.outputs[axis], .62), pr.mth(nt, "MULTIPLY", q.outputs["Fac"], 7.3)); v = pr.mth(nt, "ADD", pr.mth(nt, "ADD", sp.outputs[o1], sp.outputs[o2]), pr.mth(nt, "MULTIPLY", q.outputs["Fac"], 11.7)); cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(u, cb.inputs[0]); L(v, cb.inputs[1]); t = pic(nt, "wood.png", cb.outputs[0]); g = nt.nodes.new("ShaderNodeRGBToBW"); L(t.outputs[0], g.inputs[0]); w = g.outputs[0]
    c = mix(nt, rng(nt, w, .10, .80), dark(c1, .52), c2); c = mix(nt, rng(nt, q.outputs["Fac"], 0, 1, 0, .38), c, dark(c1, .95)); st = pic(nt, "steel.png", place(nt, objco(nt), 2.6), True, True); s3 = rgb3(nt, st.outputs[0]); c = mix(nt, rng(nt, s3[2], .40, .0, 0, .55), c, dark(c1, .45)); c = mix(nt, rng(nt, st.outputs[1], .30, .12, 0, .35), c, pale(c2, .4)); L(c, b.inputs["Base Color"]); L(rng(nt, t.outputs[1], .3, .9, rough - .18 - .3 * wet, rough + .10 - .3 * wet), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.3); bump(nt, b, w, .55, .006); return m
def concrete(name="Concrete", col=None): return printed(name, "concrete.png", .3, .5, .012, 8., False)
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
            for y in (.33, .85): b.tube([(.065, -sg * y, .08), (.065, -sg * y, H - .08)], .022, 8, 1); b.box((.075, -sg * y, 1.05), (.03, .05, .07), 1); b.beam((.105, -sg * y, 1.05), (.105, -sg * (y - .26), 1.05), .025, .045, 1); [b.box((.065, -sg * y, z), (.03, .05, .035), 1) for z in (.12, .75, 1.45, H - .14)]
            b.obj("DoorBars", [frame, bar], e, .006); s.doors.append(e)
    def holewall(s, h, mat):
        """left end wall with a small rusted-through hole: thin torn steel, bent inwards, brown with rust all around"""
        y0, z0, r = h; line = lambda a, b, n, c: np.unique(np.round(np.concatenate([np.linspace(a, b, n), c + np.linspace(-.16, .16, 81)]), 4)); gy, gz = line(-W, W, 123, y0), line(0, H, 131, z0); Y, Z = np.meshgrid(gy, gz, indexing="ij"); ny, nz = len(gy) - 1, len(gz) - 1; per = .28; u = ((Y + W) % per) / per; rib = -.05 * np.interp(u, (0, .30, .5, .80, 1.), (0, 0, 1, 1, 0)); th = np.arctan2(Z - z0, Y - y0); d = np.hypot(Y - y0, Z - z0); rn = np.random.default_rng(5); ph = rn.uniform(0, 6.28, 5); rr = r * (1 + .09 * np.sin(5 * th + ph[0]) + .06 * np.sin(9 * th + ph[1]) + .05 * np.sin(17 * th + ph[2])); snap = (d < rr) & (d > rr - .0055); Y = np.where(snap, y0 + rr * np.cos(th), Y); Z = np.where(snap, z0 + rr * np.sin(th), Z); d = np.where(snap, rr, d); near = np.clip(1 - (d - rr) / (r * 1.1), 0, 1); flat_ = np.clip(1 - (d - r * 1.6) / .10, 0, 1); X = -L - rib * (1 - flat_) + r * .55 * near ** 2 * (1 + .45 * np.sin(8 * th + ph[3])); V = np.stack([X, Y, Z], -1).reshape(-1, 3); ins = (d < rr - 1e-4).ravel(); D = (d - rr).ravel(); jag = (.030 + .022 * np.sin(6 * th + ph[4]) + .012 * np.sin(13 * th)).ravel(); drip = ((np.abs(Y - y0 - .012 * np.sin(Z * 21)) < r * (.62 + .25 * np.sin(Z * 47))) & (Z < z0) & (Z > z0 - .62 - .1 * np.sin(Y * 90))).ravel(); idx = lambda i, j: i * (nz + 1) + j
        f, mi = [], []
        for i in range(ny):
            for j in range(nz):
                q = (idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1))
                if any(ins[list(q)]): continue
                f.append(q); mi.append(1 if min(D[list(q)]) < jag[q[0]] or all(drip[list(q)]) else 0)
        o = pr.mesh("HoleWall", V, f, [mat, paint("TornSteel", "#7A4A2C", 1., .8, 1., .2, 3.)], s.root, False, mi); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .007; q.offset = 0; return o


def pallet(par=None, half=(.50, .40), broken=False, mat=None, gone=()):
    """wooden pallet, bottom on 0, .14 high. gone = boards that somebody took off"""
    mat = mat or wood("PalletWood", "#7A5230", "#C39A66", .75); b = Bld(); hx, hy = half; n = 6
    XB = np.linspace(-hx + .06, hx - .06, max(3, int(round(hx / .24)) + 1))
    for i in range(n):
        if i in gone: continue
        y = -hy + (i + .5) * 2 * hy / n; lx = hx if not (broken and i in (1, 4)) else hx * (.55 if i == 1 else .35); b.box((-(hx - lx), y, .130), (lx, hy / n - .014, .010))
    for y in (-hy + .05, 0, hy - .05):
        for x in XB: b.box((x, y, .065), (.055, .045, .045))
        b.box((0, y, .010), (hx, .045, .010))
    for x in XB: b.box((x, 0, .115), (.055, hy, .008))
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
    """a closed freight box, 6 m (or 12 m) long along X, bottom on loc: ribbed sides with the company name, doors with locking bars at +X, corner castings, fork pockets"""
    k = (col, long); n = COLS.index(col) if col in COLS else 0
    if k not in _FB:
        b = Bld(); l = L * long
        for sg in (-1, 1):
            b.ribbed(l, H / 2 - .06, (0, sg * (W - .012), H / 2 + .02), (0, sg, 0), (1, 0, 0), .045, 0, .30, uv=-sg); b.box((0, sg * W, H - .01), (l, .05, .055), 1); b.box((0, sg * W, .065), (l, .05, .075), 1)
            for x in (-l, l): b.box((x, sg * W, H / 2), (.075, .065, H / 2 - .02), 1)
            for x in (-l, l):                                     # corner castings with their slots
                for z in (.02, H + .005): b.box((x * 1.004, sg * W * 1.006, z), (.092, .088, .062), 1); b.box((x * 1.004, sg * (W * 1.006 + .087), z), (.034, .004, .028), 5); b.box((x * 1.004 + math.copysign(.091, x), sg * W * 1.006, z), (.004, .034, .028), 5)
            for x in (-.62, .62): b.box((x, sg * (W + .048), .066), (.17, .006, .048), 5)
        b.ribbed(W - .05, H / 2 - .06, (-l + .01, 0, H / 2 + .02), (-1, 0, 0), (0, -1, 0), .045, 1, .28); b.box((-l, 0, H), (.07, W, .06), 1); b.box((-l, 0, .05), (.07, W, .07), 1); b.box((l, 0, H - .02), (.075, W, .085), 1); b.box((l, 0, .05), (.075, W, .075), 1)
        b.add([(l + .01, -W + .06, .11), (l + .01, W - .06, .11), (l + .01, W - .06, H - .09), (l + .01, -W + .06, H - .09)], [(0, 1, 2, 3)], 2, [(0, 0), (1, 0), (1, 1), (0, 1)])
        for y in (-.98, -.36, .36, .98):
            b.tube([(l + .055, y, .05), (l + .055, y, H - .02)], .019, 8, 4)
            for z in (.10, .75, 1.85, H - .10): b.box((l + .045, y, z), (.034, .052, .030), 4)
            b.beam((l + .085, y, 1.02), (l + .085, y - math.copysign(.30, y), 1.05), .02, .036, 4); b.box((l + .07, y - math.copysign(.26, y), 1.05), (.02, .035, .06), 4)
        for y in (-W + .05, W - .05):
            for z in (.35, .95, 1.6, 2.25): b.box((l + .03, y, z), (.035, .045, .062), 1)
        b.box((l + .018, 0, H / 2), (.006, .016, H / 2 - .12), 5)
        x0 = [-l + 2 * l * i / 40 for i in range(41)]; b.add([(x, y, H - (.016 if (i // 2) % 2 else 0)) for i, x in enumerate(x0) for y in (-W, W)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(40)], 3, [(i / 40, q) for i in range(41) for q in (0, 1)])
        fr = paint("FF" + col, dark(col, .80), .55, .5, .5, .4, 1.4); o = b.obj("Freight", [printed("Fside" + col, f"box{n}_side.png"), fr, printed("Fend" + col, f"box{n}_end.png"), printed("Froof" + col, f"box{n}_roof.png"), paint("Fbar" + col, pale(col, .35), .5, .4, .45, .5, 3.), bpy.data.materials.get("Slot") or plain("Slot", "#0B0C0E", .9, .1)]); _FB[k] = o.data; bpy.data.objects.remove(o)
    o = pr.link(bpy.data.objects.new("Freight", _FB[k]), par); o.location = loc; o.rotation_euler[2] = rad(yaw); return o
def coil(b, c, r, m, turns=4, w=.035, lay=2):
    """a coil of thick rope lying on the ground"""
    c = np.array(c, float)
    for q in range(lay): b.tube([c + np.array(((r + w * 1.9 * t) * math.cos(t * 6.283), (r + w * 1.9 * t) * math.sin(t * 6.283), w + q * w * 1.7 + .012 * math.sin(t * 31))) for t in np.linspace(0, turns, turns * 20)], w, 7, m)
def rail(b, P, hgt=1.1, post=1.5, m=0, r=.022, bars=(.38, .74, 1.1)):
    """hand rail of thin pipes along the points P"""
    P = np.array(P, float)
    for p, q in zip(P, P[1:]):
        d = q - p; n = max(1, round(np.linalg.norm(d) / post))
        for i in range(n + 1): x = p + d * i / n; b.tube([x, x + (0, 0, hgt)], r * 1.15, 6, m); b.box(x + (0, 0, .012), (.055, .055, .012), m)
        for z in bars: b.tube([p + (0, 0, z), q + (0, 0, z)], r * (1.2 if z == max(bars) else .8), 6, m)
def barrel(b, c, m, mr=None, h=.88, r=.29): b.tube([np.array(c) + (0, 0, z) for z in (0, .02, .28, .30, .32, .56, .58, .60, h - .02, h, h - .02)], [r, r, r, r + .016, r, r, r + .016, r, r, r - .012, r - .03], 24, m)
def ship(par=None, seed=3, decky=(-3.2, 62.), hw=8.6, free=6.6):
    """freight ship seen from its stern (it points to +Y). Deck = z 0, water about free metres below. Hull with weld seams, name and rust; rudder and propeller; mooring gear,
    rails, lashings, hatches on deck; a real bridge house with windows, stairs, lifeboats, radar mast and funnel"""
    r = random.Random(seed); root = pr.empty(par=par, name="Ship"); y0, y1 = decky; sm = lambda p, q, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - p) / (q - p)))); half = lambda y: hw * (1 if y < y1 - 14 else math.sqrt(max(.004, 1 - ((y - (y1 - 14)) / 14.2) ** 2)))
    M_ = [printed("HullSide", "hull_side.png", .5), printed("HullStern", "hull_stern.png", .5), printed("ShipDeck", "deck.png", .45, .5, .012, 6.02), paint("ShipYellow", "#E2A92A", .5, .45, .5, .4, 2.), paint("ShipRailW", "#E9E8E2", .55, .42, .55, .5, 2.), paint("Bronze", "#A8793A", .2, .3, .3, .8, 2.), paint("ShipGreen", "#4F6B58", .7, .5, .6, .4, 2.), rope_mat("MoorRope", "#B9A67A"), paint("ShipOrange", "#E4581E", .35, .45, .4, .4, 2.), paint("ShipRed", "#B32A20", .4, .45, .5, .4, 2.), bpy.data.materials.get("Slot") or plain("Slot", "#0B0C0E", .9, .1), paint("ShipSteel", "#7D8488", .6, .4, .5, .6, 2.)]
    # hull: cross sections from the stern to the bow
    ys = np.r_[y0, y0 + .5, y0 + 1.2, y0 + 2.2, y0 + 3.6, y0 + 5.4, y0 + 8, y0 + 11, 20, 34, np.linspace(y1 - 14, y1, 9)]; K = 26; S = []
    for y in ys:
        t = sm(y0, y0 + 11, y); D = free + .45 + 4.6 * t ** .8; n = 2.3 + 2.4 * t; w = half(y); P = [(w, -D * .42 * i / 5) for i in range(5)] + [(w * max(0, math.cos(q)) ** (2 / n), -D * (.42 + .58 * max(0, math.sin(q)) ** (2 / n))) for q in np.linspace(0, math.pi / 2, K - 5)]; S.append(P)
    for sg in (-1, 1):
        b = Bld(); b.add([(sg * p[0], y, p[1]) for y, P in zip(ys, S) for p in P], [((i * K + j, (i + 1) * K + j, (i + 1) * K + j + 1, i * K + j + 1))[::-sg] for i in range(len(ys) - 1) for j in range(K - 1)], 0, [((lambda u: u if sg > 0 else 1 - u)((y - y0) / 65.3), 1 + p[1] / 12.) for y, P in zip(ys, S) for p in P]); b.obj("ShipSide", M_, root, 0, True)
    b = Bld(); P = [(x, z) for x, z in S[0]] + [(-x, z) for x, z in S[0][::-1]]; b.add([(x, y0, z) for x, z in P] + [(0, y0, -2.5)], [(i, len(P), i + 1) for i in range(len(P) - 1)] + [(len(P) - 1, len(P), 0)], 1, [((x + 8.6) / 17.2, 1 + z / 12.) for x, z in P] + [(.5, 1 - 2.5 / 12.)]); b.obj("ShipStern", M_, root); o = bpy.data.objects["ShipStern"]
    b = Bld(); v = [(sg * half(y), y, 0) for y in ys for sg in (-1, 1)]; b.add(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ys) - 1)], 2); b.obj("ShipDeckPlate", M_, root)
    b = Bld()                                                     # rubbing strake, gunwale pipe, rudder, propeller
    for sg in (-1, 1): b.tube([(sg * (half(y) + .02), y, -.03) for y in ys], .09, 8, 11); b.tube([(sg * (half(y) + .05), y, -2.15) for y in ys[:14]], .13, 8, 11)
    b.tube([(-hw, y0 - .02, -.03), (hw, y0 - .02, -.03)], .09, 8, 11); b.tube([(-hw * .955, y0 - .05, -4.35), (hw * .955, y0 - .05, -4.35)], .10, 8, 11); b.box((0, y0 + 2.0, -free - 2.9), (.20, 1.25, 2.1), 9); b.tube([(0, y0 + 1.7, -free - 1.0), (0, y0 + 1.7, -free + .5)], .22, 10, 11); b.tube([(0, y0 + 3.7, -free - 3.5), (0, y0 + 4.0, -free - 3.5), (0, y0 + 5., -free - 3.5), (0, y0 + 9, -free - 3.4)], [.08, .34, .42, .6], 14, 5)
    for i in range(5):
        an = i * 1.2566; b.grid(lambda u, v, an=an: (lambda q, s, tw: (q * math.cos(an + s), y0 + 4.3 + tw, -free - 3.5 + q * math.sin(an + s)))(.3 + 1.45 * v, (u - .5) * (.95 - .35 * v) * math.sin(math.pi * (.14 + .80 * v)) * 1.3, (u - .5) * .75 * (1 - .4 * v)), 7, 9, 5)
    b.obj("ShipGear", M_, root, 0, True); b = Bld()
    e = lambda y: hw - .16                                        # rails: all around, open where the box will slide off
    rail(b, [(-e(0), y0 + .16, 0), (2.0, y0 + .16, 0)], m=4); rail(b, [(-e(0), y0 + .16, 0), (-e(0), y1 - 16, 0)], m=4, post=2.); rail(b, [(e(0), 2.6, 0), (e(0), y1 - 16, 0)], m=4, post=2.)
    for x in (-6.3, -.9):                                         # life rings on the rail
        b.tube([(x + .30 * math.cos(t), y0 + .08, .70 + .30 * math.sin(t)) for t in np.linspace(0, 6.2832, 25)], .058, 8, 8, False)
        for t in (.785, 2.356, 3.927, 5.498): b.tube([(x + .30 * math.cos(q), y0 + .08, .70 + .30 * math.sin(q)) for q in np.linspace(t - .18, t + .18, 5)], .062, 8, 4)
    b.obj("ShipRail", M_, root, 0, True); b = Bld()
    # ---- mooring gear at the stern
    def winch(x, y):
        b.box((x, y, .09), (1.25, .62, .09), 6); [b.box((x + q, y, .52), (.07, .42, .42), 6) for q in (-1.05, -.32, .95)]; b.tube([(x - 1.0, y, .66), (x + 1.0, y, .66)], .11, 12, 11); [b.tube([(x + q - .03, y, .66), (x + q + .03, y, .66)], .50, 28, 6) for q in (-.22, .82)]
        for i in range(15): b.tube([(x - .17 + .068 * i, y + .40 * math.cos(t), .66 + .40 * math.sin(t)) for t in np.linspace(0, 6.2832, 21)], .036, 6, 7, False)
        b.tube([(x + 1.05, y, .66), (x + 1.10, y, .66), (x + 1.35, y, .66), (x + 1.42, y, .66)], [.30, .20, .17, .30], 18, 6); b.box((x - 1.32, y, .60), (.22, .32, .34), 11); b.tube([(x - 1.32, y - .34, .75), (x - 1.32, y - .50, .75)], .10, 12, 9)
    winch(-6.4, .55); winch(6.7, 5.2) if False else None
    for x, y in ((-7.7, -1.95), (-4.4, -2.1)):                    # double bollards
        b.box((x, y, .05), (.62, .26, .05), 3); [b.tube([(x + q, y, 0), (x + q, y, .50), (x + q, y, .54), (x + q, y, .62), (x + q, y, .66)], [.17, .17, .235, .235, .19], 18, 3) for q in (-.33, .33)]
    b.tube([(-7.4 + .52 * math.cos(t) * (1 if abs(math.cos(t)) > .2 else 1), -1.95 + .24 * math.sin(t), .24 + .018 * t) for t in np.linspace(0, 18.8, 90)], .038, 7, 7); b.tube([(-6.9, -1.9, .30), (-6.6, -1.0, .10), (-6.35, -.2, .28), (-6.2, .18, .62)], .038, 7, 7)
    for x in (-6.2, -3.0):                                        # fairleads: two rollers in a frame at the edge
        b.box((x, y0 + .14, .05), (.52, .17, .05), 11); [b.tube([(x + q, y0 + .14, .08), (x + q, y0 + .14, .42)], .11, 14, 11) for q in (-.24, .24)]
    for x, y, h in ((-8.0, 1.0, .95), (-4.05, .9, .8), (-8.0, 1.75, .7)): b.tube([(x, y, 0), (x, y, h - .12), (x, y, h - .11), (x, y, h), (x, y, h + .10), (x, y, h + .15)], [.13, .13, .15, .30, .27, .10], 18, 4)      # mushroom vents
    b.tube([(-5.0, 1.55, 0), (-5.0, 1.55, .72), (-5.0, 1.50, .84), (-5.0, 1.38, .90), (-5.0, 1.26, .84), (-5.0, 1.22, .70)], .065, 10, 4); b.box((-3.9, -1.0, .26), (.42, .42, .26), 6); b.box((-3.9, -1.0, .55), (.47, .47, .04), 6); b.tube([(-3.9 + .17 * math.cos(t), -1.0 + .17 * math.sin(t), .66) for t in np.linspace(0, 6.2832, 17)], .018, 6, 3, False); b.tube([(-3.9, -1., .58), (-3.9, -1., .66)], .02, 6, 3)      # goose neck, small hatch with wheel
    coil(b, (-5.35, -1.25, 0), .20, 7, 5, .036, 3); b.box((-8.1, -.35, .62), (.16, .30, .36), 9); b.box((-7.93, -.35, .62), (.01, .24, .28), 4)
    for x in (-3.15, 3.15):                                       # sockets and yellow corners where boxes stand
        for y in (-1.25, 1.25): b.box((x, y, .03), (.16, .13, .03), 11); b.box((x + math.copysign(.34, x), y, .006), (.05, .34, .005), 3); b.box((x + math.copysign(.10, x), y + math.copysign(.32, y), .006), (.28, .05, .005), 3)
    b.obj("ShipBits", M_, root, .006, True); n = pr.empty(par=root, name="Cargo"); k = 0; b = Bld()
    for row, y in enumerate(np.arange(3.2, y1 - 22, 2.85)):
        for x in (-5.6, .55):
            zs = 3 if row == 0 and x < 0 else 2 if row == 0 else r.choice((2, 2, 3))
            for z in range(zs): freight((x - .2 + r.uniform(-.03, .03), y, .02 + z * 2.68), COLS[(k * 5 + row * 3 + z) % len(COLS)], 0, n); k += 1
        if row % 2 == 1:                                          # lashing bridges: steel frames between the rows
            for x in (-8.3, -2.62, 3.55, 5.2): b.box((x, y + 1.42, 1.9), (.09, .09, 1.9), 6)
            b.box((-1.55, y + 1.42, 3.75), (6.85, .16, .06), 6); [b.tube([(-8.3, y + 1.42, 3.8 + q), (5.2, y + 1.42, 3.8 + q)], .022, 6, 3) for q in (.5, 1.)]
    for x in (-5.8, .35):                                         # crossed lashing rods on the first row
        for s0, s1 in ((-2.8, .2), (2.8, -.2)):
            for lv in (0, 1): p, q = np.array((x + s0, 3.2 - 1.42, .06)), np.array((x + s1, 3.2 - 1.32, 2.72 + lv * 2.6)); b.tube([p, q], .020, 6, 11); b.tube([p + (q - p) * .05, p + (q - p) * .16], .042, 8, 3)
    for y in np.arange(5.5, y1 - 20, 5.7): b.box((7.0, y, .30), (.35, .5, .30), 6); b.tube([(6.1, y + 1.4, 0), (6.1, y + 1.4, .8), (6.1, y + 1.4, .9)], [.10, .10, .22], 12, 4)
    b.obj("ShipLash", M_, root, 0, True); bridge(root, M_, y1 - 16, hw); return root
def bridge(root, M_, yb, hw):
    """the white house at the bow end: five floors, each with a walkway, framed windows, doors, stairs; wheelhouse with wings, mast, domes, funnel, lifeboats"""
    W_ = printed("ShipWhiteP", "white.png", .5, .4, .01, 6.02); gl = plain("ShipGlass", "#101C26", .08, .8); m = [W_, gl] + M_; b = Bld(); w = hw * .80; f0 = yb - 2.6
    for k in range(4):
        z = 2.45 * k; b.box((0, yb, z + 1.2), (w - .25 * k, 2.6, 1.2), 0); b.box((0, yb - .5, z + 2.44), (w + .55 - .25 * k, 3.35, .06), 0); q = w + .45 - .25 * k; rail(b, [(-q, yb - 3.7, z + 2.5), (q, yb - 3.7, z + 2.5)], 1.0, 1.3, 6, .024)
        for x in np.arange(-5.4, 5.5, 1.35):
            if k in (0, 2) and abs(x) < .1: b.box((x, f0 - .02, z + 1.02), (.40, .03, .98), 8); b.box((x, f0 - .06, z + 1.5), (.13, .02, .16), 1); b.tube([(x + .28, f0 - .06, z + .85), (x + .28, f0 - .12, z + .95)], .03, 6, 13); continue
            b.box((x, f0 - .015, z + 1.42), (.41, .03, .47), 13 if k % 2 else 0); b.box((x, f0 - .035, z + 1.42), (.33, .02, .39), 1)
        for sg in (-1, 1): [b.tube([(sg * (w - .24 * k) + sg * .02, yb + y, z + 1.45), (sg * (w - .24 * k) + sg * .06, yb + y, z + 1.45)], .24, 16, 1) for y in (-1.5, 0, 1.5)]
        for s in range(9): b.box((w - .9 - .28 * s if k % 2 == 0 else w - 3.2 + .28 * s, yb - 3.15, z + .27 * s + .15), (.15, .38, .02), 13)      # outside stairs
        a_, c_ = (w - .75, w - 3.3) if k % 2 == 0 else (w - 3.35, w - .8); [b.beam((a_, yb - 3.15 + q, z), (c_, yb - 3.15 + q, z + 2.45), .04, .18, 13) for q in (-.4, .4)]
    z = 9.8; b.box((0, yb - .3, z + .55), (hw * .62, 2.4, .55), 0); b.box((0, yb - .3, z + 2.05), (hw * .62, 2.4, .22), 0); b.box((0, yb - .2, z + 1.45), (hw * .60, 2.2, .42), 1); [b.box((x, yb - 2.62, z + 1.45), (.045, .06, .45), 0) for x in np.linspace(-hw * .60, hw * .60, 12)]
    for sg in (-1, 1): b.box((sg * hw * .82, yb - .6, z + .06), (hw * .22, 1.3, .06), 0); b.box((sg * hw * .82, yb - 1.85, z + .6), (hw * .22, .04, .52), 0); b.box((sg * hw * 1.03, yb - .6, z + .6), (.04, 1.3, .52), 0); b.tube([(sg * hw * 1.0, yb - 1.95, z + 1.2), (sg * hw * 1.0, yb - 2.05, z + 1.2)], .13, 14, 11 if sg > 0 else 8)
    rail(b, [(-5, yb - 2.5, z + 2.27), (5, yb - 2.5, z + 2.27)], .9, 1.3, 6, .024); b.tube([(-1.4, yb, z + 2.2), (-1.4, yb, z + 6.6)], [.20, .09], 10, 0); b.tube([(-1.4, yb - .1, z + 6.6), (-1.4, yb - .1, z + 9)], .025, 6, 13); b.box((-1.4, yb, z + 4.2), (1.5, .06, .06), 0); b.box((-1.4, yb - .35, z + 5.1), (.95, .10, .09), 0); b.box((-1.4, yb, z + 5.0), (.18, .3, .05), 0); b.box((-1.4, yb - .3, z + 3.6), (.62, .09, .07), 0)
    for x, rr, q in ((-3.6, .55, 0), (1.0, .38, 0), (4.4, .42, .4)): vv, ff = pr.ball((x, yb - .3 + q, z + 2.55 + rr), (rr, rr, rr * 1.08), seg=20, ring=14); b.add(vv, ff, 0); b.tube([(x, yb - .3 + q, z + 2.2), (x, yb - .3 + q, z + 2.75)], rr * .55, 12, 0)
    F = lambda s: [(2.6 + s * 1.05 * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), yb + 1.5 + s * 1.5 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t))) for t in np.linspace(0, 6.2832, 29)[:-1]]
    for z0, z1, s0, s1, mt in ((z + 2, z + 3.6, 1.0, .98, 2), (z + 3.6, z + 4.9, .98, .96, 5), (z + 4.9, z + 5.5, .96, .95, 12), (z + 5.5, z + 5.8, 1.0, 1.0, 12)): A, B = F(s0), F(s1); b.add([(*p, z0) for p in A] + [(*p, z1) for p in B], [(i, (i + 1) % 28, 28 + (i + 1) % 28, 28 + i) for i in range(28)] + [tuple(range(28, 56))], mt)
    for x, y, h in ((2.3, 1.1, .9), (2.9, 1.7, .7), (2.4, 2.1, .5)): b.tube([(x, yb + y, z + 5.7), (x, yb + y, z + 5.8 + h)], .16, 12, 12)
    b.obj("ShipBridge", m, root, .02); b = Bld()
    for sg in (-1, 1):                                            # closed orange lifeboats in their davits
        c = np.array((sg * (hw * .80 + .75), yb + .6, 4.35)); b.grid(lambda u, v, c=c: (lambda t, l: (c[0] + 1.02 * math.cos(t) * math.sin(math.pi * min(.97, max(.03, v))) ** .42, c[1] + 2.9 * (2 * v - 1), c[2] + (1.0 if math.sin(t) > 0 else .85) * math.sin(t) * math.sin(math.pi * min(.97, max(.03, v))) ** .5))(u * 6.28318, 0), 22, 18, 10); b.box(c + (0, .3, 1.0), (.42, .7, .28), 10); [b.box(c + (sg * .0, y, 1.0), (.44, .11, .12), 12) for y in (-.1, .7)]; b.box(c + (0, 0, -.12), (1.05, 2.5, .05), 6)
        for y in (-1.9, 1.9): b.beam(c + (-sg * 1.0, y, -1.9), c + (-sg * .7, y, 1.5), .2, .2, 6); b.beam(c + (-sg * .7, y, 1.5), c + (sg * .2, y, 1.7), .2, .2, 6); b.tube([c + (0, y, 1.65), c + (0, y, .7)], .03, 6, 13)
    b.obj("ShipBoats", [W_, gl] + M_, root, 0, True)


def crane(loc, col="#2F78C4", par=None, reach=26., high=22., yaw=0.):
    """gantry crane for containers: four legs on wheeled bogies, long boom towards -Y, ladders, walkways, trolley with cab, spreader"""
    e = pr.empty(loc, (0, 0, yaw), par, "Crane"); b = Bld(); w, d = 5.4, 6.0
    for x in (-w, w):
        for y in (-d, d):
            b.beam((x, y, 1.6), (x, y, high), 1.05, 1.05, 0, (0, 1, 0)); b.box((x, y, 1.32), (.62, 1.5, .30), 1)
            for q in (-1.05, 1.05): b.box((x, y + q, .74), (.50, .62, .28), 1); [b.tube([(x - .22, y + q + t, .34), (x + .22, y + q + t, .34)], .32, 16, 2) for t in (-.36, .36)]
            for z in (3.2, 9.0, 14.5): b.box((x, y, z), (.58, .58, .05), 0)
        b.beam((x, -d, 6.4), (x, d, 6.4), .9, 1.1); b.beam((x, -d, 6.6), (x, d, high - 1), .55, .55); b.beam((x, -d, high), (x, d, high), 1.1, 1.4)
        b.beam((x * .36, -d - reach, high + 1.1), (x * .36, d + 9, high + 1.1), .75, 1.35); b.beam((x * .36, 0, high + 1), (0, 0, high + 13), .6, .6); rail(b, [(x * .36 + math.copysign(.5, x), -d - reach, high + 1.78), (x * .36 + math.copysign(.5, x), d + 9, high + 1.78)], 1., 2.6, 1, .03)
        [b.beam((x * .36, y, high + .55), (x * .36, y + 1.7, high + 1.7), .16, .16) for y in np.arange(-d - reach + 1, d + 6, 3.4)]
    for y in (-d, d): b.beam((-w, y, high), (w, y, high), 1.1, 1.4); b.beam((-w, y, 6.4), (w, y, 6.4), .9, 1.1); rail(b, [(-w, y - .5, 6.95), (w, y - .5, 6.95)], 1., 1.8, 1, .03)
    for y in np.arange(-d - reach, d + 9.1, 3.4): b.beam((-w * .36, y, high + 1.1), (w * .36, y, high + 1.1), .35, .5)
    for y in (-d - reach * .9, -d - reach * .45, d + 7): [b.tube([(q, 0, high + 13), (q * 4, y, high + 1.7)], .075, 6, 2) for q in (-.25, .25)]
    for q in (-.22, .22): b.tube([(w + .62 + 0, -d + q, 1.6), (w + .62, -d + q, high)], .035, 6, 1)                 # ladder with safety hoops
    for z in np.arange(1.8, high, .34): b.tube([(w + .62, -d - .22, z), (w + .62, -d + .22, z)], .022, 5, 1)
    for z in np.arange(3.6, high, 1.1): b.tube([(w + .62 + .42 * math.sin(t), -d - .36 * math.cos(t), z) for t in np.linspace(0, math.pi, 9)], .025, 5, 1, False)
    b.box((0, d + 3, high + 3.2), (2.3, 3.2, 1.7), 3); [b.box((x, d + 3 - 3.21, high + 3.6), (.42, .03, .42), 4) for x in (-1.3, 0, 1.3)]; b.box((0, d + 3, high + 4.95), (2.5, 3.4, .08), 0); b.tube([(1.1, d + 4, high + 4.9), (1.1, d + 4, high + 6.1)], .22, 10, 2); b.box((0, -d - 6, high - .6), (1.3, 1.5, 1.2), 3); b.box((0, -d - 7.2, high - .7), (1.15, .4, .85), 4); [b.box((x, -d - 7.62, high - .7), (.04, .03, .88), 3) for x in (-1.1, -.4, .4, 1.1)]; ty = -d - 3; b.box((0, ty, high + .1), (2., 1.4, .4), 1)
    for sx in (-1, 1): [b.tube([(sx * 1.2, ty + q, high), (sx * 1.2, ty + q, high - 7)], .035, 5, 2) for q in (-.35, .35)]
    b.box((0, ty, high - 7.2), (3., .5, .25), 1); [b.box((x, ty + y, high - 7.5), (.12, .10, .16), 1) for x in (-2.9, 2.9) for y in (-1.1, 1.1)]; [b.box((x, ty, high - 7.3), (.18, 1.22, .14), 1) for x in (-2.9, 2.9)]; b.tube([(0, ty, high - 6.95), (0, ty, high - 6.5)], .5, 14, 2)
    for z in (3.4, 5.0): [b.box((x, y - .54, z), (.54, .02, .16), 2 if q else 1) for x in (-w, w) for y in (-d,) for q in (0,)]
    b.obj("Crane", [paint(f"Crane{col}", col, .45, .45, .6, .4, .55), paint("CraneYellow", "#F0B428", .45, .45, .5), plain("CraneRope", "#25272A", .6), paint("CraneCab", "#EDECE6", .3, .4, .5), plain("CraneGlass", "#101C26", .08, .8)], e, .03)
    for x in (-w * .36 - .40, w * .36 + .40): t = kit.text("QUACKINGTON", font="Anton-Regular", size=1.05, extrude=.01, loc=(x, -d - 12, high + .72), material=bpy.data.materials.get("CraneInk") or plain("CraneInk", "#F2F0E8", .5)); t.rotation_euler = (rad(90), 0, rad(90 if x > 0 else -90)); t.parent = e
    return e
def trashcan(loc, par=None, col="#8C969C"):
    """old zinc can: ribs, dents, rust, painted number, riveted handles that sit on the wall; the lid lies next to it"""
    e = pr.empty(loc, par=par, name="TrashCan"); m = printed("CanZinc", "can.png", .6, .30, .004); m2 = paint("CanSteel", col, .5, .36, .6, .6, 5.); b = Bld(); r = .33; h = .92; n = 64; rn = random.Random(4); dents = [(rn.uniform(0, 6.28), rn.uniform(.15, .85), rn.uniform(.05, .11), rn.uniform(.010, .028)) for _ in range(9)]
    def rad_(t, v, k=0.):
        q = r * (.86 + .14 * v) + .010 * max(0, math.sin(v * math.pi * 2 * 6)) ** 2 - k + .004 * math.sin(3 * t + 4 * v)
        for a, z, s, d in dents: x = (((t - a + math.pi) % 6.28318) - math.pi) * r; q -= d * math.exp(-(x * x + ((v - z) * h) ** 2) / (2 * (s * .55) ** 2))
        return q
    uv = lambda i, j: (i / n, j / 60)
    v = [(rad_(i / n * 6.28318, j / 60) * math.cos(i / n * 6.28318), rad_(i / n * 6.28318, j / 60) * math.sin(i / n * 6.28318), j / 60 * h) for i in range(n + 1) for j in range(61)]; b.add(v, [(i * 61 + j, (i + 1) * 61 + j, (i + 1) * 61 + j + 1, i * 61 + j + 1) for i in range(n) for j in range(60)], 0, [uv(i, j) for i in range(n + 1) for j in range(61)])
    b.grid(lambda u, q: (rad_(u * 6.28318, q, .010) * math.cos(u * 6.28318), rad_(u * 6.28318, q, .010) * math.sin(u * 6.28318), q * h), n, 30, 1); b.tube([(rad_(t, 1.) * math.cos(t), rad_(t, 1.) * math.sin(t), h) for t in np.linspace(0, 6.28318, 49)], .014, 8, 2, False); b.add([(r * .86 * math.cos(t), r * .86 * math.sin(t), .02) for t in np.linspace(0, 2 * math.pi, 33)[:-1]], [tuple(range(32))], 1); b.tube([(rad_(t, 0.) * math.cos(t), rad_(t, 0.) * math.sin(t), .012) for t in np.linspace(0, 6.28318, 49)], .012, 8, 2, False)
    for a in (0., math.pi):                                       # handles: plate riveted to the wall, bow hangs in it
        for t in (a - .24, a + .24):
            q = rad_(t, .76) + .003; c, s_ = math.cos(t), math.sin(t); b.box((q * c, q * s_, .76 * h), (.006, .024, .030), 2, (0, 0, math.degrees(t))); [b.tube([((q + .004) * c, (q + .004) * s_, .76 * h + z), ((q + .010) * c, (q + .010) * s_, .76 * h + z)], .006, 8, 2) for z in (-.018, .018)]
        P = [(-.24, .005), (-.22, .035), (-.12, .058), (0, .062), (.12, .058), (.22, .035), (.24, .005)]; b.tube([((rad_(a + t, .75) + o) * math.cos(a + t), (rad_(a + t, .75) + o) * math.sin(a + t), .755 * h - .45 * o) for t, o in P], .009, 8, 2)
    b.obj("TrashCan", [m, plain("CanInside", "#26292B", .7, .3), m2], e, 0, True); q = pr.empty((-.62, -.30, .03), (6, 4, 20), e, "Lid"); b = Bld(); b.grid(lambda u, v: (v * (r + .03) * math.cos(u * 6.28318), v * (r + .03) * math.sin(u * 6.28318), .055 * (1 - v ** 4) - (.03 if v > .97 else 0) + .007 * max(0, math.sin(v * 15)) - .012 * math.exp(-((v * math.cos(u * 6.283) - .4) ** 2 + (v * math.sin(u * 6.283) + .2) ** 2) / .03)), 48, 22, 0); b.tube([(-.07, 0, .052), (-.055, 0, .090), (.055, 0, .090), (.07, 0, .052)], .009, 8, 0); [b.box((x, 0, .056), (.018, .024, .004), 0) for x in (-.072, .072)]; b.obj("Lid", m2, q, 0, True); return e
def crumple(rd, seed, mat, par=None, name="PaperBall"):
    """a crumpled ball of newspaper: many flat facets with sharp folds"""
    r = np.random.default_rng(seed); N = r.normal(size=(26, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True); D = r.uniform(.72, 1., 26); v, f = pr.ball((0, 0, 0), (1, 1, 1), seg=26, ring=18); V = np.array([tuple(q) for q in v]); V /= np.linalg.norm(V, axis=1, keepdims=True); k = V @ N.T; q = np.where(k > .05, D / np.maximum(k, .05), 9.).min(1); q = np.minimum(q, 1.12) * (1 + .05 * np.sin(V[:, 0] * 23 + seed) * np.sin(V[:, 1] * 19) + r.normal(0, .012, len(V))); return pr.mesh(name, V * q[:, None] * rd, f, mat, par, False)
def newspaper():
    m = bpy.data.materials.get("Paper")
    if m: return m
    m, nt, b = nodes("Paper"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(objco(nt), sp.inputs[0]); w = pr.mth(nt, "ABSOLUTE", pr.mth(nt, "SINE", pr.mth(nt, "MULTIPLY", sp.outputs[2], 900.))); g = noise(nt, objco(nt), 130, 2, .6, (1, 1, 5)); ink = pr.mth(nt, "MULTIPLY", rng(nt, w, .45, .6), rng(nt, g, .48, .56)); c = mix(nt, pr.mth(nt, "MULTIPLY", ink, .7), "#E9E5D8", "#3A3A3E"); c = mix(nt, rng(nt, noise(nt, objco(nt), 14, 3), .5, .75, 0, .45), c, "#C7B78F"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.85, Specular_IOR_Level=.2); return m
def tin(k):
    """printed drink can: coloured body with a white wave, bare metal ends"""
    n = "TinA" if k == 0 else "TinB"; m = bpy.data.materials.get(n)
    if m: return m
    m, nt, b = nodes(n); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(objco(nt), sp.inputs[0]); x = sp.outputs[0]; wv = pr.mth(nt, "ADD", x, pr.mth(nt, "MULTIPLY", pr.mth(nt, "SINE", pr.mth(nt, "MULTIPLY", sp.outputs[1], 130.)), .010)); band = pr.mth(nt, "MULTIPLY", rng(nt, wv, -.012, -.010), rng(nt, wv, .012, .010)); c = mix(nt, band, "#D8372C" if k == 0 else "#2D73C9", "#F4F1E8"); end = rng(nt, pr.mth(nt, "ABSOLUTE", x), .046, .047); c = mix(nt, end, c, "#C4C8CA"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.28, Specular_IOR_Level=.6); nt.links.new(pr.mth(nt, "MULTIPLY", end, .9), b.inputs["Metallic"]); bump(nt, b, noise(nt, objco(nt), 34, 2), .5, .006); return m
def drinkcan(k, par=None, crushed=0.):
    b = Bld(); X = np.r_[-.056, -.052, -.050, np.linspace(-.047, .047, 17), .050, .052, .056]; Rr = np.r_[.020, .024, .0275, np.full(17, .031), .0275, .024, .020]; v = [(x * (1 - .28 * crushed), (q - crushed * .010 * (1 + math.sin(j * 1.7 + x * 160)) * (abs(x) < .046)) * math.cos(j / 24 * 6.28318), (q - crushed * .010 * (1 + math.cos(j * 2.3 + x * 210)) * (abs(x) < .046)) * math.sin(j / 24 * 6.28318)) for x, q in zip(X, Rr) for j in range(24)]; n = len(X); b.add(v, [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(n - 1) for j in range(24)] + [tuple(range(24))[::-1], tuple((n - 1) * 24 + j for j in range(24))]); return b.obj("DrinkCan", tin(k), par, 0, True)
def junk(loc, par=None, seed=4, n=14):
    """what he threw out of the can: crumpled newspaper, drink cans, a banana peel, a fish bone"""
    r = random.Random(seed); e = pr.empty(loc, par=par, name="Junk"); paper = newspaper(); peel, nt, bb = nodes("Peel"); pc = objco(nt); nt.links.new(mix(nt, rng(nt, noise(nt, pc, 60, 4, .7), .54, .64), "#EFC62B", "#5B3A14"), bb.inputs["Base Color"]); setp(bb, Roughness=.5)
    for i in range(n):
        x, y = r.uniform(-.75, .75), r.uniform(-.55, .45)
        if math.hypot(x, y) < .42: x += .5 * (1 if x > 0 else -1)
        if i % 3: rr = r.uniform(.035, .06); o = crumple(rr, seed * 50 + i, paper, e); o.location = (x, y, rr * .8); o.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), 0)
        else: o = drinkcan(i % 2, e, r.choice((0., .6, 1.))); o.location = (x, y, .029); o.rotation_euler[2] = r.uniform(0, 6.28)
    b = Bld()
    for k in range(4): t = k * 1.57 + .3; b.tube([(.0, 0, .055), (.05 * math.cos(t), .05 * math.sin(t), .045), (.10 * math.cos(t), .10 * math.sin(t), .014), (.15 * math.cos(t), .15 * math.sin(t), .010)], [.012, .020, .020, .006], 8)
    o = b.obj("BananaPeel", peel, e, 0, True); o.location = (.55, -.42, 0); b = Bld(); b.tube([(-.09, 0, .012), (.07, 0, .012)], .004, 6); [b.tube([(x, -.030 * (1 - abs(x) * 7), .010), (x + .008, 0, .014), (x, .030 * (1 - abs(x) * 7), .010)], .0024, 5) for x in np.linspace(-.05, .06, 8)]; b.tube([(.07, 0, .012), (.085, 0, .014), (.115, 0, .012), (.125, 0, .010)], [.010, .024, .018, .004], 10); b.add([(-.09, 0, .012), (-.13, .035, .012), (-.115, 0, .012), (-.13, -.035, .012)], [(0, 1, 2, 3)]); o = b.obj("FishBone", plain("Bone", "#EDE6D2", .6), e, 0, True); o.location = (.30, -.55, 0); o.rotation_euler[2] = .7; return e
def bollard(loc, par=None): b = Bld(); b.tube([(0, 0, 0), (0, 0, .42), (0, 0, .46), (0, 0, .58), (0, 0, .62)], [.17, .15, .25, .25, .20], 20); o = b.obj("Bollard", bpy.data.materials.get("BollardP") or paint("BollardP", "#E0A424", .75, .45, .7, .4, 4.), par, 0, True); o.location = loc; return o


# ---------------------------------------------------------------- the shark: he swims towards +X, about 4.4 long, mouth opens around its own hinge
def shark(par=None, scale=1.):
    """returns root, jaw hinge, tail joints, eyes (whites, pupils, lids), place of the mouth"""
    root = pr.empty(par=par, name="Shark"); root.scale = [scale] * 3; ext = {}
    def skin(name, fin=False):
        """the painted skin (surfaces.py): dark back, pale belly, gills, scars, pores; wet, so it carries a thin shiny coat"""
        m, nt, b = nodes(name); L = nt.links.new; uv = nt.nodes.new("ShaderNodeUVMap").outputs[0]; t = pic(nt, "shark.png", uv); h = pic(nt, "shark_h.png", uv, True); g = nt.nodes.new("ShaderNodeRGBToBW"); L(h.outputs[0], g.inputs[0]); c = t.outputs[0]
        if fin: q = nt.nodes.new("ShaderNodeAttribute"); q.attribute_name = "tip"; k = q.outputs["Fac"]; c = mix(nt, rng(nt, pr.mth(nt, "ADD", k, pr.mth(nt, "MULTIPLY", pr.mth(nt, "SUBTRACT", noise(nt, uv, 40, 4, .6), .5), .35)), .55, .95, 0, .72), c, "#141E27")
        L(c, b.inputs["Base Color"]); L(pr.mth(nt, "MULTIPLY", t.outputs[1], .85), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.5, Coat_Weight=.35, Coat_Roughness=.12); bump(nt, b, pr.mth(nt, "ADD", g.outputs[0], pr.mth(nt, "MULTIPLY", noise(nt, uv, 420, 2, .6, (2.6, 1, 1)), .10)), .55, .028); return m
    m, mf = skin("SharkSkin"), skin("SharkFinSkin", True); red, nt, b_ = nodes("Mouth"); co = objco(nt); nv = noise(nt, co, 9, 4, .6, (1, 3, 1)); nt.links.new(mix(nt, rng(nt, nv, .3, .7), "#6A141D", "#B24650"), b_.inputs["Base Color"]); setp(b_, Roughness=.22, Specular_IOR_Level=.6); bump(nt, b_, nv, .8, .02)
    tooth, nt, b_ = nodes("SharkTooth"); q = nt.nodes.new("ShaderNodeAttribute"); q.attribute_name = "up"; nt.links.new(mix(nt, q.outputs["Fac"], "#CBB98E", "#FBF8EE"), b_.inputs["Base Color"]); setp(b_, Roughness=.16, Specular_IOR_Level=.6, Subsurface_Weight=.1); gum, nt, b_ = nodes("SharkGum"); ng = noise(nt, objco(nt), 38, 4, .6); nt.links.new(mix(nt, rng(nt, ng, .3, .7), "#A5323F", "#DB7C80"), b_.inputs["Base Color"]); setp(b_, Roughness=.2, Specular_IOR_Level=.6); bump(nt, b_, ng, .6, .008)
    # stations: x, half width, top height, bottom depth, height of the middle line
    ST = [(-2.35, .035, .05, .05, .16), (-2.0, .07, .10, .09, .12), (-1.5, .16, .19, .17, .06), (-.9, .30, .33, .30, .02), (-.2, .43, .47, .43, 0), (.4, .50, .55, .48, 0), (.85, .515, .56, .46, 0), (1.2, .505, .52, .42, .01), (1.5, .465, .45, .36, .03), (1.75, .405, .37, .29, .05), (1.95, .315, .29, .21, .08), (2.10, .215, .215, .125, .10), (2.22, .115, .125, .065, .115), (2.285, .025, .03, .02, .125)]; A = np.array(ST); xs = np.concatenate([np.linspace(-2.35, .85, 60), np.linspace(.90, 2.0, 34), np.linspace(2.02, 2.285, 14)])
    def st(x): return [np.interp(x, A[:, 0], np.convolve(np.pad(A[:, i], 1, mode="edge"), (.0, 1, .0), "valid")) for i in range(1, 5)]
    def cub(x, i):
        from bisect import bisect; X = A[:, 0]; j = min(max(bisect(X.tolist(), x) - 1, 0), len(X) - 2); h = X[j + 1] - X[j]; u = (x - X[j]) / h; s = np.gradient(A[:, i], X); return float(A[j, i] * (2 * u ** 3 - 3 * u * u + 1) + h * s[j] * (u ** 3 - 2 * u * u + u) + A[j + 1, i] * (3 * u * u - 2 * u ** 3) + h * s[j + 1] * (u ** 3 - u * u))
    tip = lambda x: math.sqrt(max(.0009, 1 - (max(0., x - 1.62) / .385) ** 2))          # the lower jaw ends in a round chin
    HX = .92; K = 72                                              # hinge of the jaw, points around
    def ring(x, part):
        """part 0 = whole body, 1 = upper head with a palate, 2 = lower jaw with a floor"""
        w, t, d, z = (max(.012, cub(x, i)) if i < 4 else cub(x, 4) for i in (1, 2, 3, 4)); P = []; B = []; hm = -.10 * min(1, max(0, (x - HX) / .3)); hm = hm - 2. * min(1, max(0, (x - 2.035) / .02)) if part == 1 else hm; C_ = []; w = w * tip(x) if part == 2 else w; d = d * (.25 + .75 * tip(x)) if part == 2 else d
        for i in range(K):
            th = 2 * math.pi * i / K; y = math.cos(th); s = math.sin(th); sx = math.copysign(abs(y) ** .86, y); zz = (t if s > 0 else d) * math.copysign(abs(s) ** .92, s); yy = w * sx * (1 - .10 * max(0, -s))
            cutp = (part == 1 and zz < hm) or (part == 2 and zz > hm); C_.append(cutp)
            if part < 2: bw = math.exp(-((x - 1.44) / .17) ** 2 - ((abs(math.degrees(math.atan2(s, abs(y)))) - 63) / 13.) ** 2) * (s > 0); yy *= 1 + .13 * bw; zz += .055 * bw; so = math.exp(-((x - 1.40) / .13) ** 2 - ((math.degrees(math.atan2(s, abs(y))) - 40) / 12.) ** 2); yy *= 1 - .07 * so; ch = math.exp(-((x - 1.02) / .10) ** 2 - ((math.degrees(math.atan2(s, abs(y))) + 6) / 16.) ** 2); yy *= 1 + .045 * ch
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
        f += ([tuple(range(K))] if back else []) + ([tuple((len(X) - 1) * K + j for j in range(K))[::-1]] if front else []); mi += [1] * back + ([1] if front == 2 else [0] * front); o = pr.mesh(name, v, f, mats, root, True, mi); fu = [((v[i_][0] + 2.35) / 4.635, 1 - (1. if (len(q) == 4 and max(w % K for w in q) == K - 1 and i_ % K == 0) else (i_ % K) / K)) for q in f for i_ in q]; o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(fu, "f4").ravel()); o.data.attributes.new("belly", "FLOAT", "POINT").data.foreach_set("value", np.array(bl, "f4")); o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(v, "f4").ravel()); return o
    body = loft("SharkBody", [x for x in xs if x <= HX + .001] + [HX], 0, [m, red], 2, True); head = loft("SharkHead", [HX] + [x for x in xs if x > HX], 1, [m, red], True, False); jaw = pr.empty((HX, 0, -.10), par=root, name="Jaw"); lo = loft("SharkJaw", [HX - .10] + [x for x in xs if HX - .10 < x < 1.99] + [1.995, 2.004], 2, [m, red], True, True); lo.parent = jaw; lo.location = (-HX, 0, .10)
    v, f = pr.ball((HX - .05, 0, -.10), (.34, .44, .30), seg=24, ring=16); pr.mesh("Throat", v, f, red, root)
    def teeth(par_, off, up, X1, n, wk, size, gum_=True):
        """a row of triangles along the edge of the mouth"""
        b = Bld(); g = Bld(); X = X1 - (X1 - HX - .10) * np.linspace(1, 0, 60) ** 1.6; ed = [];
        for x in X: w = cub(x, 1) * (1 if up else .90 * tip(x)); z = cub(x, 4) - .10 * min(1, (x - HX) / .3); ed.append((x, w * wk * (1 - .42 * max(0, (x - 1.72) / (X1 - 1.72)) ** 2.5 * up), z))
        ed = np.array(ed); ed = np.concatenate([ed, [(X1 + .012, 0, ed[-1][2])]]); full = np.concatenate([ed, (ed * np.array([1, -1, 1]))[::-1][1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(full, axis=0), axis=1))]; g.tube([p + np.array([0, 0, -.012 if up else .0]) for p in full], .026, 8)
        for i in range(n):
            t = (i + .5) / n * s[-1]; p = np.array([np.interp(t, s, full[:, j]) for j in range(3)]); q = np.array([np.interp(min(s[-1], t + .01), s, full[:, j]) for j in range(3)]) - p; q /= max(np.linalg.norm(q), 1e-6); nr = np.array([q[1], -q[0], 0]); h = size * (1 + .25 * math.sin(i * 2.4)); sg = -1 if up else 1; a_ = p - q * h * .36; c_ = p + q * h * .36; tp = p + np.array([0, 0, sg * h]) - np.array([.12, 0, 0]) * h; md_ = (a_ + c_) / 2 + (tp - (a_ + c_) / 2) * .5; ha = q * h * .22; b.add([a_ + nr * .012, c_ + nr * .012, c_ - nr * .016, a_ - nr * .016, md_ - ha + nr * .012, md_ + ha + nr * .012, md_ + ha - nr * .010, md_ - ha - nr * .010, tp], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8), (3, 2, 1, 0)])
        o = b.obj("SharkTeeth", tooth, par_); o.location = off; o.data.attributes.new("up", "FLOAT", "POINT").data.foreach_set("value", np.tile(np.array([0, 0, 0, 0, .7, .7, .7, .7, 1.], "f4"), n))
        if gum_: o = g.obj("SharkGum", gum, par_, 0, True); o.location = off
    teeth(root, (0, 0, 0), True, 2.03, 26, .945, .135); teeth(jaw, (-HX, 0, .10), False, 1.985, 24, .95, .115); teeth(root, (-.045, 0, .012), True, 2.0, 25, .84, .085, False); teeth(jaw, (-HX - .045, 0, .088), False, 1.95, 23, .83, .075, False); tn, tf = pr.ball((.42, 0, -.09), (.40, .20, .055), (0, 4, 0), 20, 12); pr.mesh("SharkTongue", tn, tf, plain("SharkTongue", "#D9707A", .4, .4), jaw)
    fins = []; fin = lambda pts, th, nm, loc=(0, 0, 0), rot=(0, 0, 0), low=False: fins.append(_fin(pts, th, nm, mf, root, loc, rot, low))
    fin([(.38, 0, .46), (.10, 0, .82), (-.24, 0, 1.17), (-.40, 0, 1.22), (-.37, 0, 1.06), (-.33, 0, .84), (-.40, 0, .62), (-.56, 0, .55), (-.50, 0, .40)], .075, "Dorsal"); fin([(-1.38, 0, .17), (-1.52, 0, .33), (-1.63, 0, .35), (-1.62, 0, .25), (-1.72, 0, .20), (-1.66, 0, .12)], .022, "Dorsal2"); fin([(-1.44, 0, -.10), (-1.58, 0, -.25), (-1.70, 0, -.27), (-1.68, 0, -.17), (-1.76, 0, -.12), (-1.70, 0, -.05)], .020, "Anal")
    fin([(-2.08, 0, .15), (-2.46, 0, .74), (-2.72, 0, 1.06), (-2.84, 0, 1.06), (-2.72, 0, .78), (-2.60, 0, .50), (-2.50, 0, .22), (-2.52, 0, -.02), (-2.60, 0, -.28), (-2.68, 0, -.46), (-2.58, 0, -.46), (-2.38, 0, -.22), (-2.14, 0, .06)], .050, "TailFin"); tail = []
    for s_ in (-1, 1): fin([(.24, 0, 0), (.06, s_ * .40, .015), (-.28, s_ * .90, .0), (-.44, s_ * .96, -.01), (-.42, s_ * .80, 0), (-.34, s_ * .46, .01), (-.36, s_ * .16, 0), (-.28, 0, 0)], .050, "Pectoral", (.45, s_ * .43, -.22), (s_ * -24, 0, s_ * -14), True); fin([(.14, 0, 0), (.02, s_ * .16, 0), (-.16, s_ * .27, 0), (-.20, s_ * .22, 0), (-.18, s_ * .08, 0), (-.18, 0, 0)], .024, "Pelvic", (-.92, s_ * .20, -.22), (s_ * -34, 0, s_ * -10), True)
    for s_ in (-1, 1):                                            # nostrils under the snout
        w, d, z = cub(2.05, 1), cub(2.05, 3), cub(2.05, 4); v, f = pr.ball((2.05, s_ * w * .74, z - d * .52), (.040, .016, .013), (0, 0, s_ * -34), 14, 10); pr.mesh("Nostril", v, f, plain("Nostril", "#0C1116", .5, .3), root)
    # the tail bends: body points behind the joints follow them
    E = dict(white=[], pupil=[], lid=[]); wh, pu = plain("SharkEye", "#FBFBF6", .10, .6), plain("SharkPupil", "#0B0D10", .06, .7); ir, nt, b_ = nodes("SharkIris"); oc = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(objco(nt), oc.inputs[0]); an = pr.mth(nt, "ARCTAN2", oc.outputs[1], oc.outputs[2]); cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(an, cb.inputs[0]); rr_ = pr.mth(nt, "SQRT", pr.mth(nt, "ADD", pr.mth(nt, "POWER", oc.outputs[1], 2.), pr.mth(nt, "POWER", oc.outputs[2], 2.))); nt.links.new(pr.mth(nt, "MULTIPLY", rr_, 6.), cb.inputs[1]); nn = noise(nt, cb.outputs[0], 7., 3, .6); c = mix(nt, rng(nt, nn, .35, .65), "#C98A12", "#F4D04A"); c = mix(nt, rng(nt, rr_, .050, .066), c, "#5B3407"); nt.links.new(c, b_.inputs["Base Color"]); setp(b_, Roughness=.06, Specular_IOR_Level=.8, Coat_Weight=1., Coat_Roughness=.03)
    for s in (-1, 1):
        x = 1.40; w, t, z = cub(x, 1), cub(x, 2), cub(x, 4); e = pr.empty((x, s * w * .74, z + t * .62), (0, 0, s * 62), root, "Eye"); v, f = pr.ball((0, 0, 0), (.115, .115, .125), seg=24, ring=16); o = pr.mesh("SharkEye", v, f, wh, e); E["white"].append(e); p = pr.empty((0, 0, 0), par=e, name="Pupil"); v, f = pr.ball((.080, 0, 0), (.045, .066, .072), seg=20, ring=14); pr.mesh("SharkIris", v, f, ir, p); v, f = pr.ball((.100, 0, 0), (.032, .040, .046), seg=18, ring=12); pr.mesh("SharkPupil", v, f, pu, p); v, f = pr.ball((.128, s * -.012, .020), (.008, .012, .012), seg=8, ring=6); pr.mesh("SharkGlint", v, f, wh, p); E["pupil"].append(p); l = pr.empty((0, 0, 0), par=e, name="Lid"); b = Bld(); b.grid(lambda u, v: (.128 * math.sin(v * 1.5708) * math.cos(u * 6.28318), .128 * math.sin(v * 1.5708) * math.sin(u * 6.28318), .138 * math.cos(v * 1.5708)), 24, 8); o = b.obj("SharkLid", m, l, 0, True); lu = np.empty(len(o.data.loops), "i4"); o.data.loops.foreach_get("vertex_index", lu); vc = np.array([v_.co[:] for v_ in o.data.vertices], "f4"); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.c_[.60 + vc[lu, 0] * .22, .75 + vc[lu, 1] * .3].astype("f4").ravel()); E["lid"].append(l)
    return dict(root=root, jaw=jaw, tail=tail, eyes=E, body=body, fins=fins, mouth=(1.45, 0, -.10), hinge=HX, width=lambda x: cub(x, 1))
def swim(S, fn, NF, folder, sea, name="shark", x0=.80):
    """the whole body bends like a real fish: a wave runs from the shoulders to the tail and grows on its way. The head stays with the root.
    fn(f) -> (phase, amplitude 0..1, turn): turn bends the body into a curve (radians per metre)"""
    ss = np.linspace(0, 4., 90); h = ss[1]
    for o in [S["body"]] + S["fins"]:
        R = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", R); R = R.reshape(-1, 3); s_ = np.clip(x0 - R[:, 0], 0, 3.99); fw = R[:, 0] > x0; X = np.empty((NF, len(R), 3), "f4")
        for f in range(1, NF + 1):
            ph, am, tu = fn(f); th = am * .62 * (ss / 3.2) ** 1.25 * np.sin(ph - 1.55 * ss) + tu * ss * np.clip(ss / .8, 0, 1); cx = x0 - np.r_[0, np.cumsum(np.cos(th))[:-1]] * h; cy = -np.r_[0, np.cumsum(np.sin(th))[:-1]] * h; a_ = np.interp(s_, ss, th); px, py = np.interp(s_, ss, cx), np.interp(s_, ss, cy); X[f - 1] = np.c_[np.where(fw, R[:, 0], px - np.sin(a_) * R[:, 1]), np.where(fw, R[:, 1], py + np.cos(a_) * R[:, 1]), R[:, 2]]
        p = os.path.join(folder, f"{o.name}_{name}.pc2"); sea.pc2(p, X); pr.cache_mod(o, p)
def _fin(pts, th, nm, m, par, loc=(0, 0, 0), rot=(0, 0, 0), low=False):
    """thin blade from its outline (smooth), thick in front, sharp and a little torn at the back; its points are kept in the shark's own space. low = pale underside"""
    P = np.array(pts, float); n = len(P); t = np.linspace(0, n, 160, endpoint=False); Q = []
    for u in t:
        i = int(u); q = u - i; p0, p1, p2, p3 = (P[(i + j) % n] for j in (-1, 0, 1, 2)); Q.append(.5 * ((2 * p1) + (p2 - p0) * q + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q * q + (3 * p1 - p0 - 3 * p2 + p3) * q ** 3))
    Q = np.array(Q); base = (P[0] + P[-1]) / 2; dist = np.linalg.norm(Q - base, axis=1); far = dist.max(); c = Q.mean(0) * .8 + base * .2 + np.array([.10 * (Q[:, 0].max() - Q[:, 0].min()), 0, 0]); rn = np.random.default_rng(len(nm)); trail = Q[:, 0] < c[0]; nick = np.zeros(len(Q))
    for k in rn.choice(np.nonzero(trail)[0], 5, False): nick += np.exp(-((np.arange(len(Q)) - k) / 1.6) ** 2) * rn.uniform(.01, .035)
    Q = Q + (c - Q) * np.clip(nick, 0, .06)[:, None] * trail[:, None]; a, b = P[1] - P[0], P[2] - P[0]; nr = np.cross(a, b); nr = nr / np.linalg.norm(nr); v, f, tip, uv = [], [], [], []; Rn = (1., .985, .95, .88, .76, .60, .40, .2); N = len(Q); lead = np.clip((Q[:, 0] - c[0]) / max(1e-3, Q[:, 0].max() - c[0]), 0, 1)
    for sd in (1, -1):
        o = len(v); under = low and (nr * sd)[2] < 0
        for k in Rn:
            for i_, q in enumerate(Q): w = c + (q - c) * k; v.append(w + nr * sd * th * (1 - k ** (3 + 9 * lead[i_])) ** .8); tip.append(np.linalg.norm(w - base) / far)
        v.append(c + nr * sd * th); tip.append(np.linalg.norm(c - base) / far); uv += [((w[0] + (loc[0]) + 2.35) / 4.635, (.25 if under else .75) + .16 * (tip[o + i_] - .5)) for i_, w in enumerate(v[o:])]
        f += [((o + r * N + i, o + r * N + (i + 1) % N, o + (r + 1) * N + (i + 1) % N, o + (r + 1) * N + i))[::sd] for r in range(len(Rn) - 1) for i in range(N)]; f += [((o + (len(Rn) - 1) * N + i, o + (len(Rn) - 1) * N + (i + 1) % N, o + len(Rn) * N))[::sd] for i in range(N)]
    M = Matrix.Translation(loc) @ Matrix.LocRotScale(None, Euler([rad(q) for q in rot]), None); v = [tuple(M @ Vector(tuple(map(float, q)))) for q in v]; o = pr.mesh(nm, v, f, m, par); o.data.attributes.new("tip", "FLOAT", "POINT").data.foreach_set("value", np.array(tip, "f4")); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([uv[i] for q in f for i in q], "f4").ravel()); return o


# ---------------------------------------------------------------- raft parts
def board(par=None, long=2.3, wide=.12, thick=.028): b = Bld(); b.box((0, 0, long / 2), (wide / 2, thick / 2, long / 2)); return b.obj("Board", wood("MastWood", "#7A5230", "#C9A06B", .7, 2), par, .004)
def cup(par=None):
    """a duck cut open like a cup for rain water, simply a small bowl"""
    b = Bld(); b.grid(lambda u, v: (.07 * math.sin(v * 1.6) * math.cos(u * 6.28318), .07 * math.sin(v * 1.6) * math.sin(u * 6.28318), .07 * (1 - math.cos(v * 1.6))), 20, 8); return b.obj("Cup", plain("CupY", "#FFC60A", .3), par, 0, True)
