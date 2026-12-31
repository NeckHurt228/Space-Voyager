"""s2.py, 0:02.9 to 0:08.2: "and wake up in the middle of the ocean. So you bang on the door and scream for your best friend." - 157 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md, room
C = room.Room(wrap=True); SH = md.ship(); SH.location = (-2.6, .6, -.2)
SE = Sea(2.4); SE.sheet(c=(-2.6, 4), r0=.8, r1=70, n1=110, level=-6.9, mat=pr.sea_mat(-6.9, .16, (-.7, 1.5), 5., 4., ("#0C3E63", "#1F86A6", "#072B4D")), cut=lambda x, y: (abs(x + 2.6) < 7.2) & (y > -1.6) & (y < 46)); clockwork([SE.ob.data.materials[0]])
sw = lambda f: 7.5 * math.sin(f * .085)                          # everything hanging swings with the ship
B = boy(0.); DO = 62                                              # from this picture on he stands at the door
SL = PO(**room.SLEEP, face=FC["sleep"]); JO = PO(SL, spine=(4, 0, 0), neck=(0, 0, 18), head=(-10, 2, 40), hL=(.62, .30, .10), fL=(.6, .3, .7), mL=(0, 1, 0), gL="splay", hR=(.55, .35, .15), eR=(1, -.3, -.3), fR=(.5, .3, .8), mR=(0, 1, 0), gR="splay", face=FC["shock"], eye=(0, 0))
LO = PO(JO, head=(-12, -10, 34), eye=(-16, 6), face=FC["huh"])
FIST = dict(eR=(1, -.3, -.7), eL=(1, -.3, -.7), mR=(0, .4, -1), mL=(0, .4, -1), gR="fist", gL="fist", fR=(-.25, .85, .5), fL=(-.25, .85, .5)); base_ = PO(tL=(.05, .12, 0), tR=(.05, -.16, 0), kn=(.25, .1), hip=(0, .02, -.04))
up = lambda r: dict(hR=(.10, .36, .62) if r else (.02, .66, .16), hL=(.02, .66, .16) if r else (.10, .36, .62)); hit = [84, 92, 100, 108, 117, 126]
mv = [(1, 0, PO(base_, **FIST, **up(True), spine=(4, 0, 0), head=(-4, 0, 6), face=FC["shout"]))]
for i, h in enumerate(hit): r = i % 2 == 0; mv.append((h - DO + 1 - 4, 4, PO(base_, **FIST, **up(not r), spine=(9, 0, -9 if r else 9), head=(-8, 0, -14), face=FC["scream"] if h > 105 else FC["shout"])))
mv += [(132 - DO, 6, PO(base_, spine=(-6, 0, -26), head=(-16, 4, -26), face=FC["scream"], hip=(0, .02, -.07))), (145 - DO, 6, PO(base_, spine=(4, 0, -28), head=(-20, -5, -28), face=FA("scream", jawOpen=1.25)))]
HITS = {"R": hit[::2], "L": hit[1::2]}; TIPS = []
def back_(sd, f): return .20 * (1 - max(math.exp(-((f - h) / (2.4 if f < h else 3.2)) ** 2) for h in HITS[sd]))          # how far this fist is from the steel
def fix(q, f):
    """bangs with his fists: the knuckles hit the door, one hand after the other"""
    if f < DO: return q
    k = sm(DO, DO + 6, f) * (1 - sm(127, 133, f)); g = dict(q)
    if k > 0:
        # the wrist stays in line with the forearm: it cocks upwards on the way back and is almost straight at the hit
        for sd, sg in (("R", -1), ("L", 1)): d = back_(sd, f); u = .34 + 5.5 * d; g["f" + sd], g["m" + sd], g["e" + sd], g["g" + sd] = (-.04, 1, u), (0, u, -1), (1, -.25, -.45), human.HAND["fist"]; g = B.grab(g, sd, local(B, (md.L - .050 - d, -.32 + .115 * sg, 1.235 + .03 * sg + .35 * d)), .092)
        q = {**q, **{n: tuple(lerp(np.array(q[n], float), np.array(g[n], float), k)) if n[0] != "g" else g[n] for n in ("hL", "hR", "fL", "fR", "mL", "mR", "eL", "eR", "gL", "gR")}}
        if f in hit: D, X_ = B.solve(q); sd = "R" if f in HITS["R"] else "L"; TIPS.append([round(float(v), 3) for v in B.M @ Vector((X_[f"finger3-2.{sd}"]).tolist())])
    return callout(B, q, sm(131, 138, f))
perform(B, [(1, DO - 1, [(1, 0, SL), (3, 5, PO(SL, head=(-4, 10, 30))), (9, 4, JO), (24, 6, LO), (36, 6, JO)], lambda f: C.swing(f, 7.5, .085) @ room.LIE), (DO, NF, mv, lambda f: ((2.44, -.32, .02), (0, 0, 88)))], fix=fix, seed=2.2, blinks=(30, 120), folder="cloth_s2"); print("KIT knuckles at the door (steel at x =", md.L - .035, ")", TIPS); C.hammock(lambda f: C.swing(f, 7.5, .085)); fit_light(B, fill=.75)
for d, s in zip(C.box.doors, (-1, 1)):                            # the doors rattle under his fists
    move(d, lambda f, s=s: ((md.L, s * md.W, 0), (0, 0, s * sum(1.3 * math.exp(-(f - h) * .5) * math.cos((f - h) * 2.4) for h in hit if f >= h))))
CK_ = [(1, (-.70, -1.70, 1.72, -1.00, .05, 1.32, 5)), (17, (-.70, -1.95, 1.75, -1.02, .02, 1.40, -4)), (26, (-.9, -4.6, 2.0, -.8, .1, 1.4, 3)), (50, (-11., -33., 11.5, -1.6, 6., -.8, -3)), (60, (-10.4, -33.5, 11.4, -1.5, 6., -1.2, -3)), (82, (2.42, -2.95, 1.42, 2.44, -.22, 1.20, 3)), (106, (2.45, -2.6, 1.42, 2.46, -.26, 1.24, -2)), (128, (2.80, -1.30, 1.56, 2.36, -.36, 1.38, 2)), (157, (2.78, -1.08, 1.55, 2.35, -.38, 1.41, -2))]
def cam(f): q = spline(CK_, f); return q[:3], q[3:6], q[6]
fly(cam, 30, [(h, .012) for h in hit])
bg = sky("#A9BCC9", "#4A6B86", k=.75); sun(1.9, (.80, .88, 1.)); C.lamp(75., "#FFB765", sw=lambda f: (0, sw(f) * 1.6, 0)); wrap_up(haze=.75, haze_color="#9FB3C1", start=24., depth=190.)
