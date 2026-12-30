"""scene_ducks.py: "So you hug a box of ducks, and it shoots you to the top like a rocket. But the wet boxes fall apart, and ten thousand ducks float away from you."
One camera, no cuts, 300 pictures at 30 per second, 1080x1920. The boy comes from ../checkpoint (cast.py, human.py, act.py, looks.py, cloth.py).
  --arg cloth=0 : quick test without the cloth solver     --arg tracks=1 : writes tracks.json for finish_ducks.py"""
import os, sys, re, math, json, random, time, hashlib
T0 = time.time()
import numpy as np, bpy
import blender_kit as kit, style_blocks as sb
from mathutils import Matrix, Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); CK = next(p for p in (os.path.join(UP, "ck3"), os.path.join(UP, "checkpoint")) if os.path.exists(os.path.join(p, "looks.py")))
CACHE = os.environ.get("DUCKCACHE", os.path.join(UP, "duck_cache")); os.makedirs(CACHE, exist_ok=True); sys.path[:0] = [HERE, CK]
a = kit.args(); kit.setup(view="Standard", look=None, bloom=0, motion_blur=0); sc = bpy.context.scene; R = random.Random(7)
import human, cast, act, looks, cloth, sea, props as pr
from human import P as PO
F_ = sea.NF; OUT, IN, OPEN, APEX, F0 = sea.OUT, sea.IN, sea.OPEN, sea.APEX, sea.F0; smooth = lambda p, q, x: float(sea.smooth(p, q, x)); lerp = lambda p, q, u: p + (q - p) * u


def pick(path, start, stop):
    """borrows a few helper functions from the army scene instead of copying them"""
    s = open(os.path.join(CK, path)).read(); i = s.index(start); return s[i:s.index(stop, i + 1)]


ns = dict(bpy=bpy, kit=kit, sc=sc, math=math, Vector=Vector, np=np); exec(pick("checkpoint.py", "def nodes(name)", "def m_skin("), ns); wsrc = open(os.path.join(CK, "world.py")).read()
for fn in ("maprange", "mixhex", "sky_real"): exec(re.search(rf"^def {fn}\(.*?(?=^\S)", wsrc + "\n#", re.S | re.M).group(0), ns)
fs = dict(PO=PO); exec(pick("people.py", "def F(**k)", "SAL = "), fs); F, FC, FA = fs["F"], fs["FC"], fs["FA"]


def tick(n):
    """how long each part takes, kept next to the caches"""
    with open(os.path.join(CACHE, "times.txt"), "a") as h: h.write(f"{time.time() - T0:7.1f}  {n}\n")
open(os.path.join(CACHE, "times.txt"), "w").close(); SRC = open(os.path.join(HERE, "sea.py")).read()
def keep(name, fn, *key):
    """works something heavy out once and reads it back as long as nothing about it changed"""
    p = os.path.join(CACHE, name + "_" + hashlib.sha1((SRC + repr(key)).encode()).hexdigest()[:10] + ".npy")
    if not os.path.exists(p):
        for q in os.listdir(CACHE):
            if q.startswith(name + "_") and q.endswith(".npy"): os.remove(os.path.join(CACHE, q))
        np.save(p, fn())
    return np.load(p)


def lin(idb, path=None):
    for c in kit._fcurves(idb):
        for k in c.keyframe_points: k.interpolation = "LINEAR"


def hold(idb):
    for c in kit._fcurves(idb):
        for k in c.keyframe_points: k.interpolation = "CONSTANT"


# ---------------------------------------------------------------- the camera: one flight, no cuts
def camera(f):
    """place and aim of the camera in picture f"""
    c, lag = sea.chest(f), sea.chest(f - 5); u = smooth(90, 99, f); sway = math.sin(f * .045)
    ez = lerp(lag + .02 - .22 * smooth(62, 92, f), .72, u); ey = lerp(-2.55, -2.95, smooth(60, 104, f)); ey = lerp(ey, -2.50, smooth(128, 158, f)); ez = lerp(ez, .92, smooth(136, 165, f)); ex = .42 * math.cos(f * .03) - .1 * u
    tz = lerp(lag + .12 + .25 * smooth(60, 95, f), c * .86 + .05, u); tz = lerp(tz, .20, smooth(126, 146, f)); e, t = np.array([ex, ey, ez]), np.array([.05 * sway, 0, tz])
    if f > 176:                                                   # up and over until he is a dot
        w = min(1., (f - 176) / (F_ + 16 - 176)); w = w * w * (3 - 2 * w); d0 = e - t; r0 = np.linalg.norm(d0); el0 = math.asin(d0[2] / r0); az0 = math.atan2(d0[0], -d0[1]); el = lerp(el0, math.radians(88.5), 1 - (1 - w) ** 1.7); az = az0 + math.radians(24) * w; r = r0 * (13.2 / r0) ** w; e = t + r * np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    for h, k in ((OUT, .020), (IN, .030)):                        # the water hits the lens a little
        q = f - h
        if q >= 0: e = e + k * math.exp(-q * .22) * np.array([math.cos(q * 2.1), 0, math.sin(q * 2.6)])
    return e, t


LENS = 30; ASP = sc.render.resolution_x / sc.render.resolution_y; TH = 18. / LENS
def cam_axes(f):
    e, t = camera(f); q = (Vector(t) - Vector(e)).to_track_quat("-Z", "Y"); return e, np.array(q @ Vector((0, 0, -1))), np.array(q @ Vector((1, 0, 0))), np.array(q @ Vector((0, 1, 0))), TH * ASP, TH


cam = kit.camera(tuple(camera(1)[0]), look_at=tuple(camera(1)[1]), lens=LENS); cam.constraints.clear(); cam.rotation_mode = "QUATERNION"; cam.data.clip_end = 900; prev = None
for f in range(1, F_ + 1):
    e, t = camera(f); q = (Vector(t) - Vector(e)).to_track_quat("-Z", "Y"); q = q if prev is None or q.dot(prev) > 0 else -q; prev = q; cam.location, cam.rotation_quaternion = e, q; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
hold(cam)
# ---------------------------------------------------------------- the boy, soaking wet
kid = pr.empty(name="KidRoot"); cast.TEE = "#A8141C"; KID = cast.kid(kid); H = KID.height; CH = H * .66; looks.blush(KID, .5); looks.innermouth(KID); KID.hair = "hair_short02"; KID.ob["hair_locks"] = looks.locks(KID, "KidHair", cast.hairm("#2A150A", "#7A4A22")); KH = pr.empty(par=kid, name="Head")
for o in KID.ob.values():
    for m in o.data.materials:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b and m.name.split(".")[0] in ("Skin", "Tee", "Denim", "HairLock"): cast.setp(b, Roughness={"Skin": .34, "Tee": .55, "Denim": .6, "HairLock": .30}[m.name.split(".")[0]], Specular_IOR_Level=.5)
def kick(f): return math.sin(f * .42)
turn = lambda f: (lerp(-10, -16, smooth(22, 60, f)) + 22 * smooth(98, 128, f) - 12 * smooth(133, 150, f), 7 * math.sin(f * .09) * (1 - smooth(50, 80, f)) + 5 * math.sin((f - OUT) * .12) * smooth(93, 100, f) * (1 - smooth(130, 140, f)) + 3 * math.sin(f * .11) * smooth(140, 150, f), 10 + 8 * math.sin(f * .05) - 16 * smooth(180, 215, f) + 14 * smooth(235, 270, f))
def root(f):
    """where the boy's body is: chest height from sea.chest, body turned around the chest"""
    e = Euler([math.radians(v) for v in turn(f)]).to_matrix(); side = .05 * math.sin(f * .06); return Vector((side, 0, sea.chest(f))) - e @ Vector((0, 0, CH)), e
for f in range(1, F_ + 1): l, e = root(f); kid.location = l; kid.rotation_euler = e.to_euler("XYZ", kid.rotation_euler); kid.keyframe_insert("location", frame=f); kid.keyframe_insert("rotation_euler", frame=f)
hold(kid)
ARM = dict(eL=(1, -.25, -.55), eR=(1, -.25, -.55), fL=(-.62, .74, -.08), fR=(-.62, .74, -.08), mL=(-.78, -.60, 0), mR=(-.78, -.60, 0), gL=(.4, .30, .32, .34, .36, .35), gR=(.4, .30, .32, .36, .38, .35))
PUFF = F(cheekPuff=1., eyeWideLR=.75, browInnerUp=.9, browOuterUpLR=.5, mouthPucker=.25, mouthPressLR=.3); STRAIN = F(cheekPuff=1.1, eyeSquintLR=.55, browDownLR=.35, browInnerUp=.4, mouthPressLR=.5); GASP = FA("shock", eyeWideLR=.9)
hug = PO(**ARM, hL=(-.1, .6, -.3), hR=(-.1, .6, -.3), spine=(4, 0, 0), head=(-2, 0, 0), face=PUFF, yL=(4, 40), yR=(4, 40))
def legs(l, r, **k): return PO(hug, tL=(.02, l, .10 + .10 * abs(l)), tR=(.02, r, .10 + .10 * abs(r)), kn=(.15, .15), **k)
UPARMS = dict(hR=(.42, .22, .86), hL=(.42, .22, .86), eR=(1, -.3, 0), eL=(1, -.3, 0), fR=(.25, .1, 1), fL=(.25, .1, 1), mR=(0, 1, 0), mL=(0, 1, 0), gR="splay", gL="splay"); OPENH = dict(hR=(.42, .52, .08), hL=(.42, .52, .08), eR=(1, -.2, -.6), eL=(1, -.2, -.6), fR=(.25, .75, .55), fL=(.25, .75, .55), mR=(-.2, -.2, 1), mL=(-.2, -.2, 1), gR="splay", gL="splay")
REACH = dict(hR=(.30, .90, .10), hL=(.34, .84, .16), eR=(1, -.1, -.4), eL=(1, -.1, -.4), fR=(.1, 1, .1), fL=(.1, 1, .1), mR=(0, 0, -1), mL=(0, 0, -1), gR="splay", gL="splay"); swim = PO(face=FC["awe"], tL=(.12, .10, .22), tR=(.12, -.10, .22), kn=(.5, .5))
MOVES = [(1, 0, legs(.20, -.16, head=(4, 0, 6), eye=(0, -12))), (10, 7, legs(-.18, .20, head=(8, 0, 0), eye=(0, -22))), (19, 5, legs(.12, -.10, head=(-6, 0, 0), eye=(0, 6), face=FA("shock", jawOpen=0, mouthFunnel=0, mouthStretchLR=0, cheekPuff=1.1, eyeWideLR=1.1))), (26, 8, legs(-.10, -.04, head=(-14, 0, 0), eye=(0, 14), face=PUFF)), (44, 14, legs(-.05, -.10, head=(-20, 3, 0), eye=(0, 18), face=STRAIN)), (70, 14, legs(-.12, -.06, head=(-22, -2, 0), eye=(0, 16), face=STRAIN)),
         (OUT, 5, legs(-.16, .05, head=(-8, 0, -4), eye=(0, 0), face=GASP)), (OUT + 9, 7, legs(.24, .10, head=(4, 0, -6), eye=(2, -4), face=FC["laugh"])), (APEX + 4, 8, legs(.10, .30, head=(16, 0, 2), eye=(0, -20), face=FC["shock"])), (IN - 5, 5, legs(.18, .12, head=(8, 0, 0), eye=(0, -10), face=FC["flinch"])),
         (IN + 14, 5, legs(.1, -.1, head=(-2, 0, 4), eye=(0, 4), face=FC["grin"])), (OPEN - 2, 5, legs(-.1, .1, head=(16, 0, 0), eye=(0, -20), face=FC["awe"])), (OPEN + 5, 5, PO(swim, **OPENH, head=(14, 0, 0), eye=(0, -18), face=FC["shock"])), (OPEN + 20, 9, PO(swim, **OPENH, head=(4, 0, -34), eye=(-8, -8), face=FC["awe"])), (OPEN + 36, 10, PO(swim, **OPENH, head=(0, 0, 32), eye=(8, -4), face=FC["shock"])),
         (OPEN + 54, 8, PO(swim, **REACH, spine=(12, 0, 8), head=(-4, 0, 6), face=FC["sad"])), (OPEN + 74, 8, PO(swim, **UPARMS, head=(-22, 0, 0), eye=(0, 14), face=FC["shock"])), (OPEN + 88, 7, PO(swim, **{**UPARMS, "hR": (.62, .22, .70), "hL": (.26, .22, .95)}, head=(-26, 4, 8), eye=(0, 14), face=FC["sad"])), (OPEN + 101, 7, PO(swim, **{**UPARMS, "hL": (.62, .22, .70), "hR": (.26, .22, .95)}, head=(-26, -4, -8), eye=(0, 14), face=FC["sad"])), (OPEN + 116, 8, PO(swim, **UPARMS, head=(-26, 0, 0), eye=(0, 14), face=FC["shock"]))]
BH = (.205, .155, .165); BASE = np.array((0, -.095 - BH[1], H * .475)); BOX = {}
def with_box(q, f):
    """the box sticks to his chest; both hands stay on it until it falls apart"""
    D, X = KID.solve(q); off = np.array((.05, -.20, -.03)) * (1 - smooth(1, 11, f)); lift = np.array((0, -.02 * smooth(136, 146, f), .035 * math.exp(-((f - F0) / 4.) ** 2) + .15 * smooth(136, 146, f))); at = X["spine02"] + D["spine02"] @ (BASE + off + lift - KID.h["spine02"]); BOX[f] = (at, D["spine02"])
    if f <= OPEN + 3:
        for s, sg in (("L", 1), ("R", -1)): q = KID.grab(q, s, at + D["spine02"] @ np.array((sg * (BH[0] + .012), -.045, .15)))
    return q
tick("boy built"); act.play(KID, MOVES, F_, blinks=(IN - 3, IN + 9, 150, 205, 246), seed=2.2, fixed=[(KH, "head", (0, -.045, H - .155), None), (KID.ob["hair_locks"], "head", (0, 0, 0), None)], fix=with_box)
if a.get("cloth", "1") != "0": KID.ob["cloth"] = cloth.dress(KID, "outfit_male_casualsuit04", 0, range(1, F_ + 1), os.path.join(CACHE, "cloth"))
looks.castlight(list(KID.ob.values()), [o for k, o in KID.ob.items() if k.split("_")[0] in ("body", "eyes", "teeth", "tongue", "eyebrows", "eyelashes")], fill=.55, rim=1.5)
tick("acting, cloth")
# ---------------------------------------------------------------- cardboard boxes, his and the others
CARD = [pr.card_mat(), pr.plain("Tape", "#C9A46A", .35, .5)]; stampm = pr.plain("Stamp", "#2B1A0E", .7, .2)
def stamp(hinge, hz): t = kit.text("DUCKS", font="Anton-Regular", size=.115, extrude=.0004, loc=(.0012, 0, hz * .62), material=stampm); t.rotation_euler = (math.radians(90), 0, math.radians(90)); t.parent = hinge
mybox = pr.Carton(BH, CARD, None, stamp); LOOSE = []                     # LOOSE = ducks that travel in boxes: (list of world matrices per frame, release frame, slot)
def fall(q, i): return max(.07 * smooth(-16, -2, q) * (1 + .5 * math.sin(q * .9 + i * 2)), min(1., max(0., (q - i * 1.6) / 7.)) ** 1.6)      # it sags first, then the walls drop
def mat4(p, r3): m = Matrix(np.asarray(r3).tolist()).to_4x4(); m.translation = Vector(np.asarray(p, float).tolist()); return m
MY = {}
for f in range(1, F_ + 1):
    l, e = root(f); w = mat4(l, e) @ mat4(*BOX[f]); q = f - OPEN
    if q > 0:                                                     # it stays on the water in front of him, goes flat and sinks
        k = smooth(0, 14, q); p, ro, _ = w.decompose(); x, y = -.02, -.40 - .004 * q; z = float(sea.height(x, y, f)) - .10 - .012 * max(0, q - 12); w = Matrix.LocRotScale(p.lerp(Vector((x, y, z)), k), ro.slerp(Euler((.06 * math.sin(f * .2), .05, .2)).to_quaternion(), k), None)
    MY[f] = w; mybox.root.matrix_world = w; mybox.root.keyframe_insert("location", frame=f); mybox.root.keyframe_insert("rotation_euler", frame=f)
    if f % 2 or OPEN <= f <= OPEN + 14:                           # the wall at his chest drops into the box, or it would go through him
        back = min(1., max(0., q / 6.)) ** 1.5; lid = [118 + 6 * math.sin(f * .5 + i) + 20 * smooth(30, 90, f) for i in range(4)]; lid[2] *= 1 - back; mybox.key(f, [fall(q, 1), fall(q, 2), -.93 * back, fall(q, 0)], lid, 1.2 * math.sin(f * .7) * (1 - back))
hold(mybox.root); GONE = OPEN + 62
def slots(h, n, seed):
    """where ducks sit in a box: two layers, the upper ones look over the edge"""
    r = np.random.default_rng(seed); g = [(x, y, z) for z in (h[2] * 1.02, h[2] * 1.62) for x in (-.62, 0, .62) for y in (-.45, .45)]; return [(np.array((x * h[0], y * h[1], z)) + r.normal(0, .008, 3), r.uniform(0, 6.28), r.normal(0, .22, 2)) for x, y, z in g[-n:]]
for i, (p, ya, ti) in enumerate(slots(BH, 11, 3)): LOOSE.append((MY, OPEN + 3 + (i * 5) % 9 if i % 4 else OUT + 3 + i, p, ya, ti, (3.0 if i % 4 else 1.)))
SPOTS = [(-1.05, .55, 143, 159, .2), (1.10, .75, 147, 163, 1.0), (.95, -.72, 151, 168, 2.1), (-1.02, -.62, 154, 171, 2.9), (.10, 1.55, 149, 166, .5), (-2.0, 1.7, 156, 172, 1.4), (2.1, 1.9, 158, 176, 2.4)]
for j, (x, y, up, op, ya) in enumerate(SPOTS):
    h = (BH[0] * R.uniform(.95, 1.15), BH[1] * R.uniform(.95, 1.2), BH[2] * R.uniform(.9, 1.1)); c = pr.Carton(h, CARD, None, stamp); T = {}
    for f in range(1, F_ + 1):
        q = (f - up) / 30; s = float(sea.height(x, y, f)); z = -.16 + (2.4 * q if q < 0 else .30 * math.exp(-3 * q) * math.sin(8 * q)) - .012 * max(0, f - op - 14); z = max(z, -3.) ; sw = 1 + .22 * smooth(170, 260, f); T[f] = Matrix.LocRotScale(Vector((x * sw, y * sw, s + z)), Euler((.16 * math.sin(f * .16 + j) + .5 * max(0, -q), .16 * math.cos(f * .13 + j) + .4 * max(0, -q), ya + .004 * f)), None); c.root.matrix_world = T[f]; c.root.keyframe_insert("location", frame=f); c.root.keyframe_insert("rotation_euler", frame=f)
        if f % 3 == 1 or f in (op, op + 1): c.key(f, [fall(f - op, i) for i in ((0, 2, 1, 3) if j % 2 else (3, 1, 0, 2))], [116 + 8 * math.sin(f * .4 + i + j) for i in range(4)], 1.5 * math.sin(f * .6 + j))
    hold(c.root); [LOOSE.append((T, op + 2 + (i * 7) % 10, p, y_, t_, 2.4)) for i, (p, y_, t_) in enumerate(slots(h, 10, 20 + j))]
for i in range(64):                                               # a fountain of ducks comes out of the sea with him
    th = math.radians(R.uniform(-48, 228)); q0 = R.uniform(.62, 1.25); rel = OUT - 2 + int(R.uniform(0, 10)); up = R.uniform(2.6, 6.6) if i % 3 else R.uniform(1.8, 3.2); T = {f: Matrix.Translation((q0 * math.cos(th), q0 * math.sin(th) + .15, -.05 - 7 * (1 - min(1., f / rel) ** (up * rel / 210)))) for f in range(1, F_ + 1)}; LOOSE.append((T, rel, np.array((.1 * math.cos(th), .1 * math.sin(th), 0)), R.uniform(0, 6.28), (R.gauss(0, 1), R.gauss(0, 1)), 1.))
# deep down: more boxes on their way up, and the container that sinks
for j in range(9):
    x, y, z0, v = R.uniform(-2.4, 2.4), R.uniform(.9, 4.2), R.uniform(-10.5, -5.2), R.uniform(.55, 1.0); c = pr.Carton(BH, CARD, None, stamp); c.key(1, (0, 0, 0, 0), [R.uniform(4, 120)] * 4); r0 = [R.uniform(0, 6) for _ in range(3)]
    for f in (1, OUT + 6): c.root.location = (x, y, z0 + v * f / 30); c.root.rotation_euler = [r0[k] + .25 * f / 30 * (-1) ** k for k in range(3)]; c.root.keyframe_insert("location", frame=f); c.root.keyframe_insert("rotation_euler", frame=f)
    lin(c.root)
    for o in c.root.children_recursive: o.hide_render = False; o.keyframe_insert("hide_render", frame=1); o.hide_render = True; o.keyframe_insert("hide_render", frame=OUT + 7)
tick("boxes"); CO = pr.container([pr.plain("Steel", "#B23A1E", .5, .4), pr.plain("SteelD", "#7E2411", .5, .4), pr.plain("Floor", "#5B4630", .8, .2)])
for f in (1, OUT + 6): q = f / 30; CO.location = (-1.0 - .10 * q, 5.4 + .1 * q, -8.9 - 1.3 * q); CO.rotation_euler = (math.radians(-34 - 5 * q), math.radians(12 + 4 * q), math.radians(18)); CO.keyframe_insert("location", frame=f); CO.keyframe_insert("rotation_euler", frame=f)
lin(CO)
for o in CO.children_recursive: o.hide_render = False; o.keyframe_insert("hide_render", frame=1); o.hide_render = True; o.keyframe_insert("hide_render", frame=OUT + 7)
# ---------------------------------------------------------------- ten thousand ducks
def loose():
    """ducks that ride in a box until it opens, then tumble out and join the flock"""
    n = len(LOOSE); r = np.random.default_rng(12); out = np.zeros((F_, n * 3, 3), "f4"); S = .150
    for i, (T, rel, p, ya, ti, slow) in enumerate(LOOSE):
        L_ = Matrix.LocRotScale(Vector(p), Euler((ti[0], ti[1], ya)), None); w = T[rel] @ L_; p0 = np.array(w.translation); v0 = (np.array((T[rel] @ L_).translation) - np.array((T[rel - 1] @ L_).translation)) * 30; c = np.array(T[rel].translation); d = p0[:2] - c[:2] + r.normal(0, .05, 2); d = d / max(np.linalg.norm(d), .02); early = rel < IN
        v = np.r_[d * r.uniform(.5, 1.1) * (1.6 if early else 1.), (.35 if early else 0) * 0 + r.uniform(.5, 1.5)]; v = v + (np.array([0, 0, v0[2]]) * .9 if early else 0); hit = None; ax = Vector(r.normal(0, 1, 3)).normalized(); sp = r.uniform(3, 8)
        for f in range(1, F_ + 1):
            if f <= rel: m = T[f] @ L_; pos = np.array(m.translation); R3 = np.array(m.to_3x3())
            else:
                q = (f - rel) / 30; pos = p0 + v * q + np.array([0, 0, -4.905 * q * q]); s = float(sea.height(pos[0], pos[1], f)) - .03
                if hit is None and pos[2] < s and v[2] - 9.81 * q < 0: hit = (f, pos[:2].copy(), -(v[2] - 9.81 * q))
                rot_ = np.array(Matrix.Rotation(sp * q, 3, ax) @ w.to_3x3())
                if hit:
                    k = (f - hit[0]) / 30; dr = d * (.42 * (1 - math.exp(-1.1 * k)) + .16 * k); xy = hit[1] + dr; s = float(sea.height(xy[0], xy[1], f)) - .03; pos = np.r_[xy, s - .03 * min(3, hit[2]) * math.exp(-3.4 * k) * math.sin(10 * k)]; nn = sea.normal(xy[0], xy[1], f); u = nn + np.array([.09 * math.sin(f * .17 + i), .09 * math.cos(f * .14 + i), 0]) + rot_[:, 2] * 1.6 * math.exp(-4 * k); u = u / np.linalg.norm(u); g = np.array([math.cos(ya + k * .4), math.sin(ya + k * .4), 0]); g = g - u * (g @ u); g = g / np.linalg.norm(g); R3 = np.stack([g, np.cross(u, g), u], 1)
                else: R3 = rot_
            out[f - 1, i * 3:i * 3 + 3] = sea.triads(pos[None], R3[:, 0][None], R3[:, 2][None], np.array([S]), sea.view(pos[None], cam_axes(f), None).clip(0))
    return out
def deep(n=46):
    """single ducks that rise out of the container"""
    r = np.random.default_rng(4); out = np.zeros((F_, n * 3, 3), "f4"); x, y = r.normal(-.1, 1.0, n), r.uniform(.5, 4., n); z0 = r.uniform(-10.5, -5., n); v = r.uniform(.9, 1.6, n); ax = [Vector(q).normalized() for q in r.normal(0, 1, (n, 3))]; sp = r.normal(0, 1.4, n)
    for f in range(1, OUT + 7):
        P = np.stack([x + .05 * np.sin(f * .1 + x * 9), y, z0 + v * f / 30], 1); M_ = [np.array(Matrix.Rotation(i + sp[i] * f / 30, 3, ax[i])) for i in range(n)]; out[f - 1] = sea.triads(P, np.stack([m[:, 0] for m in M_]), np.stack([m[:, 2] for m in M_]), np.where(P[:, 2] < -.15, .150, 0.), np.ones(n))
    return out
tick("before ducks"); X = np.concatenate([keep("flock", lambda: sea.ducks(cam_axes), [np.round(camera(f), 4).tolist() for f in range(1, F_ + 1, 7)]), loose(), deep()], 1); tick("ducks"); print("ducks", X.shape[1] // 3); pr.scatter(pr.cached("Flock", X, CACHE, sea), pr.duck(pr.duck_mats()), X.shape[1] // 3)
# ---------------------------------------------------------------- water: surface, splash, bubbles, rays, foam rings
SEA = pr.sea_mesh(sea, CACHE); SEA.visible_shadow = False; SPM = pr.plain("SplashWater", "#D9F4FF", .10, .6); b = next(n for n in SPM.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); lw = SPM.node_tree.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .45; cl = cast.mix(SPM.node_tree, lw.outputs["Facing"], "#A9DDF2", "#F6FCFF"); SPM.node_tree.links.new(cl, b.inputs["Base Color"]); SPM.node_tree.links.new(cl, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22
tick("sea"); Y = keep("sheets", lambda: sea.splash()[0]); pr.fluid(pr.cached("Splash", Y, CACHE, sea), Y.shape[1] // 2, SPM, .021); Y = keep("drops", lambda: sea.splash()[1]); pr.scatter(pr.cached("Drops", Y, CACHE, sea), pr.drop_col(SPM), Y.shape[1] // 3)
at = lambda f: np.array(root(f)[0] + root(f)[1] @ Vector((0, 0, CH * .55))); B_ = keep("bubbles", lambda: sea.bubbles([(.62, F0 - 4, OUT, at, .15), (.16, 1, F0 + 8, lambda f: at(f) + np.array((0, -.12, .55)), .06), (.22, 1, OUT, lambda f: np.array((-.8, 4.2, -8.4 - .03 * f)), .8)]), [np.round(at(f), 3).tolist() for f in range(1, OUT, 9)]); tick("splash, bubbles"); pr.scatter(pr.cached("BubbleTrail", B_, CACHE, sea), pr.bubble_col(), B_.shape[1] // 3)
RAYS = pr.shafts(); DEEP = pr.deep_group(); DOME = pr.dome(cam, DEEP); CROSS = next(f for f in range(OUT, OUT + 20) if camera(f)[0][2] > float(sea.height(*camera(f)[0][:2], f)) + .03); print("camera leaves the water at", CROSS)
for o in RAYS + [DOME, bpy.data.objects["BubbleTrail"]]: o.hide_render = False; o.keyframe_insert("hide_render", frame=1); o.hide_render = True; o.keyframe_insert("hide_render", frame=CROSS)
ABY = pr.mesh("Abyss", [(-80, -80, -9), (80, -80, -9), (80, 80, -9), (-80, 80, -9)], [(0, 1, 2, 3)], kit.emission("#052F66", 1.)); ABY.hide_render = True; ABY.keyframe_insert("hide_render", frame=1); ABY.hide_render = False; ABY.keyframe_insert("hide_render", frame=CROSS)
NET = pr.net(9, .62, pr.plain("Rope", "#D8C08A", .8, .2)); n0 = np.array([v.co[:] for v in NET.data.vertices]); nx = []
for f in range(1, F_ + 1): sw = 1 + .3 * smooth(170, 300, f); c = np.array((1.5 * sw, 1.05 * sw)); an = .5; x = n0[:, 0] * math.cos(an) - n0[:, 1] * math.sin(an) + c[0]; y = n0[:, 0] * math.sin(an) + n0[:, 1] * math.cos(an) + c[1]; nx.append(np.stack([x, y, sea.height(x, y, f) + n0[:, 2] + .012 + min(0, (f - 158) * .09)], 1))
sea.pc2(os.path.join(CACHE, "net.pc2"), np.array(nx)); pr.cache_mod(NET, os.path.join(CACHE, "net.pc2"))
sn = SEA.data.materials[0].node_tree
for k, (f0, sp, s0) in zip("12", ((OUT, 1.5, 1.2), (IN, 1.6, 1.35))):
    r_, s_ = sn.nodes["ringR" + k].outputs[0], sn.nodes["ringS" + k].outputs[0]
    for f in range(1, F_ + 1, 3): q = max(0, f - f0) / 30; r_.default_value = .5 + sp * 1.6 * (1 - math.exp(-.8 * q)); s_.default_value = s0 * math.exp(-.95 * q) if f >= f0 else 0.; r_.keyframe_insert("default_value", frame=f); s_.keyframe_insert("default_value", frame=f)
wet = pr.caustics([m for m in bpy.data.materials if m.use_nodes and m.name.split(".")[0] in ("Skin", "Tee", "Denim", "HairLock", "Shoe", "WetCard", "Steel", "SteelD", "Floor")])
for m in wet: m.node_tree.nodes["caustic"].outputs[0].default_value = {"Skin": .16, "Steel": .16, "SteelD": .10, "WetCard": .13}.get(m.name.split(".")[0], .26); m.node_tree.nodes["caustic"].outputs[0].keyframe_insert("default_value", frame=1); m.node_tree.nodes["caustic"].outputs[0].default_value = 0.; m.node_tree.nodes["caustic"].outputs[0].keyframe_insert("default_value", frame=CROSS); hold(m.node_tree)
for m in wet + [SEA.data.materials[0]]:
    t = m.node_tree.nodes["time"].outputs[0]
    for f, v in ((1, 0.), (F_, 6.)): t.default_value = v; t.keyframe_insert("default_value", frame=f)
    for c in kit._fcurves(m.node_tree):
        if '"time"' in c.data_path:
            for k in c.keyframe_points: k.interpolation = "LINEAR"
# ---------------------------------------------------------------- light: dim and green-blue below, bright sun above
ns["sky_real"]("#D3E9FB", "#3C93EE", (-2.9, -3.9, 5.2)); wn = sc.world.node_tree; amb = [n for n in wn.nodes if n.type == "BACKGROUND"][-1]
sd = bpy.data.lights.new("Sun", "SUN"); sd.angle = math.radians(.3); so = pr.link(bpy.data.objects.new("Sun", sd)); so.rotation_euler = Vector((-2.9, -3.9, 5.2)).to_track_quat("Z", "Y").to_euler()
if hasattr(sd, "use_shadow_jitter"): sd.use_shadow_jitter = False
for f, e, c, k in ((1, 2.3, (.66, .95, 1.), .62), (CROSS, 3.6, (1., .94, .83), .85)): sd.energy = e; sd.color = c; amb.inputs["Strength"].default_value = k; sd.keyframe_insert("energy", frame=f); sd.keyframe_insert("color", frame=f); amb.inputs["Strength"].keyframe_insert("default_value", frame=f)
hold(sd); hold(wn); ee = sc.eevee; ee.use_raytracing = a.get("rt", "1") == "1"
for k_, v_ in (("ray_tracing_method", "SCREEN"), ("use_fast_gi", True), ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_distance", 0.), ("fast_gi_ray_count", 2), ("fast_gi_step_count", 8), ("fast_gi_resolution", "2")):
    try: setattr(ee, k_, v_)
    except Exception as ex: print("KIT note:", k_, ex)
sb.finish(bloom=.12, vignette=0, grain=0, haze=1., haze_color="#0D7CA6", haze_start=3, haze_depth=40); ms = sc.world.mist_settings; cg = sc.compositing_node_group; mixn = next(n for n in cg.nodes if n.type == "MIX" and any(l.from_node.type == "MATH" for i in n.inputs for l in i.links)); mul = next(n for n in cg.nodes if n.type == "MATH"); csock = [s for s in mixn.inputs if s.type == "RGBA" and not s.is_linked][0]
for f, s0, dp, k, c in ((1, 2.2, 15., 0., "#0B6F9A"), (CROSS, 16., 260., .55, "#CDE4F8")):
    ms.start, ms.depth = s0, dp; mul.inputs[1].default_value = k; csock.default_value = kit.rgb(c); ms.keyframe_insert("start", frame=f); ms.keyframe_insert("depth", frame=f); mul.inputs[1].keyframe_insert("default_value", frame=f); csock.keyframe_insert("default_value", frame=f)
hold(sc.world); hold(cg); kw = DEEP.nodes["wet"].outputs[0]
for f, v in ((1, 1.), (CROSS, 0.)): kw.default_value = v; kw.keyframe_insert("default_value", frame=f)
hold(DEEP); [pr.hazed(m, DEEP) for m in bpy.data.materials if m.use_nodes and m.users and any(n.type == "BSDF_PRINCIPLED" for n in m.node_tree.nodes) and m is not SPM]
if a.get("tracks"):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    T = []
    for f in range(1, F_ + 1): sc.frame_set(f); s = lambda q: [round(v, 4) for v in (lambda c: (c.x, 1 - c.y, c.z))(w2c(sc, cam, Vector(q)))]; T.append(dict(f=f, head=s(KH.matrix_world.translation), box=s(mybox.root.matrix_world.translation), water=s((0, 0, 0)), z=float(cam.location.z)))
    json.dump(dict(cross=CROSS, frames=T), open(os.path.join(CACHE, "tracks.json"), "w")); print("tracks written")
tick("scene ready")
if a.get("prof"):                                                 # stopwatch: --arg prof=1 --stills 1 ; which part of the picture costs the time?
    obs = lambda *n: [o for o in bpy.data.objects if o.name.split(".")[0] in n]; tick("---- stopwatch")
    def shot(name, f):
        sc.frame_set(f); t = time.time(); sc.render.filepath = os.path.join(CACHE, "prof.png"); bpy.ops.render.render(write_still=False); tick(f"{name:28s} picture {f}: {time.time() - t:5.1f} s")
    def off(*n):
        for o in obs(*n):
            if o.animation_data and o.animation_data.action: [setattr(c, "mute", True) for c in kit._fcurves(o) if "hide" in c.data_path]
            o.hide_render = True
    fr = int(a.get("prof")); shot("everything, first", fr); shot("everything, again", fr + 1)
    for n in (("Shaft",), ("BubbleTrail",), ("Sea",), ("Flock",), ("Splash",), tuple({o.name.split(".")[0] for o in KID.ob.values()})): off(*n); shot("without " + n[0], fr + 2)
    ee.use_raytracing = False; shot("without ray tracing", fr + 2)
