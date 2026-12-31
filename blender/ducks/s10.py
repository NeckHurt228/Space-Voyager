"""s10.py, 1:00.6 to 1:11.2: "But three days later, the wind blows you right back into the harbor, where your best friend is still looking for you in a trash can. He finds you, so now it's his turn to hide, and he climbs into a container." - 319 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from raft import *
import room
GUST, BUMP, POP, RUN, IN_, SHUT_ = 38, 86, 186, 236, 262, 290; RX = -5.2; CAN = np.array([-5.35, .55]); BOX = np.array([.70, .35, .20])
# ---- harbor in the morning sun, as in s1, but another container stands open
SE = Sea(.45); SE.sheet(c=(RX, -11), r1=30, n1=104, level=-1.7, cut=lambda x, y: y > -2.4); clockwork([SE.ob.data.materials[0]]); room.quay(-2.5); md.freight((8.6, .1, 0), "#D9A12B"); md.crane((-13.5, 17, 0)); md.crane((13, 24, 0), "#D9722B"); r_ = random.Random(5)
for i, x in enumerate((-13.4, -6.7, 0, 6.7, 13.4)):
    for j in range(2):
        for z in range((3, 2, 2, 3, 2)[i]): md.freight((x + r_.uniform(-.1, .1), 7.6 + 2.75 * j, 2.68 * z), md.COLS[(i * 3 + z * 5 + j * 2) % 8])
TC = md.trashcan((*CAN, 0)); md.bollard((-7.9, -2.2, 0)); md.junk((CAN[0] + .1, CAN[1] - .35, 0)); CB = md.CutBox(None, None, "#C8452F"); CB.root.location = BOX; CB.root.rotation_euler[2] = rad(180); b = md.Bld(); b.ribbed(md.L, md.H / 2, (0, -md.W, md.H / 2), (0, -1, 0), (1, 0, 0), .05); w_ = b.obj("BoxFront", bpy.data.materials.get("BoxPaint") or CB.sheet.data.materials[0], CB.root); q = w_.modifiers.new("s", "SOLIDIFY"); q.thickness = .022; q.offset = 0
card = [pr.card_mat("Card", "#BD8A54", "#8F6238"), pr.plain("Tape", "#DDBB82", .35, .5)]
for i, (x, y, z, ro) in enumerate(((1.75, .60, .0, 2), (1.75, .05, .0, -3), (1.75, -.52, .0, 1), (1.73, .35, .34, 4), (1.76, -.20, .34, -2), (2.3, .3, .0, 0), (2.3, -.4, .0, 3), (2.3, .1, .68, 0))): c = pr.Carton(room.BH, card, CB.root, lambda h, z_: md.stamp(h, z_, "TOYS")); c.root.location = (-x + .45, y, z + .01); c.root.rotation_euler[2] = rad(90 + ro); c.key(1, (0, 0, 0, 0), room.SHUT)
for d, sg in zip(CB.doors, (-1, 1)):
    for f in range(1, NF + 1): k = sm(SHUT_ + (2 if sg > 0 else 0), SHUT_ + 11 + (2 if sg > 0 else 0), f) ** 1.5; d.rotation_euler = (0, 0, rad(sg * (1 - k) * 112 + (f > SHUT_ + 12) * 2.2 * math.exp(-(f - SHUT_ - 12) * .5) * abs(math.sin((f - SHUT_ - 12) * 1.1)) * sg)); d.keyframe_insert("rotation_euler", frame=f)
    lin(d)
for d, sg in zip(CB.doors, (-1, 1)):                              # lock bars on the outside, seen when the doors are shut
    b = md.Bld()
    for y in (.33, .85): b.tube([(.05, -sg * y, .08), (.05, -sg * y, md.H - .08)], .022, 8, 0); b.box((.06, -sg * y, 1.05), (.03, .05, .07), 0); b.beam((.09, -sg * y, 1.05), (.09, -sg * (y - .26), 1.05), .025, .045, 0)
    b.obj("DoorBarsOut", [md.paint("BoxBar", "#B9BFC0", .3, .35, .3, .6)], d, .006)
lamp((BOX[0] - 2.2, BOX[1] - .2, 2.3), 16., "#FFE2B8", .3)
# ---- the raft: slow, then the wind takes it
def ry(f):
    if f <= GUST: return -26.6 + .9 * f / GUST
    u = min(1, (f - GUST) / (BUMP - GUST)); return -25.7 + 20.8 * (.12 * u + .88 * u * u) - .22 * bell(BUMP + 5, 4, f) * (f > BUMP)
IS = Island(sea_=SE); kick = lambda f: math.exp(-max(0, f - BUMP) * .13) * math.sin((f - BUMP) * .5) * (f >= BUMP); fast = lambda f: sm(GUST + 2, GUST + 20, f) * (f < BUMP); IM = lambda f: Tr(RX, ry(f), -1.7) @ IS.M(f) @ Rx(-13 * kick(f) + 5.5 * fast(f) + 1.5 * fast(f) * math.sin(f * .7)) @ Tr(0, 0, .16 * abs(kick(f)) + .05 * fast(f)) @ Rz(180)
# ---- camera: beside him, round to the back of the throne, over the edge of the quay to the trash can, both of them, the container
def rl(x, y, z, f): return np.array([RX - x, ry(f) - y, z - 1.62])
CR_ = [(1, (1.05, -4.7, 1.45, .02, -.6, 1.32, -1)), (34, (1.35, -4.3, 1.50, .02, -.6, 1.34, 1)), (47, (4.3, -2.6, 1.9, -.2, -.7, 1.25, 4)), (59, (4.6, 3.0, 2.6, -1.6, -2.6, 1.15, 3)), (72, (3.4, 5.6, 2.75, -1.3, -6.0, 1.4, 0)), (100, (3.2, 5.6, 2.75, -1.2, -6.0, 1.5, 0))]
CW_ = [(84, (-8.35, -10.3, 1.15, -5.35, .9, .25, 0)), (99, (-7.1, -5.4, 1.65, -5.6, .55, .85, -3)), (112, (-5.05, -3.5, 1.35, -5.32, .55, 1.02, 0)), (178, (-5.20, -2.75, 1.22, -5.35, .55, 1.06, 0)), (188, (-5.60, -4.05, 1.42, -5.58, .35, 1.02, 0)), (232, (-5.56, -3.85, 1.40, -5.54, .30, 1.0, 0)), (248, (-5.3, -2.7, 1.42, -3.7, .15, .98, -2)), (266, (-4.75, -.75, 1.45, -2.0, .32, 1.08, 1)), (284, (-3.95, .28, 1.36, -1.0, .35, 1.24, 0)), (302, (-3.98, .34, 1.32, -1.0, .35, 1.24, 0)), (319, (-3.90, .35, 1.36, -1.0, .35, 1.24, 0))]
def cam(f):
    q = spline(CR_, f); A = np.r_[rl(*q[:3], f), rl(*q[3:6], f), q[6]]; w = sm(84, 99, f); q = A if f < 84 else lerp(A, spline(CW_, f), w) if f < 99 else spline(CW_, f); return q[:3], q[3:6], q[6]
fly(cam, 30, [(BUMP, .07), (SHUT_ + 13, .03)])
# ---- the ducks (after the camera: far ducks get a simpler model)
GONE = 116; TM = Tr(0, -.56, topz - .09); X = np.zeros((NF, IS.n * 3, 3), "f4")
for f in range(1, GONE): P, fw, up = IS.local(f, [(0, -.66, .5, .05), (*MAST, .14, .06)]); P[:, 2] += .10 * abs(kick(f)) * (.4 + np.abs(np.sin(IS.ph[:, 0] * 3 + f * .5))); X[f - 1] = tri(f, *moved(IM(f), P, fw, up), IS.size)
flock("Island10", X); del X; heap("Throne10", throne(), (1, GONE), TM, IM, 0); gust = lambda f: (1., .16 + .10 * math.sin(f * .16) + 1.05 * sm(GUST, GUST + 9, f) * (1 + .20 * math.exp(-max(0, f - GUST - 8) * .10) * math.sin((f - GUST - 8) * .7)) - .55 * sm(BUMP, BUMP + 8, f), .012 * sm(GUST, GUST + 6, f)); Y_, SL_ = rig(IM, gust, a.get("name", "s10")); BO = md.board(long=ML_, wide=.115); move(BO, lambda f: IM(f) @ Tr(*MAST, mz)); PAL = md.pallet(broken=True); move(PAL, lambda f: IM(f) @ Tr(.86, -1.40, .28) @ Rx(16)); N_ = md.ropes("Net10", lambda u, v, f: skirt(u, v, IM(min(f, GONE))), 96, 6, NF, CACHE, sea, md.rope_mat(), .0125, 60, a.get("name", "s10")); KING = oneduck(None, .185)
# ---- you
B = boy(0.); SIT = dict(hip=(0, -.04, -.42), tL=(.10, .40, .04), tR=(.12, .34, .02), kn=(.55, .55), yL=(20, 0), yR=(20, 0)); bore = PO(**SIT, spine=(14, -8, 0), neck=(6, 0, 0), head=(2, -14, 0), hR=(.10, .30, .16), eR=(.8, .2, -.9), fR=(-.3, .1, .95), mR=(-.6, -.6, 0), gR="fist", hL=(.28, .40, -.42), eL=(.9, -.5, -.2), fL=(.05, .9, -.3), mL=(0, -.1, -1), gL="relax", face=FC["deadpan"]); bore2 = PO(bore, spine=(16, -10, 0), head=(6, -18, 0), face=FA("deadpan", eyeBlinkLR=.35)); back = PO(**SIT, spine=(-14, 0, 0), head=(-6, 0, 0), hR=(.36, .30, -.40), hL=(.36, .30, -.40), eR=(.9, -.5, -.2), eL=(.9, -.5, -.2), fR=(.05, .9, -.3), fL=(.05, .9, -.3), mR=(0, -.1, -1), mL=(0, -.1, -1), gR="claw", gL="claw", face=FC["awe"]); yes = PO(back, spine=(-2, 0, 0), hR=(.36, .20, .88), eR=(1, -.3, .1), fR=(.1, .1, 1), mR=(-.2, 1, 0), gR="fist", hL=(.36, .20, .88), eL=(1, -.3, .1), fL=(.1, .1, 1), mL=(-.2, 1, 0), gL="fist", face=FC["laugh"])
fl1 = PO(hR=(.80, .1, .45), hL=(.75, .3, .15), eR=(.2, -.3, -.9), eL=(.2, -.3, -.9), gR="splay", gL="splay", tL=(.18, .34, .30), tR=(.16, -.22, .22), kn=(.4, .4), spine=(4, 0, 0), head=(-14, 0, 0), face=FC["scream"]); fl2 = PO(fl1, hR=(.75, .3, .15), hL=(.80, .1, .45), tL=(.16, -.22, .22), tR=(.18, .34, .30)); ST = dict(tL=(.09, .05, 0), tR=(.09, -.04, 0)); arms = PO(**ST, hR=(-.12, .34, -.10), hL=(-.12, .36, -.02), eR=(1, .1, -.5), eL=(1, .1, -.5), fR=(-1, .15, .15), fL=(-1, .15, .1), mR=(0, -1, 0), mL=(0, -1, 0), gR="flat", gL="flat", spine=(-5, 0, 6), head=(6, -8, 10), face=FC["smirk"])
shrug_ = PO(**ST, shrug=(.8, .8), hR=(.42, .34, -.12), hL=(.42, .34, -.12), eR=(.6, -.4, -.8), eL=(.6, -.4, -.8), fR=(.7, .6, .2), fL=(.7, .6, .2), mR=(0, .2, 1), mL=(0, .2, 1), gR="flat", gL="flat", spine=(-2, 0, 0), head=(4, 12, 6), face=FA("smirk", browInnerUp=.6)); turn_ = PO(**ST, hL=(.28, .80, .18), eL=(.8, -.2, -.6), fL=(.1, 1, .1), mL=(-.4, .2, -1), gL=(.2, .0, 1, 1, 1, 0), hR=(.30, -.05, -.42), eR=(1, -.5, 0), fR=(-.8, .4, -.3), mR=(-.8, -.3, 0), gR="fist", spine=(6, 0, 4), head=(8, 0, 4), face=FC["grin"]); cnt = PO(**ST, spine=(8, 0, 0), head=(12, 0, 0), face=F(eyeBlinkLR=1., mouthSmileLR=.6, jawOpen=.2)); cnt2 = PO(cnt, head=(6, 0, 0), face=F(eyeBlinkLR=1., mouthSmileLR=.6, jawOpen=.5))
S0, S1 = None, np.array([-7.6, .9, 0.])
def seat(f): return IM(f) @ TM @ Tr(0, -.12, .06)
def whereB(f):
    if f <= BUMP: return seat(f)
    if f < 106: u = min(1, (f - BUMP) / 16); m = seat(BUMP); p = lerp(np.array(m.translation), S1, u) + (0, 0, 1.7 * 4 * u * (1 - u)); return Tr(*p) @ Rz(180 + 30 * u) @ Rx(26 * math.sin(math.pi * u))
    return Tr(lerp(-7.25, -6.42, sm(174, 192, f)), .12, .03 * abs(math.sin(f * .55)) * (174 < f < 192)) @ Rz(lerp(58, 8, sm(RUN - 6, RUN + 4, f)))
def face_hands(H, q, k, off, fing, palm, sides="LR", grip=(.04, .04, .04, .04, .04, .1)):
    """hands at the own face: off = place next to the eyes, seen from the head"""
    if k <= .01: return q
    q0 = {x + s_: q[x + s_] for x in "hfmeg" for s_ in sides}; q = dict(q); D, X = H.solve(q); ch, hd = D["spine01"], D["head"]; eye = (H.h["eye.L"] + H.h["eye.R"]) / 2
    for s_ in sides: sg = 1 if s_ == "L" else -1; lo = lambda v: (lambda w: (float(w[0]) * sg, -float(w[1]), float(w[2])))(ch.T @ hd @ np.array(v, float)); q["f" + s_] = lo((fing[0] * sg, fing[1], fing[2])); q["m" + s_] = lo((palm[0] * sg, palm[1], palm[2])); q["e" + s_] = (1, .1, -.5); q["g" + s_] = grip
    D, X = H.solve(q)
    for s_ in sides: sg = 1 if s_ == "L" else -1; q = H.grab(q, s_, X["head"] + D["head"] @ (eye + np.array([off[0] * sg, off[1], off[2]]) - H.h["head"]), .07)
    return {**q, **{x: tuple(lerp(np.array(v, float), np.array(q[x], float), min(1., k)).tolist()) for x, v in q0.items()}}
perform(B, [(1, BUMP, [(1, 0, bore), (14, 12, bore2), (GUST + 1, 5, back), (GUST + 16, 8, yes)], whereB), (BUMP + 1, 105, [(1, 0, fl1), (4, 4, fl2), (9, 4, fl1), (14, 4, fl2)], whereB), (106, NF, [(1, 0, arms), (POP + 14 - 105, 6, PO(arms, head=(0, 0, 4), face=FC["grin"])), (POP + 26 - 105, 6, shrug_), (POP + 38 - 105, 6, turn_), (RUN - 105, 7, cnt), (RUN + 9 - 105, 5, cnt2), (RUN + 17 - 105, 5, cnt)], whereB)], fix=lambda q, f: face_hands(B, q, sm(RUN, RUN + 7, f), (.034, -.050, -.012), (-.45, -.05, .9), (0, 1, 0)), seed=9.1, blinks=(8, 30, 200, 226), folder="cloth_s10"); crowned(B, KING, lambda f: f <= BUMP, whereB)
# ---- your best friend, head first in the trash can
P = friend(); wob = lambda f: 4.5 * math.sin(f * .62) * (f < POP) + 9 * math.exp(-max(0, f - POP) * .12) * math.sin((f - POP) * .6) * (f >= POP); move(TC, lambda f: Tr(*CAN, 0) @ Ry(wob(f)) @ Rx(2.5 * math.sin(f * .47) * (f < POP)))
UPSD = lambda f: Tr(*CAN, 0) @ Ry(wob(f) * 1.25) @ Rx(2.5 * math.sin(f * .47)) @ Tr(.0, .02, P.height + .26 + .035 * math.sin(f * .9)) @ Rz(25 + 9 * math.sin(f * .21)) @ Rx(180); hid = dict(hR=(.06, .10, 1.0), hL=(.06, .10, 1.0), eR=(1, -.3, .1), eL=(1, -.3, .1), fR=(0, 0, 1), fL=(0, 0, 1), gR="claw", gL="claw"); k1 = PO(**hid, tL=(.10, .34, .30), tR=(.12, -.24, .12), kn=(.5, .2), face=FC["effort"]); k2 = PO(**hid, tL=(.12, -.24, .12), tR=(.10, .34, .30), kn=(.2, .5), face=FC["effort"]); k3 = PO(**hid, tL=(.30, .05, .06), tR=(.30, .05, .06), face=FC["effort"])
STAND = Tr(-4.55, .12, 0); jmp = PO(fl1, face=FC["shock"]); find = PO(tL=(.10, .10, 0), tR=(.10, -.08, 0), spine=(6, 0, 0), head=(-2, 0, 0), hR=(.10, .92, .10), eR=(.8, -.2, -.6), fR=(-.05, 1, .05), mR=(-.6, 0, -1), gR=(.2, .0, 1, 1, 1, 0), hL=(.42, .10, -.30), eL=(1, -.4, 0), fL=(.3, .4, -.7), mL=(-.6, 0, -.6), gL="splay", face=FC["scream"]); find2 = PO(find, spine=(-3, 0, 0), head=(-8, 0, 0), face=FC["laugh"]); idea = PO(**ST, spine=(4, 0, -10), head=(4, 0, -34), eye=(-12, 0), hR=(.05, .36, -.16), hL=(.05, .36, -.16), eR=(1, -.2, -.4), eL=(1, -.2, -.4), fR=(-.7, .5, .4), fL=(-.7, .5, .4), mR=(-.8, 0, .1), mL=(-.8, 0, .1), gR="flat", gL="flat", face=FC["grin"])
def run_(r1, **k): h, t = dict(hR=(.10, .48, -.05), fR=(-.2, .7, .7), hL=(.22, -.42, -.40), fL=(0, .4, -.8)), dict(tL=(.04, .52, .14), tR=(.04, -.42, .22)); g = dict(eR=(.7, -.8, -.2), eL=(.7, -.8, -.2), mR=(-.9, 0, 0), mL=(-.9, 0, 0), gR="fist", gL="fist"); sw = {**h, **t} if r1 else {**{x[:-1] + ("L" if x[-1] == "R" else "R"): v for x, v in {**h, **t}.items()}}; return PO(**{**g, **sw, "hip": (0, 0, -.05), "spine": (16, 0, 0), "head": (-8, 0, 0), "kn": (.1, .1), "face": FC["grin"], **k})
hush = PO(**ST, hip=(0, 0, -.06), spine=(9, 0, 0), head=(-10, 0, 0), hL=(.24, .10, -.70), face=F(mouthPucker=.9, mouthFunnel=.3, eyeWideLR=.3, browOuterUpLR=.7)); hush2 = PO(hush, spine=(10, 0, 0), head=(-9, 7, 0), face=F(mouthSmileLR=1., eyeSquintLR=.4, browOuterUpLR=.6, cheekSquintLR=.6))
def whereP(f):
    if f <= POP: return UPSD(f)
    if f <= POP + 11: u = (f - POP) / 9; u = min(1, u); m = UPSD(POP).lerp(STAND @ Rz(-52), sm(0, 1, u)); return Tr(0, 0, 1.0 * math.sin(math.pi * u)) @ m
    if f <= RUN: return STAND @ Rz(lerp(-52, -20, sm(RUN - 14, RUN - 6, f)))
    p = path([(RUN, (-4.55, .12, 0)), (RUN + 1, (-4.50, .12, 0)), (IN_ - 6, (-2.75, .30, 0)), (IN_ + 3, (-2.15, .33, .21)), (IN_ + 13, (-1.22, .35, .21))], f) if f > RUN + 22 else np.r_[lerp(-4.55, -2.75, (lambda u: u ** 1.4)((f - RUN) / 20.) if f <= RUN + 20 else 1), lerp(.12, .30, (f - RUN) / 22), .05 * abs(math.sin((f - RUN) * .63))]
    return Tr(*p) @ Tr(0, 0, .10 * bell(IN_ - 1, 4, f)) @ Rz(lerp(-20, 90, sm(RUN - 1, RUN + 5, f)) - 180 * sm(IN_ + 7, IN_ + 17, f))
KK = [(1, 0, k1)] + [(1 + 7 * i, 6, (k2, k1, k2, k3, k1, k3)[i % 6]) for i in range(1, 26)]; RR = [(1, 3, run_(0))] + [(1 + 5 * i, 4, run_(i % 2)) for i in range(1, 5)] + [(IN_ - 5 - RUN, 5, run_(1, tL=(.06, .40, .34), tR=(.04, -.10, 0))), (IN_ + 1 - RUN, 5, run_(0, tR=(.06, .34, .26), tL=(.04, -.10, 0))), (IN_ + 7 - RUN, 5, run_(1)), (IN_ + 13 - RUN, 6, hush), (SHUT_ - RUN, 7, hush2)]
perform(P, [(1, POP, KK, whereP), (POP + 1, RUN, [(1, 0, jmp), (8, 4, PO(find, hip=(0, 0, -.12))), (13, 5, find), (22, 6, find2), (34, 7, PO(find2, head=(2, 8, 0), face=FC["huh"], hR=(.20, .16, -.62), gR="relax")), (43, 5, idea)], whereP), (RUN + 1, NF, RR, whereP)], fix=lambda q, f: face_hands(P, q, sm(IN_ + 14, IN_ + 20, f) * (1 - sm(SHUT_ + 1, SHUT_ + 8, f)), (.0, -.075, -.085), (.12, -.10, 1.), (.7, .5, 0), "R", (.3, .0, 1, 1, 1, 0)), seed=5.2, blinks=(POP + 30, RUN + 40), cloth_on=False, folder="cloth_s10p"); fit_light(B, P)
pe = bpy.data.objects["BananaPeel"].copy(); bpy.context.scene.collection.objects.link(pe); pe.parent = P.KH; pe.location = (.01, .02, .150); pe.rotation_euler = (rad(-8), rad(6), rad(40)); pe.scale = (1.15,) * 3; show([pe], (POP - 1, NF))
# ---- what he throws out of the can
paper = bpy.data.materials.get("Paper"); rr = random.Random(9)
for i in range(13):
    f0 = 84 + i * 8; rd = rr.uniform(.04, .06); v, fc = pr.ball((0, 0, 0), (rd, rd, rd * .85), seg=12, ring=8); v = [Vector(q) * rr.uniform(.82, 1.12) for q in v]; o = pr.mesh("Throw", v, fc, paper if i % 3 else bpy.data.materials["TinA" if i % 2 else "TinB"], None, False); V = (rr.choice((-1, 1)) * rr.uniform(.7, 1.6), rr.uniform(-1.7, -.5), rr.uniform(3.2, 4.4)); T = (V[2] + math.sqrt(V[2] ** 2 + 19.62 * .85)) / 9.81
    move(o, lambda f, f0=f0, V=V, T=T, i=i: (lambda q: ((CAN[0] + V[0] * min(q, T) + V[0] * .12 * (1 - math.exp(-3 * max(0, q - T))), CAN[1] + V[1] * min(q, T) + V[1] * .12 * (1 - math.exp(-3 * max(0, q - T))), max(.045, .9 + V[2] * min(q, T) - 4.905 * min(q, T) ** 2) + .10 * abs(math.sin(9 * max(0, q - T))) * math.exp(-4 * max(0, q - T))), (min(q, T) * 500, min(q, T) * 300 + i * 40, 0)))(max(0, f - f0) / 30)); show([o], (f0, NF))
# ---- wind and spray
bow = lambda q: (RX + 1.9 * math.sin(q * 7.3), ry(q) + 1.75 * (.6 + .4 * abs(math.cos(q * 7.3))), -1.62); L1 = [jet(2600, GUST + 10, BUMP, bow, lambda q: (1.4 * math.sin(q * 7.3), 6. * fast(q), 2.4), (.010, .026), .7, 3, .12), crown(1500, BUMP - 1, (RX, -2.75, -1.6), .9, (.1, 1.2), (2.2, 5.6), (.012, .028), 4, .4, 5)]; L2 = [jet(6000, GUST + 8, BUMP, bow, lambda q: (1.8 * math.sin(q * 7.3), 5. * fast(q), 2.8), (.004, .012), 1.2, 4, .15), jet(1500, GUST - 4, GUST + 24, lambda q: (RX + 3 * math.sin(q * 5.1), ry(q) - 6, -.3 + 1.3 * math.sin(q * 3.3)), (0, 19, .4), (.004, .010), 1.2, 6, .6), crown(2600, BUMP - 1, (RX, -2.75, -1.6), 1.1, (.2, 1.8), (2.4, 6.6), (.004, .013), 5, .4, 7)]
water("Har", L1, L2, floor=lambda x, y, f: SE.z(x, y, f) - 1.7, voxel=.021)
sky("#FFE0BF", "#5BA4EA"); sun(3.7, (1., .87, .68)); fi = sun(1.9, (1., .82, .62), (1.6, 4.2, 2.6), "Morning"); fi.data.use_shadow = False
for f, v in ((1, 1.9), (44, 1.9), (62, 0.)): fi.data.energy = v; fi.data.keyframe_insert("energy", frame=f)
wrap_up(haze=.42, haze_color="#FBE3CC", start=20.)
