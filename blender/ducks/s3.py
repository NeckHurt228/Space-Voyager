"""s3.py, 0:08.2 to 0:12.9: "But a giant wave tips the ship, and your container slides off and crashes into the water." - 142 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md, room
WL = -6.9; HIT, S0, EDGE = 32, 62, 90                             # wave at the hull, box starts to slide, middle of the box over the edge
Ry = lambda d: Matrix.Rotation(rad(d), 4, "Y"); Rz = lambda d: Matrix.Rotation(rad(d), 4, "Z"); Tr = lambda *p: Matrix.Translation(p)
roll = lambda f: float(path([(1, 1.), (20, -8.), (30, -5.), (60, 35.), (84, 33.), (118, 6.), (142, 9.)], f)); heave = lambda f: 2.4 * bell(44, 15, f)
SHIPM = lambda f: Tr(-2.6, 0, WL + heave(f)) @ Ry(roll(f)) @ Tr(2.6, 0, -WL)
slide = lambda f: 6.1 * (max(0, f - S0) / (EDGE - S0)) ** 2
M0 = SHIPM(EDGE) @ Tr(slide(EDGE), 0, 0); c0 = np.array(M0 @ Vector((0, 0, 1.3))); c1 = np.array(SHIPM(EDGE - 1) @ Tr(slide(EDGE - 1), 0, 0) @ Vector((0, 0, 1.3))); v0 = (c0 - c1) * 30 * .92; T_ = lambda f: (f - EDGE) / 30
fall = lambda t: c0 + v0 * t + np.array([0, 0, -4.905 * t * t]); ti = next(t for t in np.arange(0, 3, .005) if fall(t)[2] < WL + 1.35); FI = EDGE + ti * 30; vi = v0[2] - 9.81 * ti; print("KIT impact at", round(FI, 1), fall(ti).round(2))
def boxm(f):
    if f <= EDGE: return SHIPM(f) @ Tr(slide(f), 0, 0)
    t = T_(f); w = 62.; ang = roll(EDGE) + w * min(t, ti)
    if t <= ti: p = fall(t)
    else: q = t - ti; e = math.exp(-2.3 * q); p = fall(ti) + np.array([v0[0] * (1 - math.exp(-3 * q)) / 3, 0, 0]); p[2] = WL + .95 + e * ((fall(ti)[2] - WL - .95) * math.cos(4.2 * q) + (vi * .55) / 4.2 * math.sin(4.2 * q)); ang = 4 + (ang - 4) * math.exp(-1.5 * q) * math.cos(2.6 * q)
    return Tr(*p) @ Ry(ang) @ Rz(5 * min(1, t)) @ Tr(0, 0, -1.3)
XI = fall(ti)
# ---- the wave: a wall of water that runs in from the left
def wave(x, y, f):
    c = -11 + 1.35 * (f - HIT); d = np.asarray(x) + .10 * np.asarray(y) - c; h = np.where(d > 0, np.exp(-(d / 6.) ** 2), np.exp(-(d / 13.) ** 2)); return h * (12.6 * (1 - .72 * np.clip((np.asarray(x) + 13) / 12., 0, 1))) * min(1., .55 + f / 45.) - 1.6 * np.exp(-((d - 11) / 7.) ** 2)
wave.key = "wave4"; SE = Sea(2.4, rings=((FI, 1.5, XI[0] + 1.4, 0.), (FI + 9, .9, XI[0] + 1.4, 0.)), extra=wave, seed=157 / 30.); SE.sheet(c=(-6, 0), r0=.8, r1=80, n1=150, S=216, level=WL, mat=pr.sea_mat(WL, .085, (-.7, 5.5), 5., 4., ("#0C3E63", "#2394B2", "#072B4D"), (float(XI[0]) + 1.4, 0.))); clockwork([SE.ob.data.materials[0]])
SH = md.ship(); RO = pr.empty(name="Roll"); SH.parent = RO; SH.location = (-2.6, .6, -.2); move(RO, SHIPM); C = room.Room(wrap=True); BO = pr.empty(name="Box"); C.root.parent = BO; move(BO, boxm)
# ---- the boy is thrown through the box
MID = .72
KP = [(1, (2.05, -.38, MID, 0, 40)), (16, (1.2, -.40, MID, 0, -60)), (30, (.1, -.42, MID, 0, -30)), (40, (-.5, -.42, MID + .05, -16, -10)), (54, (1.7, -.42, 1.0, 74, -4)), (62, (2.45, -.42, .80, 58, 0)), (86, (2.42, -.42, .86, 52, 0)), (98, (1.2, -.42, 1.42, 150, 0)), (108, (.35, -.42, 1.50, 235, 0)), (116, (1.5, -.42, .55, 300, 0)), (124, (1.3, -.42, .60, 330, 0)), (142, (1.2, -.42, MID, 352, 0))]
def where(f):
    x, y, z, r, yaw = spline(KP, f); stand = 1 - sm(34, 42, f); return boxm(f) @ Tr(x, y, z) @ Ry(r - stand * roll(f)) @ Rz(yaw) @ Tr(0, 0, -MID)
B = boy(0.); OUT_ = dict(hR=(.80, .15, .25), hL=(.80, .15, .25), eR=(.2, -.3, -.9), eL=(.2, -.3, -.9), fR=(.8, .1, .5), fL=(.8, .1, .5), mR=(0, 1, -.3), mL=(0, 1, -.3), gR="splay", gL="splay"); UPA_ = {**OUT_, "hR": (.45, .20, .80), "hL": (.60, .10, .62)}
brace = PO(**OUT_, tL=(.14, .05, 0), tR=(.14, -.05, 0), kn=(.4, .4), hip=(0, 0, -.06), spine=(6, 0, 0), face=FC["shock"]); st1 = PO(brace, tL=(.16, .28, .10), tR=(.10, -.22, 0), spine=(8, -10, 0), face=FC["scream"]); st2 = PO(brace, tL=(.10, -.22, 0), tR=(.16, .28, .10), spine=(8, 10, 0), face=FC["scream"])
fl1 = PO(**UPA_, tL=(.22, .30, .34), tR=(.10, -.12, .12), kn=(.4, .3), spine=(-10, 6, 6), head=(-12, 0, 6), face=FC["scream"]); fl2 = PO(fl1, hR=(.75, .1, .30), hL=(.35, .2, .85), tL=(.06, -.14, .12), tR=(.24, .32, .36), spine=(12, -8, -6), head=(6, 0, -8)); sq = PO(hR=(.30, .40, .10), hL=(.55, .25, .45), tL=(.10, .30, .40), tR=(.04, .10, .18), gR="splay", gL="splay", mR=(0, 1, 0), mL=(0, 1, 0), fR=(.4, .3, .8), fL=(.4, .3, .8), spine=(14, 0, 0), head=(-6, 0, 10), face=FC["flinch"])
perform(B, [(1, NF, [(1, 0, brace), (8, 6, st1), (16, 6, st2), (24, 6, st1), (33, 7, fl1), (44, 7, fl2), (55, 5, sq), (70, 6, PO(sq, face=FC["scream"])), (86, 7, fl1), (96, 7, fl2), (105, 7, fl1), (112, 4, PO(sq, face=FC["flinch"])), (128, 8, brace)], where)], seed=3.4, blinks=(), folder="cloth_s3"); fit_light(B, fill=.75); C.hammock()
# ---- water that flies
r = np.random.default_rng(4); n = 9000; y = r.uniform(-3, 16, n); up_ = r.uniform(5, 17, n) * (.75 + .35 * np.sin(y * 1.3)); L = np.stack([HIT - 3 + r.uniform(0, 9, n), np.full(n, -11.6) + r.uniform(-.8, .5, n), y, r.uniform(-3, .5, n), r.normal(1.5, 3., n), r.normal(-1.5, 2.2, n), up_, r.uniform(.03, .085, n)], 1); cr = (XI[0] + 1.6, 0., WL + .2)
SH1 = L[:1800].copy(); SH1[:, 7] *= 1.3; big = [crown(3000, FI, cr, 2.2, (2, 8), (5, 15), (.05, .13), 5, .4, 7), crown(1600, FI + 5, cr, 1.2, (1, 4), (6, 17), (.05, .12), 5, .4, 8)]; sml = [crown(9000, FI, cr, 2.2, (2, 10), (4, 17), (.012, .042), 7, .4, 9), crown(4500, FI + 1, (cr[0], -1.6, cr[2]), 1.0, (3, 11), (4, 12), (.010, .032), 9, .4, 10, (math.pi * 1.1, math.pi * 1.9)), L]
water("Wave", [SH1] + big, sml, floor=lambda x, y, f: SE.z(x, y, f) + WL, life=(1.5, 2.6), voxel=.05)
# ---- camera
bm = lambda f: np.array(boxm(f) @ Vector((0, 0, 1.3)))
CK_ = [(1, (3, -33, 5.5, -21, 14, 1.5, 0)), (18, (3, -33, 5.5, -19, 6, 1.0, -2)), (36, (-1, -34, 5.0, -4.5, 0, 1.5, 4)), (58, (1, -23, 4.2, .8, 0, 1.0, 7)), (76, (4.5, -17, 2.4, 3.6, 0, -.2, 6)), (92, (9., -15.5, -1.4, 7.6, 0, -2.4, 2)), (106, (12.4, -13.6, -4.2, *(XI + (0, 0, .4)), -2)), (142, (13.6, -10.5, -4.6, XI[0] + 2.2, 0, -5.2, 1))]
def cam(f): q = spline(CK_, f); return q[:3], q[3:6], q[6]
if a.get("cam") == "hook":                                      # the first second of the film: the same fall from close by, pictures 74 to 108 only (--stills)
    HX = [(60, (2.15, 0)), (86, (2.05, 0)), (98, (.9, 0)), (110, (.5, 0))]; HO_ = [(60, (.1, -2.9, .45, 8)), (78, (.0, -3.3, .55, 5)), (90, (-.3, -5.0, 1.1, -3)), (99, (-.4, -6.8, 1.8, -5)), (112, (-.4, -8.0, 2.3, -2))]
    def cam(f): t_ = np.array(boxm(min(f, FI + 3)) @ Vector((float(path(HX, f)[0]), -.3, 1.15))); q = spline(HO_, f); return t_ + q[:3], t_, q[3]
fly(cam, 30, [(HIT, .10), (FI, .16)]); rings(SE.ob, [(FI, 1.5, 6., 1.)]); sky("#A9BCC9", "#4A6B86", k=.75); sun(2.1, (.80, .88, 1.)); C.lamp(75., "#FFB765"); wrap_up(haze=.75, haze_color="#9FB3C1", start=24., depth=190.)
