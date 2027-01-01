"""human.py: a real, dressed, rigged person for Blender from CC0 MakeHuman data: skeleton, 52 face controls, eyes, teeth, hair, clothes.
Character space: he faces -Y, his left is +X, Z up, feet on 0.  Poses are plain dictionaries (see REST), blended with springy follow-through."""
import os, math, numpy as np, bpy, mh
from mathutils import Matrix, Vector
TX = os.path.join(mh.A, "textures")
KEEP = ["root", "pelvis.L", "pelvis.R", "spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head", "eye.L", "eye.R"] + [f"{b}.{s}" for s in "LR" for b in ["clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"] + [f"finger{i}-{j}" for i in range(1, 6) for j in (1, 2, 3)] + ["upperleg01", "upperleg02", "lowerleg01", "lowerleg02", "foot"]]
FACE = sorted(f[:-7] for f in os.listdir(mh.FU) if f.endswith(".target"))
nrm = lambda v: v / max(1e-9, float(np.linalg.norm(v)))
def rot(ax, deg):
    ax = nrm(np.asarray(ax, float)); t = math.radians(deg); c, s = math.cos(t), math.sin(t); x, y, z = ax; K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def frame(a, b):
    """a turned frame: first axis a, second as close to b as possible"""
    a = nrm(a); b = nrm(b - a * float(a @ b)); return np.stack([a, b, np.cross(a, b)], 1)
def eul(p, r, y): return rot((0, 0, 1), y) @ rot((0, 1, 0), r) @ rot((1, 0, 0), p)      # pitch forward +, roll towards his left +, yaw towards his left +
def partrot(R, k):
    """the same turn, only k of it"""
    c = np.clip((np.trace(R) - 1) / 2, -1, 1); t = math.acos(c)
    if t < 1e-5: return np.eye(3)
    return rot((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]), math.degrees(t) * k)
# ---------------------------------------------------------------- pose language
# hands: position from the shoulder in arm lengths (out, front, up); pole = where the elbow points; f = finger direction; m = where the palm faces
REST = dict(hip=(0, 0, 0), hipr=(0, 0, 0), spine=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), eye=(0, 0), shrug=(0, 0),
            hL=(.16, .10, -.93), hR=(.16, .10, -.93), eL=(.35, -1, 0), eR=(.35, -1, 0), fL=(0, .16, -1), fR=(0, .16, -1), mL=(-1, .15, 0), mR=(-1, .15, 0),
            gL=(.30, .28, .32, .36, .42, .12), gR=(.30, .28, .32, .36, .42, .12), tL=(0, 0, 0), tR=(0, 0, 0), yL=(8, 0), yR=(8, 0), kn=(.1, .1))
HAND = dict(relax=(.30, .28, .32, .36, .42, .12), flat=(.10, .02, .02, .02, .03, .05), splay=(-.25, -.05, -.05, -.05, -.05, .9), fist=(1.25, 1.06, 1.08, 1.10, 1.12, 0), point=(1.25, .02, 1.08, 1.10, 1.12, 0), hold=(.55, .62, .64, .66, .68, .1), claw=(.2, .45, .45, .45, .45, .7))
def P(base=REST, face=None, **kw):
    q = dict(base); q["face"] = dict(base.get("face", {})) if face is None else dict(face)
    for k, v in kw.items(): q[k] = HAND[v] if isinstance(v, str) else tuple(v)
    return q
# ---------------------------------------------------------------- what a real wrist can do
def handframes(g, Dl):
    """the frame of a relaxed hand on this forearm: fingers along the forearm, palm inwards, thumb on the side the elbow bends to"""
    l = Dl @ g["l"]; t0 = nrm(np.cross(Dl @ g["n"], l)); so = nrm(g["side"] - g["f"] * float(g["side"] @ g["f"])); ch = 1. if float(np.cross(so, g["f"]) @ g["m"]) > 0 else -1.; return np.stack([l, ch * np.cross(t0, l), t0], 1), np.stack([g["f"], ch * np.cross(so, g["f"]), so], 1)
def wrist_angles(g, Dl, Dh):
    """(bend towards the palm, side towards the thumb, forearm turned: + palm down, - palm up) in degrees"""
    N, H0 = handframes(g, Dl); r = N.T @ Dh @ H0; x, w = r[2, 1] - r[1, 2], 1 + np.trace(r); tau = 2 * math.atan2(x, w) if abs(x) + abs(w) > 1e-9 else math.pi; tau = (tau + math.pi) % (2 * math.pi) - math.pi; f = rot((1, 0, 0), math.degrees(tau)).T @ r[:, 0]; return math.degrees(math.atan2(f[1], f[0])), math.degrees(math.asin(max(-1, min(1, f[2])))), math.degrees(tau) * g["sg"]
WRIST = dict(bend=(-58, 62), side=(-30, 18), twist=(-85, 85)); KNEE = (10, 6, 10)            # how far a real wrist goes, and how softly it stops there
def soft(x, lo, hi, k):
    """nothing happens well inside the limits, near them the value slows down and never gets past"""
    x = np.asarray(x, float); a, b = hi - k, lo + k; return np.where(x > a, a + k * (1 - np.exp(-np.maximum(x - a, 0) / k)), np.where(x < b, b - k * (1 - np.exp(-np.maximum(b - x, 0) / k)), x))
def mean_turn(Rs, w):
    u, _, v = np.linalg.svd(np.einsum("i,ijk->jk", w, Rs)); return u @ np.diag([1, 1, np.sign(np.linalg.det(u @ v))]) @ v
def step_deg(R): return np.degrees(np.arccos(np.clip((np.einsum("ijk,ijk->i", R[:-1], R[1:]) - 1) / 2, -1, 1)))
def steady(R, most=24., keep=None):
    """takes the flips out of a row of hand turns: where the hand turns faster than `most` degrees per picture, the turn starts earlier and ends later"""
    R = R.copy(); n = len(R)
    for _ in range(400):
        d = step_deg(R) if n > 1 else np.zeros(0)
        if not len(d) or d.max() <= most: break
        hot = np.zeros(n, bool)
        for i in np.nonzero(d > most)[0]: hot[max(1, i - 1):min(n - 1, i + 3)] = True
        if n > 2 and (d[0] > most or d[-1] > most): hot[0] |= d[0] > most; hot[-1] |= d[-1] > most
        if keep is not None:
            hot &= ~keep
            if not hot.any(): break
        N = R.copy()
        for i in np.nonzero(hot)[0]: a, b = max(0, i - 1), min(n - 1, i + 1); N[i] = mean_turn(R[[a, i, b]], np.array([.34, .36, .30]) if a != i != b else np.array([.5, .2, .3]))
        R = N
    return R
LOG = {} if os.environ.get("POSELOG") else None; EXTRA = {}              # EXTRA: camera and things in the hands, for the tools outside Blender
def dump(path):
    """every pose of this scene and the measures of its people, so that the arms can be checked outside Blender (ducks/joints.py)"""
    import pickle; out = {}
    for n, (s, Q) in LOG.items(): out[n] = dict(Q=Q, **{k: getattr(s, k) for k in ("L", "h", "t", "par", "order", "names", "scale", "height", "reach", "W", "map")}, V=s.toblend(s.V[:13380]), F=np.array([f for f in mh.base()["faceVerts"] if f.max() < 13380]))
    out["extra"] = EXTRA; pickle.dump(out, open(path, "wb")); print("KIT poses of", {n: len(v["Q"]) for n, v in out.items() if "Q" in v})
class Human:
    def __init__(s, name, V, skin, wear, mats, parent, scale=1., hair_mat=None, face_gain=1., sub=1, solid={}):
        s.name = name; s.V = V; B = mh.base(); s.scale = scale; b0 = mh.bw(V); s.z0 = min(float(mh.bw(mh.fit(f"proxies/{p}.pack", V)["pos"])[:, 2].min()) for p in wear if p.startswith("shoes")); s.sc = bpy.context.scene; s.root = parent
        s.names = [b["name"] for b in B["meta"]["bones"]]; par = {b["name"]: b["parent"] for b in B["meta"]["bones"]}; J = B["meta"]["joints"]; s.toblend = lambda v: (mh.bw(v) - np.array([0, 0, s.z0])) * scale
        Pj = lambda k: s.toblend(V[J[k]].mean(0)).astype(float)
        s.h = {n: Pj(n + "____head") for n in s.names}; s.t = {n: Pj(n + "____tail") for n in s.names}
        def up(n):
            while n and n not in KEEP: n = par.get(n)
            return n
        s.map = {n: up(n) or "root" for n in s.names}; s.map.update({n: "spine02" for n in s.names if n.startswith("breast")}); s.par = {n: (up(par[n]) if par.get(n) else None) for n in KEEP}; s.order = []
        def walk(n): s.order.append(n); [walk(c) for c in KEEP if s.par[c] == n]
        walk("root"); kid = {n: i for i, n in enumerate(s.order)}; W = np.zeros((19158, len(s.order)), "f4"); vi = np.repeat(np.arange(19158), np.diff(B["wOff"])); np.add.at(W, (vi, np.array([kid[s.map[s.names[b]]] for b in B["wBone"]])), B["wVal"]); s.W = W
        # skeleton
        ad = bpy.data.armatures.new(name); s.arm = bpy.data.objects.new(name + "_rig", ad); s.sc.collection.objects.link(s.arm); s.arm.parent = parent; bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode="EDIT")
        for n in s.order:
            e = ad.edit_bones.new(n); e.head = s.h[n]; e.tail = s.t[n] if np.linalg.norm(s.t[n] - s.h[n]) > .004 else s.h[n] + np.array([0, 0, .02])
            if s.par[n]: e.parent = ad.edit_bones[s.par[n]]
        bpy.ops.object.mode_set(mode="OBJECT"); s.arm.hide_render = True; s.R = {n: np.array(ad.bones[n].matrix_local.to_3x3()) for n in s.order}
        for b in s.arm.pose.bones: b.rotation_mode = "QUATERNION"
        # shape of every face control on the base mesh, scaled to this head
        s.gain = face_gain
        s.units = {f: mh.target(os.path.join(mh.FU, f + ".target")) * s.gain for f in FACE}
        # clothes, eyes, teeth
        gone = set(); s.ob = {}; s.pieces = {}
        for p in wear: q = mh.fit(f"proxies/{p}.pack", V); gone |= q["delete"]; s.pieces[p] = q
        q = s.pieces.get("eyes_high-poly")
        if q:                                                                     # the clear shell over the iris only veils it at one sample: leave it out
            fu = np.asarray(q["uv"]).reshape(-1, 4, 2); ok = ~((fu[..., 0].min(1) > .87) & (fu[..., 1].max(1) < .13)); q["faces"] = [f for f, k in zip(q["faces"], ok) if k]; q["uv"] = fu[ok].reshape(-1, 2)
        F0, U0 = B["faceVerts"], B["faceUVs"]; keep = [i for i, f in enumerate(F0) if f.max() < 13380 and not all(int(v) in gone for v in f)]; F, U = F0[keep], B["uvs"][U0[keep]]; used = np.unique(F); ix = np.zeros(19158, int); ix[used] = np.arange(len(used)); s.used = used
        tri = F[:, 2] == F[:, 3]; faces = [tuple(int(x) for x in (f[:3] if t else f)) for f, t in zip(ix[F], tri)]; uv = np.concatenate([u[:3] if t else u for u, t in zip(U, tri)])
        s.ob["body"] = s.mesh("body", s.toblend(V[used]), faces, uv, [skin], None, W[used], {f: d[used] for f, d in s.units.items()}, sub)
        for p, q in s.pieces.items():
            w = (W[q["refs"]] * q["w"][..., None]).sum(1); face = p.split("_")[0] in ("eyebrows", "eyelashes", "teeth", "tongue"); D = {f: mh.carry(q, d) for f, d in s.units.items()} if face else {}
            q = s.cutout(p, q, solid, w, D) if p in solid else q; w = q.get("w_", w); D = q.get("D_", D); M_ = mats[p]; ml, sel = (M_ if isinstance(M_, tuple) else ([M_], None)); s.ob[p] = s.mesh(p, s.toblend(q["pos"]), q["faces"], q["uv"], ml, sel, w, D, 1 if p.startswith(("outfit", "shoes")) else 0)
        s.setup()
    def cutout(s, p, q, solid, w, D):
        """see-through card -> real geometry; bones and face controls come along"""
        import looks
        k = dict(solid[p]); pos, faces, uv, take = looks.solid(q, k.pop("img"), **k); return dict(pos=pos, faces=faces, uv=uv, w_=take(w), D_={f: take(d) for f, d in D.items()})
    def mesh(s, n, pos, faces, uv, mats, sel, w, D, sub):
        me = bpy.data.meshes.new(f"{s.name}_{n}"); me.from_pydata(pos.tolist(), [], faces); me.uv_layers.new().data.foreach_set("uv", np.asarray(uv, "f4").ravel()); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        if sel is not None: me.polygons.foreach_set("material_index", np.asarray(sel(pos / s.scale, faces), int))
        at = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", (pos / s.scale).astype("f4").ravel()); me.update()          # position in the T-pose: patterns stick to the cloth
        o = bpy.data.objects.new(me.name, me); s.sc.collection.objects.link(o); o.parent = s.root; w = np.clip(w, 0, None); w /= np.maximum(w.sum(1, keepdims=True), 1e-6)
        for j, b in enumerate(s.order):
            iv = np.where(w[:, j] > .004)[0]
            if len(iv):
                g = o.vertex_groups.new(name=b)
                for v in iv: g.add([int(v)], float(w[v, j]), "REPLACE")
        D = {f: d for f, d in D.items() if np.abs(d).max() > 1e-4}
        if D:
            o.shape_key_add(name="Basis")
            for f, d in D.items(): k = o.shape_key_add(name=f, from_mix=False); k.data.foreach_set("co", (pos + mh.bw(d) * s.scale).astype("f4").ravel()); k.value = 0.     # Blender 5.2 switches new keys on
        a = o.modifiers.new("arm", "ARMATURE"); a.object = s.arm; a.use_deform_preserve_volume = True
        if sub: m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = sub
        return o
    # ------------------------------------------------------------ measurements for the solver
    def setup(s):
        s.L = {}; h = s.h
        for sd in "LR":
            sg = 1 if sd == "L" else -1; S_, E_, W_ = h[f"upperarm01.{sd}"], h[f"lowerarm01.{sd}"], h[f"wrist.{sd}"]; u, l = nrm(E_ - S_), nrm(W_ - E_); n = nrm(np.cross(u, l)); K3, K2, K5 = h[f"finger3-1.{sd}"], h[f"finger2-1.{sd}"], h[f"finger5-1.{sd}"]; f = nrm(K3 - W_); side = nrm(K2 - K5); tip = s.t[f"finger3-3.{sd}"] - K3; m = nrm(np.cross(f, side)); m = m * (1 if float(tip @ m) > 0 else -1)
            H_, N_, A_ = h[f"upperleg01.{sd}"], h[f"lowerleg01.{sd}"], h[f"foot.{sd}"]; hu, hl = nrm(N_ - H_), nrm(A_ - N_); hn = nrm(np.cross(hu, hl)) if np.linalg.norm(np.cross(hu, hl)) > .02 else np.array([1., 0, 0]); hn = hn if hn[0] > 0 else -hn
            s.L[sd] = dict(sg=sg, a=np.linalg.norm(E_ - S_), b=np.linalg.norm(W_ - E_), u=u, l=l, n=n, f=f, m=m, side=side, la=np.linalg.norm(N_ - H_), lb=np.linalg.norm(A_ - N_), hu=hu, hl=hl, hn=hn, foot=A_); s.L[sd]["fist"] = s.fistthumb(sd)
        s.height = float(max(s.toblend(s.V[:13380])[:, 2])); s.reach = s.L["L"]["a"] + s.L["L"]["b"]
    def fistthumb(s, sd):
        """how the thumb has to turn so that in a fist it lies across the first joints of the index and middle finger, instead of hanging down"""
        h = s.h; g = s.L[sd]; m, f = g["m"], g["f"]; J = {}; G = HAND["fist"]
        for k in (2, 3):
            p = [h[f"finger{k}-{j}.{sd}"] for j in (1, 2, 3)] + [s.t[f"finger{k}-3.{sd}"]]; td = nrm(p[1] - p[0]); td = nrm(td - m * float(td @ m)); ck = np.cross(td, m); r = np.eye(3); x = p[0]; out = [x]
            for j in (1, 2, 3): r = r @ rot(ck, (72, 92, 62)[j - 1] * G[k - 1]); x = x + r @ (p[j] - p[j - 1]); out.append(x)
            J[k] = out
        T = [h[f"finger1-{j}.{sd}"] for j in (1, 2, 3)] + [s.t[f"finger1-3.{sd}"]]; td = nrm(T[3] - T[0]); c = nrm(-g["side"] * .75 + m * .66); a_ = nrm(np.cross(td, c)); unit = float(np.linalg.norm(J[3][1] - J[3][0])); fat = .46 * unit
        ip, tip = J[2][1] * .45 + J[2][2] * .55 + m * fat, J[3][1] * .5 + J[3][2] * .5 + m * fat * .92
        def cost(v):
            r = rot(v[:3], float(np.linalg.norm(v[:3]))) if np.linalg.norm(v[:3]) > 1e-6 else np.eye(3); x = T[0] + r @ (T[1] - T[0]); r = r @ rot(a_, v[3]); y = x + r @ (T[2] - T[1]); r = r @ rot(a_, v[4]); z = y + r @ (T[3] - T[2]); pad = r @ nrm(c - td * float(c @ td))
            return (2.2 * np.sum((y - ip) ** 2) + 3 * np.sum((z - tip) ** 2)) / unit ** 2 + .10 * float(1 + pad @ m) + 2e-5 * float(v[:3] @ v[:3]) + .002 * sum(max(0, -b) ** 2 + max(0, b - 80) ** 2 for b in v[3:])
        v = np.array([*(a_ * 20), 30., 30.]); best = cost(v); step = 24.
        while step > .4:
            hit = False
            for i in range(5):
                for d in (step, -step):
                    w = v.copy(); w[i] += d; e = cost(w)
                    if e < best: v, best, hit = w, e, True
            step = step if hit else step * .5
        return v
    def solve(s, q):
        """pose dictionary -> turn of every bone (character space) and the root move"""
        D, X = {}, {}; h = s.h; leg = s.L["L"]["la"] + s.L["L"]["lb"]; hip = np.array([q["hip"][0], -q["hip"][1], q["hip"][2]]) * leg; D["root"] = eul(*q["hipr"]); X["root"] = h["root"] + hip
        def go(n, d): p = s.par[n]; X[n] = X[p] + D[p] @ (h[n] - h[p]); D[n] = d
        sp = eul(*q["spine"]); base = D["root"]
        for i, n in enumerate(("spine05", "spine04", "spine03", "spine02", "spine01")): go(n, base @ partrot(sp, (.12, .32, .58, .85, 1.)[i]))
        ch = D["spine01"]; nk = eul(*q["neck"]); hd = eul(*q["head"])
        for i, n in enumerate(("neck01", "neck02", "neck03")): go(n, ch @ partrot(nk, (.4, .75, 1.)[i]) @ partrot(hd, (.10, .22, .34)[i]))
        go("head", ch @ nk @ hd)
        for sd in "LR": go(f"eye.{sd}", D["head"] @ rot((0, 0, 1), q["eye"][0]) @ rot((1, 0, 0), -q["eye"][1]))
        for sd in "LR":
            g = s.L[sd]; sg = g["sg"]; ax = lambda v: np.array([v[0] * sg, -v[1], v[2]], float); i_ = 0 if sd == "L" else 1; hv = np.array(q["h" + sd], float); lift = max(0., hv[2] + .15) * 24 + q["shrug"][i_] * 22; fw = max(-.4, min(1, hv[1])) * 9 - max(0, -hv[0]) * 6
            cl = ch @ rot((0, 0, 1), -sg * fw) @ rot((0, 1, 0), -sg * lift); go(f"clavicle.{sd}", cl); go(f"shoulder01.{sd}", ch @ partrot(ch.T @ cl, 1.1)); p = s.par[f"upperarm01.{sd}"]; S_ = X[p] + D[p] @ (h[f"upperarm01.{sd}"] - h[p])
            tgt = X["spine01"] + ch @ (h[f"upperarm01.{sd}"] - h["spine01"]) + ch @ ax(hv) * (g["a"] + g["b"]); v = tgt - S_; d = float(np.linalg.norm(v)); v = v / max(d, 1e-6); d = min(d, (g["a"] + g["b"]) * .997); d = max(d, abs(g["a"] - g["b"]) + .02)
            po = ch @ ax(q["e" + sd]); po = nrm(po - v * float(po @ v)); ca = (g["a"] ** 2 + d * d - g["b"] ** 2) / (2 * g["a"] * d); E_ = S_ + v * g["a"] * ca + po * g["a"] * math.sqrt(max(0, 1 - ca * ca)); u = nrm(E_ - S_); l = nrm(S_ + v * d - E_)
            n = nrm(np.cross(u, l)); Du = frame(u, n) @ frame(g["u"], g["n"]).T; Dl = frame(l, n) @ frame(g["l"], g["n"]).T; f = nrm(ch @ ax(q["f" + sd])); m = ch @ ax(q["m" + sd]); Dh = frame(f, m) @ frame(g["f"], g["m"]).T
            # split the twist along the upper arm and forearm like real muscle
            def twist(Dto, Dfrom, a0):
                r = Dfrom.T @ Dto; b = nrm(np.cross(a0, [.3, .5, .81])); c = r @ b; c = nrm(c - a0 * float(c @ a0)); return math.degrees(math.atan2(float(np.cross(b, c) @ a0), float(b @ c)))
            tu = twist(Du, cl, g["u"]); go(f"upperarm01.{sd}", Du @ rot(g["u"], -tu * .5)); go(f"upperarm02.{sd}", Du); go(f"lowerarm01.{sd}", Dl); tl = twist(Dh, Dl, g["l"]); D[f"lowerarm01.{sd}"] = Dl @ rot(g["l"], tl * .22); go(f"lowerarm02.{sd}", Dl @ rot(g["l"], tl * .62)); go(f"wrist.{sd}", Dh); D[f"_low.{sd}"] = Dl
            G = q["g" + sd]; cu = np.cross(g["f"], g["m"])
            for k in range(1, 6):
                n1 = f"finger{k}-1.{sd}"
                if k == 1:
                    td = nrm(s.t[f"finger1-3.{sd}"] - h[f"finger1-1.{sd}"]); c = nrm(-g["side"] * .75 + g["m"] * .66); a_ = np.cross(td, c); an = (18, 34, 44)
                    r = np.eye(3); wf = max(0., min(1., (G[0] - .6) / .65)); wf = wf * wf * (3 - 2 * wf); fv = g["fist"]; G0 = min(G[0], .85) if wf else G[0]
                    for j in (1, 2, 3):
                        t_ = nrm(a_) * an[j - 1] * G0 * (1 - wf) + (fv[:3] if j == 1 else nrm(a_) * fv[j + 1]) * wf; n_ = float(np.linalg.norm(t_)); r = r @ rot(t_ if n_ > 1e-6 else a_, n_); go(f"finger1-{j}.{sd}", Dh @ r)
                else:
                    td = h[f"finger{k}-2.{sd}"] - h[n1]; td = nrm(td - g["m"] * float(td @ g["m"])); ck = np.cross(td, g["m"]); w = max(0., min(1., (G[k - 1] - .4) / .5))      # every finger bends around its own axis, and the spread closes as it curls
                    off = math.degrees(math.atan2(float(np.cross(td, g["f"]) @ g["m"]), float(td @ g["f"]))) * w
                    r = rot(g["m"], off + (3 - k + .4) * 7 * G[5] * (-1 if float(np.cross(g["m"], g["f"]) @ g["side"]) < 0 else 1) * 1.)
                    for j in (1, 2, 3): r = r @ rot(ck, (72, 92, 62)[j - 1] * G[k - 1]); go(f"finger{k}-{j}.{sd}", Dh @ r)
            # legs: feet stay where they are planted, knees follow
            go(f"pelvis.{sd}", D["root"]); H_ = X[f"pelvis.{sd}"] + D["root"] @ (h[f"upperleg01.{sd}"] - h[f"pelvis.{sd}"]); A_ = g["foot"] + ax(q["t" + sd]) * leg; yw, pt = q["y" + sd]; Df = rot((0, 0, 1), sg * (yw - 8)) @ rot((1, 0, 0), -pt); v = A_ - H_; d = float(np.linalg.norm(v)); v /= d; d = min(d, (g["la"] + g["lb"]) * .9985)
            fw_ = Df @ np.array([0, -1., 0]); po = nrm(fw_ * np.array([1, 1, 0]) + np.array([sg * q["kn"][i_], 0, .15])); po = nrm(po - v * float(po @ v)); ca = (g["la"] ** 2 + d * d - g["lb"] ** 2) / (2 * g["la"] * d); N_ = H_ + v * g["la"] * ca + po * g["la"] * math.sqrt(max(0, 1 - ca * ca)); u = nrm(N_ - H_); l = nrm(H_ + v * d - N_); n = nrm(np.cross(po, v)); n = n if float(n @ (D["root"] @ np.array([1., 0, 0]))) > 0 else -n
            Du = frame(u, n) @ frame(g["hu"], g["hn"]).T; Dl = frame(l, n) @ frame(g["hl"], g["hn"]).T; tw = twist(Du, D["root"], g["hu"]); go(f"upperleg01.{sd}", Du @ rot(g["hu"], -tw * .5)); go(f"upperleg02.{sd}", Du); go(f"lowerleg01.{sd}", Dl); go(f"lowerleg02.{sd}", Dl); go(f"foot.{sd}", Df)
        return D, X
    def apply(s, q, f=None):
        D, X = s.solve(q); s.D, s.X = D, X
        if LOG is not None and f is not None: LOG.setdefault(s.name, (s, {}))[1][f] = ({k: v for k, v in q.items() if k != "face"}, np.array(s.root.matrix_basis.to_4x4() if getattr(s, "M", None) is None else s.M))
        for n in s.order:
            p = s.par[n]; b = s.arm.pose.bones[n]; r = s.R[n].T @ ((D[p].T @ D[n]) if p else D[n]) @ s.R[n]; b.rotation_quaternion = Matrix(r.tolist()).to_quaternion()
            if f is not None: b.keyframe_insert("rotation_quaternion", frame=f)
        rb = s.arm.pose.bones["root"]; rb.location = Vector(s.R["root"].T @ (X["root"] - s.h["root"]))
        if f is not None: rb.keyframe_insert("location", frame=f)
        fc = q.get("face", {}); used = getattr(s, "used", None)
        for o in s.ob.values():
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks[1:]:
                    if used is not None and k.name not in used: continue
                    k.slider_min, k.slider_max = -1.5, 1.8; k.value = fc.get(k.name, 0.)
                    if f is not None: k.keyframe_insert("value", frame=f)
    def place(s, o, bone, rest, turn=None):
        """fix an object to a bone: rest = its place in the T-pose (character space)"""
        o.location = Vector(s.X[bone] + s.D[bone] @ (np.asarray(rest, float) - s.h[bone])); m = Matrix(s.D[bone].tolist()); m = m @ turn if turn is not None else m; o.rotation_mode = "XYZ"; o.rotation_euler = m.to_euler("XYZ", o.rotation_euler)
    def handat(s, q, sd, wrist, turn, curl=None):
        """same pose, but this hand has exactly this place (wrist) and this turn (T-pose hand -> character space): for things that are held"""
        q = dict(q); g = s.L[sd]; fl = np.array([g["sg"], -1, 1.]); wrist = np.asarray(wrist, float)
        if curl is not None: q["g" + sd] = tuple(float(v) for v in curl)
        W = wrist
        for _ in range(6):
            D, X = s.solve(q); c = D["spine01"]; S0 = X["spine01"] + c @ (s.h[f"upperarm01.{sd}"] - s.h["spine01"]); q["f" + sd] = tuple((c.T @ turn @ g["f"] * fl).tolist()); q["m" + sd] = tuple((c.T @ turn @ g["m"] * fl).tolist()); q["h" + sd] = tuple((c.T @ (W - S0) / (g["a"] + g["b"]) * fl).tolist()); D, X = s.solve(q); e = wrist - X["wrist." + sd]; W = W + e
            if np.linalg.norm(e) < .0005: break
        return q
    def handof(s, q, sd):
        """(place of the wrist, turn) of a hand in this pose"""
        D, X = s.solve(q); return X["wrist." + sd], D["wrist." + sd]
    def settle(s, Q, palm=.080, keep={}):
        """Q = the poses of one beat in a row. Gives the same acting with arms that a real person has: the wrist stays inside its limits, the elbow goes along to make that possible,
        no hand flips over within a few pictures, and the palm stays at the place where it was. Poses that were fine stay untouched.
        keep = {"L": places in Q where the hand holds something}: there only the elbow moves."""
        Q = [dict(q) for q in Q]; n = len(Q); ph = np.radians(np.arange(-110, 111, 10.)); s.fixed_ = {}
        for sd in "LR":
            g = s.L[sd]; sg = g["sg"]; fl = np.array([sg, -1, 1.]); a, b = g["a"], g["b"]; RA = a + b; T = []; P = []; S0 = s.h[f"upperarm01.{sd}"] - s.h["spine01"]; Sh = []; Po = []
            H0 = handframes(g, np.eye(3))[1]; so = H0[:, 2]; ch_ = 1. if float(np.cross(so, g["f"]) @ g["m"]) > 0 else -1.
            for q in Q:
                D, X = s.solve(q); c = D["spine01"]; w = f"upperarm01.{sd}"; T.append(c.T @ D["wrist." + sd]); P.append(c.T @ (X["wrist." + sd] - X["spine01"]) + T[-1] @ g["f"] * palm * s.scale); Sh.append(c.T @ (X[w] - X["spine01"])); Po.append(nrm(np.array(q["e" + sd], float) * fl))
            T, P, Sh, Po = map(np.array, (T, P, Sh, Po)); T0 = T.copy(); phi = np.zeros(n); kp = np.zeros(n, bool); kp[[i for i in keep.get(sd, ()) if 0 <= i < n]] = True
            def arm(i, W, tw):
                """elbow, forearm and its relaxed hand frame for all these swivels"""
                v = W - Sh[i]; d = float(np.linalg.norm(v)); v = v / max(d, 1e-6); d = max(min(d, RA * .997), abs(a - b) + .02); po = nrm(Po[i] - v * float(Po[i] @ v)); qo = np.cross(v, po); po = np.cos(tw)[:, None] * po + np.sin(tw)[:, None] * qo; ca = (a * a + d * d - b * b) / (2 * a * d); E = v * a * ca + po * a * math.sqrt(max(0, 1 - ca * ca)); u = E / a; l = v * d - E; l = l / np.linalg.norm(l, axis=1, keepdims=True); k = np.cross(u, l); k /= np.linalg.norm(k, axis=1, keepdims=True) + 1e-9; t0 = np.cross(k, l); return E, np.stack([l, ch_ * np.cross(t0, l), t0], 2)
            def angles(N, H):
                r = np.einsum("nji,jk,kl->nil", N, H, H0); tau = 2 * np.arctan2(r[:, 2, 1] - r[:, 1, 2], 1 + np.einsum("nii->n", r)); tau = (tau + np.pi) % (2 * np.pi) - np.pi; f = r[:, :, 0]; c, z = np.cos(tau), np.sin(tau); y = c * f[:, 1] + z * f[:, 2]; x = -z * f[:, 1] + c * f[:, 2]; return np.stack([np.degrees(np.arctan2(y, f[:, 0])), np.degrees(np.arcsin(np.clip(x, -1, 1))), np.degrees(tau) * sg], 1)
            def build(N, A):
                be, si, tw = np.radians(A[0]), np.radians(A[1]), A[2] * sg; f = np.array([math.cos(si) * math.cos(be), math.cos(si) * math.sin(be), math.sin(si)]); ax = np.cross([1., 0, 0], f); sw = rot(ax, math.degrees(math.acos(max(-1, min(1, f[0]))))) if np.linalg.norm(ax) > 1e-7 else np.eye(3); return N @ rot((1, 0, 0), tw) @ sw @ H0.T
            lim = [WRIST[k] for k in ("bend", "side", "twist")]; mid = np.array([4., -5., 0.]); half = np.array([32., 12., 55.]); unit = np.array([20., 10., 25.])
            T = steady(T, keep=kp)
            for turn_ in range(5):
                # 1. the elbow: swings around the line from shoulder to hand until the wrist is comfortable
                new = np.zeros(n)
                for i in range(n):
                    W = P[i] - T[i] @ g["f"] * palm * s.scale
                    for _ in range(3):
                        E, N = arm(i, W, ph); A = angles(N, T[i]); E0, N0 = arm(i, W, np.zeros(1)); A0 = angles(N0, T[i])[0]; bad = max(max(0, lo + 4 - x, x - hi + 4) for x, (lo, hi) in zip(A0, lim)); up = E[:, 2] / a; out = E[:, 0] * sg / a; top = max(.05, float((W - Sh[i])[2]) / a * .75 + .05); pen = lambda e_up, e_out: (np.maximum(0, e_up - top) / .30) ** 2 * .8 + (np.maximum(0, -.10 - e_out) / .20) ** 2; J = ((np.maximum(0, np.abs(A - mid) - half) / unit) ** 2).sum(1) + .30 * (ph / 1.2) ** 2 + np.maximum(0, pen(up, out) - pen(E0[:, 2] / a, E0[:, 0] * sg / a)); w = np.exp(-(J - J.min()) / .12); u = min(1., bad / 12.); new[i] = float((w * ph).sum() / w.sum()) * u * u * (3 - 2 * u); break
                k = np.exp(-(np.arange(-5, 6) / 2.2) ** 2); k /= k.sum(); phi = np.convolve(np.pad(new, 5, mode="edge"), k, "valid")
                # 2. the wrist: stops softly at its limits
                C_ = T.copy()
                for i in np.nonzero(~kp)[0]:
                    for _ in range(4):
                        W = P[i] - C_[i] @ g["f"] * palm * s.scale; E, N = arm(i, W, phi[i:i + 1]); A = angles(N, T[i])[0]; B_ = np.array([float(soft(x, lo, hi, kk)) for x, (lo, hi), kk in zip(A, lim, KNEE)])
                        if np.abs(B_ - A).max() < .01: C_[i] = T[i]; break
                        C_[i] = build(N[0], B_)
                T = steady(C_, keep=kp) if turn_ < 4 else C_
            # a few pictures can be left where a hand turns over in no time: there the joint itself moves evenly from the good picture before to the good one after
            for it in range(7):
                A = np.zeros((n, 3)); NN = []
                for i in range(n): W = P[i] - T[i] @ g["f"] * palm * s.scale; N = arm(i, W, phi[i:i + 1])[1]; NN.append(N[0]); A[i] = angles(N, T[i])[0]
                bad = np.array([max(max(lo - x, x - hi) for x, (lo, hi) in zip(r, lim)) > 2 for r in A]); d = step_deg(T) if n > 1 else np.zeros(0); bad[1:] |= d > 32; bad[:-1] |= d > 32; bad &= ~kp
                if not bad.any(): break
                wide = np.convolve(bad, np.ones(min(n, 7 + 2 * it)), "same")[:n] > 0; wide &= ~kp; ok = np.nonzero(~wide)[0]
                if not len(ok): break
                for i in np.nonzero(wide)[0]:
                    v = [float(np.clip(np.interp(i, ok, A[ok, j]), lim[j][0] + 1, lim[j][1] - 1)) for j in range(3)]; N = NN[i]
                    for _ in range(6): T[i] = build(N, v); N = arm(i, P[i] - T[i] @ g["f"] * palm * s.scale, phi[i:i + 1])[1][0]          # the wrist moves with the hand, so the forearm turns a little too
            # 3. written back as an ordinary pose
            dt = np.degrees(np.arccos(np.clip((np.einsum("ijk,ijk->i", T0, T) - 1) / 2, -1, 1))); s.fixed_[sd] = []; s.turned_ = getattr(s, "turned_", {}); s.turned_[sd] = dt
            for i, q in enumerate(Q):
                if dt[i] < .6 and abs(phi[i]) < .01: continue
                s.fixed_[sd].append(i); W = P[i] - T[i] @ g["f"] * palm * s.scale; E, _ = arm(i, W, phi[i:i + 1]); v = nrm(W - Sh[i]); po = nrm(E[0] - v * float(E[0] @ v)) if np.linalg.norm(E[0] - v * float(E[0] @ v)) > 1e-4 else Po[i]
                q["f" + sd] = tuple((T[i] @ g["f"] * fl).tolist()); q["m" + sd] = tuple((T[i] @ g["m"] * fl).tolist()); q["e" + sd] = tuple((po * fl).tolist())
                for _ in range(3):                                            # the shoulder moves a little with the hand, so the place is found in a few steps
                    q["h" + sd] = tuple(((W - S0) / RA * fl).tolist()); D, X = s.solve(q); c = D["spine01"]; e_ = P[i] - (c.T @ (X["wrist." + sd] - X["spine01"]) + c.T @ D["wrist." + sd] @ g["f"] * palm * s.scale); W = W + e_
                    if np.linalg.norm(e_) < .001: break
        return Q
    def grab(s, q, sd, at, palm=.085):
        """same pose, but the palm of hand sd is at this point of character space"""
        q = dict(q); g = s.L[sd]; sg = g["sg"]; ax = lambda v: np.array([v[0] * sg, -v[1], v[2]], float)
        for _ in range(4):
            D, X = s.solve(q); ch = D["spine01"]; w = np.asarray(at, float) - nrm(ch @ ax(q["f" + sd])) * palm * s.scale; sh = X["spine01"] + ch @ (s.h[f"upperarm01.{sd}"] - s.h["spine01"]); v = ch.T @ (w - sh) / (g["a"] + g["b"]); q["h" + sd] = (float(v[0]) * sg, -float(v[1]), float(v[2]))
        return q
