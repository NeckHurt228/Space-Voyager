"""s9.py, 0:53.1 to 1:02.4: "So before he comes back, you pull a broken pallet out of the water, stand up the longest board, and tie a plastic sheet to it. Now you have a sail, a duck bed and a duck throne." - 278 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from raft import *
UPP, TOPP, LIFT, THUNK, TIE, FILL, C1, C2 = 12, 46, 66, 98, 116, 150, 196, 226               # pallet comes up; board goes up; sheet; wind; bed; throne
BED = (196, 225); THR = (226, NF); SE = Sea(1., seed=21.); SE.sheet(c=(0, 0), r0=.35, r1=26, n1=104, level=0.); clockwork([SE.ob.data.materials[0]]); IS = Island(sea_=SE); IM = lambda f: IS.M(f)
JOIN = 60; CUTS = (1, JOIN, 196, 226)
CK_ = [(1, (1.9, -6.9, 1.20, .15, -1.9, .62, -2)), (14, (1.65, -6.5, 1.10, .10, -1.95, .58, 1)), (48, (1.35, -6.4, 1.35, .08, -1.7, .92, -1)), (55, (1.25, -6.4, 1.35, .06, -1.6, .97, 0)), (59, (-1.2, -6.4, 1.5, 1.6, -1.0, 1.05, -4)),
       (60, (1.6, -5.8, 1.45, -2.4, .3, 1.15, 4)), (67, (-.35, -5.7, 1.35, -.85, .3, 1.15, 1)), (98, (.15, -6.2, 1.30, -.10, .3, 1.55, -1)), (118, (.8, -4.8, 1.5, .0, .5, 1.65, 1)), (146, (.7, -5.0, 1.4, .0, .5, 1.75, -1)), (164, (.3, -6.8, 1.0, .0, .4, 1.60, 2)), (190, (-.6, -7.0, .9, .0, .3, 1.60, -1)), (195, (-2.6, -6.6, 1.2, .6, 0, 1.5, -4)),
       (196, (2.2, -4.3, 2.0, -1.1, 0, 1.1, 4)), (203, (.35, -4.1, 1.95, -.05, -.25, .98, 1)), (220, (.15, -3.8, 1.90, -.05, -.25, .98, -1)), (225, (-1.9, -4.2, 1.8, 1.0, -.2, 1.0, -4)), (226, (2.5, -5.9, .8, -1.2, -.6, 1.3, 4)), (233, (.25, -5.6, .72, .0, -.6, 1.42, 1)), (262, (.10, -4.7, .82, .0, -.6, 1.44, -1)), (278, (-.06, -4.55, .86, .0, -.6, 1.45, 0))]
def cam(f):
    k = [q for q in CK_ if all((q[0] < c) == (f < c) for c in CUTS)]; q = spline(k, f); return q[:3], q[3:6], q[6]
fly(cam, 30, [(THUNK, .02)])
# ---- ducks: the island, a bed, a throne
r = np.random.default_rng(6); X = np.zeros((NF, IS.n * 3, 3), "f4")
def PRESS(f):
    if f < BED[0]: x, y = bpos(f); return [(x, y, .30, .10), (*MAST, .14, .06)]
    return [(0, -.1, .55, .05), (*MAST, .14, .06)]
ANG = lambda f: float(path([(1, 17), (LIFT, 17), (75, 30), (80, 34), (89, 62), (THUNK, 90)], f)); HS = 1.42                            # the board: angle over the ground, and where he holds it
BACK, SIDE, FACE_ = .39, lambda f: lerp(.20, .15, sm(84, 94, f)), 25                 # how far behind the place he holds, how far beside the board, how much he turns to it. Closer, and his right arm has to go through his own chest
def bpos(f):
    if f < JOIN: return tuple(path([(1, (.05, -1.95)), (UPP, (.05, -1.95)), (22, (.05, -1.86)), (28, (.05, -1.86)), (36, (.05, -1.70)), (40, (.05, -1.70)), (TOPP, (.05, -1.56)), (59, (.05, -1.54))], f))
    w = np.array([-HS * math.cos(rad(ANG(f))) - BACK, MAST[1] - SIDE(f)]); q = path([(1, (-.05, .34)), (FILL, (-.05, .34)), (FILL + 14, (-.42, -.12)), (195, (-.42, -.12))], f); return tuple(lerp(w, np.array(q, float), sm(THUNK + 3, TIE - 1, f)))
for f in range(1, NF + 1): X[f - 1] = tri(f, *moved(IM(f), *IS.local(f, PRESS(f))), IS.size)
flock("Island9", X)
BM, TM = Tr(0, -.32, topz - .06), Tr(0, -.56, topz - .09); heap("Bed", bed(), BED, BM, IM); heap("Throne", throne(), THR, TM, IM); KING = oneduck(None, .185)
# ---- the pallet, its longest board, the mast
PAL = md.pallet(half=(1.18, .40), broken=True); PAL2 = md.pallet(half=(1.18, .40), broken=True, gone=(3,)); r2 = random.Random(3)
TILT = lambda f: float(path([(1, 24), (UPP, 28), (22, 42), (28, 38), (36, 58), (40, 55), (TOPP, 76), (59, 74)], f)); PM = {}
def hang(f):
    """the pallet hangs from his real hands; in the second half it lies on the island"""
    if f >= JOIN: return IM(f) @ Tr(.38, -1.46, .33) @ Rz(3) @ Rx(19)
    if f not in PM:
        q = B.Q[f]; D, X_ = B.solve(q); P = []
        for sd in "LR": v = q["f" + sd]; sg = B.L[sd]["sg"]; P.append(X_["wrist." + sd] + human.nrm(D["spine01"] @ np.array([v[0] * sg, -v[1], v[2]], float)) * .085 * B.scale)
        w = [np.array(where(f) @ Vector(p_.tolist())) for p_ in P]; d = w[0] - w[1]; PM[f] = Tr(*((w[0] + w[1]) / 2)) @ Rz(math.degrees(math.atan2(d[1], d[0]))) @ Rx(TILT(f)) @ Tr(0, -.40, -.13)
    return PM[f]
BOA = md.board(long=ML_, wide=.115); base0 = np.array([MAST[0], MAST[1], mz])
def boardm(f): w = 3.0 * math.exp(-max(0, f - THUNK) * .12) * math.sin((f - THUNK) * .9) if f >= THUNK else 0; return IM(f) @ Tr(*base0) @ Ry(ANG(f) - 90 + w)
move(BOA, boardm); show([BOA], (JOIN, NF)); human.EXTRA["board"] = {f: np.array(boardm(f)) for f in range(JOIN, NF + 1)}
# ---- the sheet: rolled at the top, falls down, fills with wind
sail = lambda f: (float(path([(TIE, .06), (TIE + 6, .10), (TIE + 20, 1.0)], f)), sm(FILL, FILL + 12, f) * (1 + .22 * math.exp(-max(0, f - FILL - 10) * .10) * math.sin((f - FILL - 10) * .7)) + .06 * math.sin(f * .33) * sm(FILL + 10, FILL + 20, f), 0.)
rig(IM, sail, a.get("name", "s9"), TIE - 6, TIE, TIE + 20)
md.ropes("Net9", lambda u, v, f: skirt(u, v, IM(f)), 96, 6, NF, CACHE, sea, md.rope_mat(), .0125, 60, a.get("name", "s9"))
# ---- the boy
B = boy(.35); B.cloth_kw = dict(damp=.90); ST = dict(tL=(.10, .10, 0), tR=(.10, -.10, 0)); SQ = dict(hip=(0, -.16, -.42), tL=(.14, .10, 0), tR=(.14, .04, 0), kn=(.15, .15))          # he grips outside his knees: between them the arms went through his thighs
pull = PO(**SQ, spine=(54, 0, 0), head=(-26, 0, 0), eye=(0, -14), hR=(.34, .80, -.34), hL=(.34, .80, -.34), eR=(1, -.3, -.2), eL=(1, -.3, -.2), fR=(-.1, .5, -.9), fL=(-.1, .5, -.9), mR=(-.2, -.9, -.4), mL=(-.2, -.9, -.4), gR="fist", gL="fist", face=FC["effort"]); heave_ = PO(pull, hip=(0, -.20, -.22), spine=(24, 0, 0), head=(-14, 0, 0), face=FC["shout"]); got = PO(**ST, spine=(-3, 0, 0), head=(4, 0, 0), hR=(.30, .55, -.25), hL=(.30, .55, -.25), eR=(1, -.3, -.3), eL=(1, -.3, -.3), fR=(-.1, .8, -.5), fL=(-.1, .8, -.5), mR=(-.3, -.9, 0), mL=(-.3, -.9, 0), gR="fist", gL="fist", face=FC["grin"])
push = PO(tL=(.09, .20, 0), tR=(.09, -.20, .02), hip=(0, .04, -.05), spine=(12, 0, -24), head=(-14, 0, 18), hR=(.10, .55, .45), hL=(.10, .60, .30), eR=(1, -.2, -.5), eL=(1, -.2, -.5), fR=(-.1, .4, .9), fL=(-.1, .4, .9), mR=(0, 1, 0), mL=(0, 1, 0), gR=(.3, .5, .5, .5, .5, 0), gL=(.3, .5, .5, .5, .5, 0), face=FC["effort"]); crou = PO(push, tL=(.14, .16, 0), tR=(.14, -.06, 0), hip=(0, -.12, -.42), kn=(.5, .5), spine=(50, 0, -18), head=(-26, 0, 16)); push2 = PO(push, tL=(.09, -.20, .02), tR=(.09, .20, 0)); dust = PO(push, hip=(0, 0, 0), spine=(-3, 0, 0), head=(-20, 0, 0), eye=(0, 10), hR=(.14, .46, .14), hL=(.14, .46, .20), eR=(1, -.3, -.6), eL=(1, -.3, -.6), fR=(-.1, .7, .7), fL=(-.1, .7, .7), mR=(-.5, .7, 0), mL=(-.5, .7, 0), gR="relax", gL="relax", face=FC["proud"])
tie1 = PO(tL=(.07, .04, .02), tR=(.07, -.02, .02), yL=(4, 26), yR=(4, 26), hip=(0, .02, .04), spine=(-8, 0, 0), head=(-26, 0, 0), eye=(0, 12), hR=(.06, .30, .92), hL=(.06, .30, .92), eR=(1, -.2, 0), eL=(1, -.2, 0), fR=(-.3, .2, 1), fL=(-.3, .2, 1), mR=(-.2, 1, 0), mL=(-.2, 1, 0), gR="fist", gL="fist", face=FC["effort"]); tie2 = PO(tie1, hR=(.22, .24, .84), hL=(-.02, .36, .96), spine=(-8, 6, 6), head=(-26, 0, 8)); down = PO(tie1, hR=(.14, .52, .20), hL=(.14, .52, .20), hip=(0, 0, -.08), yL=(4, 0), yR=(4, 0), spine=(8, 0, 0), head=(-4, 0, 0), face=FC["shout"])
show_ = PO(**ST, hR=(.30, -.05, -.42), eR=(1, -.5, 0), fR=(-.8, .4, -.3), mR=(-.8, -.3, 0), gR="fist", hL=(.62, .20, .52), eL=(.6, -.2, -.8), fL=(.7, .3, .7), mL=(-.3, .5, .6), gL="splay", spine=(-6, 0, 12), head=(-4, 0, -4), face=FC["laugh"]); arms = PO(show_, hL=(.56, .28, .62), spine=(-8, 0, 2), head=(-15, 0, 20), eye=(6, 8), face=FC["proud"])
RE = dict(hR=(.30, -.10, .50), hL=(.30, -.10, .50), eR=(1, .3, .3), eL=(1, .3, .3), fR=(-.8, -.5, .1), fL=(-.8, -.5, .1), mR=(0, 1, 0), mL=(0, 1, 0), gR="flat", gL="flat"); lieb = PO(**RE, hip=(0, 0, 0), spine=(14, 0, 0), neck=(6, 0, 0), head=(4, 0, 26), tL=(.03, .06, .02), tR=(.03, .24, .34), kn=(.2, .2), yL=(18, 10), yR=(10, 0), face=FC["proud"]); lieb2 = PO(lieb, head=(2, 0, 30), face=FC["grin"], tR=(.03, .24, .36))
SIT = dict(hip=(0, -.04, -.42), tL=(.10, .40, .04), tR=(.12, .34, .02), kn=(.55, .55), yL=(20, 0), yR=(20, 0)); king = PO(**SIT, spine=(-8, 0, 0), head=(6, 0, 0), hR=(.28, .40, -.42), hL=(.28, .40, -.42), eR=(.9, -.5, -.2), eL=(.9, -.5, -.2), fR=(.05, .9, -.3), fL=(.05, .9, -.3), mR=(0, -.1, -1), mL=(0, -.1, -1), gR="relax", gL="relax", face=FC["proud"]); king2 = PO(king, spine=(2, 0, 0), head=(12, 0, -8), face=FC["smirk"]); king3 = PO(king, hR=(.20, .34, .36), eR=(.9, -.2, -.6), fR=(.3, .2, 1), mR=(-.2, 1, 0), gR="flat", head=(4, 4, -6), face=FC["smirk"])
zt = lambda x, y: float(dome(math.hypot(x, y))) - .075
def where(f):
    if f < BED[0]:
        x, y = bpos(f); ya = -4 if f < JOIN else 90 + FACE_ + (82 - FACE_) * sm(THUNK + 3, TIE - 2, f) - 178 * sm(FILL + 2, FILL + 12, f); return IM(f) @ Tr(x, y, zt(x, y) + .03 * abs(math.sin((f - 66) * .628)) * (JOIN < f < THUNK)) @ Rz(ya)
    if f < THR[0]: return IM(f) @ BM @ Tr(.80, .02, .32) @ LIEB
    return IM(f) @ TM @ Tr(0, -.12, .06) @ Rz(0)
LIEB = Matrix.LocRotScale(None, Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))), None).to_4x4()                          # on his back, head to the left, feet to the right
FAR = []; EXTRA_ = human.EXTRA.setdefault("gap", {}); PALM = .025                                             # from the middle of the hand to the skin of the palm
def mix(q, g, k): return {**q, **{n: tuple(lerp(np.array(q[n], float), np.array(g[n], float), k)) for n in ("hL", "hR")}}
def fix(q, f):
    g = None
    if f < JOIN: return q
    if f <= THUNK + 6:                                            # one palm flat on each side of the board, fingers round its front edge
        m = np.array(B.M.inverted() @ boardm(f)); u = [human.nrm(m[:3, j]) for j in range(3)]; k = 1 - sm(THUNK + 1, THUNK + 6, f)
        for sd, sg, at in (("R", 1, HS + .08 - .16 * sm(82, 96, f)), ("L", -1, HS - .08 - .16 * sm(82, 96, f))): g_ = B.L[sd]; fi = human.nrm(u[0] + .25 * u[2]); T = human.frame(fi, u[1] * sg) @ human.frame(g_["f"], g_["m"]).T; q = handmix(B, q, sd, m[:3, 3] + u[2] * at - u[0] * .025 - u[1] * sg * (.014 + PALM) - fi * .080 * B.scale, T, (.2, -.14, -.12, -.10, -.06, .1), k); EXTRA_.setdefault(sd, {})[f] = float(np.linalg.norm(B.handof(q, sd)[0] - (m[:3, 3] + u[2] * at - u[0] * .025 - u[1] * sg * (.014 + PALM) - fi * .080 * B.scale)))
        return q
    if TIE - 6 <= f <= TIE + 26: m = IM(f) @ YARD; w = math.sin(f * .75); g, k = [m @ Vector((.06 + .035 * w, -.03, .02 - .05 * w)), m @ Vector((-.06 + .035 * w, -.03, .02 + .05 * w))], sm(TIE - 6, TIE - 1, f) * (1 - sm(TIE + 21, TIE + 26, f))
    if g is None: return q
    gq = B.grab(B.grab(q, "R", local(B, g[0])), "L", local(B, g[1])); FAR.append((round(max(np.linalg.norm(gq["hL"]), np.linalg.norm(gq["hR"])), 2), f)) if k > .9 else None; return mix(q, gq, k)
mv = [(1, 0, pull), (UPP, 8, heave_), (20, 8, PO(pull, spine=(44, 0, 0), head=(-20, 0, 0))), (29, 7, heave_), (36, 4, PO(heave_, spine=(30, 0, 0))), (39, 7, got), (52, 5, PO(got, head=(6, 0, 10)))]; mv2 = [(JOIN, 0, crou), (LIFT + 1, 19, push)] + [(LIFT + 20 + 5 * i, 4, push2 if i % 2 == 0 else push) for i in range(3)] + [(THUNK + 2, 6, dust), (TIE - 9, 9, tie1)] + [(TIE + 5 * i, 4, tie2 if i % 2 == 0 else tie1) for i in range(5)] + [(TIE + 25, 6, down), (FILL + 2, 8, show_), (FILL + 24, 8, arms), (FILL + 36, 7, show_)]
mv2 = [(f - JOIN + 1, *b_) for f, *b_ in mv2]; perform(B, [(1, JOIN - 1, mv, where), (JOIN, BED[0] - 1, mv2, where), (BED[0], BED[1], [(1, 0, lieb), (12, 8, lieb2)], where), (THR[0], NF, [(1, 0, king), (9, 7, king2), (20, 7, king3), (36, 9, PO(king2, head=(4, 0, 6), face=FC["proud"]))], where)], fix, seed=8.3, blinks=(20, 60, 108, 172, 212, 244, 268), folder="cloth_s9"); fit_light(B); move(PAL, hang); move(PAL2, lambda f: IM(f) @ Tr(.38, -1.46, .33) @ Rz(3) @ Rx(19)); show([PAL], (1, JOIN - 1)); show([PAL2], (JOIN, NF)); print('KIT pallet edge heights', [round((hang(f) @ Vector((0, .40, .13))).z, 2) for f in (1, 12, 22, 30, 46)]); print('KIT farthest reach (1 = arm straight)', sorted(FAR, reverse=True)[::6][:9])
crowned(B, KING, lambda f: f >= THR[0], where)
# ---- water
up_ = lambda q: (.05 + 1.1 * math.sin(q * 57.), -2.62, .02); PW = [jet(1300, 28, 44, up_, (0, -.2, 1.7), (.006, .015), .9, 3, .28)]; dr = lambda q: np.array(hang(int(q)) @ Vector((1.1 * math.sin(q * 91.), -.38, .05))); PD = [jet(1800, 26, 46, up_, (0, -.2, 2.3), (.004, .012), 1.1, 4, .30), jet(1500, 30, 59, dr, (0, 0, -.2), (.004, .010), .2, 5, .28)]; water("Pal", PW, PD, floor=lambda x, y, f: SE.z(x, y, f), voxel=.020)
rr = np.random.default_rng(5); nf = 300; t_ = rr.uniform(0, 6.28, nf); q_ = rr.uniform(3.6, 15, nf); far_ = np.stack([q_ * np.cos(t_), q_ * np.sin(t_)], 1); far_ = far_[~((abs(far_[:, 0]) < 1.5) & (far_[:, 1] < 0))]; nf = len(far_); X = np.zeros((NF, nf * 3, 3), "f4"); fy = rr.uniform(0, 6.28, nf)
for f in range(1, NF + 1): fw, up = frame3(np.stack([np.cos(fy), np.sin(fy), 0 * fy], 1), SE.n(far_[:, 0], far_[:, 1], f)); X[f - 1] = tri(f, np.c_[far_, SE.z(far_[:, 0], far_[:, 1], f) - .03], fw, up, np.full(nf, SZ))
flock("Far9", X); del X
sky(); sun(); wrap_up()
