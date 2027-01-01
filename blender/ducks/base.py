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
        e, q = rot(f); human.EXTRA.setdefault("cam", {})[f] = (e, [list(q @ Vector(v)) for v in ((0, 0, -1), (1, 0, 0), (0, 1, 0))], th * asp, th); q = q if prev is None or q.dot(prev) > 0 else -q; prev = q; cam.location, cam.rotation_quaternion = e, q; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    hold(cam); CAM.update(ob=cam, at=at, axes=lambda f: (lambda e, q: (e, *(np.array(q @ Vector(v)) for v in ((0, 0, -1), (1, 0, 0), (0, 1, 0))), th * asp, th))(*rot(f))); return cam


# ---------------------------------------------------------------- people
WETK = {"Skin": (.46, .34), "Tee": (.84, .55), "Denim": (.85, .6), "HairLock": (.62, .30)}
def dampen(H, wet):
    for o in H.ob.values():
        for m in o.data.materials:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None); k = m.name.split(".")[0]
            if b and k in WETK: setp(b, Roughness=lerp(*WETK[k], wet), Specular_IOR_Level=lerp(.35, .5, wet))
def sneakers(H, up, cap, tab, sole, line):
    """worn canvas shoes instead of one flat colour: rubber toe cap, heel tab, stitched seams, elastic at the sides, weave, scuffs, and dirt above the sole"""
    o = H.ob["shoes_shoes05"]; me = o.data; P = np.zeros(len(me.vertices) * 3, "f4"); me.attributes["rest"].data.foreach_get("vector", P); P = P.reshape(-1, 3); mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get("material_index", mi); k = np.zeros(len(P), bool)
    for f in me.polygons:
        if mi[f.index] < 2: k[list(f.vertices)] = True
    Q = P[k & (P[:, 0] > 0)]; lo, hi = Q.min(0), Q.max(0); cx, hw = (lo[0] + hi[0]) / 2, (hi[0] - lo[0]) / 2
    def base(name):
        m, nt, b = nodes(name); L = nt.links.new; co = cast.rest(nt); s = nt.nodes.new("ShaderNodeSeparateXYZ"); L(co, s.inputs[0]); M = lambda op, p, q=None, r=None: (lambda n: (setattr(n, "operation", op), [L(v, n.inputs[i]) if hasattr(v, "is_linked") else setattr(n.inputs[i], "default_value", v) for i, v in enumerate((p, q, r)) if v is not None], n.outputs[0])[-1])(nt.nodes.new("ShaderNodeMath"))
        return m, nt, b, co, M, rng(nt, s.outputs[1], float(lo[1]), float(hi[1])), M("DIVIDE", M("SUBTRACT", M("ABSOLUTE", s.outputs[0]), float(cx)), float(hw)), rng(nt, s.outputs[2], float(lo[2]), float(hi[2]))
    m, nt, b, co, M, u, w, h = base("ShoeUpper"); toe = M("ADD", u, M("MULTIPLY", M("MULTIPLY", w, w), .10)); near = lambda v, at, wd: rng(nt, M("ABSOLUTE", M("SUBTRACT", v, at)), wd * .55, wd, 1., 0.); dash = M("GREATER_THAN", M("SINE", M("MULTIPLY", w, 46.)), -.25)
    side = M("MULTIPLY", M("MULTIPLY", near(u, .50, .085), rng(nt, M("ABSOLUTE", w), .42, .46)), rng(nt, h, .40, .44)); c = mix(nt, side, up, line); c = mix(nt, M("MULTIPLY", side, M("GREATER_THAN", M("SINE", M("MULTIPLY", u, 620.)), .1)), c, "#6B6B70"); c = mix(nt, rng(nt, u, .855, .86), c, tab); c = mix(nt, rng(nt, toe, .272, .276, 1., 0.), c, cap)
    seams = M("MAXIMUM", M("MAXIMUM", near(toe, .278, .008), near(u, .855, .008)), M("MULTIPLY", near(u, .855, .0), 0.)); c = mix(nt, M("MULTIPLY", seams, .75), c, line); st = M("MULTIPLY", M("MAXIMUM", near(toe, .305, .007), near(u, .83, .007)), dash); c = mix(nt, M("MULTIPLY", st, .85), c, "#FBF7EC")
    d1, d2 = noise(nt, co, 34, 5, .65), noise(nt, co, 120, 3, .6); c = mix(nt, rng(nt, d1, .35, .75, 0., .30), c, mix(nt, .5, up, "#5A4A34")); c = mix(nt, M("MULTIPLY", rng(nt, M("ADD", h, M("MULTIPLY", d1, .30)), .18, .46, .75, 0.), rng(nt, d2, .30, .60)), c, "#6A5C48"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.72, Specular_IOR_Level=.3, Sheen_Weight=.12); nt.links.new(rng(nt, toe, .272, .276, .38, .76), b.inputs["Roughness"])
    weave = M("MULTIPLY", M("ADD", M("SINE", M("MULTIPLY", u, 900.)), M("SINE", M("MULTIPLY", w, 420.))), .10); bump(nt, b, M("SUBTRACT", M("ADD", weave, M("MULTIPLY", d2, .5)), M("MULTIPLY", M("MAXIMUM", seams, st), 1.6)), .35, .0016); o.data.materials[0] = m
    m, nt, b, co, M, u, w, h = base("ShoeSole"); d1 = noise(nt, co, 40, 5, .65); c = mix(nt, rng(nt, M("ABSOLUTE", M("SUBTRACT", h, .20)), .010, .018, .85, 0.), sole, line); c = mix(nt, rng(nt, d1, .42, .70, 0., .60), c, "#75685A"); c = mix(nt, rng(nt, h, .02, .09, .55, 0.), c, "#3B352E"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.6, Specular_IOR_Level=.35); bump(nt, b, M("ADD", M("SINE", M("MULTIPLY", u, 260.)), d1), .20, .001); o.data.materials[1] = m; return H
def boy(wet=1., name="Kid"):
    """the hero: red shirt with a white band. Returns the person, his root empty and what sits on his head"""
    root = pr.empty(name=name + "Root"); cast.TEE = "#A8141C"; H = sneakers(cast.kid(root), "#EFB814", "#F1EBDC", "#D89A0C", "#EFE9DB", "#6E4A06"); looks.blush(H, .5); looks.innermouth(H); H.hair = "hair_short02"; dark = wet > .5; H.ob["hair_locks"] = looks.locks(H, name + "Hair", cast.hairm("#2A150A" if dark else "#41230F", "#7A4A22" if dark else "#A2662F")); dampen(H, wet); return person(H, root)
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
    H = human.Human(name.lower(), V, cast.skin("skin_young_caucasian_male.jpg", "#FFF3E8", blush="#FF9A84"), list(mats), mats, root, 1.045, face_gain=.86, solid=SOL); sneakers(H, "#C9CBCB", "#E9E5DA", "#2C5FA8", "#E3DED1", "#3A3F49"); looks.blush(H, .4); looks.innermouth(H); H.hair = "hair_short02"; H.ob["hair_locks"] = looks.locks(H, name + "Hair", cast.hairm("#A57A34", "#DDB765"), seed=11, side=-1.)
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
HIP = (.30, -.05, -.42)                                              # a pose that says this for a hand means: hand on the hip
def hiphand(H, q, sd):
    """the fist really rests on the hip bone: knuckles against the side of the trousers, thumb up, elbow out"""
    sg = 1 if sd == "L" else -1; h = H.h; z = h["upperleg01.L"][2] + .062 * H.height
    if not hasattr(H, "waist"): v = H.toblend(H.V[:13380]); k = (np.abs(v[:, 2] - z) < .02) & (np.abs(v[:, 0]) < .14 * H.height); H.waist = float(np.abs(v[k, 0]).max()) + .014; H.waisty = float((v[k, 1].min() + v[k, 1].max()) / 2)
    q = dict(q); q["f" + sd], q["m" + sd], q["e" + sd], q["g" + sd] = (-.86, .30, -.42), (-.10, -.85, -.35), (1, -.62, .10), human.HAND["fist"]; D, X = H.solve(q)
    return H.grab(q, sd, X["root"] + D["root"] @ (np.array([sg * H.waist, H.waisty - .02, z]) - h["root"]), .082)
SPOTS = {HIP: hiphand}                                                # hand values that stand for a real place: the hand is put there
def perform(H, beats, fix=None, blinks=(), seed=0., life=1., cloth_on=True, folder="cloth"):
    """beats = [(first picture, last picture, moves with pictures counted from 1 in this beat, place)], place(f) -> (location, turn in degrees) or a matrix.
    A person may jump between beats, so every beat ends under a whip or a wipe. fix(q, f) can put a hand on something."""
    names = sorted({n for b in beats for m in b[2] for n in m[2].get("face", {})}); H.used = set(names) | {"eyeBlinkLeft", "eyeBlinkRight"}
    for o, *_ in H.fixed: o.animation_data_clear()
    H.root.rotation_mode = "XYZ"; prev = None; H.Q = {}; human.EXTRA.setdefault("beats", {})[H.name] = [(b[0], b[1]) for b in beats]
    for i, (s, e, mv, place) in enumerate(beats):
        for sd in "LR": mv = [(m0, d, SPOTS.get(tuple(p.get("h" + sd, ())), lambda H_, p_, s_: p_)(H, p, sd)) for m0, d, p in mv]
        mv = [(m0, d, {**p, "face": {**{n: 0. for n in names}, **p.get("face", {})}}) for m0, d, p in mv]; _, Q = act.poses(mv, e - s + 1, [b - s + 1 for b in blinks if s <= b <= e], seed + i * 3.1, life)
        mat = lambda m: m if isinstance(m, Matrix) else Matrix.LocRotScale(Vector(np.asarray(m[0], float).tolist()), Euler([rad(v) for v in m[1]]), None); W_ = [mat(place(f)) for f in range(s, e + 1)]
        if fix:
            for f in range(s, e + 1): H.M = W_[f - s]; Q[f - s] = fix(Q[f - s], f)
        if a.get("settle", "1") == "1": Q = H.settle(Q, keep={sd: [f - s for f in getattr(H, "holds", {}).get(sd, ())] for sd in "LR"}); print("KIT arms put right in pictures", {sd: len(v) for sd, v in H.fixed_.items()}, "of", len(Q))
        for f in range(s, e + 1):
            m = W_[f - s]
            l, r, _ = m.decompose(); prev = r.to_euler("XYZ", prev) if prev else r.to_euler("XYZ"); H.root.location, H.root.rotation_euler = l, prev; H.root.keyframe_insert("location", frame=f); H.root.keyframe_insert("rotation_euler", frame=f); H.M = m
            q = Q[f - s]; H.Q[f] = q; H.apply(q, f)
            for o, bone, rest, turn in H.fixed: H.place(o, bone, rest, turn); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    hold(H.root)
    if cloth_on and a.get("cloth", "1") != "0": H.ob["cloth"] = cloth.dress(H, "outfit_male_casualsuit04", 0, range(1, NF + 1), os.path.join(CACHE, folder), starts=tuple(b[0] - 1 for b in beats[1:]), **getattr(H, "cloth_kw", {})); pants(H); over(H); lining(H)          # H.cloth_kw = dict(ease=.0105): more room, for fast turns where skin comes through the collar
def pants(H, deep=.013):
    """the trousers under the shirt go a little inwards, more the further they are under it: bending and big steps would push them through the cloth"""
    from mathutils.kdtree import KDTree
    sh = H.ob["cloth"].data; P = cloth.co(sh); dh = np.empty(len(P), "f4"); sh.attributes["dhem"].data.foreach_get("value", dh); t = KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P.tolist())]; t.balance(); me = H.ob["outfit_male_casualsuit04"].data; X = cloth.co(me); N = np.empty(len(X) * 3, "f4"); me.vertex_normals.foreach_get("vector", N); N = N.reshape(-1, 3); H.pants0 = X.copy(); H.under = np.zeros(len(X))
    for i, p in enumerate(X.tolist()):
        _, j, d = t.find(p)
        if d < .06: H.under[i] = dh[j]
    u = np.clip((H.under - .004) / .030, 0, 1); X = X - N * (deep * u * u * (3 - 2 * u))[:, None]; assert me.shape_keys is None; me.vertices.foreach_set("co", X.ravel()); me.update(); human.EXTRA.setdefault("people", []).append(H); print("KIT trousers under the shirt:", int((u > 0).sum()), "points")
def lining(H):
    """the inside of the shirt has no white band: with a lifted arm the camera looks into the sleeve, and there is no body in there to hide it"""
    o = H.ob["cloth"]; ms = o.data.materials; m = ms[0].copy(); q = m.node_tree.nodes.get("Stripe")
    if q is None: return
    for i in q.inputs:
        for l in list(i.links): m.node_tree.links.remove(l)
        i.default_value = 0.
    m.name = "TeeInside"; ms.append(m); o.modifiers["thick"].material_offset = len(ms) - 1
def over(H, gap=.0045, reach=.055):
    """the shirt lies on the trousers: wherever a thigh or the seat pushes up under the hem, the cloth is lifted out, and its neighbours go along softly"""
    import struct; from mathutils.bvhtree import BVHTree
    sh, tr = H.ob["cloth"], H.ob["outfit_male_casualsuit04"]; md = next(m for m in sh.modifiers if m.type == "MESH_CACHE"); path = md.filepath[:-4] + "_over1.pc2"
    if not os.path.exists(path):
        raw = open(md.filepath, "rb").read(); n, fr = struct.unpack("<i", raw[16:20])[0], struct.unpack("<i", raw[28:32])[0]; X = np.frombuffer(raw[32:], "<f4").reshape(fr, n, 3).copy(); dh = np.empty(n, "f4"); sh.data.attributes["dhem"].data.foreach_get("value", dh); low = np.nonzero(dh < .20)[0]; E = np.empty(len(sh.data.edges) * 2, int); sh.data.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); deg = np.bincount(E.ravel(), minlength=n)[:, None]; keep = sc.frame_current; worst, seen = [0, 0., 0], []
        mean = lambda D: np.stack([np.bincount(E[:, 0], D[E[:, 1], k], n) + np.bincount(E[:, 1], D[E[:, 0], k], n) for k in range(3)], 1) / deg
        for f in range(1, fr + 1):
            sc.frame_set(f); ev = tr.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); V = np.empty(len(m.vertices) * 3, "f4"); m.vertices.foreach_get("co", V); M = np.array(sh.matrix_world.inverted() @ ev.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; T = BVHTree.FromPolygons(V.tolist(), [q.vertices[:] for q in m.polygons]); ev.to_mesh_clear(); P = X[f - 1].astype(float); hit = 0
            for round_ in range(3):
                D = np.zeros((n, 3))
                for i in low.tolist():
                    l, no, _, d = T.find_nearest(P[i].tolist(), reach)
                    if l is None: continue
                    s = sum((P[i, k] - l[k]) * no[k] for k in range(3))
                    if s < gap: D[i] = [no[k] * (gap - s) for k in range(3)]; hit += s < -.001 and not round_; worst = max(worst, [round(-s * 1000), f, i]) if not round_ else worst
                if not D.any(): break
                for _ in range(3): A = mean(D); u, v = np.linalg.norm(D, axis=1), np.linalg.norm(A, axis=1) * .85; D = np.where((u < v)[:, None], A * .85, D)
                P += D
            X[f - 1] = P; worst[2] = 0; seen += [f] if hit > 2 else []
        sc.frame_set(keep); tmp = f"{path}.{os.getpid()}"; open(tmp, "wb").write(raw[:32] + X.astype("<f4").tobytes()); os.replace(tmp, path); print("KIT shirt lifted off the trousers, deepest (mm, picture)", worst[:2], "pictures:", " ".join(f"{g[0]}-{g[-1]}" for g in np.split(np.array(seen), np.nonzero(np.diff(seen) > 1)[0] + 1)) if seen else "none")
    md.filepath = path
def local(H, p): return np.array(H.M.inverted() @ Vector(np.asarray(p, float).tolist()))          # a place in the world, seen from the person
def handmix(H, q, sd, wrist, turn, curl, k):
    """k = 0: the hand of this pose, 1: this hand (place of the wrist, turn, fingers) exactly, in between: on the way there"""
    if k <= .001: return q
    w, r = H.handof(q, sd); k = min(1., k); return H.handat(q, sd, lerp(w, np.asarray(wrist, float), k), r @ human.partrot(r.T @ turn, k), lerp(np.array(q["g" + sd], float), np.array(curl, float), k))
def callout(H, q, k=1., gap=.072):
    """both hands make a funnel in front of the mouth, like calling somebody from far away: the heels beside the corners of the mouth, fingers forward, mouth and eyes free. The hands follow the head"""
    if k <= .01: return q
    D, X = H.solve(q); hd = D["head"]; eye = (H.h["eye.L"] + H.h["eye.R"]) / 2; mouth = eye + np.array([0, -.022, -.066]); q = dict(q)
    for sd, sg in (("L", 1), ("R", -1)):
        g = H.L[sd]; T = human.frame(hd @ np.array([sg * .10, -.55, .83]), hd @ np.array([-sg * .95, -.05, .35])) @ human.frame(g["f"], g["m"]).T; q["e" + sd] = tuple(lerp(np.array(q["e" + sd], float), np.array((.4, .1, -1.)), min(1., k)).tolist())
        q = handmix(H, q, sd, X["head"] + hd @ (mouth + np.array([sg * gap, -.052, -.026]) - H.h["head"]) - T @ g["f"] * .075 * H.scale, T, (.2, .08, .10, .12, .15, .05), k)
    return q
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
            if q > 0: b_ = max(1., h * 3.); fr = 1.9 * q * b_ ** .5; z = z + h * np.exp(-((r - fr) / ((.35 + .35 * q) * b_)) ** 2) * math.exp(-q * .9) * np.cos((r - fr) * 2 * math.pi / (.75 * b_)) * np.minimum(1, r / (.25 * b_))      # big hits make long waves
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
def attr(nt, n): q = nt.nodes.new("ShaderNodeAttribute"); q.attribute_name = n; return q.outputs["Fac"]
def water_mat(glow_=.20):
    """clear drops with a glint, and white ones full of air"""
    global SPM
    if SPM is None:
        SPM, nt, b = nodes("SplashWater"); wh = attr(nt, "wh"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; c = mix(nt, wh, mix(nt, lw.outputs["Facing"], "#B9D9E4", "#EEF7FA"), "#F1F6F8"); nt.links.new(c, b.inputs["Base Color"]); nt.links.new(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow_; nt.links.new(pr.mth(nt, "ADD", pr.mth(nt, "MULTIPLY", wh, .52), .06), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.75); fa_ = nt.nodes.new("ShaderNodeLayerWeight"); fa_.inputs[0].default_value = .5; nt.links.new(pr.mth(nt, "MULTIPLY", pr.mth(nt, "ADD", pr.mth(nt, "MULTIPLY", wh, .45), .42), rng(nt, fa_.outputs["Facing"], .10, .88, 1., 0.), clamp=True), b.inputs["Alpha"]); SPM.surface_render_method = "BLENDED"
    return SPM
def mist_mat(bright=.10, col="#B4C3CD"):
    """a cloud of drops too small to see: soft edge, torn inside, lit like a cloud and not like a ball"""
    m, nt, b = nodes(f"Mist{bright}"); L = nt.links.new; g = nt.nodes.new("ShaderNodeNewGeometry"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; soft = pr.mth(nt, "POWER", rng(nt, lw.outputs["Facing"], .0, .80, 1., 0.), 1.6); sp_ = nt.nodes.new("ShaderNodeSeparateXYZ"); L(g.outputs["Position"], sp_.inputs[0]); cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(pr.mth(nt, "ADD", sp_.outputs[0], pr.mth(nt, "MULTIPLY", sp_.outputs[1], .7)), cb.inputs[0]); L(pr.mth(nt, "SUBTRACT", sp_.outputs[2], pr.mth(nt, "MULTIPLY", sp_.outputs[1], .4)), cb.inputs[1]); sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.name = "MistScale"; L(cb.outputs[0], sc_.inputs[0]); im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(pr.SURF, "cloud.png"), check_existing=True); im.image.colorspace_settings.name = "Non-Color"; L(sc_.outputs[0], im.inputs[0]); n1 = im.outputs[0]; al = pr.mth(nt, "MULTIPLY", pr.mth(nt, "MULTIPLY", soft, rng(nt, n1, .36, .66)), attr(nt, "al"), clamp=True); b.inputs["Base Color"].default_value = kit.rgb(col); b.inputs["Emission Color"].default_value = kit.rgb(col); b.inputs["Emission Strength"].default_value = bright; setp(b, Roughness=1., Specular_IOR_Level=0.); L(al, b.inputs["Alpha"]); v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY_ADD"; L(g.outputs["Normal"], v.inputs[0]); v.inputs[1].default_value = (.35,) * 3; v.inputs[2].default_value = (-.35, -.45, .65); q = nt.nodes.new("ShaderNodeVectorMath"); q.operation = "NORMALIZE"; L(v.outputs[0], q.inputs[0]); L(q.outputs[0], b.inputs["Normal"]); m.surface_render_method = "BLENDED"; return m
def crown(n, f0, c, r0, out_, up_, size, late=5., lobes=.30, seed=1, arc=(0, 2 * math.pi), fingers=None):
    """a ring of water thrown up and out. It tears into fingers: many drops share one way and trail behind each other"""
    r = np.random.default_rng(seed); K = fingers or max(8, n // 45); T = r.uniform(*arc, K); lob = 1 + lobes * np.sin(T * 6 + r.uniform(0, 6)) + lobes * .6 * np.sin(T * 13 + 1.3); FU = lerp(up_[0], up_[1], r.beta(1.3, 1.2, K)) * lob; FO = lerp(out_[0], out_[1], r.uniform(0, 1, K)); FT = r.uniform(0, late, K) * .7; k = r.integers(0, K, n); u = r.beta(1.5, 1.1, n); loose = r.random(n) < .30; w = np.where(loose, .22, .035 + .05 * (1 - u)); th = T[k] + r.normal(0, 1, n) * w; q = r0 * (1 + r.normal(0, .06, n)); up = FU[k] * (.30 + .75 * u) + r.normal(0, .06, n) * up_[1]; ou = FO[k] * (.55 + .5 * u) + r.normal(0, .05, n) * out_[1]
    return np.stack([f0 + np.minimum(FT[k] + r.uniform(0, late * .3, n), late), c[0] + q * np.cos(th), c[1] + q * np.sin(th), np.full(n, c[2]), ou * np.cos(th), ou * np.sin(th), np.maximum(up, .1), size[0] + (size[1] - size[0]) * r.beta(1., 2.2, n)], 1)
def jet(n, f0, f1, p, v, size, spread=.25, seed=2, r0=.03):
    """water sprayed from one place for a while; p and v may be functions of the picture"""
    r = np.random.default_rng(seed); t = np.sort(r.uniform(f0, f1, n)); P = np.array([p(q) if callable(p) else p for q in t], float) + r.normal(0, r0, (n, 3)); V = np.array([v(q) if callable(v) else v for q in t], float); K = max(6, n // 25); k = np.minimum(((t - f0) / max(f1 - f0, .01) * K).astype(int), K - 1); pul = r.normal(0, spread * .75, (K, 3))[k]; return np.c_[t, P, V + pul + r.normal(0, spread * .55, (n, 3)), size[0] + (size[1] - size[0]) * r.beta(1., 2.2, n)]
def fall_(L, f, g, drag): q = (f - L[:, 0]) / 30; dr = np.exp(-drag * np.maximum(q, 0)); return q, np.c_[L[:, 1:3] + L[:, 4:6] * ((1 - dr) / drag)[:, None], L[:, 3] + L[:, 6] * q - .5 * g * q * q], np.c_[L[:, 4:6] * dr[:, None], L[:, 6] - g * q]
class Slots:
    """rows that live one after the other share the same points, so the files stay small"""
    def __init__(s, t, life): o = np.argsort(t); b = np.sort(t); s.o = o; s.n = max(1, int((np.searchsorted(b, b + life * 30 + 1.5) - np.arange(len(b))).max())); s.s = np.empty(len(t), int); s.s[o] = np.arange(len(t)) % s.n
def stream_pc2(name, n, fn):
    """writes the places of n points picture by picture; fn(f) -> n x 3"""
    import struct
    p = os.path.join(CACHE, f"{name}_{a.get('name', 'shot')}.pc2"); only = a.get("only")
    with open(p, "wb") as h:
        h.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, n, 1., 1., NF))
        for f in range(1, NF + 1): X = np.asarray(fn(f), "<f4"); X.tofile(h); x0 = X if f == 1 else x0
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", x0.ravel()); o = pr.link(bpy.data.objects.new(name, me)); pr.cache_mod(o, p); o.visible_shadow = False; return o
def water(name, sheets, drops, floor=None, life=(.72, 1.6), voxel=.021, stop=None, g=9.81, drag=.55, mist=None, streak=1., fat=1.):
    """flying water made of very many very small drops. sheets = heavy water: every row is a torn thread, drops = fine spray. floor(x, y, f) -> height where it vanishes;
    stop(P, f) -> True where something solid ends it. mist = (how many clouds, radius, density, brightness)"""
    out = []; FAR = np.array([0, 0, -900.])
    def alive(L, q, P, lf, f):
        live = (q > 0) & (q < lf)
        if floor is not None: live &= P[:, 2] > floor(P[:, 0], P[:, 1], f) - .04
        if stop is not None: live &= ~stop(P, f)
        return live
    for part, Ls, lf, K, lagm, k_ in (("S", sheets, life[0], 18, .036, (.07, .40)), ("D", drops, life[1], 5, .016, (.30, .80))):
        if not len(Ls): continue
        L = np.concatenate(Ls); n = len(L); S = Slots(L[:, 0], lf); r = np.random.default_rng(len(L)); rs = np.zeros(S.n * K, "f4"); size = np.median(L[:, 7])
        u = np.tile(np.linspace(0, 1, K), S.n); heavy = r.pareto(3.4, S.n * K) * .13 + k_[0]; rs = np.clip(heavy, k_[0], k_[1]) * size * (1.15 - .55 * u) * fat; white = np.clip(r.normal(.72 if part == "S" else .55, .28, S.n * K), 0, 1); lag = (np.linspace(0, 1, K)[None] + r.uniform(-.5, .5, (S.n, K)) / K) * lagm * streak; dirs = r.normal(0, 1, (S.n, K, 3)); scl = np.clip(L[:, 7] / size, .5, 2.2)
        def pts(f, L=L, S=S, K=K, lag=lag, dirs=dirs, lf=lf, size=size, scl=scl):
            q, P, v = fall_(L, f, g, drag); ix = np.nonzero(alive(L, q, P, lf, f))[0]; X = np.tile(FAR, (S.n * K, 1)); s = S.s[ix]; w = size * scl[ix] * (.45 + 2.6 * q[ix]) * np.clip(q[ix] * 14, .3, 1); Y = P[ix][:, None] - v[ix][:, None] * lag[s][..., None] + dirs[s] * w[:, None, None] * .55; X.reshape(S.n, K, 3)[s] = Y; return X
        o = stream_pc2(name + part, S.n * K, pts); pr.spray(o, rs, white, water_mat()); out.append(o)
    if mist:
        n, (r0, r1), dens, br = mist; L = np.concatenate(sheets if len(sheets) else drops); r = np.random.default_rng(5); L = L[np.sort(r.choice(len(L), min(n, len(L)), False))].copy(); L[:, 4:7] *= r.uniform(.45, .95, (len(L), 1)); lf = life[1] * 1.1; S = Slots(L[:, 0], lf); R0 = r.uniform(r0, r1, len(L))
        def clouds(f):
            q, P, v = fall_(L, f, g * .55, drag + 1.2); live = (q > 0) & (q < lf); live &= True if floor is None else P[:, 2] > floor(P[:, 0], P[:, 1], f) - R0 * .3; X = np.tile(FAR, (S.n * 3, 1)).reshape(S.n, 3, 3); ix = np.nonzero(live)[0]; Y = np.repeat(P[ix][:, None], 3, 1); Y[:, 1, 0] += R0[ix] * (.35 + 1.1 * np.sqrt(np.clip(q[ix], 0, None))); Y[:, 2, 0] += dens * np.clip(q[ix] * 9, 0, 1) * np.clip(1 - q[ix] / lf, 0, 1) ** 1.3; X[S.s[ix]] = Y; return X.reshape(-1, 3)
        o = stream_pc2(name + "M", S.n * 3, clouds); m = mist_mat(br); m.node_tree.nodes["MistScale"].inputs[3].default_value = .16 / r1; pr.puffs(o, S.n, m); out.append(o)
    return out
def stream(name, f0, f1, p, v, r0, r1, life, stop=None, g=9.81, wild=.35, seed=1, rings_=54, seg=20, speed=9., dead=None):
    """a hard jet out of a hole: one rope of water, round and smooth where it leaves, torn further out. p = place, v(f) = speed it leaves with, stop(P, f) as in water().
    dead(e, s) -> True where water that left at picture e and is s seconds old was already stopped on its way: it never comes out again behind whatever stopped it"""
    s = np.linspace(0, 1, rings_) ** 1.15 * life; th = np.arange(seg) * 2 * math.pi / seg; r = np.random.default_rng(seed); A = [(r.integers(1, 5), r.uniform(18, 60), r.uniform(0, 6.28), r.uniform(.5, 1)) for _ in range(9)]; p = np.array(p, float)
    def pts(f):
        t = np.maximum(f / 30 - s, 0); on = (f / 30 - s > f0 / 30) & (f / 30 - s < f1 / 30); V = np.array([v(q * 30) for q in t]); C = p + V * s[:, None] - np.array([0, 0, .5 * g]) * (s ** 2)[:, None]; D = V - np.array([0, 0, g]) * s[:, None]; D /= np.linalg.norm(D, axis=1, keepdims=True); X_ = np.cross(D, (0, 0, 1.)); X_ /= np.linalg.norm(X_, axis=1, keepdims=True); Z_ = np.cross(X_, D); k = s / life; R_ = r0 + (r1 - r0) * k; lum = sum(w * np.sin(m * th[None] + o * t[:, None] + ph) for m, o, ph, w in A) / 4.; Q = R_[:, None] * (1 + lum * (wild * (.25 + 1.6 * k))[:, None]); side = np.cumsum(np.sin(t * 47) * .004 * k + np.sin(t * 83 + 1) * .003 * k)
        if stop is not None: bad = stop(C, f); on &= ~(np.cumsum(bad) > 1)
        if dead is not None and on.any():
            on &= ~dead(f - 30 * s, s); e = np.nonzero(np.diff(np.r_[0, on.astype(int), 0]))[0]
            for i, j in zip(e[::2], e[1::2]): on[i:j] = j - i > 4 or (i == 0 and j > 1)          # a scrap of rope looks like paper: it has already broken up into drops
        Q = np.where(on[:, None], np.maximum(Q, .002), 0.); X = C[:, None] + X_[:, None] * (Q * np.cos(th))[..., None] + Z_[:, None] * (Q * np.sin(th) + side[:, None])[..., None]; last = np.nonzero(on)[0]
        if len(last): X[:last[0]] = X[last[0]].mean(0); X[last[-1] + 1:] = X[last[-1]].mean(0)
        return X.reshape(-1, 3) if len(last) else np.tile([0, 0, -900.], (rings_ * seg, 1))
    import struct; path_ = os.path.join(CACHE, f"{name}_{a.get('name', 'shot')}.pc2")
    with open(path_, "wb") as h:
        h.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, rings_ * seg, 1., 1., NF)); [np.asarray(pts(f), "<f4").tofile(h) for f in range(1, NF + 1)]
    m, nt, b = nodes("Stream" + name); L = nt.links.new; ti = pr.val(nt, 0., "time"); cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(attr(nt, "ang"), cb.inputs[0]); L(pr.mth(nt, "MULTIPLY", pr.mth(nt, "SUBTRACT", attr(nt, "age"), ti), speed * .55), cb.inputs[1]); st = noise(nt, cb.outputs[0], 1.6, 5, .66, (2.2, 1., 1.)); k = attr(nt, "far"); w = rng(nt, pr.mth(nt, "ADD", st, pr.mth(nt, "MULTIPLY", k, .30)), .44, .66); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .45; c = mix(nt, w, mix(nt, lw.outputs["Facing"], "#3E94AE", "#BFE5F0"), "#EEF5F8"); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16; L(rng(nt, w, 0, 1, .05, .5), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.8); L(pr.mth(nt, "MAXIMUM", rng(nt, w, 0, 1, .55, .97), lw.outputs["Facing"], clamp=True), b.inputs["Alpha"]); bump(nt, b, st, .6, .02); m.surface_render_method = "DITHERED"
    F_ = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rings_ - 1) for j in range(seg)]; o = pr.mesh(name, np.zeros((rings_ * seg, 3)), F_, m); pr.cache_mod(o, path_); o.visible_shadow = False
    for n_, v_ in (("ang", np.tile(np.sin(th) * 1.0 + np.cos(th) * .7, rings_)), ("age", np.repeat(s, seg)), ("far", np.repeat(s / life, seg))): o.data.attributes.new(n_, "FLOAT", "POINT").data.foreach_set("value", v_.astype("f4"))
    clockwork([m], 1.); return o
def waterline(parts, place, sea_, mid, f0, f1, K=96):
    """where a body meets the water. parts = [(points in the body's own space, edges, move(f) or None)], place(f) = its 4x4 place, mid(f) = a point inside the outline.
    returns R[picture, K] = how far from mid the skin is, in K directions"""
    R = np.zeros((NF + 1, K)); th = np.arange(K) * 2 * math.pi / K
    for f in range(f0, f1 + 1):
        m = np.array(place(f)); c = mid(f); Q = []
        for V, E_, mv in parts:
            P = V if mv is None else mv(f, V); P = P @ m[:3, :3].T + m[:3, 3]; h = P[:, 2] - sea_.z(P[:, 0], P[:, 1], f); i, j = E_.T; k = h[i] * h[j] < 0; t = (h[i] / np.where(h[i] == h[j], 1, h[i] - h[j]))[k][:, None]; Q.append((P[i[k]] + (P[j[k]] - P[i[k]]) * t)[:, :2] - c)
        Q = np.concatenate(Q); b = np.round(np.arctan2(Q[:, 1], Q[:, 0]) * K / 2 / math.pi).astype(int) % K; r = np.zeros(K); np.maximum.at(r, b, np.hypot(*Q.T)); ok = r > .02
        if ok.sum() < 8: R[f] = R[f - 1]; continue
        r = np.interp(np.arange(K), np.r_[np.nonzero(ok)[0] - K, np.nonzero(ok)[0], np.nonzero(ok)[0] + K], np.tile(r[ok], 3)); w = np.exp(-(np.arange(-5, 6) / 1.8) ** 2); R[f] = np.convolve(np.r_[r[-5:], r, r[:5]], w / w.sum(), "valid")
    for _ in range(2): R[f0 + 1:f1] = (R[f0:f1 - 1] + 2 * R[f0 + 1:f1] + R[f0 + 2:f1 + 1]) / 4
    return R
def collar(name, sea_, mid, R, f0, f1, amount=lambda f: 1., up=.035):
    """foam and a little swell of water right around a body that stands in the sea (R from waterline). Without it big things look pasted on, or as if they hover"""
    off = np.array([-.08, -.03, 0., .02, .045, .08, .13, .20, .30, .42]); K = R.shape[1]; M = len(off); th = np.arange(K) * 2 * math.pi / K; d = np.stack([np.cos(th), np.sin(th)], 1); X = np.zeros((NF, K * M, 3), "f4"); X[..., 2] = -40
    for f in range(f0, f1 + 1): P = (np.array(mid(f))[None, None] + d[None] * np.maximum(R[f][None] + off[:, None], .01)[..., None]).reshape(-1, 2); X[f - 1] = np.c_[P, sea_.z(P[:, 0], P[:, 1], f) + .012 + up * np.repeat(np.exp(-((off - .01) / .055) ** 2), K)]
    m, nt, b = nodes("Collar" + name); L = nt.links.new; ti = pr.val(nt, 0., "time"); pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]; o_ = attr(nt, "off"); am = pr.val(nt, 0., "amount")
    def lace(sc_, off_, go): q = nt.nodes.new("ShaderNodeCombineXYZ"); L(pr.mth(nt, "ADD", pr.mth(nt, "MULTIPLY", ti, go), off_), q.inputs[0]); L(pr.mth(nt, "ADD", pr.mth(nt, "MULTIPLY", ti, -.6 * go), off_ * .6), q.inputs[1]); v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY_ADD"; L(pos, v.inputs[0]); v.inputs[1].default_value = (sc_, sc_, 0); L(q.outputs[0], v.inputs[2]); im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(pr.SURF, "foam.png"), check_existing=True); im.image.colorspace_settings.name = "Non-Color"; L(v.outputs[0], im.inputs[0]); q = nt.nodes.new("ShaderNodeSeparateColor"); L(im.outputs[0], q.inputs[0]); return q.outputs[0]
    tex = pr.mth(nt, "ADD", pr.mth(nt, "MULTIPLY", lace(.62, .1, .020), .5), pr.mth(nt, "MULTIPLY", lace(1.7, .43, -.035), .5)); core = pr.mth(nt, "MULTIPLY", rng(nt, o_, .012, .060, .92, 0.), rng(nt, tex, .15, .55, .35, 1.)); lev = pr.mth(nt, "SUBTRACT", 1.0, rng(nt, o_, .02, .40, .80, .05)); web = rng(nt, pr.mth(nt, "SUBTRACT", tex, lev), 0, .16); veil = rng(nt, o_, .0, .30, .28, 0.); mask = pr.mth(nt, "MULTIPLY", pr.mth(nt, "MAXIMUM", pr.mth(nt, "MAXIMUM", core, pr.mth(nt, "MULTIPLY", web, rng(nt, o_, .30, .41, 1., 0.))), veil), am)
    c = mix(nt, rng(nt, mask, .30, .95), "#6FBFD2", pr.FOAM); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16; setp(b, Roughness=.6, Specular_IOR_Level=.3); L(mask, b.inputs["Alpha"]); m.surface_render_method = "BLENDED"
    for f in range(f0, f1 + 1, 2): am.node.outputs[0].default_value = amount(f); am.node.outputs[0].keyframe_insert("default_value", frame=f)
    fc = [(r * K + i, r * K + (i + 1) % K, (r + 1) * K + (i + 1) % K, (r + 1) * K + i)[::-1] for r in range(M - 1) for i in range(K)]; ob = pr.mesh("Collar" + name, X[f0].astype(float), fc, m, None, True); ob.data.attributes.new("off", "FLOAT", "POINT").data.foreach_set("value", np.repeat(off, K).astype("f4")); p = os.path.join(CACHE, f"collar{name}_{a.get('name', 'shot')}.pc2"); sea.pc2(p, X); pr.cache_mod(ob, p); ob.visible_shadow = False; clockwork([m]); return ob
def wake(name, sea_, way, f0, f1, w0=.20, w1=1.15, life=2.8, k=.62, z0=0.):
    """the white trail something leaves in the water: a strip along way(f) -> (x, y). Foam is born where it passes, spreads to the sides and breaks up"""
    T = np.arange(f0, f1 + .1, .5); C = np.array([way(t) for t in T], float); D = np.gradient(C, axis=0); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6); N = np.stack([-D[:, 1], D[:, 0]], 1); M = 13; u = np.linspace(-1, 1, M); XY = (C[:, None] + N[:, None] * (u * w1)[None, :, None]).reshape(-1, 2); n = len(XY); X = np.zeros((NF, n, 3), "f4")
    for f in range(1, NF + 1): X[f - 1] = np.c_[XY, sea_.z(XY[:, 0], XY[:, 1], f) + z0 + .014]
    m, nt, b = nodes("Wake" + name); L = nt.links.new; ti = pr.val(nt, 0., "time"); pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]; age = pr.mth(nt, "SUBTRACT", ti, attr(nt, "born")); side = pr.mth(nt, "ABSOLUTE", attr(nt, "side"))
    def lace(sc_, off): q = nt.nodes.new("ShaderNodeVectorMath"); q.operation = "MULTIPLY_ADD"; L(pos, q.inputs[0]); q.inputs[1].default_value = (sc_, sc_, 0); q.inputs[2].default_value = (off, off * .6, 0); im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(pr.SURF, "foam.png"), check_existing=True); im.image.colorspace_settings.name = "Non-Color"; L(q.outputs[0], im.inputs[0]); q = nt.nodes.new("ShaderNodeSeparateColor"); L(im.outputs[0], q.inputs[0]); return q.outputs
    A, B_ = lace(.38, .1), lace(1.05, .43); tex = pr.mth(nt, "ADD", pr.mth(nt, "MULTIPLY", A[0], .55), pr.mth(nt, "MULTIPLY", B_[0], .45)); wide = pr.mth(nt, "ADD", w0 / w1, pr.mth(nt, "MULTIPLY", pr.mth(nt, "SQRT", pr.mth(nt, "MAXIMUM", age, 0.)), k)); edge = rng(nt, pr.mth(nt, "DIVIDE", side, wide), .45, 1., 1., 0.); amt = pr.mth(nt, "MULTIPLY", edge, rng(nt, age, .0, .12)); amt = pr.mth(nt, "MULTIPLY", amt, rng(nt, age, .25, life, 1., .0)); amt = pr.mth(nt, "MULTIPLY", amt, rng(nt, side, .85, 1., 1., 0.)); lev = pr.mth(nt, "SUBTRACT", 1.02, pr.mth(nt, "MULTIPLY", amt, .92)); mask = pr.mth(nt, "MULTIPLY", rng(nt, pr.mth(nt, "SUBTRACT", tex, lev), 0, .16), rng(nt, amt, .02, .10)); mask = pr.mth(nt, "MAXIMUM", mask, pr.mth(nt, "MULTIPLY", rng(nt, amt, .2, 1.), .30)); c = mix(nt, rng(nt, mask, .30, .95), "#6FBFD2", pr.FOAM); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16; setp(b, Roughness=.6, Specular_IOR_Level=.3); L(mask, b.inputs["Alpha"]); m.surface_render_method = "BLENDED"
    o = pr.mesh("Wake" + name, X[0], [(i * M + j, (i + 1) * M + j, (i + 1) * M + j + 1, i * M + j + 1) for i in range(len(T) - 1) for j in range(M - 1)], m); o.data.attributes.new("born", "FLOAT", "POINT").data.foreach_set("value", np.repeat((T - 1) / 30, M).astype("f4")); o.data.attributes.new("side", "FLOAT", "POINT").data.foreach_set("value", np.tile(u, len(T)).astype("f4")); p = os.path.join(CACHE, f"Wake{name}_{a.get('name', 'shot')}.pc2"); sea.pc2(p, X); pr.cache_mod(o, p); o.visible_shadow = False; clockwork([m], 1.); return o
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
