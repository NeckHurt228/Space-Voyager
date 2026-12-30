# ---------------------------------------------------------------- characters (real rigged people, see human.py / cast.py / act.py)
import sys
sys.path.insert(0, HERE); os.environ.setdefault("MHDATA", os.path.join(HERE, "chars"))
import human, cast, act, looks, cloth
from human import P as PO, REST
kid = emp((.25, .02, 0), a.get("kr", -14., float)); KH = emp((0, 0, 1.3), 0, kid, s=1.13); cast.TEE = "#9C171D" if int(a.get("shot", "1")) >= 4 else cast.TEE; KID = cast.kid(kid)
sgt = emp((-.60, .16, 0), a.get("sr", 44., float)); SH = emp((0, 0, 1.7), 0, sgt, s=1.04); SGT = cast.sgt(sgt)
KTOP, STOP = KID.height, SGT.height; looks.blush(KID, .5); looks.blush(SGT, .20); looks.innermouth(KID); looks.innermouth(SGT); looks.creases(SGT); looks.stubble(SGT); SGT.ob["tash"] = looks.tash(SGT, cast.hairm("#120B07", "#4A3120"))
KID.hair = "hair_short02"; _hm = cast.hairm("#41230F", "#A2662F"); KID.ob["hair_locks"] = looks.locks(KID, "KidHair", _hm)
_rim = lambda p: KTOP - .082 if abs(p[0]) > .052 or p[1] > -.06 else -9.; KID.ob["low_locks"] = looks.locks(KID, "KidLow", _hm, n=620, top=.036, low=.024, lift=.05, wid=.022, rim=_rim); KID.ob["low_cap"] = looks.undercap(KID, "KidLowCap", _rim); LOW = [KID.ob["low_locks"], KID.ob["low_cap"]]
for o_ in LOW: o_.hide_render = True      # what still shows under a helmet
HS = emp((0, 0, 0), 0, sgt, s=1.0); VS = emp((0, 0, 0), 0, sgt); VS.scale = (1.10, 1.20, 1.0)                                    # helmet and plate carrier follow the skull and the chest
M["cordura"] = cast.cordura("Cordura", "#94794F"); GEAR = [load("sgt_" + n_, m_, HS) for n_, m_ in (("helmet", "camoh"), ("strap", "web"))]
GEAR += [load("sgt_" + n_, m_, VS) for n_, m_ in (("vest", "cordura"), ("radio", "black"), ("patch", "patch"))]
cb = emp((0, 0, 0), 0, sgt); box((0, 0, .02), (.115, .004, .155), m_wood("Clip", "#8A5A30", "#B98350", "Z"), par=cb, bev=.003); box((0, -.006, .012), (.100, .0015, .132), M["white"], par=cb, bev=0); box((0, -.010, .163), (.035, .006, .014), m_plain("Chrome", "#C9CDD2", .2, 1.), par=cb, bev=.004)
for i in range(6): box((-.02 + .01 * (i % 2), -.009, .095 - i * .036), (.060, .0008, .0035), M["black"], par=cb, bev=0)
CBP = np.array((-.17, -.345, 1.13)); CBR = human.rot((0, 0, 1), -26) @ human.rot((1, 0, 0), -24)
FIXK = [(KH, "head", (0, -.045, KTOP - .155), None), (KID.ob["hair_locks"], "head", (0, 0, 0), None), (LOW[0], "head", (0, 0, 0), None), (LOW[1], "head", (0, 0, 0), None)]
FIXS = [(SH, "head", (0, -.045, STOP - .150), None), (HS, "head", (0, -.050, STOP - .126), None), (VS, "spine02", (0, -.032, .030), None), (cb, "spine02", CBP, Matrix(CBR.tolist()))]
def board(q, f):
    """his right hand keeps hold of the clipboard"""
    D, X = SGT.solve(q); at = X["spine02"] + D["spine02"] @ (CBP + CBR @ np.array((-.085, .012, -.105)) - SGT.h["spine02"]); return SGT.grab(q, "R", at)
HOLD = dict(eR=(.75, -.5, -.6), fR=(-.62, .62, .48), mR=(-.45, -.35, .82), gR=(.45, .55, .55, .55, .55, .1))
def F(**k):
    d = {}
    for n, v in k.items(): d.update({n[:-2] + "Left": v, n[:-2] + "Right": v} if n.endswith("LR") else {n: v})
    return d
FC = dict(calm=F(mouthSmileLR=.12, browInnerUp=.05), smile=F(mouthSmileLR=.75, cheekSquintLR=.45, eyeSquintLR=.10, browOuterUpLR=.10, browInnerUp=.75, mouthDimpleLR=.3), grin=F(mouthSmileLR=.95, jawOpen=.30, mouthUpperUpLR=.35, cheekSquintLR=.6, eyeSquintLR=.1, browOuterUpLR=.20, browInnerUp=.95),
          laugh=F(mouthSmileLR=.9, jawOpen=.75, mouthUpperUpLR=.45, mouthLowerDownLR=.3, cheekSquintLR=.8, eyeSquintLR=.35, browOuterUpLR=.20, browInnerUp=1.05), shock=F(jawOpen=.95, eyeWideLR=1., browInnerUp=1., browOuterUpLR=.8, mouthStretchLR=.25, mouthFunnel=.25), awe=F(jawOpen=.45, eyeWideLR=.8, browInnerUp=.9, browOuterUpLR=.7),
          flinch=F(eyeBlinkLR=1., eyeSquintLR=.8, browDownLR=.8, noseSneerLR=.6, mouthStretchLR=.9, jawOpen=.18, cheekSquintLR=.7, mouthUpperUpLR=.4), sad=F(browInnerUp=1., mouthFrownLR=.9, jawOpen=.35, mouthLowerDownLR=.4, eyeSquintLR=.3, mouthShrugLower=.4), stern=F(browDownLR=.7, eyeSquintLR=.3, mouthFrownLR=.4, mouthPressLR=.3),
          angry=F(browDownLR=1., eyeSquintLR=.35, noseSneerLR=.55, mouthFrownLR=.55, mouthPressLR=.35, jawForward=.3), shout=F(browDownLR=.95, jawOpen=.62, mouthUpperUpLR=.55, mouthLowerDownLR=.55, noseSneerLR=.7, mouthStretchLR=.35, eyeWideLR=.25), oo=F(browDownLR=.9, jawOpen=.28, mouthFunnel=.9, mouthPucker=.4, noseSneerLR=.4),
          smirk=F(mouthSmileLeft=1.25, mouthSmileRight=.45, mouthDimpleLeft=.6, cheekSquintLeft=.6, browOuterUpLeft=1.1, browInnerUp=.15, browDownRight=.6, eyeSquintLR=.3, mouthUpperUpLeft=.3))
FA = lambda n, **k: {**FC[n], **F(**k)}
SAL = dict(hR=(.10, .36, .50), eR=(1, .05, -.10), fR=(-.80, -.12, .50), mR=(-.35, -.35, -.80), gR="flat")
UPA = lambda x=.30, z=.92, y=.08: dict(hR=(x, y, z), hL=(x, y, z), eR=(1, -.3, 0), eL=(1, -.3, 0), fR=(.15, 0, 1), fL=(.15, 0, 1), mR=(0, 1, 0), mL=(0, 1, 0), gR="splay", gL="splay")
HEAD = dict(hR=(-.10, .22, .52), hL=(-.10, .22, .52), eR=(1, .25, -.1), eL=(1, .25, -.1), fR=(-.55, -.25, .75), fL=(-.55, -.25, .75), mR=(-.8, -.2, -.5), mL=(-.8, -.2, -.5), gR="claw", gL="claw")
SHLD = dict(hR=(-.02, .42, .36), hL=(-.02, .42, .36), eR=(.9, .1, -.6), eL=(.9, .1, -.6), fR=(-.45, -.05, .9), fL=(-.45, -.05, .9), mR=(-.1, 1, .1), mL=(-.1, 1, .1), gR="splay", gL="splay")
def chinstrap(o, H, z0, s, gap=.006):
    """shortens the strap so it sits right under this person's chin (z0, s = height and size of the helmet on the head)"""
    V = np.array([v.co[:] for v in H.ob["body"].data.vertices]); f = V[(abs(V[:, 0]) < .012) & (V[:, 2] > H.h["head"][2] - .10)]; f = f[f[:, 1] < f[:, 1].min() + .045]; chin = f[:, 2].min(); me = o.data; P = cloth.co(me); top = P[:, 2].max(); lowz = P[:, 2].min(); want = (chin - gap - z0) / s; k = (top - want) / (top - lowz); P[:, 2] = top - (top - P[:, 2]) * k; me.vertices.foreach_set("co", P.ravel()); me.update(); print("chin", round(float(chin), 3), "strap was", round(z0 + lowz * s, 3), "factor", round(float(k), 2))
def webstrap(o, H, hz, s_=1., hy=-.050, gap=.0032, wide=.0105, thick=.0024):
    """flat webbing instead of the modelled cords: from inside the helmet over the cheeks to under the chin. It lies on the skin and follows the jaw. o = the modelled strap (its cords are cut away), hz = height of the helmet on the head, s_ = its size"""
    import bmesh
    from mathutils.bvhtree import BVHTree
    P = cloth.co(o.data); cut = P[:, 2] < np.interp(P[:, 1], (-.05, -.02, .04, .06), (.030, .016, -.004, -.004)); cut &= P[:, 1] > -.10; cut |= P[:, 2] < -.02; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(cut)[0]], context="VERTS"); bm.to_mesh(o.data); bm.free()
    m = looks.marks(H); V = m["V"]; me = H.ob["body"].data; bvh = BVHTree.FromPolygons(V.tolist(), [tuple(p.vertices) for p in me.polygons]); at = lambda p: np.array(p) * s_ + np.array([0, hy, hz]); f = V[(abs(V[:, 0]) < .014 * s_) & (V[:, 2] > m["lip"] - .085 * H.height / 1.8) & (V[:, 1] < m["nose"][1] + .075)]; low = f[f[:, 2].argmin()]; cz = np.array([0, low[1] + .002, low[2] - .003]); A = [[], [], [], []]; vv, ff, uv, nn = [], [], [], []
    def smooth(q, k): 
        for _ in range(k): q[1:-1] = q[1:-1] * .5 + (q[:-2] + q[2:]) * .25
        return q
    def lay(path, n=26, ends=(1, 1)):
        path = np.array(path); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; q = np.stack([np.interp(np.linspace(0, L[-1], n), L, path[:, j]) for j in range(3)], 1); q = smooth(q, 3); no = np.zeros_like(q)
        for it in range(6):
            for i in range(n):
                h, n_, _, d = bvh.find_nearest(q[i].tolist()); h, n_ = np.array(h), np.array(n_); sd = (q[i] - h) @ n_; no[i] = n_; want = gap * (1 if ends[0] or i > 0 else 1)
                if sd < want: q[i] = q[i] + n_ * (want - sd)
            if it < 5: a, b = q[0].copy(), q[-1].copy(); q = smooth(q, 2); q[0], q[-1] = a, b
        no = smooth(no, 4); no /= np.linalg.norm(no, axis=1, keepdims=True); return q, no
    def sweep(q, no, w=wide * s_, t=thick * s_):
        tan = np.gradient(q, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True); bi = np.cross(tan, no); bi /= np.linalg.norm(bi, axis=1, keepdims=True); no = np.cross(bi, tan); o0 = len(vv); C = [(-.5, 0), (-.46, .42), (-.2, .5), (.2, .5), (.46, .42), (.5, 0), (.46, -.4), (-.46, -.4)]; k = len(C)
        for i in range(len(q)):
            for c, (x, y) in enumerate(C): vv.append(q[i] + bi[i] * x * w + no[i] * y * t); uv.append((c / k, i / 6))
        for i in range(len(q) - 1):
            for c in range(k): ff.append((o0 + i * k + c, o0 + i * k + (c + 1) % k, o0 + (i + 1) * k + (c + 1) % k, o0 + (i + 1) * k + c))
        ff.extend([tuple(o0 + c for c in range(k))[::-1], tuple(o0 + (len(q) - 1) * k + c for c in range(k))])
    side = lambda p, s: np.array([p[0] * s, p[1], p[2]]); J = {}
    for s in (-1, 1):
        j = at((s * .066, -.040, -.070)); h, n_, _, _ = bvh.find_nearest(j.tolist()); j = np.array(h) + np.array(n_) * gap; J[s] = j
        sweep(*lay([at((s * .088, -.034, .022)), at((s * .092, -.034, .004)), j])); sweep(*lay([at((s * .070, .052, .004)), at((s * .076, .040, -.020)), j]))
    mid = lambda s: J[s] * .45 + side(cz, 1) * .55 + np.array([s * .016 * s_, -.004, -.004]); q, no = lay([J[-1], mid(-1), cz, mid(1), J[1]], 44); sweep(q, no); c = slice(17, 27); sweep(q[c] - no[c] * -.0012, no[c], wide * s_ * 2.0, thick * s_ * 1.5)      # chin pad
    for s in (-1, 1):                                                               # the buckle where the straps meet
        h, n_, _, _ = bvh.find_nearest(J[s].tolist()); n_ = np.array(n_); d = nrm_(cz - J[s]); sweep(np.array([J[s] - d * .009 * s_, J[s], J[s] + d * .009 * s_]) + n_ * .0016, np.array([n_] * 3), wide * s_ * 1.35, thick * s_ * 1.7)
    vv = np.array(vv); t = mathutils_kd(V[m["head"]]); ids = np.where(m["head"])[0]; ix = np.zeros((len(vv), 8), int); w = np.zeros((len(vv), 8))
    for i, p in enumerate(vv.tolist()):
        for k, (_, j, d) in enumerate(t.find_n(p, 8)): ix[i, k] = ids[j]; w[i, k] = 1 / (d + .004)
    w /= w.sum(1, keepdims=True); D = {}
    for k in m["names"]:
        if k.startswith("jaw"): d = (m["key"](k)[ix] * w[..., None]).sum(1) * 10 / H.scale; D[k] = np.stack([d[:, 0], d[:, 2], -d[:, 1]], 1).astype("f4")
    W = np.zeros((len(vv), len(H.order)), "f4"); W[:, H.order.index("head")] = 1; o2 = H.mesh("webstrap", vv, ff, np.array(uv)[np.concatenate([np.array(f_) for f_ in ff])], [M["web"]], None, W, D, 0); H.ob["webstrap"] = o2; return o2
def nrm_(v): return v / np.linalg.norm(v)
def mathutils_kd(P):
    from mathutils.kdtree import KDTree
    t = KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P.tolist())]; t.balance(); return t
webstrap(GEAR[1], SGT, STOP - .126)
def finish_people(n, fill=.55, rim=1.5, **kw):
    """after the acting is keyed: the T-shirt becomes real cloth and the people get their own soft light"""
    KID.ob["cloth"] = cloth.dress(KID, "outfit_male_casualsuit04", 0, range(1, n + 1), os.path.join(HERE, "cloth")); al = [o for H in (KID, SGT) for o in H.ob.values()]; sk = [o for H in (KID, SGT) for k, o in H.ob.items() if k.split("_")[0] in ("body", "eyes", "teeth", "tongue", "eyebrows", "eyelashes")]; return looks.castlight(al + GEAR, sk, fill=fill, rim=rim, **kw)
