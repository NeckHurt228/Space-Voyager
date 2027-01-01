"""cloth.py: cloth for a rigged person. The shirt is a fine mesh that wants to keep its own size: where the body squeezes it, it folds; where the body stretches it, it slides.
It is tied to the skinned shape by a leash (short at the collar, long at the hem), so it can swing and crease but never fall off or sink into the body.
The result is kept in a .pc2 file next to the shot and is only worked out again when the acting or the shirt changes."""
import os, math, struct, hashlib, time, numpy as np, bpy, bmesh
def co(me): a = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def garment(H, piece, part=0, levels=2):
    """one part of an outfit as its own finer mesh, still skinned to the bones"""
    src = H.ob[piece]; o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = f"{H.name}_cloth"; bpy.context.scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != part], context="FACES"); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); [o.modifiers.remove(m) for m in list(o.modifiers)]
    m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = levels; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); n = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); o.data = n; o.data.polygons.foreach_set("use_smooth", [True] * len(n.polygons)); a = o.modifiers.new("arm", "ARMATURE"); a.object = H.arm; a.use_deform_preserve_volume = True; return o
def drop(H, piece, part=0):
    """takes that part off the original outfit"""
    bm = bmesh.new(); me = H.ob[piece].data; bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == part], context="FACES"); bm.to_mesh(me); bm.free()
class Net:
    """who is next to whom in the cloth"""
    def __init__(s, me):
        s.n = len(me.vertices); s.F = np.array([p.vertices[:] for p in me.polygons], int); assert s.F.shape[1] == 4; F = s.F; E = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); key = np.sort(E, 1); u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); s.E = u; s.D = np.concatenate([F[:, [0, 2]], F[:, [1, 3]]]); s.rim = u[cnt == 1]; inv = inv.ravel()
        opp = {}; B = []                                                     # bending: the points straight across an edge
        for fi in range(len(F)):
            for i in range(4): opp.setdefault(inv[i * len(F) + fi], []).append((F[fi][(i + 3) % 4], F[fi][(i + 2) % 4], F[fi][i], F[fi][(i + 1) % 4]))
        for k in opp.values():
            if len(k) == 2:
                a, b = k; bb = b if b[2] == a[2] else (b[1], b[0], b[3], b[2]); B += [(a[0], bb[0]), (a[1], bb[1])]
        s.B = np.unique(np.sort(np.array(B), 1), axis=0); adj = {}
        for x, y in s.rim: adj.setdefault(int(x), []).append(int(y)); adj.setdefault(int(y), []).append(int(x))
        seen, s.loops = set(), []
        for q in adj:
            if q in seen: continue
            st, g = [q], []
            while st:
                x = st.pop()
                if x in seen: continue
                seen.add(x); g.append(x); st += adj[x]
            s.loops.append(np.array(g))
    def normals(s, X):
        a, b, c, d = (X[s.F[:, i]] for i in range(4)); n = np.cross(c - a, d - b); o = np.stack([np.bincount(s.F.ravel(), np.repeat(n[:, k], 4), s.n) for k in range(3)], 1); return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
def near(P, g): return np.concatenate([np.linalg.norm(P[i:i + 2000, None] - P[g][None], axis=2).min(1) for i in range(0, len(P), 2000)])
def fields(net, P):
    """distance to the collar, the sleeve ends and the hem"""
    L = sorted(net.loops, key=lambda g: P[g][:, 2].mean()); hem, neck = L[0], L[-1]; sl = np.concatenate(L[1:-1]); return near(P, neck), near(P, sl), near(P, hem)
def wrinkle(P, net, k=.0065):
    """where the first folds start: soft slanted waves, not random crumbs"""
    r = np.random.default_rng(4); N = net.normals(P); h = np.zeros(len(P))
    for _ in range(9): d = r.normal(0, 1, 3) * np.array([.75, .6, 1.]); d /= np.linalg.norm(d); h += np.sin(P @ d * 2 * math.pi / r.uniform(.09, .20) + r.uniform(0, 6.28)) / 3
    return N * (h * k)[:, None]
def solve(net, rest, Y, dn, ds, dh, loose=1.11, ease=.0065, sub=3, it=14, grav=6.5, damp=.965, bend=.16, log=print, settle=40, starts=()):
    """Y = skinned shirt for every frame. Returns the draped one. starts = places in Y where the person is suddenly somewhere else (behind a hidden cut): there the shirt is dressed anew"""
    t0 = time.time(); N0 = net.normals(rest); sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)); fr = sm(dn, .018, .11); puff = ease * (.35 + .65 * fr) + .007 * sm(-dh, -.16, 0) * fr + .005 * sm(-ds, -.06, 0); R0 = rest + N0 * puff[:, None]
    C = np.concatenate([net.E, net.D, net.B]); k = np.concatenate([np.full(len(net.E), 1.), np.full(len(net.D), .45), np.full(len(net.B), bend)]); l0 = np.linalg.norm(R0[C[:, 0]] - R0[C[:, 1]], axis=1); lo = 1 + (loose - 1) * fr[C].mean(1); l0 *= lo; ia, ib = C[:, 0], C[:, 1]; w = np.bincount(ia, k, net.n) + np.bincount(ib, k, net.n); idx = np.concatenate([ia, ib]); leash = .0015 + fr * (.020 + .030 * sm(-dh, -.20, 0) + .012 * sm(-ds, -.08, 0)); inner = puff * .75
    rs = np.random.default_rng(1); X = Y[0] + net.normals(Y[0]) * puff[:, None] + wrinkle(rest, net) * fr[:, None]; V = np.zeros_like(X); out = []; dt = 1 / 30 / sub; prev = Y[0]
    for f in range(len(Y)):
        new = f == 0 or f in starts
        if new and f: X = Y[f] + net.normals(Y[f]) * puff[:, None] + wrinkle(rest, net) * fr[:, None]; V = np.zeros_like(X); prev = Y[f]
        for q in range(sub + (settle if new else 0)):
            u = min(1., (q + 1) / sub); T = prev + (Y[f] - prev) * u; Nt = net.normals(T); old = X; X = X + V * dt; X[:, 2] -= grav * dt * dt * fr; T_ = T + Nt * puff[:, None]
            for _ in range(it):
                d = X[ib] - X[ia]; l = np.sqrt((d * d).sum(1)) + 1e-9; s_ = k * (l - l0) / l; s_ = np.where((l < l0) & (k > .9), s_ * .55, s_); m = d * (s_ * .5)[:, None]; X = X + np.stack([np.bincount(idx, np.concatenate([m[:, j], -m[:, j]]), net.n) for j in range(3)], 1) * (1.75 / w)[:, None]
                o = X - T_; L_ = np.sqrt((o * o).sum(1)); X = T_ + o * np.minimum(1, leash / np.maximum(L_, 1e-9))[:, None]; h = ((X - T_) * Nt).sum(1); X = X + Nt * np.maximum(0, -inner - h)[:, None]
            V = (X - old) / dt * damp; sp = np.linalg.norm(V, axis=1); V *= np.minimum(1, 6 / np.maximum(sp, 1e-6))[:, None]
        prev = Y[f]; out.append(X.copy())
    out = np.array(out, "f4"); deg = np.bincount(net.E.ravel(), minlength=net.n)
    for _ in range(1): a = np.stack([[np.bincount(net.E[:, 0], x[net.E[:, 1], j], net.n) + np.bincount(net.E[:, 1], x[net.E[:, 0], j], net.n) for j in range(3)] for x in out]).transpose(0, 2, 1) / deg[None, :, None]; out = out * .72 + a.astype("f4") * .28
    log(f"cloth {net.n} points, {len(Y)} frames, {time.time() - t0:.0f} s", flush=True); return out
def tuck(H, o, dn, ds, dh, edge=.020, depth=.035):
    """leaves out the skin that is always under the cloth, so it can never poke through"""
    from mathutils.kdtree import KDTree
    P = co(o.data); t = KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P.tolist())]; t.balance(); me = H.ob["body"].data; bm = bmesh.new(); bm.from_mesh(me); hid = set()
    for v in bm.verts:
        _, i, d = t.find(v.co)
        if d < depth and min(dn[i], ds[i], dh[i]) > edge: hid.add(v.index)
    n = [f for f in bm.faces if all(v.index in hid for v in f.verts)]; bmesh.ops.delete(bm, geom=n, context="FACES"); bm.to_mesh(me); bm.free(); return len(n)
def pc2(path, X, start=1):
    with open(path, "wb") as h: h.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, X.shape[1], float(start), 1.0, len(X))); h.write(X.astype("<f4").tobytes())
def calm(net, rest, Y, dn, reach=.13, rounds=14):
    """raised arms crumple the skinned shirt beside the neck: there the movement (not the shape) is spread over the neighbours"""
    w = np.clip((reach - dn) / (reach * .45), 0, 1)[:, None] * .6; deg = np.bincount(net.E.ravel(), minlength=net.n)[:, None]; out = Y.copy(); core = dn < reach
    for f in range(len(Y)):
        c0, c1 = rest[core].mean(0), Y[f][core].mean(0); U, _, Vt = np.linalg.svd((rest[core] - c0).T @ (Y[f][core] - c1)); R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T; base = (rest - c0) @ R.T + c1; D = Y[f] - base
        for _ in range(rounds): a = np.stack([np.bincount(net.E[:, 0], D[net.E[:, 1], j], net.n) + np.bincount(net.E[:, 1], D[net.E[:, 0], j], net.n) for j in range(3)], 1) / deg; D = D + (a - D) * w
        out[f] = base + D
    return out
def dress(H, piece, part, frames, folder, mats=None, levels=1, thick=.0022, **kw):
    """replaces one part of the outfit by draped cloth for these frames (after the acting is keyed)"""
    sc = bpy.context.scene; o = garment(H, piece, part, levels); drop(H, piece, part); net = Net(o.data); P = co(o.data); dn, ds, dh = fields(net, P); print("skin faces under the shirt left out:", tuck(H, o, dn, ds, dh)); keep = sc.frame_current; Y = []
    for f in frames: sc.frame_set(f); Y.append(co(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data))
    sc.frame_set(keep); Y = calm(net, P, np.array(Y, "f4"), dn).astype("f4"); os.makedirs(folder, exist_ok=True); tag = hashlib.sha1(np.round(Y, 5).tobytes() + repr(sorted(kw.items())).encode() + open(__file__, "rb").read()).hexdigest()[:12]; path = os.path.join(folder, f"{H.name}_{tag}.pc2")
    if not os.path.exists(path): pc2(path, solve(net, P, Y, dn, ds, dh, **kw), frames[0])
    for n, d in (("dneck", dn), ("dsleeve", ds), ("dhem", dh)): o.data.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", d.astype("f4"))
    o.modifiers.clear(); m = o.modifiers.new("cache", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = path; m.interpolation = "LINEAR"; m.frame_start = 0; m.deform_mode = "OVERWRITE"; m = o.modifiers.new("fine", "SUBSURF"); m.levels = m.render_levels = 1; m = o.modifiers.new("thick", "SOLIDIFY"); m.thickness = thick; m.offset = -1; H.ob["cloth"] = o; return o
