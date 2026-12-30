"""base.py: the common ground of every shot in the duck story: camera, the boy, his friend, sea, sky, light, haze.
A shot does  `from base import *`,  builds its set, lets people act with perform(), then calls daylight() or stormlight() and wrap_up()."""
import os, sys, re, math, json, random, time, hashlib
T0 = time.time()
import numpy as np, bpy
import blender_kit as kit, style_blocks as sb
from mathutils import Matrix, Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); CK = next(p for p in (os.path.join(UP, "ck3"), os.path.join(UP, "checkpoint")) if os.path.exists(os.path.join(p, "looks.py")))
CACHE = os.environ.get("DUCKCACHE", os.path.join(UP, "duck_cache")); os.makedirs(CACHE, exist_ok=True); sys.path[:0] = [HERE, CK]
a = kit.args(); kit.setup(view="Standard", look=None, bloom=0, motion_blur=0); sc = bpy.context.scene; NF = sc.frame_end; SHOT = os.path.basename(sys._getframe(1).f_globals.get("__file__", "shot")).split(".")[0] if False else a.get("name", "shot")
import human, cast, act, looks, cloth, sea, props as pr
from human import P as PO
from cast import nodes, mix, rng, noise, bump, setp, plain
R = random.Random(7); lerp = lambda p, q, u: p + (q - p) * u; rad = math.radians


def sm(p, q, x): u = min(1., max(0., (x - p) / (q - p))); return u * u * (3 - 2 * u)
def ease(p, q, x, k=2.2): u = min(1., max(0., (x - p) / (q - p))); return 1 - (1 - u) ** k          # quick start, soft landing
def bell(c, w, x): return math.exp(-((x - c) / w) ** 2)
def path(keys, f):
    """smooth way through [(frame, value or tuple), ...]: eased between neighbours, never overshooting"""
    if f <= keys[0][0]: return np.array(keys[0][1], float)
    for (a0, v0), (a1, v1) in zip(keys, keys[1:]):
        if f <= a1: return np.array(v0, float) + (np.array(v1, float) - np.array(v0, float)) * sm(a0, a1, f)
    return np.array(keys[-1][1], float)
def spline(keys, f):
    """Catmull-Rom way through the keys: keeps its speed at every key, for the camera"""
    T = [k[0] for k in keys]; V = [np.array(k[1], float) for k in keys]
    if f <= T[0]: return V[0]
    if f >= T[-1]: return V[-1]
    i = next(i for i in range(len(T) - 1) if f <= T[i + 1]); h = T[i + 1] - T[i]; u = (f - T[i]) / h
    def tan(j):
        if j in (0, len(T) - 1): return np.zeros_like(V[0])
        l, r = (V[j] - V[j - 1]) / (T[j] - T[j - 1]), (V[j + 1] - V[j]) / (T[j + 1] - T[j]); return np.where(l * r > 0, 2 * l * r / np.where(np.abs(l + r) < 1e-9, 1, l + r), 0.)      # no overshoot
    m0, m1 = tan(i) * h, tan(i + 1) * h; return V[i] * (2 * u ** 3 - 3 * u * u + 1) + m0 * (u ** 3 - 2 * u * u + u) + V[i + 1] * (3 * u * u - 2 * u ** 3) + m1 * (u ** 3 - u * u)


# ---------------------------------------------------------------- helpers borrowed from the army scene
def pick(fn, start, stop): s = open(os.path.join(CK, fn)).read(); i = s.index(start); return s[i:s.index(stop, i + 1)]
ns = dict(bpy=bpy, kit=kit, sc=sc, math=math, Vector=Vector, np=np); exec(pick("checkpoint.py", "def nodes(name)", "def m_skin("), ns); _w = open(os.path.join(CK, "world.py")).read()
for fn in ("maprange", "mixhex", "sky_real"): exec(re.search(rf"^def {fn}\(.*?(?=^\S)", _w + "\n#", re.S | re.M).group(0), ns)
fs = dict(PO=PO); exec(pick("people.py", "def F(**k)", "SAL = "), fs); F, FC, FA = fs["F"], fs["FC"], fs["FA"]
FC["sleep"] = F(eyeBlinkLR=1., jawOpen=.30, mouthFunnel=.25, browInnerUp=.35, mouthRollLower=.1); FC["snore"] = F(eyeBlinkLR=1., jawOpen=.55, mouthFunnel=.55, browInnerUp=.55, noseSneerLR=.25)
FC["scream"] = F(jawOpen=1.1, eyeWideLR=.7, browInnerUp=1.1, browOuterUpLR=.4, mouthStretchLR=.45, mouthUpperUpLR=.55, mouthLowerDownLR=.6, noseSneerLR=.3); FC["effort"] = F(eyeSquintLR=.7, browDownLR=.8, mouthStretchLR=.7, mouthUpperUpLR=.6, mouthLowerDownLR=.5, jawOpen=.10, noseSneerLR=.6, cheekSquintLR=.5)
FC["deadpan"] = F(eyeSquintLR=.35, browInnerUp=.1, browOuterUpLeft=.55, browDownRight=.35, mouthPressLR=.45, mouthFrownLR=.25); FC["proud"] = F(mouthSmileLR=.85, eyeSquintLR=.35, browOuterUpLR=.45, cheekSquintLR=.5, mouthDimpleLR=.4, mouthPressLR=.2, eyeBlinkLR=.25); FC["huh"] = F(jawOpen=.25, browInnerUp=.4, browOuterUpLeft=1., browDownRight=.6, eyeWideLR=.35, mouthFrownLR=.3)


def tick(n):
    with open(os.path.join(CACHE, "times.txt"), "a") as h: h.write(f"{a.get('name', 'shot'):8s}{time.time() - T0:7.1f}  {n}\n")
def keep(name, fn, *key):
    """works something heavy out once and reads it back as long as nothing about it changed"""
    p = os.path.join(CACHE, name + "_" + hashlib.sha1(repr(key).encode()).hexdigest()[:10] + ".npy")
    if not os.path.exists(p):
        for q in os.listdir(CACHE):
            if re.fullmatch(re.escape(name) + r"_[0-9a-f]{10}\.npy", q): os.remove(os.path.join(CACHE, q))
        np.save(p, fn())
    return np.load(p)
def _interp(idb, k):
    for c in kit._fcurves(idb):
        for q in c.keyframe_points: q.interpolation = k
def lin(idb): _interp(idb, "LINEAR")
def hold(idb): _interp(idb, "CONSTANT")
def move(o, fn, frames=None, scale=False):
    """keys an object picture by picture: fn(f) -> matrix, or (place, turn in degrees)"""
    o.rotation_mode = "XYZ"; prev = None
    for f in frames or range(1, NF + 1):
        m = fn(f)
        if not isinstance(m, Matrix): m = Matrix.LocRotScale(Vector(np.asarray(m[0], float).tolist()), Euler([rad(v) for v in m[1]]), Vector([m[2]] * 3) if len(m) > 2 else None)
        l, r, s = m.decompose(); prev = r.to_euler("XYZ", prev) if prev else r.to_euler("XYZ"); o.location, o.rotation_euler = l, prev; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        if scale: o.scale = s; o.keyframe_insert("scale", frame=f)
    lin(o)
def show(objs, *spans):
    """objects are only drawn in these picture ranges [(first, last), ...]"""
    for o in objs:
        for q in [o] + list(o.children_recursive):
            if q.type in ("EMPTY", "ARMATURE"): continue
            on = lambda f: any(s <= f <= e for s, e in spans)
            for f in sorted({1} | {s for s, e in spans} | {e + 1 for s, e in spans}):
                if 1 <= f <= NF + 1: q.hide_render = not on(f); q.keyframe_insert("hide_render", frame=f)
            for c in kit._fcurves(q):
                if "hide_render" in c.data_path:
                    for k in c.keyframe_points: k.interpolation = "CONSTANT"
def tree(*roots): return [q for o in roots for q in [o] + list(o.children_recursive)]


# ---------------------------------------------------------------- camera
CAM = {}
def fly(fn, lens=30, jolt=()):
    """fn(f) -> (place, aim) or (place, aim, roll). jolt = [(frame, strength), ...] shakes the camera a little"""
    asp = sc.render.resolution_x / sc.render.resolution_y; th = 18. / lens; cam = kit.camera((0, -5, 1), look_at=(0, 0, 1), lens=lens); cam.constraints.clear(); cam.rotation_mode = "QUATERNION"; cam.data.clip_start = .02; cam.data.clip_end = 1500; prev = None
    def at(f):
        q = fn(f); e, t, r = (np.array(q[0], float), np.array(q[1], float), q[2] if len(q) > 2 else 0.)
        for h, k in jolt:
            d = f - h
            if d >= 0: w = k * math.exp(-d * .20); v = w * np.array([math.cos(d * 2.1), .3 * math.cos(d * 1.7), math.sin(d * 2.6)]); e = e + v; t = t + v * .4; r += w * 40 * math.sin(d * 1.9)
        return e, t, r
    def rot(f): e, t, r = at(f); return e, (Vector(t) - Vector(e)).to_track_quat("-Z", "Y") @ Euler((0, 0, rad(r))).to_quaternion()
    for f in range(1, NF + 1):
        e, q = rot(f); q = q if prev is None or q.dot(prev) > 0 else -q; prev = q; cam.location, cam.rotation_quaternion = e, q; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    hold(cam); CAM.update(ob=cam, at=at, axes=lambda f: (lambda e, q: (e, *(np.array(q @ Vector(v)) for v in ((0, 0, -1), (1, 0, 0), (0, 1, 0))), th * asp, th))(*rot(f))); return cam


# ---------------------------------------------------------------- people
WETK = {"Skin": (.46, .34), "Tee": (.84, .55), "Denim": (.85, .6), "HairLock": (.62, .30)}
def dampen(H, wet):
    for o in H.ob.values():
        for m in o.data.materials:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None); k = m.name.split(".")[0]
            if b and k in WETK: setp(b, Roughness=lerp(*WETK[k], wet), Specular_IOR_Level=lerp(.35, .5, wet))
def boy(wet=1., name="Kid"):
    """the hero: red shirt with a white band. Returns the person, his root empty and what sits on his head"""
    root = pr.empty(name=name + "Root"); cast.TEE = "#A8141C"; H = cast.kid(root); looks.blush(H, .5); looks.innermouth(H); H.hair = "hair_short02"; dark = wet > .5; H.ob["hair_locks"] = looks.locks(H, name + "Hair", cast.hairm("#2A150A" if dark else "#41230F", "#7A4A22" if dark else "#A2662F")); dampen(H, wet); return person(H, root)
def person(H, root):
    KH = pr.empty(par=root, name="Head"); H.fixed = [(KH, "head", (0, -.045, H.height - .155), None), (H.ob["hair_locks"], "head", (0, 0, 0), None)] + getattr(H, "extra", []); H.KH = KH; return H
def friend(name="Pal"):
    """the best friend: blond, round glasses, blue shirt"""
    import mh; root = pr.empty(name=name + "Root"); sym = cast.sym
    V = mh.shape({"head/head-oval": .5, "head/head-scale-vert-incr": .45, "head/head-scale-depth-incr": .30, "head/head-scale-horiz-incr": .12, "nose/nose-scale-vert-incr": .15, "nose/nose-point-up": .2, **sym({("eyes", "eye-scale-incr"): .75, ("cheek", "cheek-volume-incr"): .15})}, sex="male", age=.245, muscle=.40, weight=.42, prop=.75, race=dict(caucasian=1.))
    def cl(pos, faces): r = cast.comp(pos, faces); z = {k: pos[r == k][:, 2].mean() for k in np.unique(r)}; top = max(z, key=z.get); return [0 if r[f[0]] == top else 1 for f in faces]
    def shoe(pos, faces): return [2 if pos[list(f), 2].min() > .085 else (0 if np.median(pos[list(f), 2]) > .031 else 1) for f in faces]
    b = mh.bw(V); z0 = b[:13380, 2].min(); HH = b[:13380, 2].max() - z0; T = "outfit_male_casualsuit04"
    mats = {T: ([cast.tee("#1D5FC4", stripe="#FFD54A", z=(HH * .700, HH * .716)), cast.denim(T + "_dye.jpg", T + "_normal.jpg", "#8A7A5C")], cl), "shoes_shoes05": ([plain("Shoe", "#E8E6E0", .45, coat=.15), plain("Sole", "#3A3A3C", .5), plain("Sock", "#F3F1EC", .85, .2)], shoe), "hair_short02": cast.cutout("hair_short02_dye.png", "#C79A4A", .45, .3, 1.5), "eyebrows_eyebrow001": cast.flat("Brow", "#8A6228"), "eyelashes_eyelashes01": cast.flat("Lash", "#3A2412"), "eyes_high-poly": cast.eyes("green"), "teeth_teeth_base": ([cast.tooth(), plain("Gum", "#B9545A", .4)], cast.gums), "tongue_tongue01": plain("Tongue", "#C9525A", .35)}
    SOL = {"eyebrows_eyebrow001": dict(img="eyebrows_eyebrow001.png", r=5, th=.35), "eyelashes_eyelashes01": dict(img="eyelashes_eyelashes01.png", r=8, th=.24, lift=.0005, upper=True)}
    H = human.Human(name.lower(), V, cast.skin("skin_young_caucasian_male.jpg", "#FFF3E8", blush="#FF9A84"), list(mats), mats, root, 1.045, face_gain=.86, solid=SOL); looks.blush(H, .4); looks.innermouth(H); H.hair = "hair_short02"; H.ob["hair_locks"] = looks.locks(H, name + "Hair", cast.hairm("#A57A34", "#DDB765"), seed=11, side=-1.)
    for m_ in H.ob[T].data.materials:                            # his seams are blue, not red
        if not m_.name.startswith("Tee"): continue
        for n_ in m_.node_tree.nodes:
            if n_.type == "MIX":
                for q in n_.inputs:
                    if q.type == "RGBA" and not q.is_linked:
                        v = q.default_value
                        if v[0] > .08 and v[1] < .04 and v[2] < .05: q.default_value = kit.rgb("#123E86")
    G = pr.empty(par=root, name="Glasses"); ey = {s: H.h[f"eye.{s}"] for s in "LR"}; mid = (ey["L"] + ey["R"]) / 2; fr = plain("Frame", "#1B1B1F", .35, .5); r = .027
    for s in "LR":
        c = ey[s] - mid; v, f = [], []; n, k = 28, 8
        for i in range(n):
            t = 2 * math.pi * i / n
            for j in range(k): u = 2 * math.pi * j / k; q = r + .0028 * math.cos(u); v.append((c[0] * 1.06 + q * math.cos(t), -.036 + .0028 * math.sin(u) + .06 * abs(c[0] * 1.06 + q * math.cos(t)) ** 1.0, q * .94 * math.sin(t)))
        f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)]; pr.mesh("Rim", v, f, fr, G); sg = 1 if c[0] > 0 else -1; pr.slab((sg * (abs(c[0]) * 1.06 + r + .006), .012, .004), (.0018, .042, .0022), fr, G, 0)
    pr.slab((0, -.035, .004), (.007, .002, .002), fr, G, 0); H.extra = [(G, "head", tuple(mid), None)]; return person(H, root)
def perform(H, beats, fix=None, blinks=(), seed=0., life=1., cloth_on=True, folder="cloth"):
    """beats = [(first picture, last picture, moves with pictures counted from 1 in this beat, place)], place(f) -> (location, turn in degrees) or a matrix.
    A person may jump between beats, so every beat ends under a whip or a wipe. fix(q, f) can put a hand on something."""
    names = sorted({n for b in beats for m in b[2] for n in m[2].get("face", {})}); H.used = set(names) | {"eyeBlinkLeft", "eyeBlinkRight"}
    for o, *_ in H.fixed: o.animation_data_clear()
    H.root.rotation_mode = "XYZ"; prev = None; H.Q = {}
    for i, (s, e, mv, place) in enumerate(beats):
        mv = [(m0, d, {**p, "face": {**{n: 0. for n in names}, **p.get("face", {})}}) for m0, d, p in mv]; _, Q = act.poses(mv, e - s + 1, [b - s + 1 for b in blinks if s <= b <= e], seed + i * 3.1, life)
        for f in range(s, e + 1):
            m = place(f)
            if not isinstance(m, Matrix): m = Matrix.LocRotScale(Vector(np.asarray(m[0], float).tolist()), Euler([rad(v) for v in m[1]]), None)
            l, r, _ = m.decompose(); prev = r.to_euler("XYZ", prev) if prev else r.to_euler("XYZ"); H.root.location, H.root.rotation_euler = l, prev; H.root.keyframe_insert("location", frame=f); H.root.keyframe_insert("rotation_euler", frame=f); H.M = m
            q = Q[f - s]; q = fix(q, f) if fix else q; H.Q[f] = q; H.apply(q, f)
            for o, bone, rest, turn in H.fixed: H.place(o, bone, rest, turn); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    hold(H.root)
    if cloth_on and a.get("cloth", "1") != "0": H.ob["cloth"] = cloth.dress(H, "outfit_male_casualsuit04", 0, range(1, NF + 1), os.path.join(CACHE, folder))
def local(H, p): return np.array(H.M.inverted() @ Vector(np.asarray(p, float).tolist()))          # a place in the world, seen from the person
def callout(H, q, k=1., gap=.062):
    """both hands around the mouth, like calling somebody from far away. The hands follow the head"""
    if k <= .01: return q
    q0 = {x: q[x] for x in ("hL", "hR", "fL", "fR", "mL", "mR", "eL", "eR", "gL", "gR")}; q = dict(q); D, X = H.solve(q); ch, hd = D["spine01"], D["head"]; eye = (H.h["eye.L"] + H.h["eye.R"]) / 2; mouth = eye + np.array([0, -.022, -.066])
    for sd, sg in (("L", 1), ("R", -1)):
        lo = lambda v: (lambda w: (float(w[0]) * sg, -float(w[1]), float(w[2])))(ch.T @ hd @ np.array(v, float)); q["f" + sd] = lo((sg * .10, -.62, .78)); q["m" + sd] = lo((-sg * .95, -.10, 0)); q["e" + sd] = (1, .1, -.45); q["g" + sd] = (.25, .25, .25, .25, .25, .0)
    D, X = H.solve(q); at = lambda sg: X["head"] + D["head"] @ (mouth + np.array([sg * gap, -.045, -.010]) - H.h["head"]); q = H.grab(H.grab(q, "L", at(1), .075), "R", at(-1), .075)
    return {**q, **{x: tuple(lerp(np.array(v, float), np.array(q[x], float), min(1., k)).tolist()) for x, v in q0.items()}}
def fit_light(*people, fill=.55, rim=1.5):
    al = [o for H in people for o in H.ob.values()]; looks.castlight(al, [o for H in people for k, o in H.ob.items() if k.split("_")[0] in ("body", "eyes", "teeth", "tongue", "eyebrows", "eyelashes")], fill=fill, rim=rim)


# ---------------------------------------------------------------- the sea of a shot: waves are plain functions, so everything can float on them
class Sea:
    def __init__(s, amp=1., rings=(), extra=None, seed=0.): s.amp, s.rings, s.extra, s.seed = amp, rings, extra, seed; s.key = (amp, rings, getattr(extra, "key", None), seed, NF)
    def z(s, x, y, f):
        t = f / 30 + s.seed; x, y = np.asarray(x, float), np.asarray(y, float); z = np.zeros(np.broadcast(x, y).shape)
        for h, l, d, p in sea.W: k = 2 * math.pi / l; w = math.sqrt(9.81 * k) * .8; z = z + s.amp * h * np.sin(k * (x * math.cos(rad(d)) + y * math.sin(rad(d))) - w * t + p)
        if s.amp > 1.6:                                          # a storm has long swells too
            for h, l, d, p in ((.16, 17., 8, .3), (.10, 11., -22, 2.)): k = 2 * math.pi / l; z = z + s.amp * h * np.sin(k * (x * math.cos(rad(d)) + y * math.sin(rad(d))) - math.sqrt(9.81 * k) * .8 * t + p)
        for f0, h, cx, cy in s.rings:
            q = (f - f0) / 30; r = np.hypot(x - cx, y - cy)
            if q > 0: fr = 1.9 * q; z = z + h * np.exp(-((r - fr) / (.35 + .35 * q)) ** 2) * math.exp(-q * .9) * np.cos((r - fr) * 2 * math.pi / .75) * np.minimum(1, r / .25)
        return z + (s.extra(x, y, f) if s.extra else 0.)
    def n(s, x, y, f, e=.05): dx = (s.z(x + e, y, f) - s.z(x - e, y, f)) / (2 * e); dy = (s.z(x, y + e, f) - s.z(x, y - e, f)) / (2 * e); n = np.stack([-dx, -dy, np.ones_like(dx)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
    def sheet(s, name="Sea", c=(0, 0), r0=.10, r1=16, n1=118, level=0., cut=None, S=168, mat=None, frames=None):
        """round sheet around c, fine in the middle, coarse at the horizon. cut(x, y) -> True leaves a hole"""
        Rr = np.concatenate([[0.], np.geomspace(r0, r1, n1), np.geomspace(r1 * 1.1, 900, 40)]); th = np.arange(S) * 2 * math.pi / S; x = np.r_[0, np.outer(Rr[1:], np.cos(th)).ravel()] + c[0]; y = np.r_[0, np.outer(Rr[1:], np.sin(th)).ravel()] + c[1]; far = np.clip(1.25 - np.hypot(x - c[0], y - c[1]) / 90, 0 if s.amp < 1.6 else .35, 1)
        fc = np.array([(0, 1 + i, 1 + (i + 1) % S, 1 + (i + 1) % S) for i in range(S)] + [(1 + r * S + i, 1 + (r + 1) * S + i, 1 + (r + 1) * S + (i + 1) % S, 1 + r * S + (i + 1) % S) for r in range(len(Rr) - 2) for i in range(S)])
        if cut is not None: hit = cut(x, y); fc = fc[~hit[fc].all(1)]
        fc = [tuple(q[:3]) if q[2] == q[3] else tuple(q) for q in fc.tolist()]; tag = hashlib.sha1(repr((s.key, c, r0, r1, n1, level, S)).encode()).hexdigest()[:10]; p = os.path.join(CACHE, f"{name}_{a.get('name', 'shot')}_{tag}.pc2")
        if not os.path.exists(p):
            for q in os.listdir(CACHE):
                if q.startswith(f"{name}_{a.get('name', 'shot')}_") and q.endswith(".pc2"): os.remove(os.path.join(CACHE, q))
            sea.pc2(p, np.stack([np.stack([x, y, s.z(x, y, k) * far + level], 1) for k in range(1, NF + 1)]).astype("f4"))
        o = pr.mesh(name, np.stack([x, y, 0 * x], 1), fc, mat or pr.sea_mat()); pr.cache_mod(o, p); o.visible_shadow = False; s.ob = o; return o
def rings(ob, hits, last=None):
    """foam that spreads after a splash: hits = up to two of (picture, start radius, speed, strength)"""
    nt = ob.data.materials[0].node_tree
    for k, (f0, r0, sp, s0) in zip("12", hits):
        r_, s_ = nt.nodes["ringR" + k].outputs[0], nt.nodes["ringS" + k].outputs[0]
        for f in range(1, NF + 1, 3): q = max(0, f - f0) / 30; r_.default_value = r0 + sp * 1.6 * (1 - math.exp(-.8 * q)); s_.default_value = s0 * math.exp(-.95 * q) if f >= f0 else 0.; r_.keyframe_insert("default_value", frame=f); s_.keyframe_insert("default_value", frame=f)
def clockwork(mats, speed=.6):
    """lets the ripples and light patterns inside materials run"""
    for m in mats:
        n = m.node_tree.nodes.get("time")
        if n is None: continue
        t = n.outputs[0]
        for f, v in ((1, 0.), (NF, NF / 30 * speed)): t.default_value = v; t.keyframe_insert("default_value", frame=f)
        for c in kit._fcurves(m.node_tree):
            if '"time"' in c.data_path:
                for k in c.keyframe_points: k.interpolation = "LINEAR"


# ---------------------------------------------------------------- splashes anywhere: rings and columns of water
SPM = None
def water_mat():
    global SPM
    if SPM is None: SPM = plain("SplashWater", "#D9F4FF", .10, .6); b = next(n for n in SPM.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); lw = SPM.node_tree.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .45; cl = mix(SPM.node_tree, lw.outputs["Facing"], "#A9DDF2", "#F6FCFF"); SPM.node_tree.links.new(cl, b.inputs["Base Color"]); SPM.node_tree.links.new(cl, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22
    return SPM
def crown(n, f0, c, r0, out_, up_, size, late=5., lobes=.30, seed=1, arc=(0, 2 * math.pi)):
    """a ring of water thrown up and out"""
    r = np.random.default_rng(seed); th = r.uniform(*arc, n); lob = 1 + lobes * np.sin(th * 6 + r.uniform(0, 6)) + lobes * .6 * np.sin(th * 13 + 1.3); k = r.beta(1.2, 1.1, n); q = r0 * (1 + r.normal(0, .06, n)); up = lerp(up_[0], up_[1], k) * lob; ou = lerp(out_[0], out_[1], r.uniform(0, 1, n))
    return np.stack([f0 + r.uniform(0, late, n), c[0] + q * np.cos(th), c[1] + q * np.sin(th), np.full(n, c[2]), ou * np.cos(th) + r.normal(0, .1, n), ou * np.sin(th) + r.normal(0, .1, n), up, r.uniform(*size, n)], 1)
def jet(n, f0, f1, p, v, size, spread=.25, seed=2, r0=.03):
    """water sprayed from one place for a while; p and v may be functions of the picture"""
    r = np.random.default_rng(seed); t = r.uniform(f0, f1, n); P = np.array([p(q) if callable(p) else p for q in t], float) + r.normal(0, r0, (n, 3)); V = np.array([v(q) if callable(v) else v for q in t], float); return np.c_[t, P, V + r.normal(0, spread, (n, 3)), r.uniform(*size, n)]
def water(name, sheets, drops, floor=None, life=(.72, 1.6), voxel=.021, stop=None, g=9.81, drag=.55):
    """sheets = drops that melt together into threads, drops = single flying drops. floor(x, y, f) -> height where they vanish; stop(P, f) -> True where something solid ends them"""
    lag, thick = np.array([0., .010, .021, .034, .049]), np.array([1., .92, .78, .60, .42]); out = []
    def fl(L, lf):
        for f in range(1, NF + 1):
            q = (f - L[:, 0]) / 30; dr = np.exp(-drag * np.maximum(q, 0)); p = L[:, 1:3] + L[:, 4:6] * ((1 - dr) / drag)[:, None]; z = L[:, 3] + L[:, 6] * q - .5 * g * q * q; P = np.c_[p, z]; live = (q > 0) & (q < lf)
            if floor is not None: live &= z > floor(p[:, 0], p[:, 1], f) - .04
            if stop is not None: live &= ~stop(P, f)
            yield f, q, P, np.c_[L[:, 4:6] * dr[:, None], L[:, 6] - g * q], live
    if len(sheets):
        L = np.concatenate(sheets); n = len(L); X = np.zeros((NF, n * 10, 3), "f4")
        for f, q, P, v, live in fl(L, life[0]):
            rd = np.where(live, L[:, 7] * np.clip(q * 12 + .4, 0, 1) * np.clip(1.15 - q / (life[0] * .86), 0, 1), 0.); P = np.where(live[:, None], P, (0, 0, -60.)); A = (P[:, None] - v[:, None] * lag[None, :, None]).reshape(-1, 3); Q = (rd[:, None] * thick[None]).ravel(); X[f - 1, 0::2] = A; X[f - 1, 1::2] = A + np.c_[Q, np.zeros((n * 5, 2))]
        out.append(pr.fluid(pr.cached(f"{name}S_{a.get('name', 'shot')}", X, CACHE, sea), X.shape[1] // 2, water_mat(), voxel))
    if len(drops):
        L = np.concatenate(drops); n = len(L); X = np.zeros((NF, n * 3, 3), "f4"); rd = L[:, 7]
        for f, q, P, v, live in fl(L, life[1]): sp = np.linalg.norm(v, axis=1); fw = v / np.maximum(sp, .01)[:, None]; up = np.cross(fw, np.c_[np.sin(rd * 900), np.cos(rd * 900), np.zeros(n)]); up /= np.maximum(np.linalg.norm(up, axis=1), .01)[:, None]; X[f - 1] = sea.triads(P, fw, up, np.where(live, rd * (2 + .24 * np.minimum(sp, 12)), 0.), np.zeros(n))
        out.append(pr.scatter(pr.cached(f"{name}D_{a.get('name', 'shot')}", X, CACHE, sea), dropcol(), n))
    return out
_D = {}
def dropcol():
    if "drop" not in _D: _D["drop"] = pr.drop_col(water_mat())
    return _D["drop"]
def duckcol():
    if "duck" not in _D: _D["duck"] = pr.duck(pr.duck_mats())
    return _D["duck"]
def oneduck(par=None, size=.150, lod=0):
    """a single duck as its own object"""
    d = pr.link(bpy.data.objects.new("OneDuck", duckcol().objects[f"Duck{lod}"].data), par); d.scale = [size] * 3; return d
def flock(name, X): return pr.scatter(pr.cached(f"{name}_{a.get('name', 'shot')}", X, CACHE, sea), duckcol(), X.shape[1] // 3)
def frame3(fw, up):
    """forward and up, made square"""
    up = up / np.linalg.norm(up, axis=-1, keepdims=True); fw = fw - up * (fw * up).sum(-1, keepdims=True); return fw / np.maximum(np.linalg.norm(fw, axis=-1, keepdims=True), 1e-6), up


# ---------------------------------------------------------------- light
SUN = (-2.9, -3.9, 5.2)
def sun(energy=3.6, color=(1., .94, .83), direction=SUN, name="Sun", angle=.3):
    d = bpy.data.lights.new(name, "SUN"); d.angle = rad(angle); d.energy = energy; d.color = color; o = pr.link(bpy.data.objects.new(name, d)); o.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    if hasattr(d, "use_shadow_jitter"): d.use_shadow_jitter = False
    return o
def lamp(loc, energy, color="#FFC477", size=.10, par=None, name="Lamp"):
    d = bpy.data.lights.new(name, "POINT"); d.energy = energy; d.color = kit.rgb(color)[:3]; d.shadow_soft_size = size; o = pr.link(bpy.data.objects.new(name, d), par); o.location = loc
    if hasattr(d, "use_shadow_jitter"): d.use_shadow_jitter = False
    return o
def sky(horizon="#D3E9FB", zenith="#3C93EE", sundir=SUN, k=.85, **kw): ns["sky_real"](horizon, zenith, sundir, amb_k=k, **kw); return [n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"][-1]
def wrap_up(haze=.55, haze_color="#CDE4F8", start=16., depth=260., bloom=.12, wet=None):
    """render settings, soft bounce light, distance haze. wet = [(picture, how much under water 0..1), ...] when the camera dives"""
    ee = sc.eevee; ee.use_raytracing = a.get("rt", "1") == "1"
    for k_, v_ in (("ray_tracing_method", "SCREEN"), ("use_fast_gi", True), ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_distance", 0.), ("fast_gi_ray_count", 2), ("fast_gi_step_count", 8), ("fast_gi_resolution", "2"), ("shadow_pool_size", "1024")):
        try: setattr(ee, k_, v_)
        except Exception as ex: print("KIT note:", k_, ex)
    sb.finish(bloom=bloom, vignette=0, grain=0, haze=haze, haze_color=haze_color, haze_start=start, haze_depth=depth); tick("scene ready")
