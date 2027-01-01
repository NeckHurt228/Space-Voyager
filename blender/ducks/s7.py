"""s7.py, 0:39.0 to 0:45.2: "So you grab the cargo net you slept in, swim a circle around them, pull it tight, and climb onto your own duck island." - 183 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from raft import *
GO, END, PULL, TIGHT, CLIMB, TOP = 50, 90, 93, 110, 116, 142; RC = 3.62                      # swims from GO to END on a circle, island closes from PULL to TIGHT
SE = Sea(1., rings=((TIGHT, .06, 0, 0),), seed=8.); SE.sheet(c=(0, 0), r0=.35, r1=26, n1=112, level=0.); clockwork([SE.ob.data.materials[0]])
IS = Island(sea_=SE); ang = lambda f: -math.pi / 2 + 2 * math.pi * 1.04 * (lambda u: u * u * (3 - 2 * u) * .55 + u * .45)(min(1., max(0., (f - GO) / (END - GO))))
tg = lambda f: ease(PULL, TIGHT, f, 1.8) * 1.0; B = boy(1.); CHH = B.height * .66; IM = lambda f: Matrix().lerp(IS.M(f), 1.)
# ---- camera
CK_ = [(1, (.55, -6.35, 1.05, .05, -3.6, .30, 2)), (30, (.35, -6.0, .95, .0, -3.6, .34, -1)), (46, (.2, -7.4, 5.4, 0, -2.4, 0, 0)), (60, (0, -4.9, 13.6, 0, -.15, 0, 8)), (90, (0, -4.4, 13.2, 0, -.10, 0, 24)), (108, (.3, -8.2, 6.2, 0, -.2, .1, 4)), (124, (.75, -6.6, 1.7, .05, -1.0, .62, -1)), (146, (.95, -5.9, .62, .0, -.1, 1.12, -2)), (183, (.35, -5.2, .50, .0, 0, 1.22, 1))]
fly(lambda f: (lambda q: (q[:3], q[3:6], q[6]))(spline(CK_, f)), 30, [(TIGHT, .02)])
# ---- the ducks: first a wide carpet, then an island
rk = np.argsort(np.argsort(np.linalg.norm(IS.P, axis=1))); th = np.arctan2(IS.P[:, 1], IS.P[:, 0]); FLAT = relax(np.stack([3.30 * np.sqrt((rk + .5) / IS.n) * np.cos(th), 3.30 * np.sqrt((rk + .5) / IS.n) * np.sin(th)], 1), .150, 80, 3.32); r = np.random.default_rng(2)
far_ = np.stack([r.uniform(4.3, 13, 500) ** 1. * np.cos(t_ := r.uniform(0, 6.28, 500)), np.zeros(500), np.zeros(500)], 1); fr_ = np.abs(far_[:, 0] / np.cos(t_)); far_ = np.stack([fr_ * np.cos(t_), fr_ * np.sin(t_)], 1); far_ = far_[~((abs(far_[:, 0]) < 1.6) & (far_[:, 1] < -3) & (far_[:, 1] > -7.5))]; nf = len(far_); X = np.zeros((NF, (IS.n + nf) * 3, 3), "f4"); fy, fp = r.uniform(0, 6.28, nf), r.uniform(0, 6.28, (nf, 2))
def feet(f): return (0., -.02, .30, .10 * sm(TOP - 4, TOP + 2, f)) if f > TOP - 6 else (0, 0, .3, 0.)
def surf(P, fw, f, ph): z = SE.z(P[:, 0], P[:, 1], f) - .030; n = SE.n(P[:, 0], P[:, 1], f) + np.stack([.09 * np.sin(f * .17 + ph[:, 0]), .09 * np.cos(f * .14 + ph[:, 1]), np.zeros(len(P))], 1); fw, up = frame3(fw, n); return np.c_[P, z], fw, up
for f in range(1, NF + 1):
    k = np.clip((tg(f) * 1.25 - .25 * (1 - rk / IS.n)), 0, 1)[:, None]; k = k * k * (3 - 2 * k); s0 = 1 + .035 * math.sin(f * .05); fw0 = np.stack([np.cos(IS.yaw), np.sin(IS.yaw), np.zeros(IS.n)], 1); A = surf(FLAT * s0, fw0, f, IS.ph); W_ = moved(IS.M(f), *IS.local(f, [feet(f)])); j = .10 * np.sin(np.pi * k) * np.abs(np.sin(f * .9 + IS.ph[:, :1])); P = A[0] + (W_[0] - A[0]) * k + np.c_[np.zeros((IS.n, 2)), j]; fw, up = frame3(A[1] + (W_[1] - A[1]) * k, A[2] + (W_[2] - A[2]) * k + np.sin(np.pi * k) * .5 * np.stack([np.sin(f * .8 + IS.ph[:, 1]), np.cos(f * .7 + IS.ph[:, 2]), np.zeros(IS.n)], 1)); X[f - 1, :IS.n * 3] = tri(f, P, fw, up, IS.size)
    q = far_ * (1 + .0006 * f); X[f - 1, IS.n * 3:] = tri(f, *surf(q, np.stack([np.cos(fy), np.sin(fy), np.zeros(nf)], 1), f, fp), np.full(nf, SZ))
flock("Island7", X); del X
# ---- the boy: in the water, around, up
def swimm(f): t = ang(f); p = np.array([RC * math.cos(t), RC * math.sin(t)]); return p, math.degrees(t) + 180              # he faces -Y, so this turn looks along the circle
def where(f):
    z = float(SE.z(0, -3.62, f)); up = Tr(0, -3.62, z + .10) @ Rz(4 * math.sin(f * .08)) @ Rx(6) @ Tr(0, 0, -CHH)
    if f < GO - 8: return up
    p, h = swimm(f); s = Tr(p[0], p[1], float(SE.z(p[0], p[1], f)) + .06) @ Rz(h) @ Rx(76) @ Ry(14 * math.sin(f * .75)) @ Tr(0, 0, -CHH - .05)
    if f <= END: return up.lerp(s, sm(GO - 8, GO, f))
    e = Tr(0, -3.55 + 1.12 * sm(PULL, TIGHT, f), float(SE.z(0, -2.6, f)) + .16) @ Rz(180) @ Rx(4) @ Tr(0, 0, -CHH)
    if f <= CLIMB: return s.lerp(e, sm(END, END + 6, f))
    y = lerp(-2.43, -.02, sm(CLIMB, TOP, f)); q = IS.M(f) @ Tr(0, y, float(dome(max(.0, -y))) - .06 + .10 * abs(math.sin((f - CLIMB) * .42)) * (f < TOP)) @ Rz(180 - 188 * sm(TOP - 8, TOP + 2, f)) @ Rx(34 * sm(CLIMB, CLIMB + 6, f) * (1 - sm(TOP - 10, TOP - 1, f))); return e.lerp(q, sm(CLIMB, CLIMB + 7, f))
TW = dict(tL=(.12, .10, .22), tR=(.12, -.10, .22), kn=(.5, .5)); reach = PO(**TW, hR=(.35, .75, .05), hL=(.35, .75, .05), eR=(1, -.1, -.4), eL=(1, -.1, -.4), fR=(.1, 1, -.1), fL=(.1, 1, -.1), mR=(0, 0, -1), mL=(0, 0, -1), gR="claw", gL="claw", spine=(12, 0, 0), head=(6, 0, 0), eye=(0, -10), face=FC["awe"]); lift = PO(**{**TW, "tL": (.12, -.1, .2), "tR": (.12, .1, .2)}, hR=(.34, .52, .52), hL=(.34, .52, .52), eR=(1, -.1, -.5), eL=(1, -.1, -.5), fR=(-.2, .5, .8), fL=(-.2, .5, .8), mR=(0, 1, 0), mL=(0, 1, 0), gR="fist", gL="fist", spine=(-4, 0, 0), head=(-6, 0, 0), face=FC["grin"]); lift2 = PO(lift, head=(-2, 0, 14), eye=(8, 0), face=FC["smirk"])
CR = lambda r_: dict(hR=(.12, .20, 1.0) if r_ else (.30, -.10, -.75), hL=(.30, -.10, -.75) if r_ else (.12, .20, 1.0), fR=(0, .1, 1) if r_ else (0, .2, -1), fL=(0, .2, -1) if r_ else (0, .1, 1), eR=(1, -.3, .1), eL=(1, -.3, .1), mR=(-.2, 1, 0) if r_ else (-.3, -1, 0), mL=(-.3, -1, 0) if r_ else (-.2, 1, 0), gR="flat", gL="flat", tL=(.03, .16, .05) if r_ else (.03, -.18, .05), tR=(.03, -.18, .05) if r_ else (.03, .16, .05), yL=(4, 60), yR=(4, 60)); cr1, cr2 = PO(**CR(1), head=(-40, 0, 0), face=FC["effort"]), PO(**CR(0), head=(-40, 0, 0), face=FC["effort"])
HAUL = lambda k: PO(**TW, hR=(.10, .62 - .34 * k, .10), hL=(.10, .30 + .34 * k, .16), eR=(1, -.2, -.6), eL=(1, -.2, -.6), fR=(-.3, .9, .2), fL=(-.3, .9, .2), mR=(-.6, 0, -.6), mL=(-.6, 0, -.6), gR="fist", gL="fist", spine=(-8 + 14 * k, 0, 8 - 16 * k), head=(4, 0, 0), face=FC["effort"])
CL = lambda r_: PO(hR=(.16, .62, .46) if r_ else (.20, .50, -.05), hL=(.20, .50, -.05) if r_ else (.16, .62, .46), eR=(1, -.2, -.4), eL=(1, -.2, -.4), fR=(0, 1, .2), fL=(0, 1, .2), mR=(0, 0, -1), mL=(0, 0, -1), gR="claw", gL="claw", spine=(18, 0, 0), head=(-20, 0, 0), tL=(.08, .26, .22) if r_ else (.06, -.10, 0), tR=(.06, -.10, 0) if r_ else (.08, .26, .22), kn=(.4, .4), face=FC["effort"]); WIN = PO(hR=(.42, .10, .86), hL=(.42, .10, .86), eR=(1, -.3, .1), eL=(1, -.3, .1), fR=(.1, .1, 1), fL=(.1, .1, 1), mR=(-.2, 1, 0), mL=(-.2, 1, 0), gR="fist", gL="fist", tL=(.09, .02, 0), tR=(.09, -.02, 0), spine=(-6, 0, 0), head=(4, 0, 0), face=FC["laugh"]); PROUD = PO(hR=(.30, -.05, -.42), hL=(.30, -.05, -.42), eR=(1, -.5, 0), eL=(1, -.5, 0), fR=(-.8, .4, -.3), fL=(-.8, .4, -.3), mR=(-.8, -.3, 0), mL=(-.8, -.3, 0), gR="fist", gL="fist", tL=(.09, .04, 0), tR=(.09, -.04, 0), spine=(-5, 0, 0), head=(7, 0, 10), face=FC["proud"])
mv = [(1, 0, reach), (8, 7, PO(reach, spine=(18, 0, 0), hR=(.30, .80, -.10), hL=(.30, .80, -.10))), (15, 7, lift), (28, 7, lift2)] + [(GO - 7 + 5 * i, 4, cr1 if i % 2 else cr2) for i in range(10)] + [(PULL - 1 + 5 * i, 4, HAUL(i % 2)) for i in range(5)] + [(CLIMB + 5 * i, 4, CL(i % 2)) for i in range(5)] + [(TOP - 1, 6, WIN), (TOP + 9, 4, PO(WIN, hip=(0, 0, -.05))), (TOP + 14, 5, WIN), (TOP + 21, 8, PO(WIN, hR=(.34, .46, .02), hL=(.34, .46, .02), eR=(1, -.4, -.3), eL=(1, -.4, -.3), fR=(-.3, .7, .5), fL=(-.3, .7, .5), mR=(-.7, -.2, -.1), mL=(-.7, -.2, -.1))), (TOP + 27, 9, PROUD)]
# place, fingers, palm, elbow of one arm during a stroke: ahead, pull under the body, out at the hip, back through the air with a high elbow
CRAWL = [(0, (.10, .12, .95, 0, .1, 1, -.1, 1, 0, 1, -.1, .2)), (.25, (.06, .62, .35, 0, .8, .5, 0, .5, -.8, 1, -.1, .2)), (.45, (.12, .38, -.42, 0, .5, -.8, 0, -.8, -.5, 1, -.3, .1)), (.58, (.26, .0, -.72, .1, .1, -1, -.6, -.7, 0, 1, -.8, .1)), (.74, (.55, -.28, -.18, .2, .45, -.6, -.5, -.3, -.6, .5, -1, .3)), (.88, (.42, -.05, .55, 0, .5, .7, -.3, .8, -.3, .8, -.6, .3)), (1, (.10, .12, .95, 0, .1, 1, -.1, 1, 0, 1, -.1, .2))]
def hands(f): z = float(SE.z(0, -4.0, f)); k = sm(14, 22, f); return [np.array([sg * lerp(.34, .42, k), -4.02 + .06 * k, z + lerp(.02, .46, k) + .015 * math.sin(f * .3 + sg)]) for sg in (-1, 1)]           # screen left, screen right
def fix(q, f):
    k = sm(GO - 9, GO + 3, f) * (1 - sm(END - 3, END + 6, f))
    if k > 0:                                                     # a real crawl: every arm goes round in a circle, the other one is half a turn behind
        c = {}
        for sd, ph in (("R", .36), ("L", .86)):
            u = ((f - GO) / 16 + ph) % 1; w = lambda i: float(np.interp(u, *zip(*[(a_, v[i]) for a_, v in CRAWL])))
            for n_, ids in (("h", (0, 1, 2)), ("f", (3, 4, 5)), ("m", (6, 7, 8)), ("e", (9, 10, 11))): c[n_ + sd] = tuple(w(i) for i in ids)
        q = {**q, **{n_: tuple(lerp(np.array(q[n_], float), np.array(v), k).tolist()) for n_, v in c.items()}}
    if 5 <= f <= GO - 2: h = hands(f); w_ = 1 - sm(GO - 12, GO - 2, f); g = B.grab(B.grab(q, "R", local(B, h[0])), "L", local(B, h[1])); q = {**q, **{n_: tuple(lerp(np.array(q[n_], float), np.array(g[n_], float), w_).tolist()) for n_ in ("hL", "hR")}}
    return q
perform(B, [(1, NF, mv, where)], fix, seed=6.2, blinks=(12, 40, TOP + 12, TOP + 30), folder="cloth_s7"); fit_light(B)
# ---- the net: in his hands, then a ribbon behind him, then a skirt around the island
def net(u, v, f):
    hL_, hR_ = hands(min(f, GO)); w = v; x = lerp(hL_[0] - .35, hR_[0] + .35, u); yy = -4.05 + .05 * np.sin(u * 9) - .75 * (1 - w) * .55; out = np.maximum(0, np.abs(x) - abs(hR_[0])); ztop = hR_[2] - 1.6 * out - .10 * np.sin(np.clip((x - hL_[0]) / (hR_[0] - hL_[0]), 0, 1) * np.pi); zs = SE.z(x, yy, f) + .012; A = np.stack([x, yy, np.maximum(zs, ztop - (1 - w) * .62)], -1)
    if f <= GO + 2: return A
    t = -math.pi / 2 + u * (ang(f) + math.pi / 2) - (.03 if f < END else 0); k = tg(f); rr = 3.42 + .46 * (v - .5) * (1 + .3 * np.sin(u * 60)); x, y = rr * np.cos(t), rr * np.sin(t); Bn = np.stack([x, y, SE.z(x, y, f) + .03 + .02 * np.sin(u * 90 + v * 5)], -1)
    if k > 0: S_ = skirt(u, v, IS.M(f)); kk = k * k * (3 - 2 * k); Bn = Bn + (S_ - Bn) * kk
    return Bn
NH = md.ropes("Net7H", lambda u, v, f: net(u, v, min(f, GO + 2)), 13, 7, NF, CACHE, sea, md.rope_mat(), .0125, 40, a.get("name", "s7")); show([NH], (1, GO + 2))
N7 = md.ropes("Net7", net, 96, 6, NF, CACHE, sea, md.rope_mat(), .0125, 60, a.get("name", "s7")); show([N7], (GO + 3, NF))
# ---- spray behind the swimmer, splash when it closes
def beh(q): p, h = swimm(q); return np.array([p[0], p[1], .0])
vel = lambda q: np.array([-math.sin(ang(q)), math.cos(ang(q)), 0]) * -1.4 + np.array([math.cos(ang(q)) * 1.2, math.sin(ang(q)) * 1.2, 2.3])
water("Swim", [jet(5200, GO, END + 2, beh, vel, (.012, .030), .75, 3, .10), crown(1500, TIGHT - 4, (0, 0, 0), 2.45, (.2, 1.4), (.7, 2.2), (.012, .024), 5)], [jet(9000, GO, END + 2, beh, vel, (.004, .013), 1.3, 4, .12), crown(3000, TIGHT - 5, (0, 0, 0), 2.45, (.3, 2.), (.8, 3.), (.004, .011), 6), jet(500, 10, 40, lambda q: (0, -4.05, .30), (0, -.1, -.1), (.004, .008), .25, 5, .25)], floor=lambda x, y, f: SE.z(x, y, f), voxel=.020)
rings(SE.ob, [(TIGHT, 2.3, 1.2, .9), (CLIMB, .0, .1, 0.)])
# ---- a fin already goes round the island
SH = md.shark(scale=1.15); fa = lambda f: rad(-142 + (f - 150) * 2.1); move(SH["root"], lambda f: Tr(3.25 * math.cos(fa(f)), 3.25 * math.sin(fa(f)), -.88 + .05 * math.sin(f * .2) - 1.3 * (1 - sm(146, 160, f))) @ Rz(math.degrees(fa(f)) + 90) @ Rx(0)); show([SH["root"]], (146, NF)); md.swim(SH, lambda f: (f * .30, .75, .10), NF, CACHE, sea, a.get("name", "s7")); wake("Fin", SE, lambda f: 3.25 * np.array([math.cos(fa(f + 3)), math.sin(fa(f + 3))]), 150, NF, .12, .75, 1.8, .42, -.009)
def bow(off, k, side):                                                 # the fin cuts the water: small spray along its waterline, so it does not end in a ruler-straight line
    p = lambda q: (lambda t: np.array([*(3.25 * np.array([math.cos(t), math.sin(t)])), SE.z(np.array([3.25 * math.cos(t)]), np.array([3.25 * math.sin(t)]), q)[0] + .01]))(fa(q) + off); v = lambda q: (lambda t: np.array([-math.sin(t) * k + side * math.cos(t) * .42, math.cos(t) * k + side * math.sin(t) * .42, .62]))(fa(q) + off); return p, v
J = [(*bow(o_, k_, s_), n_) for o_, k_, n_ in ((.10, 1.3, 420), (.05, 1.0, 260), (.0, .8, 220), (-.05, .7, 200), (-.10, .6, 200)) for s_ in (-1, 1)]
water("FinSpray", [jet(n_, 150, NF, p_, v_, (.006, .014), .35, 20 + i, .035) for i, (p_, v_, n_) in enumerate(J)], [jet(n_ * 2, 150, NF, p_, v_, (.003, .008), .5, 40 + i, .045) for i, (p_, v_, n_) in enumerate(J)], floor=lambda x, y, f: SE.z(x, y, f) - .02, life=(.32, .55), voxel=.02)
sky(); sun(); wrap_up()
