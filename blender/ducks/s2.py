"""s2.py, 0:02.9 to 0:08.2: "and wake up in the middle of the ocean. So you bang on the door and scream for your best friend." - 157 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md, room
C = room.Room(wrap=True); SH = md.ship(); SH.location = (-2.6, .6, -.2)
SE = Sea(2.4); SE.sheet(c=(-2.6, 4), r0=.8, r1=70, n1=110, level=-6.9, mat=pr.sea_mat(-6.9, .16, (-.7, 1.5), 5., 4., ("#0C3E63", "#1F86A6", "#072B4D")), cut=lambda x, y: (abs(x + 2.6) < 7.2) & (y > -1.6) & (y < 46)); clockwork([SE.ob.data.materials[0]])
sw = lambda f: 7.5 * math.sin(f * .085)                          # everything hanging swings with the ship
B = boy(0.); B.cloth_kw = dict(ease=.0105); DO = 62                                              # from this picture on he stands at the door
SL = PO(**room.SLEEP, face=FC["sleep"]); JO = PO(SL, spine=(4, 0, 0), neck=(0, 0, 18), head=(-10, 2, 40), hL=(.62, .30, .10), fL=(.6, .3, .7), mL=(0, 1, 0), gL="splay", hR=(.55, .35, .15), eR=(1, -.3, -.3), fR=(.5, .3, .8), mR=(0, 1, 0), gR="splay", face=FC["shock"], eye=(0, 0))
LO = PO(JO, head=(-12, -10, 34), eye=(-16, 6), face=FC["huh"])
FIST = dict(eR=(1, -.3, -.7), eL=(1, -.3, -.7), mR=(0, .4, -1), mL=(0, .4, -1), gR="fist", gL="fist", fR=(-.25, .85, .5), fL=(-.25, .85, .5)); base_ = PO(tL=(.05, .12, 0), tR=(.05, -.16, 0), kn=(.25, .1), hip=(0, .02, -.04))
up = lambda r: dict(hR=(.10, .36, .62) if r else (.02, .66, .16), hL=(.02, .66, .16) if r else (.10, .36, .62)); hit = [84, 92, 100, 108, 117, 126]
mv = [(1, 0, PO(base_, **FIST, **up(True), spine=(4, 0, 0), head=(-4, 0, 6), face=FC["shout"]))]
for i, h in enumerate(hit): r = i % 2 == 0; mv.append((h - DO + 1 - 4, 4, PO(base_, **FIST, **up(not r), spine=(5, 0, -8 if r else 8), head=(-5, 0, -12), face=FC["scream"] if h > 105 else FC["shout"])))
mv += [(131 - DO, 9, PO(base_, spine=(-6, 0, -26), head=(-16, 4, -26), face=FC["scream"], hip=(0, .02, -.07))), (145 - DO, 6, PO(base_, spine=(4, 0, -28), head=(-20, -5, -28), face=FA("scream", jawOpen=1.25)))]
HITS = {"R": hit[::2], "L": hit[1::2]}; TIPS = []
def back_(sd, f): return 1 - max(math.exp(-((f - h) / (2.3 if f < h else 3.4)) ** 2) for h in HITS[sd])          # 0 = this fist is on the steel, 1 = pulled back next to his head
NEAR = lambda f: .12 * (1 - sm(126, 146, f))                     # he pounds with bent arms, so he stands close to the door, and steps back when he turns round
SIDE = (1.25, 1.06, 1.06, 1.02, .98, 0)                          # a fist; ring and little finger a bit looser, or their nails come out at the back of the hand
STEEL, SPOT = 2.954, {"R": -.400, "L": -.112}                     # the ridges of the corrugated door: his fists land on them, not over a groove
WX = {"R": .037, "L": .037}                                       # wrist to steel at the hit: half a fist, seen from the little finger
def fix(q, f):
    """pounds like on a real door: not the knuckles but the SIDE of the fist (little finger edge) hits the steel. The forearm stands up and swings in around the elbow, one arm after the other"""
    if f < DO: return q
    k = sm(DO, DO + 6, f) * (1 - sm(127, 133, f)); g = dict(q)
    if k > 0:
        for sd, sg in (("R", -1), ("L", 1)):
            d = back_(sd, f); u = rad(81 + 22 * d); c, s = math.cos(u), math.sin(u)          # how steep the fist stands: almost upright at the hit, tipped back over the shoulder before it
            ch = B.solve(g)[0]["spine01"]; lo = lambda v: (lambda w: (float(w[0]) * sg, -float(w[1]), float(w[2])))(ch.T @ np.array(B.M.to_3x3().inverted() @ Vector(v)))          # aimed at the door, however he leans
            g["f" + sd], g["m" + sd], g["e" + sd], g["g" + sd] = lo((c, 0, s)), lo((.10 * d, -sg, 0)), (.28, -.10, -1), SIDE
            g = B.grab(g, sd, local(B, (STEEL - WX[sd] - .125 * d, SPOT[sd] + .02 * d * sg, 1.415 + .02 * sg + .050 * d)), 0.)
        q = {**q, **{n: tuple(lerp(np.array(q[n], float), np.array(g[n], float), k)) if n[0] != "g" else g[n] for n in ("hL", "hR", "fL", "fR", "mL", "mR", "eL", "eR", "gL", "gR")}}
        if f in hit: D, X_ = B.solve(q); sd = "R" if f in HITS["R"] else "L"; w_ = lambda n: [round(float(v), 3) for v in B.M @ Vector((X_[f"{n}.{sd}"]).tolist())]; TIPS.append((f, "little finger", w_("finger5-1"), w_("finger5-2"), "wrist", w_("wrist"), "elbow", w_("lowerarm01"), "shoulder", w_("upperarm01")))
    return callout(B, q, sm(131, 138, f))
def touch():
    """test only (--arg dbg=file): how far the skin of the fist is from the steel at every hit, height by height, and how much the wrist bends"""
    if not a.get("dbg"): return
    out = []; body = B.ob["body"]; sc.frame_set(80); dg = bpy.context.evaluated_depsgraph_get(); prof = []
    for y in range(-56, -8, 1):
        p = Vector((2.60, y / 100, 1.75))                       # above his fists, so nothing is in the way: which part of the corrugated door stands out
        ok, q, *_ = sc.ray_cast(dg, p, Vector((1, 0, 0))); prof.append(f"{y}:{q.x * 1000:.0f}" if ok else f"{y}:-")
    out.append("steel at each y in cm: " + " ".join(prof))
    for f, _, k5, _, _, w_, _, el, *_ in TIPS:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); o = body.evaluated_get(dg); me = o.to_mesh(); V = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation); o.to_mesh_clear(); h = V[np.linalg.norm(V - np.array(k5), axis=1) < .10]; row = []
        for z in range(-10, 90, 10):
            b = h[np.abs(h[:, 2] - w_[2] - z / 1000) < .005]
            if not len(b): continue
            v = b[b[:, 0].argmax()]; p = Vector(v.tolist())
            for _i in range(20):
                ok, q, _n, _k, ob, _m = sc.ray_cast(dg, p + Vector((.0004, 0, 0)), Vector((1, 0, 0)))
                if not ok or ob.name.split(".")[0] != body.name.split(".")[0]: break
                p = q
            row.append(f"{z}:{(q.x - float(v[0])) * 1000 if ok else 999:.0f}")
        fa = np.array(w_) - np.array(el); out.append(f"{f} gap in mm at each height above the wrist {' '.join(row)} | forearm stands at {math.degrees(math.atan2(fa[2], math.hypot(fa[0], fa[1]))):.0f} degrees | steel: {ob.name if ok else '-'}")
    open(a.get("dbg"), "w").write("\n".join(out))
perform(B, [(1, DO - 1, [(1, 0, SL), (3, 5, PO(SL, head=(-4, 10, 30))), (9, 4, JO), (24, 6, LO), (36, 6, JO)], lambda f: C.swing(f, 7.5, .085) @ room.LIE), (DO, NF, mv, lambda f: ((2.44 + NEAR(f), -.32 + NEAR(f) * .5, .02), (0, 0, 88)))], fix=fix, seed=2.2, blinks=(30, 120), folder="cloth_s2"); touch(); C.hammock(lambda f: C.swing(f, 7.5, .085), full=lambda f: 1. if f < DO else 0.); fit_light(B, fill=.75)
for d, s in zip(C.box.doors, (-1, 1)):                            # the doors rattle under his fists
    move(d, lambda f, s=s: ((md.L, s * md.W, 0), (0, 0, s * sum(1.3 * math.exp(-(f - h) * .5) * math.cos((f - h) * 2.4) for h in hit if f >= h))))
CK_ = [(1, (-.70, -1.70, 1.72, -1.00, .05, 1.32, 5)), (17, (-.70, -1.95, 1.75, -1.02, .02, 1.40, -4)), (26, (-.9, -4.6, 2.0, -.8, .1, 1.4, 3)), (50, (-11., -33., 11.5, -1.6, 6., -.8, -3)), (60, (-10.4, -33.5, 11.4, -1.5, 6., -1.2, -3)), (82, (2.42, -2.95, 1.42, 2.44, -.22, 1.20, 3)), (106, (2.50, -2.55, 1.42, 2.53, -.26, 1.26, -2)), (121, (2.55, -2.15, 1.46, 2.52, -.30, 1.31, -1)), (135, (2.80, -1.28, 1.56, 2.36, -.36, 1.38, 2)), (157, (2.78, -1.08, 1.55, 2.35, -.38, 1.41, -2))]
def cam(f): q = spline(CK_, f); return q[:3], q[3:6], q[6]
fly(cam, 30, [(h, .012) for h in hit])
bg = sky("#A9BCC9", "#4A6B86", k=.75); sun(1.9, (.80, .88, 1.)); C.lamp(75., "#FFB765", sw=lambda f: (0, sw(f) * 1.6, 0)); wrap_up(haze=.75, haze_color="#9FB3C1", start=24., depth=190.)
