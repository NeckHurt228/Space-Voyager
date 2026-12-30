"""looks.py: the parts that make the people look finished: solid brows and lashes, hair made of locks, clean teeth, livelier eyes and skin."""
import os, math, numpy as np, bpy, mh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
TX = os.path.join(mh.A, "textures")
def alpha(img):
    im = bpy.data.images.load(os.path.join(TX, img), check_existing=True); w, h = im.size; a = np.empty(w * h * 4, "f4"); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[..., 3]       # row 0 = bottom, like UV
def blur(a, r):
    for ax in (0, 1):
        for _ in range(3):
            k = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], "edge"); c = np.cumsum(k, ax, dtype="f8"); a = ((c[2 * r + 1:] - c[:-2 * r - 1]) if ax == 0 else (c[:, 2 * r + 1:] - c[:, :-2 * r - 1])).astype("f4") / (2 * r + 1)
    return a
def solid(q, img, r=6, th=.4, res=150, lift=.0012, upper=False):
    """cuts a see-through card (brow, lash) out as real geometry with a soft body: returns pos, faces, uv and the recipe (which corners, how much) so bones and face controls follow"""
    A = blur(alpha(img), r); H, W = A.shape; uv = np.asarray(q["uv"], "f4"); P = q["pos"]; tri, tuv, o = [], [], 0
    for f in q["faces"]:
        for k in range(1, len(f) - 1): tri.append((f[0], f[k], f[k + 1])); tuv.append((uv[o], uv[o + k], uv[o + k + 1]))
        o += len(f)
    tri, tuv = np.array(tri), np.array(tuv, "f4"); par = list(range(len(P)))
    def root(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for t in tri: par[root(t[1])] = root(t[0]); par[root(t[2])] = root(t[0])
    cid = np.array([root(t[0]) for t in tri])
    if upper: zc = {c: mh.bw(P)[np.unique(tri[cid == c])][:, 2].mean() for c in np.unique(cid)}; mid = np.mean(list(zc.values())); ok_ = np.array([zc[c] > mid for c in cid]); tri, tuv, cid = tri[ok_], tuv[ok_], cid[ok_]      # upper lids only
    VI, VB, VL, F, UV = [], [], [], [], []
    for c in np.unique(cid):
        T, U = tri[cid == c], tuv[cid == c]; lo, hi = U.reshape(-1, 2).min(0), U.reshape(-1, 2).max(0); sz = (hi - lo).max(); n = np.maximum(3, np.ceil((hi - lo) / sz * res)).astype(int); gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], n[0]), np.linspace(lo[1], hi[1], n[1])); G = np.stack([gx.ravel(), gy.ravel()], 1)
        val = A[np.clip((G[:, 1] * H).astype(int), 0, H - 1), np.clip((G[:, 0] * W).astype(int), 0, W - 1)]; ti = np.full(len(G), -1); tb = np.zeros((len(G), 3), "f4")
        for i, (a, b, d) in enumerate(U):
            m = np.array([b - a, d - a]).T; de = np.linalg.det(m)
            if abs(de) < 1e-12: continue
            s = (G - a) @ np.linalg.inv(m).T; ok = (s[:, 0] >= -1e-3) & (s[:, 1] >= -1e-3) & (s.sum(1) <= 1.001) & (ti < 0); ti[ok] = i; tb[ok] = np.stack([1 - s[ok].sum(1), s[ok, 0], s[ok, 1]], 1)
        # marching along the threshold: grid points just outside are pulled onto the edge, so the outline is smooth and not stepped
        val = np.where(ti < 0, 0, val); V2 = val.reshape(n[1], n[0]); on = V2 >= th; gyv, gxv = np.gradient(V2); near = np.zeros_like(on); near[1:, :] |= on[:-1, :]; near[:-1, :] |= on[1:, :]; near[:, 1:] |= on[:, :-1]; near[:, :-1] |= on[:, 1:]; rim = near & ~on; g2 = gxv ** 2 + gyv ** 2 + 1e-6; st = np.clip((th - V2) / g2, 0, 1.5 / np.sqrt(g2)); X = G.reshape(n[1], n[0], 2).copy(); X[..., 0] += np.where(rim, st * gxv, 0) * (hi[0] - lo[0]) / (n[0] - 1); X[..., 1] += np.where(rim, st * gyv, 0) * (hi[1] - lo[1]) / (n[1] - 1); use = (on | rim) & (ti.reshape(n[1], n[0]) >= 0)
        body = np.clip((V2 - th) / (1 - th), 0, 1) ** .5; idx = np.full(use.shape, -1); idx[use] = np.arange(use.sum()) + sum(len(v) for v in VI); g = X[use]; k = ti.reshape(n[1], n[0])[use]; bb = np.zeros((len(g), 3), "f4")
        for j in range(len(g)): a, b, d = U[k[j]]; s = np.linalg.solve(np.array([b - a, d - a]).T, g[j] - a); bb[j] = (1 - s.sum(), s[0], s[1])
        VI.append(T[k]); VB.append(bb); VL.append(body[use]); UV.append(g); q4 = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); F += [tuple(int(x) for x in f if x >= 0) for f in q4 if (f >= 0).sum() >= 3 and any(on.ravel()[np.where(idx.ravel() == x)[0][0]] for x in f if x >= 0)]
    VI, VB, VL, UV = np.concatenate(VI), np.concatenate(VB), np.concatenate(VL), np.concatenate(UV); take = lambda X: (X[VI] * VB[..., None]).sum(1); pos = take(P); ce = np.array([0, pos[:, 1].mean(), pos[:, 2].mean() - 1.2], "f4"); out = pos - ce; out /= np.linalg.norm(out, axis=1, keepdims=True); pos = pos + out * (VL * lift * 10)[:, None]     # MakeHuman units are decimetres
    return pos, F, UV[np.concatenate([np.array(f) for f in F])], take
# ---------------------------------------------------------------- hair
def locks(H, name, mat, n=440, seed=3, whorl=(.014, .030), side=1., top=.078, low=.021, lift=.25, wid=.021, rim=None):
    """hair as separate tapered locks on a smoothed skull. They run away from the whorl, sweep up and to one side at the front and lie short and flat at the sides.
    Returns one object in character space, to be fixed to the head bone (rest place 0,0,0). rim(point) -> highest allowed z, for hair under a helmet."""
    r = np.random.default_rng(seed); me = H.ob[H.hair].data; V = np.array([v.co[:] for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; zt, zb = V[:, 2].max(), V[:, 2].min(); ce = np.array([0., V[:, 1].mean() + .004, zb + (zt - zb) * .52]); Q = V - ce; R_ = np.linalg.norm(Q, axis=1); U_ = Q / R_[:, None]
    def skull(p):
        """smoothed distance from the middle of the head, and the outward direction there"""
        u = (p - ce) / np.linalg.norm(p - ce); w = np.exp((U_ @ u - 1) * 55); return float((w * R_).sum() / w.sum()), u
    def surf(p):
        k, u = skull(p); q = ce + u * k; e = .012; a = np.cross(u, [.31, .52, .80]); a /= np.linalg.norm(a); b = np.cross(u, a); A, B = q + a * e, q + b * e; ka, ua = skull(A); kb, ub = skull(B); no = np.cross(ce + ua * ka - q, ce + ub * kb - q); no /= np.linalg.norm(no); return q, (no if no @ u > 0 else -no)
    W = surf(ce + np.array([whorl[0], whorl[1] + .02, .1]))[0]; yf = V[:, 1].min(); ar = np.array([p.area for p in me.polygons]); pick = r.choice(len(F), n * 7, p=ar / ar.sum()); C = np.array([V[list(F[i])].mean(0) for i in pick]) + r.normal(0, .003, (n * 7, 3)); gl = np.clip((C[:, 2] - zb) / (zt - zb), 0, 1); sc_ = 1.25 - .5 * gl; S_ = [0]; far = np.linalg.norm(C - C[0], axis=1)
    for _ in range(n - 1): i = int((far * sc_).argmax()); S_.append(i); far = np.minimum(far, np.linalg.norm(C - C[i], axis=1))      # evenly spread roots, denser at the short sides
    v, f, uv, sh, nn = [], [], [], [], []; M, K = 9, 5
    for p in sorted((C[i] for i in S_), key=lambda q: q[2]):
        p, n0 = surf(p); u = (p[2] - zb) / (zt - zb); fr = np.clip((ce[1] - p[1]) / (ce[1] - yf), -1, 1); hi = np.clip((u - .50) / .26, 0, 1); hi = hi * hi * (3 - 2 * hi); fh = np.clip((fr - .55) / .25, 0, 1); L = (low + (top - low) * hi) * r.uniform(.85, 1.15); li = lift * (.10 + .90 * hi) * r.uniform(.75, 1.25) * (1 + .5 * max(0, fr) * hi); w = wid * (.44 + .56 * hi) * r.uniform(.8, 1.2); ang = r.normal(0, .13); bend = r.normal(0, .35); q = p.copy(); pts, nr = [], []; vel = None
        for j in range(M):
            t = j / (M - 1); loc, no = surf(q); d = q - W; d = d - no * (d @ no); d /= max(1e-6, np.linalg.norm(d)); sw = np.array([side, -.42, .10]); sw = sw - no * (sw @ no); sw /= max(1e-6, np.linalg.norm(sw)); m = np.clip(fr * 1.7 - .1, 0, 1) * hi; m = m * m * (3 - 2 * m); d = d * (1 - m) + sw * m; d[2] -= .45 * (1 - hi) * (1 - fh); d = d + np.array([side * .9, 0, .25]) * fh * (1 - hi); d = d - no * (d @ no); d /= max(1e-6, np.linalg.norm(d)); b = np.cross(no, d); a = ang + bend * t; d = d * math.cos(a) + b * math.sin(a); vel = d if vel is None else vel * .6 + d * .4; vel /= np.linalg.norm(vel)
            h = .0012 + (1 - hi) * .001 + L * li * (math.sin(min(1., t * 1.15) * math.pi * .62) - .45 * t * t * (1 - m)); pts.append(loc + no * h); nr.append(no); q = loc + vel * L / (M - 1)
        pts, nr = np.array(pts), np.array(nr); tan = np.gradient(pts, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True); no2 = nr - tan * (nr * tan).sum(1, keepdims=True); no2 /= np.linalg.norm(no2, axis=1, keepdims=True); bi = np.cross(tan, no2); o = len(v); c_ = r.uniform(.80, 1.14); ro = r.normal(0, .16)
        for j in range(M):
            t = j / (M - 1); wj = w * (min(1, .62 + 1.9 * t) * (1 - t ** 3) ** .8 + .015); B_ = bi[j] * math.cos(ro) + no2[j] * math.sin(ro); N_ = no2[j] * math.cos(ro) - bi[j] * math.sin(ro)
            for i in range(K):
                e = 2 * i / (K - 1) - 1; v.append(pts[j] + B_ * wj * .5 * e + N_ * wj * (.26 * (1 - e * e) - .10)); uv.append((c_ * 7 + i / (K - 1), t)); sh.append(c_ * (.56 + .5 * min(1, t * 1.7)) * (1 - .20 * e * e)); m_ = N_ + B_ * e * .75 + nr[j] * .5; nn.append(m_ / np.linalg.norm(m_))
        f.append([(o + j * K + i, o + j * K + i + 1, o + (j + 1) * K + i + 1, o + (j + 1) * K + i) for j in range(M - 1) for i in range(K - 1)])
    v, nn, sh, uv, f = np.array(v), np.array(nn), np.array(sh), np.array(uv), np.array(f)
    if rim is not None: f = f[np.array([all(v[i][2] < rim(v[i]) for i in np.unique(q)) for q in f])]
    f = f.reshape(-1, 4); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.uv_layers.new().data.foreach_set("uv", uv[f.ravel()].astype("f4").ravel()); a = me.attributes.new("shade", "FLOAT", "POINT"); a.data.foreach_set("value", sh.astype("f4")); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(f)); me.normals_split_custom_set_from_vertices(nn.tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = H.root; return o
def undercap(H, name, rim):
    """the part of the hair cap that still shows below a helmet, for the head bone"""
    import bmesh
    src = H.ob[H.hair]; bm = bmesh.new(); bm.from_mesh(src.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.co.z > rim(v.co) for v in f.verts)], context="FACES"); me = src.data.copy(); me.shape_keys and None; bm.to_mesh(me); bm.free(); me.name = name; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = H.root; return o
# ---------------------------------------------------------------- skin, light
def blush(H, k=1.):
    """a painted-in warm glow: cheeks, nose, ears, chin, knuckles and elbows"""
    me = H.ob["body"].data; V = np.array([v.co[:] for v in me.vertices]); t = H.height; hd = V[:, 2] > H.h["head"][2]; f = np.zeros(len(V)); nose = V[hd][V[hd][:, 1].argmin()]; ear = V[hd][abs(V[hd][:, 0]).argmax()]; g = lambda c, r: np.exp(-((V - np.asarray(c)) ** 2).sum(1) / (2 * r * r)); u = t / 1.48
    for s in (-1, 1): f += .95 * g((s * .047 * u, nose[1] + .030 * u, nose[2] + .001 * u), .021 * u) + .9 * g((s * abs(ear[0]), ear[1], ear[2]), .020 * u)
    f += .75 * g(nose, .011 * u) + .30 * g(nose + np.array([0, .015, -.055]) * u, .016 * u)
    for s in "LR": f += sum(.55 * g(H.h[f"finger{i}-2.{s}"], .012 * u) for i in range(1, 6)) + .45 * g(H.h[f"lowerarm01.{s}"], .035 * u)
    a = me.attributes.new("blush", "FLOAT", "POINT"); a.data.foreach_set("value", np.clip(f * k, 0, 1).astype("f4"))
def innermouth(H):
    """0 on the front teeth, 1 on the back ones"""
    me = H.ob["teeth_teeth_base"].data; V = np.array([v.co[:] for v in me.vertices]) / H.scale; x = abs(V[:, 0]); d = V[:, 1] - V[:, 1].min(); a = me.attributes.new("inner", "FLOAT", "POINT"); a.data.foreach_set("value", np.clip((d - .0045) / .011, 0, 1).astype("f4"))
def castlight(objs, skin, fill=.55, rim=1.5, fillc=(1., .95, .90), rimc=(1., .96, .88)):
    """two soft extra lights that touch only the people: one from the camera side opens the shadows on faces and hands (skin), one from behind draws a light edge on everything they wear"""
    sc = bpy.context.scene; out = []; cols = []
    for n, ob in (("CastSkin", skin), ("Cast", objs)): c_ = bpy.data.collections.new(n); [c_.objects.link(o) for o in ob if o.type == "MESH" and o.name not in c_.objects]; cols.append(c_)
    for n, e, c, d, sp, col in (("CastFill", fill, fillc, (.25, -4., 1.1), .8, cols[0]), ("CastRim", rim, rimc, (2.6, 3.4, 2.9), .3, cols[1])):
        l = bpy.data.lights.new(n, "SUN"); l.energy = e; l.color = c; l.angle = math.radians(12); l.use_shadow = False; l.specular_factor = sp; o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); o.light_linking.receiver_collection = col; out.append(o)
    return out
# ---------------------------------------------------------------- a grown man's face: moustache, stubble, creases
def marks(H):
    """places on the resting face, measured from the mesh and its face controls (metres, character space)"""
    o = H.ob["body"]; V = np.array([v.co[:] for v in o.data.vertices]); K = o.data.shape_keys.key_blocks; key = lambda n: (lambda a: (K[n].data.foreach_get("co", a), a.reshape(-1, 3) - V)[1])(np.empty(len(V) * 3, "f4")) if n in K else np.zeros_like(V)
    hd = V[:, 2] > H.h["head"][2] - .075 * H.height; jaw = np.linalg.norm(key("jawOpen"), axis=1); jaw /= jaw.max(); nose = V[hd][V[hd][:, 1].argmin()]; mid = hd & (abs(V[:, 0]) < .006) & (V[:, 1] < nose[1] + .035) & (V[:, 2] < nose[2])
    up = mid & (jaw < .3); lip = float(V[up][:, 2].min()); z_ = np.linspace(lip + .003, nose[2] - .004, 24); prof = np.array([V[up][np.argsort(abs(V[up][:, 2] - z))[:3], 1].min() for z in z_]); base = float(z_[prof.argmax()])      # deepest place between nose and lip
    sm = np.linalg.norm(key("mouthSmileLeft"), axis=1); near = hd & (abs(V[:, 2] - lip) < .012) & (V[:, 0] > .01); c = V[near][(sm[near] * 1.).argmax()]
    lv = hd & (abs(V[:, 2] - lip) < .008) & (V[:, 1] < nose[1] + .06); a_, b_ = V[lv & (jaw < .25)], V[lv & (jaw > .5)]; gap = np.linalg.norm(a_[:, None] - b_[None], axis=2).min(1); half = float(abs(a_[gap < .0045][:, 0]).max()); print("mouth half width %.3f, lip %.3f, under nose %.3f" % (half, lip, base))      # the corner = the last place where upper and lower lip touch
    return dict(V=V, key=key, jaw=jaw, nose=nose, lip=lip, base=base, half=half, smile=c, head=hd, names=[k.name for k in K][1:])
def tube(pts, nr, w, r, ro=0., thick=.30, K=5):
    """one lock: a tapered, rounded strip along pts. Returns points, normals, uv, shade, faces"""
    M = len(pts); tan = np.gradient(pts, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True); no = nr - tan * (nr * tan).sum(1, keepdims=True); no /= np.linalg.norm(no, axis=1, keepdims=True); bi = np.cross(tan, no); c_ = r.uniform(.78, 1.16); v, n_, uv, sh = [], [], [], []
    for j in range(M):
        t = j / (M - 1); wj = w * (min(1, .55 + 1.9 * t) * (1 - t ** 2.6) ** .8 + .02); B_ = bi[j] * math.cos(ro) + no[j] * math.sin(ro); N_ = no[j] * math.cos(ro) - bi[j] * math.sin(ro)
        for i in range(K): e = 2 * i / (K - 1) - 1; v.append(pts[j] + B_ * wj * .5 * e + N_ * wj * (thick * (1 - e * e) - .10)); uv.append((c_ * 7 + i / (K - 1), t)); sh.append(c_ * (.56 + .5 * min(1, t * 1.7)) * (1 - .22 * e * e)); m_ = N_ + B_ * e * .75 + nr[j] * .4; n_.append(m_ / np.linalg.norm(m_))
    return v, n_, uv, sh, [(j * K + i, j * K + i + 1, (j + 1) * K + i + 1, (j + 1) * K + i) for j in range(M - 1) for i in range(K - 1)]
def tash(H, mat, rows=5, n=15, reach=1.22, long=.024, wid=.0072, droop=.008, bulk=.0060, seed=5):
    """a thick sergeant's moustache. The hairs start under the nose, run outwards over the upper lip and droop past the corners of the mouth. Every point is tied to the skin of the upper lip, so it talks and shouts along"""
    import mathutils
    m = marks(H); r = np.random.default_rng(seed); V = m["V"]; ok = np.where(m["head"] & (m["jaw"] < .32) & (V[:, 1] < m["nose"][1] + .075) & (V[:, 2] < m["nose"][2] + .012) & (V[:, 2] > m["lip"] - .030))[0]; P = V[ok]; hw = m["half"] * reach; top, lip = m["base"] + .0035, m["lip"]
    me = H.ob["body"].data; from mathutils.bvhtree import BVHTree; bvh = BVHTree.FromPolygons(V.tolist(), [tuple(p.vertices) for p in me.polygons]); y0 = m["nose"][1] - .10
    def skin_at(x, z):
        z = max(z, lip + .0012) if abs(x) < m["half"] else z; q, no = [], np.zeros(3)
        for dx, dz in ((0, 0), (.005, 0), (-.005, 0), (0, .004), (0, -.004)):      # the skin seen from the front, slightly evened out
            h, n_, _, _ = bvh.ray_cast((x + dx, y0, max(z + dz, lip + .0012) if abs(x) < m["half"] else z + dz), (0, 1, 0), .30)
            if h: q.append(h[1]); no += np.array(n_) * (1 if n_[1] < 0 else -1)
        return np.array([x, .5 * q[0] + .5 * float(np.mean(q)), z]), no / np.linalg.norm(no)
    A = [[], [], [], [], []]; path = []
    for row in range(rows):                                                        # lowest row first, the upper ones lie on top
        g = 1 - row / (rows - 1)                                                   # 1 = at the lip, 0 = under the nose
        for s in (-1, 1):
            for i in range(n):
                u = (i + r.uniform(.2, .8)) / n; x = .0012 + (hw - .010) * u ** .95 * (1 - .10 * (1 - g)); z = top + (lip + .0045 - top) * g - droop * u ** 2.2 * .75 + r.normal(0, .0005); an = math.radians(62 - 44 * u + r.normal(0, 6)); L = long * r.uniform(.85, 1.15) * (.80 + .35 * math.sin(math.pi * min(1, u * 1.1))); q = np.array([x, z]); pts, nr = [], []
                for j in range(7):
                    t = j / 6; loc, no = skin_at(s * q[0], q[1]); lay = bulk * (.22 + .78 * (row / (rows - 1))) * math.sin(math.pi * min(1, .20 + .75 * t)) + .0010; pts.append(loc + no * lay); nr.append(no); path.append(loc); ang = an * (1 - .35 * t) + math.radians(26) * t * u; q = q + np.array([math.cos(ang), -math.sin(ang)]) * L / 6
                v, n_, uv, sh, f = tube(np.array(pts), np.array(nr), wid * r.uniform(.8, 1.2), r, r.normal(0, .18)); o = len(A[0]); A[0] += v; A[1] += n_; A[2] += uv; A[3] += sh; A[4] += [tuple(k + o for k in q_) for q_ in f]
    v, nn, uv, sh = (np.array(x) for x in A[:4]); path = np.repeat(np.array(path), 5, 0); t = mathutils.kdtree.KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P.tolist())]; t.balance(); ix = np.zeros((len(v), 6), int); w = np.zeros((len(v), 6))
    for i, p in enumerate(path.tolist()):
        for k, (_, j, d) in enumerate(t.find_n(p, 6)): ix[i, k] = ok[j]; w[i, k] = 1 / (d + .002)
    w /= w.sum(1, keepdims=True); D = {}
    for k in m["names"]: d = (m["key"](k)[ix] * w[..., None]).sum(1) * 10 / H.scale; D[k] = np.stack([d[:, 0], d[:, 2], -d[:, 1]], 1).astype("f4")      # back to MakeHuman axes
    W = np.zeros((len(v), len(H.order)), "f4"); W[:, H.order.index("head")] = 1; o = H.mesh("tash", v, A[4], uv[np.array(A[4]).ravel()], [mat], None, W, D, 0); o.data.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", sh.astype("f4")); o.data.normals_split_custom_set_from_vertices(nn.tolist()); H.ob["tash"] = o; return o
def creases(H, k=1.):
    """painted-in depth: folds get darker, ridges lighter. Gives a face its lines at phone size"""
    me = H.ob["body"].data; V = np.array([v.co[:] for v in me.vertices]); N = np.array([v.normal[:] for v in me.vertices]); E = np.array([e.vertices[:] for e in me.edges]); n = len(V); deg = np.maximum(1, np.bincount(E.ravel(), minlength=n)); avg = lambda x: (np.bincount(E[:, 0], x[E[:, 1]], n) + np.bincount(E[:, 1], x[E[:, 0]], n)) / deg; X = V.copy(); f = np.zeros(n)
    for step in range(1, 9):
        X = np.stack([avg(X[:, j]) for j in range(3)], 1)
        if step in (1, 3, 8): d = ((X - V) * N).sum(1); f += d / {1: .0010, 3: .0022, 8: .0046}[step] / 3
    f = .5 * f + .5 * avg(f); hd = np.clip((V[:, 2] - H.h["neck01"][2]) / .03, 0, 1); f *= hd; me.attributes.new("fold", "FLOAT", "POINT").data.foreach_set("value", np.clip(f * k, 0, 1).astype("f4")); me.attributes.new("ridge", "FLOAT", "POINT").data.foreach_set("value", np.clip(-f * k, 0, 1).astype("f4")); return f
def stubble(H):
    """where a beard would grow: jaw, chin, upper lip"""
    m = marks(H); V = m["V"]; ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); ear = V[m["head"]][abs(V[m["head"]][:, 0]).argmax()]; back = np.clip((V[:, 1] - m["nose"][1] - .02) / (ear[1] - m["nose"][1] - .03), 0, 1); line = m["base"] + .001 - .004 * np.sin(back * math.pi) + (ear[2] + .010 - m["base"]) * back ** 1.7
    f = ss(line - V[:, 2], -.004, .012) * ss(V[:, 2], m["lip"] - .115, m["lip"] - .070) * ss(ear[1] - V[:, 1], -.004, .016); mouth = ss(np.sqrt((V[:, 0] / (m["half"] * 1.02)) ** 2 + ((V[:, 2] - m["lip"]) / .0105) ** 2), .85, 1.2); front = V[:, 1] < m["nose"][1] + .05; f *= np.where(front, mouth, 1); H.ob["body"].data.attributes.new("stubble", "FLOAT", "POINT").data.foreach_set("value", (f * m["head"]).astype("f4"))
