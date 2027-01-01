"""leakview.py: shows the water of leak.py in Blender. Every picture has its own drops and its own water surface, loaded when the picture changes."""
import os, pickle, numpy as np, bpy
import leak, props as pr, models as md
from base import nodes, mix, rng, noise, bump, setp, attr, water_mat
def liquid_mat():
    """clear in the middle, bright at the rims, white where air is in it"""
    m, nt, b = nodes("LeakLiquid"); L = nt.links.new; M = lambda *q, **k: pr.mth(nt, *q, **k); wh = attr(nt, "wh"); po = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]; n1 = noise(nt, po, 46., 3, .6); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .40; fa = lw.outputs["Facing"]
    air = rng(nt, M("ADD", wh, M("MULTIPLY", M("SUBTRACT", n1, .5), 1.1)), .34, .86); c = mix(nt, air, mix(nt, fa, "#5FA3B4", "#DCEFF4"), "#F3F8F9"); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .12; L(rng(nt, air, 0, 1, .04, .45), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.9)
    L(M("MAXIMUM", rng(nt, air, 0, 1, .34, .80), rng(nt, fa, .15, .85, .0, .92), clamp=True), b.inputs["Alpha"]); bump(nt, b, n1, .35, .012); pr.blend(m); return m
def drop_mat():
    """one drop: clear and a little blue, brighter where it holds air. Never solid white: thousands of white grains look like rice"""
    m, nt, b = nodes("LeakDrop"); L = nt.links.new; M = lambda *q, **k: pr.mth(nt, *q, **k); wh = attr(nt, "wh"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fa = lw.outputs["Facing"]
    c = mix(nt, wh, mix(nt, fa, "#A9D0DC", "#E4F3F7"), "#F3F8F9"); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .14; setp(b, Roughness=.06, Specular_IOR_Level=1.); L(M("ADD", .30, M("ADD", M("MULTIPLY", fa, .28), M("MULTIPLY", wh, .35)), clamp=True), b.inputs["Alpha"]); pr.blend(m); return m
def own(rad):
    """a number from 0 to 1 that stays with a drop for its whole flight (its size never changes), so the same drops are left out in every picture"""
    return np.modf(np.abs(np.asarray(rad, "f8")) * 618033.98875)[0]
def pool_mat(front=False):
    """the water on the floor: nearly clear where it is thin, blue green where it is deep, foam that drifts with it"""
    m, nt, b = nodes("LeakFront" if front else "LeakPool"); L = nt.links.new; M = lambda *q, **k: pr.mth(nt, *q, **k); dep = attr(nt, "dep")
    if front:
        rim = attr(nt, "rim"); c = mix(nt, M("POWER", rim, 2.), mix(nt, rng(nt, dep, .0, .45), "#3E98A8", "#1B6F8C"), "#CDEBF2"); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22; setp(b, Roughness=.25, Specular_IOR_Level=.3); L(M("MULTIPLY", rng(nt, dep, .002, .02), M("ADD", .20, M("MULTIPLY", M("POWER", rim, 2.), .60))), b.inputs["Alpha"]); pr.blend(m); return m
    wa, wb = pr.val(nt, 1., "wa"), pr.val(nt, 0., "wb"); U = []
    for n in ("ua", "ub"): q = nt.nodes.new("ShaderNodeAttribute"); q.attribute_name = n; U.append(q.outputs["Vector"])
    both = lambda fn: M("ADD", M("MULTIPLY", fn(U[0]), wa), M("MULTIPLY", fn(U[1]), wb))
    def pic(v, k): s = nt.nodes.new("ShaderNodeVectorMath"); s.operation = "SCALE"; L(v, s.inputs[0]); s.inputs[3].default_value = k; return md.rgb3(nt, md.pic(nt, "foam.png", s.outputs[0], True).outputs[0])[0]
    fo = attr(nt, "foam"); big, small = both(lambda v: pic(v, .55)), both(lambda v: pic(v, 1.7)); n1 = both(lambda v: noise(nt, v, 6., 4, .6)); tex = M("ADD", M("MULTIPLY", big, .55), M("MULTIPLY", small, .45)); mask = M("MULTIPLY", rng(nt, M("SUBTRACT", tex, M("SUBTRACT", .92, M("MULTIPLY", fo, .95))), .0, .26), rng(nt, fo, .03, .16))
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; bn = bump(nt, b, M("ADD", M("MULTIPLY", n1, .7), M("MULTIPLY", mask, .5)), .55, .035); L(bn, lw.inputs["Normal"]); fr = lw.outputs["Fresnel"]
    c = mix(nt, rng(nt, dep, .0, .34), "#33717A", "#1C7391"); c = mix(nt, rng(nt, n1, .45, .75, 0., .18), c, "#7FC6CC"); c = mix(nt, mask, c, mix(nt, rng(nt, small, .2, .8), "#BBD5DB", "#F6FAFA")); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); L(M("ADD", .03, M("MULTIPLY", mask, .12)), b.inputs["Emission Strength"]); L(rng(nt, mask, 0, 1, .05, .65), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.75)
    al = M("ADD", rng(nt, dep, 0., .36, .16, .58), M("ADD", M("MULTIPLY", fr, .55), M("MULTIPLY", mask, .8)), clamp=True); L(M("MULTIPLY", al, rng(nt, dep, .0004, .0045)), b.inputs["Alpha"]); pr.blend(m); return m
def skin(o, mat, voxel=.0070):
    """parts of water melt into one smooth skin; how white they are is handed over to it"""
    t = pr.Tree(o.name + "GN"); geo = t.i.outputs[0]
    def named(n): q = t.n("GeometryNodeInputNamedAttribute"); q.data_type = "FLOAT"; q.inputs[0].default_value = n; return q.outputs[0]
    mp = t.n("GeometryNodeMeshToPoints"); t.l(geo, mp.inputs["Mesh"]); t.l(named("rad"), mp.inputs["Radius"]); rd = t.n("GeometryNodeInputRadius"); pv = t.n("GeometryNodePointsToVolume"); pr.set_mode(pv, "VOXEL_SIZE", "Size"); pv.name = "Vol"; pv.inputs["Voxel Size"].default_value = voxel; t.l(mp.outputs[0], pv.inputs["Points"]); t.l(rd.outputs[0], pv.inputs["Radius"]); vm = t.n("GeometryNodeVolumeToMesh"); vm.inputs["Threshold"].default_value = .10; t.l(pv.outputs[0], vm.inputs[0])
    bl = t.n("GeometryNodeBlurAttribute", data_type="FLOAT_VECTOR"); bl.name = "Soft"; bl.inputs["Iterations"].default_value = 3; t.l(t.n("GeometryNodeInputPosition").outputs[0], next(i for i in bl.inputs if i.type == "VECTOR" and i.enabled)); sp = t.n("GeometryNodeSetPosition"); t.l(vm.outputs[0], sp.inputs["Geometry"]); t.l(next(i for i in bl.outputs if i.enabled), sp.inputs["Position"])
    sn = t.n("GeometryNodeSampleNearest"); t.l(mp.outputs[0], sn.inputs[0]); si = t.n("GeometryNodeSampleIndex", data_type="FLOAT", domain="POINT"); t.l(mp.outputs[0], si.inputs["Geometry"]); t.l(named("wh"), next(i for i in si.inputs if i.name == "Value" and i.enabled)); t.l(sn.outputs[0], si.inputs["Index"]); st = t.n("GeometryNodeStoreNamedAttribute", data_type="FLOAT", domain="POINT"); t.l(sp.outputs[0], st.inputs["Geometry"]); st.inputs["Name"].default_value = "wh"; t.l(si.outputs[0], next(i for i in st.inputs if i.name == "Value" and i.enabled))
    ab = t.n("GeometryNodeBlurAttribute", data_type="FLOAT"); ab.inputs["Iterations"].default_value = 4; t.l(si.outputs[0], next(i for i in ab.inputs if i.type == "VALUE" and i.enabled)); t.l(next(i for i in ab.outputs if i.enabled), next(i for i in st.inputs if i.name == "Value" and i.enabled))
    sm = t.n("GeometryNodeSetShadeSmooth"); t.l(st.outputs[0], sm.inputs[0]); mt = t.n("GeometryNodeSetMaterial"); mt.inputs["Material"].default_value = mat; t.l(sm.outputs[0], mt.inputs[0]); t.l(mt.outputs[0], t.o.inputs[0]); m = o.modifiers.new("gn", "NODES"); m.node_group = t.g
def streaks(o, mat):
    """every point becomes one drop, drawn long in the direction it flies. Attributes: dir, size (thick, thick, half length), wh"""
    t = pr.Tree(o.name + "GN"); geo = t.i.outputs[0]
    def named(n, kind="FLOAT_VECTOR"): q = t.n("GeometryNodeInputNamedAttribute"); q.data_type = kind; q.inputs[0].default_value = n; return q.outputs[0]
    ic = t.n("GeometryNodeMeshIcoSphere"); ic.inputs["Radius"].default_value = 1.; ic.inputs["Subdivisions"].default_value = 2; al = t.n("FunctionNodeAlignRotationToVector"); al.axis = "Z"; t.l(named("dir"), al.inputs["Vector"]); ip = t.n("GeometryNodeInstanceOnPoints"); t.l(geo, ip.inputs["Points"]); t.l(ic.outputs[0], ip.inputs["Instance"]); t.l(al.outputs[0], ip.inputs["Rotation"]); t.l(named("size"), ip.inputs["Scale"])
    re = t.n("GeometryNodeRealizeInstances"); t.l(ip.outputs[0], re.inputs[0]); sm = t.n("GeometryNodeSetShadeSmooth"); t.l(re.outputs[0], sm.inputs[0]); mt = t.n("GeometryNodeSetMaterial"); mt.inputs["Material"].default_value = mat; t.l(sm.outputs[0], mt.inputs[0]); t.l(mt.outputs[0], t.o.inputs[0]); m = o.modifiers.new("gn", "NODES"); m.node_group = t.g
def alone(P, d=.035, few=3):
    """parts of water that fly nearly alone: drops, not a skin"""
    k = np.floor(P / d).astype(np.int64) + 2000; k = k[:, 0] * 10 ** 8 + k[:, 1] * 10 ** 4 + k[:, 2]; _, i, c = np.unique(k, return_inverse=True, return_counts=True); return c[i.ravel()] <= few
class Leak:
    def __init__(s, Q, par, folder, on=True):
        s.NF = Q["NF"]; s.off = {}; W_ = leak.W; s.on = on; s.last = None; key = leak.key(Q); s.dir = f"{folder}_{key}"; os.makedirs(os.path.dirname(folder), exist_ok=True); pickle.dump(Q, open(folder + "_tables.pkl", "wb"))
        if on and not os.path.exists(os.path.join(s.dir, f"w{s.NF:04d}.npz")):
            leak.run(s.dir, Q)
        s.Z = [np.load(os.path.join(s.dir, f"w{f:04d}.npz"))["z"][::3, ::3].astype("f4") for f in range(1, s.NF + 1)] if on else None
        if not on: return
        nx, ny = len(leak.MX), len(leak.MY); x, y = np.meshgrid(leak.MX, leak.MY, indexing="ij"); s.co = np.stack([x, y, x * 0], -1).astype("f4"); i, j = [q.ravel() for q in np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij")]; F = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1)
        s.pm = pool_mat(); s.pool = pr.mesh("LeakPool", s.co.reshape(-1, 3), F.tolist(), s.pm, par); k = np.arange(nx - 1); s.front = pr.mesh("LeakFront", np.zeros((nx * 3, 3)), np.concatenate([np.stack([(r + 1) * nx + k, (r + 1) * nx + k + 1, r * nx + k + 1, r * nx + k], 1) for r in range(2)]).tolist(), pool_mat(True), par)
        for o, q in ((s.pool, (("foam", "FLOAT"), ("dep", "FLOAT"), ("ua", "FLOAT2"), ("ub", "FLOAT2"))), (s.front, (("dep", "FLOAT"), ("rim", "FLOAT")))): [o.data.attributes.new(n, t, "POINT") for n, t in q]; o.visible_shadow = False
        s.front.data.attributes["rim"].data.foreach_set("value", np.repeat([1., .35, 0.], nx).astype("f4")); s.liq, s.fine = [pr.link(bpy.data.objects.new(n, bpy.data.meshes.new(n)), par) for n in ("LeakLiquid", "LeakFine")]; s.put(s.liq, np.zeros((1, 3)), [.001], [0]); skin(s.liq, liquid_mat()); s.drops(np.zeros((1, 3)), np.ones((1, 3)), [.001], [0.]); streaks(s.fine, drop_mat())
        for o, q in ((s.pool, W_), (s.front, -W_ - .1), (s.fine, -.5)): o.location.y = q; s.off[o.name] = q          # from far to near: Blender draws see-through things in the order of their places
        for o in (s.liq, s.fine): o.visible_shadow = False
        bpy.app.handlers.frame_change_pre.append(s.show)
    def put(s, o, P, rad, wh):
        me = o.data; me.clear_geometry(); me.vertices.add(len(P)); me.vertices.foreach_set("co", np.ascontiguousarray(P, "f4").ravel())
        for n, v in (("rad", rad), ("wh", wh)):
            q = me.attributes.get(n) or me.attributes.new(n, "FLOAT", "POINT"); q.data.foreach_set("value", np.ascontiguousarray(v, "f4"))
        me.update()
    def drops(s, P, v, rad, wh, least=.0008):
        me = s.fine.data; n = len(P); me.clear_geometry(); me.vertices.add(n); me.vertices.foreach_set("co", (np.asarray(P, "f4") - np.array([0, s.off.get(s.fine.name, 0.), 0], "f4")).ravel()); sp = np.linalg.norm(v, axis=1); ln = np.minimum(sp / 30 * .15, .030); rad = np.asarray(rad); th = np.maximum(rad * np.clip((2 * rad / np.maximum(ln, 1e-4)) ** .35, .45, 1), least)
        for n_, kind, q in (("dir", "FLOAT_VECTOR", np.asarray(v, "f4") + 1e-5), ("size", "FLOAT_VECTOR", np.stack([th, th, np.maximum(th, ln)], 1)), ("wh", "FLOAT", np.asarray(wh))): A = me.attributes.get(n_) or me.attributes.new(n_, kind, "POINT"); A.data.foreach_set("vector" if "V" in kind else "value", np.ascontiguousarray(q, "f4").ravel())
        me.update()
    def surf(s, x, y, f): return np.maximum(leak.bil(s.Z[f - 1], np.asarray(x), np.asarray(y), leak.MX[0], leak.MY[0], leak.FX * 3), 0) if s.on else 0.          # height of the water at this place
    def show(s, scene=None, *_):
        f = max(1, min(s.NF, int(round(scene.frame_current)) if scene else 1))
        if f == s.last: return
        s.last = f; d = np.load(os.path.join(s.dir, f"w{f:04d}.npz")); P, D, z = d["P"], d["D"], d["z"]; tri = 1 - abs(2 * ((f % 60) / 60.) - 1); nt = s.pm.node_tree.nodes; nt["wa"].outputs[0].default_value = tri; nt["wb"].outputs[0].default_value = 1 - tri; dry = float(z.max()) < .0003
        s.co[..., 2] = np.maximum(z, -.004); me = s.pool.data; me.vertices.foreach_set("co", (s.co - np.array([0, s.off[s.pool.name], 0], "f4")).ravel()); A = me.attributes; A["foam"].data.foreach_set("value", d["foam"].ravel()); A["dep"].data.foreach_set("value", np.maximum(z, 0).ravel()); [A[n].data.foreach_set("vector", d[n].ravel()) for n in ("ua", "ub")]; me.update(); nx = len(z); e = np.maximum(z[:, 0], 0); x, y = s.co[:, 0, 0], s.co[:, 0, 1] - .002 - s.off[s.front.name]; me = s.front.data; me.vertices.foreach_set("co", np.concatenate([np.stack([x, y, q], -1) for q in (e, np.maximum(e - .016, 0), e * 0)]).astype("f4").ravel()); me.attributes["dep"].data.foreach_set("value", np.tile(e, 3).astype("f4")); me.update()
        for o in (s.pool, s.front): o.hide_render = dry
        big = len(P) > 0 and float(np.quantile(P[:, 6], .95)) > .0145; G_ = s.liq.modifiers["gn"].node_group.nodes; G_["Soft"].inputs["Iterations"].default_value = 8 if big else 3; G_["Vol"].inputs["Voxel Size"].default_value = .0110 if big else .0070         # the flood is seen from far away
        lone = (alone(P[:, :3]) & (P[:, 7] > .15) & (P[:, 6] < .0145)) if len(P) else np.zeros(0, bool); L_ = P[lone] if len(P) else np.zeros((0, 8)); P = P[~lone] if len(P) else P
        if len(P): v = P[:, 3:6]; sp = np.maximum(np.linalg.norm(v, axis=1), 1e-6); st = np.minimum(sp / 30 * .22, P[:, 6] * 1.15); K = np.array([-2., -1., 0., 1., 2.]); K = K if np.quantile(P[:, 6], .95) > .0145 else K[1:4]; s.put(s.liq, (P[:, None, :3] + (v / sp[:, None] * st[:, None])[:, None] * K[None, :, None]).reshape(-1, 3), np.repeat(P[:, 6], len(K)) * np.tile(1 - .05 * abs(K), len(P)), np.repeat(P[:, 7], len(K)))
        else: s.put(s.liq, np.array([[0, 0, -900.]]), [.001], [0.])
        if not big:                                                        # close to the camera: fine drops, and the spray thins out while it flies (a drop shrinks away, it never blinks out)
            up = lambda q: np.clip((q[:, 5] + 2.6) / 1.2, 0, 1) * np.clip((.75 - q[:, 2]) / .25, 0, 1)          # 1 = thrown up by the floor where the jet lands: these stay big
            if len(D): D = D.copy(); g_ = up(D); D[:, 6] *= np.clip((1.0 - .72 * (1 - g_) * np.clip((D[:, 7] - .10) / .38, 0, 1) - own(D[:, 6])) / .14, 0, 1) * (.62 + .36 * g_)
            if len(L_): L_ = L_.copy(); g_ = up(L_); L_[:, 6] *= np.where(own(L_[:, 6]) < .75, .56 + .38 * g_, .9 * g_)
        D = np.concatenate([np.c_[D[:, :7], np.full(len(D), .12)] if len(D) else np.zeros((0, 8)), np.c_[L_[:, :6], L_[:, 6] * .50, L_[:, 7] * .3]]); D = D[D[:, 6] > .0002]
        if len(D): s.drops(D[:, :3], D[:, 3:6], D[:, 6], D[:, 7], .0008 if big else .00055)
        else: s.drops(np.array([[0, 0, -900.]]), np.ones((1, 3)), [.001], [0.])
