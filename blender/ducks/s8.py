"""s8.py, 0:45.2 to 0:52.0: "But a shark takes a bite, and forty ducks scream in his mouth at once. He gets so scared that he spits them out and swims home." - 204 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from raft import *
LEAP, BITE, SQ0, FEAR, SPIT, FLEE = 15, 29, 58, 114, 152, 170; K = 1.15; BC = np.array([1.72, -.62])
SE = Sea(1., rings=((BITE, .16, 2.6, -.4), (FLEE + 6, .10, 3.6, 0)), seed=14.); SE.sheet(c=(1., 0), r0=.35, r1=26, n1=104, level=0., mat=pr.sea_mat(center=(2.6, -.3))); clockwork([SE.ob.data.materials[0]]); IS = Island(sea_=SE)
bump_ = lambda f: math.exp(-max(0, f - BITE) * .10) * math.sin((f - BITE) * .55) * (f >= BITE); IM = lambda f: IS.M(f) @ Tr(-.10 * abs(bump_(f)), 0, -.12 * bump_(f)) @ Ry(9 * bump_(f)) @ Rx(-3 * bump_(f))
CK_ = [(1, (-.35, -7.6, 1.25, .55, 0, 1.0, 1)), (14, (-.1, -7.4, 1.15, 1.05, 0, .85, -1)), (BITE, (.5, -6.9, 1.10, 1.75, -.2, .75, 2)), (46, (1.55, -5.0, .80, 2.35, -.75, .50, -2)), (72, (1.75, -3.7, .72, 2.40, -.90, .42, 1)), (104, (1.78, -3.35, .70, 2.44, -.92, .42, -1)), (FEAR + 8, (1.75, -3.6, .95, 2.55, -.80, .58, 1)), (146, (1.85, -3.5, .92, 2.62, -.75, .58, -1)), (SPIT + 1, (1.80, -3.55, .92, 2.62, -.75, .58, -1)), (SPIT + 14, (.35, -6.9, 1.25, 1.45, -.4, .75, 2)), (FLEE + 6, (-.6, -7.0, 1.6, 1.5, 0, .85, -1)), (188, (-1.6, -6.6, 2.1, 2.6, 1.0, .75, -2)), (204, (-1.9, -6.3, 2.2, 3.4, 2.0, .75, -1))]
fly(lambda f: (lambda q: (q[:3], q[3:6], q[6]))(spline(CK_, f)), 30, [(BITE, .07), (SPIT, .03)])
# ---- the shark
S = md.shark(scale=K); mouth = lambda M: np.array(M @ Vector((1.45 * K, 0, -.10 * K)))
def at_mouth(x, y, z, yaw, pitch, roll=0.): R3 = Rz(yaw) @ Ry(-pitch) @ Rx(roll); o = R3 @ Vector((1.45 * K, 0, -.10 * K)); return Tr(x - o.x, y - o.y, z - o.z) @ R3
def lerpM(A, B_, u): return A.lerp(B_, u)
def shk(f):
    sw = 3.5 * math.sin(f * .55)
    if f <= LEAP: u = f / LEAP; return Tr(lerp(8.4, 5.9, u), lerp(2.2, .75, u), -1.0 + .10 * u) @ Rz(202 + sw)
    if f <= BITE: u = (f - LEAP) / (BITE - LEAP); m = at_mouth(lerp(4.3, 1.85, u), lerp(.25, -.55, u), lerp(-.8, .16, u) + 1.25 * math.sin(math.pi * u) ** 1.0, 197, 34 * (1 - u) - 14 * u, 6 * u); s = Tr(lerp(5.9, 4.6, min(1, u * 2)), .7, -.9) @ Rz(202) @ Ry(-20 * min(1, u * 3)); return lerpM(s, m, sm(0, .35, u))
    shake = (6 * math.sin((f - BITE) * 1.35) * math.exp(-max(0, f - BITE - 12) * .12)) if f < SQ0 + 6 else 0; trem = sm(SQ0, SQ0 + 10, f) * (1 - sm(SPIT - 2, SPIT, f)); b = at_mouth(1.85, -.55, .16, 197 + shake, -14, 6); v = .012 * trem; hold_ = at_mouth(2.50 + v * math.sin(f * 2.3) + .55 * sm(FEAR, FEAR + 14, f), -.98 + .40 * sm(FEAR, FEAR + 14, f), .44 + .06 * sm(FEAR, FEAR + 14, f) + .02 * math.sin(f * .15) + v * math.sin(f * 2.9), 248 + shake + 3 * math.sin(f * .07), 17 + 5 * sm(FEAR, FEAR + 12, f) - 12 * bell(SPIT + 5, 6, f), 3 * math.sin(f * .09))
    if f < FLEE - 4: return lerpM(b, hold_, sm(BITE + 7, BITE + 22, f))
    u = (f - FLEE + 4) / 30; yaw = 250 + 185 * sm(FLEE - 4, FLEE + 12, f); d = 6.6 * max(0, u - .22) ** 1.4; g = Tr(3.35 + d * .93, .30 + d * .50, -.42 - .35 * sm(FLEE, FLEE + 20, f) + .22 * abs(math.sin(f * .45)) * sm(FLEE + 6, FLEE + 14, f)) @ Rz(yaw + 9 * math.sin(f * .9)) @ Ry(-10); return lerpM(hold_, g, sm(FLEE - 4, FLEE + 8, f))
move(S["root"], lambda f: (lambda m: Matrix.LocRotScale(m.translation, m.to_quaternion(), Vector((K, K, K))))(shk(f))); S["root"].scale = (K, K, K)
jaw = lambda f: float(path([(1, 4), (LEAP + 3, 8), (BITE - 4, 46), (BITE, 9), (BITE + 8, 7), (BITE + 20, 21), (SPIT - 8, 20), (SPIT - 3, 12), (SPIT + 1, 46), (SPIT + 14, 44), (FLEE + 2, 14), (NF, 10)], f)) + (2.6 * math.sin(f * 1.9) * sm(SQ0, SQ0 + 6, f) * (1 - sm(SPIT - 6, SPIT - 2, f)))
wide = lambda f: sm(FEAR - 40, FEAR - 26, f) * .45 + sm(FEAR - 3, FEAR + 4, f) * .55
for f in range(1, NF + 1):
    S["jaw"].rotation_euler = (0, rad(jaw(f)), 0); S["jaw"].keyframe_insert("rotation_euler", frame=f); w = wide(f)
    for j, t in enumerate(S["tail"]): t.rotation_euler = (0, 0, rad((8 + 14 * j) * math.sin(f * (.55 if f < FLEE else 1.1) - j * .9))); t.keyframe_insert("rotation_euler", frame=f)
    for e in S["eyes"]["white"]: k = 1 + .42 * w + .03 * w * math.sin(f * 2.1); e.scale = (k, k, k); e.keyframe_insert("scale", frame=f)
    for e in S["eyes"]["pupil"]: k = 1 - .48 * sm(FEAR - 3, FEAR + 4, f); e.scale = (1, k, k); e.rotation_euler = (0, rad(18 * bell(BITE + 34, 14, f) + 8 * math.sin(f * .8) * w), rad(6 * math.sin(f * 1.3) * w)); e.keyframe_insert("scale", frame=f); e.keyframe_insert("rotation_euler", frame=f)
    for e in S["eyes"]["lid"]: e.rotation_euler = (0, rad(18 * (1 - w) - 82 * w), 0); e.keyframe_insert("rotation_euler", frame=f)
for e in S["eyes"]["white"] + S["eyes"]["pupil"] + S["eyes"]["lid"] + S["tail"] + [S["jaw"]]: lin(e)
# ---- ducks: the island with a hole, the mouthful, crumbs that fly
r = np.random.default_rng(8); d0 = np.linalg.norm(IS.P - BC, axis=1); jag = .56 + .07 * np.sin(np.arctan2(*(IS.P - BC).T) * 7); gone = d0 < jag; gi = np.where(gone)[0]; r.shuffle(gi); NM = 44; mi, fi = gi[:NM], gi[NM:]; print("KIT bitten ducks", len(gi))
ML = np.array([(1.22 + .150 * i + r.normal(0, .012), (j - (nj - 1) / 2) * .165 + r.normal(0, .012), -.005 + .100 * l + r.normal(0, .008)) for l in range(3) for i, nj in enumerate(((4, 5, 4, 4, 2), (4, 4, 4, 3, 0), (3, 4, 3, 0, 0))[l]) for j in range(nj)])[:NM]; NM = len(ML); mi = mi[:NM]; myaw = r.normal(0, .35, NM); X = np.zeros((NF, IS.n * 3, 3), "f4"); PRESS = lambda f: [(*bpos(f), .30, .10)]
def bpos(f): return tuple(path([(1, (0., -.02)), (BITE + 2, (0., -.02)), (BITE + 12, (-.45, -.12)), (SPIT, (-.45, -.12)), (SPIT + 14, (-.25, -.10)), (FLEE + 10, (.10, -.12)), (NF, (.12, -.12))], f))
def mduck(f):
    """the ducks between his teeth"""
    J = shk(f) @ Matrix.Diagonal((K, K, K, 1)) @ Tr(S["hinge"], 0, -.10) @ Ry(jaw(f) * .62) @ Tr(-S["hinge"], 0, 0); trem = sm(SQ0, SQ0 + 8, f) * (1 - sm(SPIT - 1, SPIT, f)); P = ML + np.c_[.010 * np.sin(f * 2.7 + myaw * 40), .010 * np.sin(f * 3.1 + myaw * 60), .016 * np.abs(np.sin(f * 1.6 + myaw * 50))] * trem; tl = .16 * trem * np.sin(f * 1.5 + myaw * 70); fw = np.stack([np.cos(myaw), np.sin(myaw), .15 + tl * 2], 1); up = np.stack([-.15 - tl * 2, tl, np.ones(NM)], 1); fw, up = frame3(fw, up); m = np.array(J); R3 = np.array(J.to_quaternion().to_matrix()); return P @ m[:3, :3].T + m[:3, 3], fw @ R3.T, up @ R3.T
P1, F1, U1 = mduck(SPIT + 1); fwd = np.array(shk(SPIT + 1).to_quaternion() @ Vector((1, 0, 0))); VO = fwd[None] * r.uniform(5., 9.5, (NM, 1)) + r.normal(0, .9, (NM, 3)) + (0, 0, 2.2); TO = SPIT + 1 + np.sort(r.uniform(0, 8, NM))[::-1][np.argsort(-ML[:, 0])[::-1].argsort()]
a0_ = moved(IM(BITE - 1), *IS.local(BITE - 1, [(0., -.02, .30, .10)]))[0][fi]; q0 = r.uniform(0, 1, (len(fi), 2)); LT = relax(np.stack([1.15 + 2.6 * q0[:, 0], -2.35 - 2.5 * q0[:, 1]], 1), .26, 90); vz = r.uniform(2.6, 5.4, len(fi)); la = (vz + np.sqrt(vz ** 2 + 19.62 * np.maximum(a0_[:, 2], .01))) / 9.81; VC = np.c_[(LT - a0_[:, :2]) / ((1 - np.exp(-.25 * la)) / .25 + .10)[:, None], vz]; ax = r.normal(0, 1, (IS.n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); spn = r.uniform(4, 11, IS.n)
def spinv(v, a_, t): c, s_ = np.cos(t)[:, None], np.sin(t)[:, None]; return v * c + np.cross(a_, v) * s_ + a_ * (a_ * v).sum(1, keepdims=True) * (1 - c)
def throw(P, V, fw, up, f, t0, idx, drag=.25):
    """flies, lands on water, floats"""
    q = np.maximum(0, (f - t0) / 30); Z = P[:, 2] + V[:, 2] * q - 4.905 * q * q; XY = P[:, :2] + V[:, :2] * ((1 - np.exp(-drag * q)) / drag)[:, None]; land = (V[:, 2] + np.sqrt(V[:, 2] ** 2 + 19.62 * np.maximum(P[:, 2], .01))) / 9.81; dn = q > land; XYl = P[:, :2] + V[:, :2] * ((1 - np.exp(-drag * land)) / drag)[:, None] + V[:, :2] * .10 * (1 - np.exp(-2.5 * np.maximum(0, q - land)))[:, None]; XY = np.where(dn[:, None], XYl, XY); s_ = SE.z(XY[:, 0], XY[:, 1], f) - .03 - .16 * np.exp(-4 * np.maximum(0, q - land)) * np.sin(10 * np.maximum(0, q - land)); a_ = spn[idx] * np.minimum(q, land); fw, up = spinv(fw, ax[idx], a_), spinv(up, ax[idx], a_); k = np.clip((q - land) * 4, 0, 1)[:, None] * dn[:, None]; up = up * (1 - k) + np.array([0, 0, 1.]) * k + 1e-4; fw, up = frame3(fw + 1e-4, up); return np.c_[XY, np.where(dn, s_, Z)], fw, up
for f in range(1, NF + 1):
    P, fw, up = moved(IM(f), *IS.local(f, PRESS(f))); sz = IS.size.copy()
    if f >= BITE:
        a0, b0, c0 = moved(IM(BITE - 1), *IS.local(BITE - 1, PRESS(BITE - 1))); P[fi], fw[fi], up[fi] = throw(a0[fi], VC, b0[fi], c0[fi], f, np.full(len(fi), BITE), fi); sz[gi[NM + len(fi):]] = 0
        if f <= SPIT: P[mi], fw[mi], up[mi] = mduck(f)
        else: A, Fv, Uv = mduck(min(f, SPIT + 9)); B2 = throw(A if f < SPIT + 1 else P1, VO, F1, U1, f, TO, mi); w = (f > TO)[:, None]; P[mi], fw[mi], up[mi] = np.where(w, B2[0], A), np.where(w, B2[1], Fv), np.where(w, B2[2], Uv)
    X[f - 1] = tri(f, P, fw, up, sz)
flock("Island8", X); rr = np.random.default_rng(5); nf = 260; t_ = rr.uniform(0, 6.28, nf); q_ = rr.uniform(4.6, 15, nf); far_ = np.stack([q_ * np.cos(t_), q_ * np.sin(t_)], 1); far_ = far_[~((abs(far_[:, 0] - 1) < 3.6) & (far_[:, 1] < 1.8) & (far_[:, 1] > -9))]; nf = len(far_); X = np.zeros((NF, nf * 3, 3), "f4"); fy = rr.uniform(0, 6.28, nf)
for f in range(1, NF + 1): fw, up = frame3(np.stack([np.cos(fy), np.sin(fy), 0 * fy], 1), SE.n(far_[:, 0], far_[:, 1], f)); X[f - 1] = tri(f, np.c_[far_, SE.z(far_[:, 0], far_[:, 1], f) - .03], fw, up, np.full(nf, SZ))
flock("Far8", X); del X
def net(u, v, f):
    P = skirt(u, v)
    if f >= BITE: d = P[..., :2] - BC; l = np.linalg.norm(d, axis=-1, keepdims=True); k = 1 + (np.maximum(l, .62) / np.maximum(l, .05) - 1) * min(1, (f - BITE + 1) / 4); P = np.concatenate([BC + d * k, P[..., 2:] - .16 * (l < .60) * min(1, (f - BITE + 1) / 4)], -1)
    m = np.array(IM(f)); return P @ m[:3, :3].T + m[:3, 3]
md.ropes("Net8", net, 96, 6, NF, CACHE, sea, md.rope_mat(), .0125, 60, a.get("name", "s8"))
# ---- the boy on top
B = boy(.7); ST = dict(tL=(.09, .04, 0), tR=(.09, -.04, 0)); OUTA = dict(hR=(.80, .15, .25), hL=(.80, .15, .25), eR=(.2, -.3, -.9), eL=(.2, -.3, -.9), fR=(.8, .1, .5), fL=(.8, .1, .5), mR=(0, 1, -.3), mL=(0, 1, -.3), gR="splay", gL="splay")
PROUD = PO(**ST, hR=(.30, -.05, -.42), hL=(.30, -.05, -.42), eR=(1, -.5, 0), eL=(1, -.5, 0), fR=(-.8, .4, -.3), fL=(-.8, .4, -.3), mR=(-.8, -.3, 0), mL=(-.8, -.3, 0), gR="fist", gL="fist", spine=(-5, 0, 0), head=(7, 0, 10), face=FC["proud"]); SEE = PO(PROUD, **{k: v for k, v in OUTA.items() if k[1] == "L"}, spine=(0, 0, 14), head=(4, 0, 40), eye=(10, -4), face=FC["shock"]); JUMP = PO(**OUTA, tL=(.12, .16, .34), tR=(.14, .06, .30), kn=(.4, .4), spine=(12, 0, 10), head=(0, 0, 30), face=FC["scream"]); BAL = PO(**OUTA, tL=(.16, .06, 0), tR=(.16, -.08, 0), hip=(0, 0, -.10), kn=(.4, .4), spine=(10, 8, 14), head=(4, 0, 38), face=FC["shock"]); EARS = PO(tL=(.10, .06, 0), tR=(.10, -.06, 0), hip=(0, 0, -.07), hR=(-.06, .10, .50), hL=(-.06, .10, .50), eR=(1, .3, .1), eL=(1, .3, .1), fR=(-.35, -.3, .9), fL=(-.35, -.3, .9), mR=(-1, 0, 0), mL=(-1, 0, 0), gR="flat", gL="flat", spine=(12, 0, 10), head=(8, 0, 30), face=FC["flinch"]); EARS2 = PO(EARS, spine=(16, 5, 14), head=(10, 6, 34)); HUH = PO(**ST, hR=(.20, .16, -.62), hL=(.26, .22, -.55), spine=(6, 0, 18), head=(2, 0, 38), eye=(6, -4), face=FC["huh"]); POINT = PO(**ST, hL=(.55, .62, .20), eL=(.8, -.2, -.6), fL=(.5, .85, .1), mL=(-.4, .2, -1), gL="point" if "point" in getattr(human, "HANDS", {}) else (.2, .0, 1, 1, 1, 0), hR=(.05, .30, -.35), eR=(1, 0, -.4), fR=(-.8, .4, -.2), mR=(0, -1, 0), gR="fist", spine=(-8, 0, 24), head=(-6, 0, 24), face=FC["laugh"]); POINT2 = PO(POINT, spine=(8, 0, 24), head=(4, 4, 22))
hop = lambda f: .34 * math.sin(math.pi * min(1, max(0, (f - BITE) / 13)))
def where(f): x, y = bpos(f); return IM(f) @ Tr(x, y, float(dome(math.hypot(x, y))) - .075 + hop(f)) @ Rz(-8 + 14 * sm(8, 16, f) - 6 * sm(FLEE, FLEE + 14, f))
perform(B, [(1, NF, [(1, 0, PROUD), (9, 5, SEE), (BITE - 1, 4, JUMP), (BITE + 11, 5, BAL), (BITE + 22, 7, PO(BAL, spine=(10, -8, 14))), (SQ0 + 1, 6, EARS), (SQ0 + 14, 8, EARS2), (SQ0 + 28, 8, EARS), (SQ0 + 42, 8, EARS2), (FEAR + 6, 8, HUH), (SPIT - 1, 4, PO(JUMP, tL=(.12, .06, 0), tR=(.12, -.06, 0))), (SPIT + 14, 7, HUH), (FLEE + 8, 6, POINT), (FLEE + 16, 5, POINT2), (FLEE + 23, 5, POINT)], where)], seed=7.7, blinks=(6, 48, 118, 140, 178), folder="cloth_s8"); fit_light(B)
# ---- comic squeaks around the mouth
yel, blk = plain("SqY", "#FFD21A", .5, .3), plain("SqK", "#15151A", .6, .2)
for t_ in (yel, blk): b_ = next(n for n in t_.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b_.inputs["Emission Color"].default_value = b_.inputs["Base Color"].default_value; b_.inputs["Emission Strength"].default_value = .35
for i, (f0, x, y, z, ro, sz) in enumerate(((60, 1.98, -1.6, 1.16, 10, .19), (67, 2.44, -2.0, .13, -8, .16), (75, 2.62, -1.6, 1.22, -7, .18), (83, 1.92, -2.0, .12, 8, .16), (91, 2.18, -1.6, 1.30, 5, .21), (99, 2.46, -2.0, .10, -6, .17))):
    e = pr.empty(name="Squeak"); t1 = kit.text("SQUEAK!", font="Anton-Regular", size=sz, extrude=.012, loc=(0, 0, 0), material=yel); t2 = kit.text("SQUEAK!", font="Anton-Regular", size=sz, extrude=.012, loc=(.0, .02, 0), material=blk); t2.location = (0, .02, 0); bl = [t2]
    for w_ in range(9): t3 = t2.copy(); bpy.context.scene.collection.objects.link(t3); t3.location = (.017 * math.cos(w_ * .698), .02, .017 * math.sin(w_ * .698)); bl.append(t3)
    for t in [t1] + bl: t.parent = e; t.rotation_euler = (rad(90), 0, 0)
    def mm(f, f0=f0, x=x, y=y, z=z, ro=ro): u = f - f0; k = 0.001 if u < 0 or u > 22 else (ease(0, 5, u, 2.5) * (1 + .35 * math.exp(-((u - 3) / 2.) ** 2))) * (1 - sm(17, 22, u)); return ((x + .010 * math.sin(f * 2.6), y, z + .10 * u / 22 + .010 * math.sin(f * 3.1)), (0, -ro, -10), max(k, .001))
    move(e, mm, scale=True); show([e], (f0, f0 + 22))
# ---- water
mo = lambda f: mouth(shk(f)); c1 = (2.7, -.2, 0.); L1 = [crown(3400, BITE - 1, c1, .75, (.8, 3.2), (2., 6.4), (.014, .034), 6, .4, 3), jet(1500, LEAP + 1, LEAP + 9, lambda q: (*np.array(shk(q).translation)[:2], .0), (-1.6, -.5, 2.6), (.014, .034), 1.0, 4, .35), jet(1500, SPIT, SPIT + 9, mo, fwd * 7.5 + (0, 0, 1.6), (.012, .028), .8, 5, .12), crown(1800, FLEE + 3, (3.6, .2, 0), .7, (.8, 2.8), (1.6, 5.), (.014, .032), 6, .4, 6)]
fl_ = lambda q: (*np.array(shk(q).translation)[:2], .02); L2 = [crown(5200, BITE - 1, c1, .75, (.8, 4.2), (2., 7.4), (.004, .015), 8, .4, 7), jet(2600, LEAP, LEAP + 12, lambda q: (*np.array(shk(q).translation)[:2], .0), (-1.6, -.5, 3.), (.004, .014), 1.5, 8, .4), jet(2600, SPIT, SPIT + 12, mo, fwd * 7. + (0, 0, 1.6), (.004, .012), 1.6, 9, .12), crown(3400, FLEE + 3, (3.6, .2, 0), .7, (.8, 3.6), (1.6, 6.), (.004, .014), 8, .4, 10), jet(4200, FLEE + 8, NF, fl_, (-1.6, -.8, 1.9), (.004, .012), 1.0, 11, .30), jet(260, SQ0, SPIT, mo, (-.2, -.4, -.2), (.004, .009), .5, 12, .2)]
water("Shk", L1, L2, floor=lambda x, y, f: SE.z(x, y, f), voxel=.021); rings(SE.ob, [(BITE, .8, 2.0, 1.1), (FLEE + 4, .7, 2.2, 1.)]); sky(); sun(); wrap_up()
