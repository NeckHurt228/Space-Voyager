"""leakview.py: shows the water of leak.py in Blender. Every picture has its own drops and its own water surface, loaded when the picture changes."""
import os, pickle, numpy as np, bpy
import leak, props as pr, models as md
from base import nodes, mix, rng, noise, bump, setp, attr, water_mat
def liquid_mat():
    """clear in the middle, bright at the rims, white where air is in it"""
    m, nt, b = nodes("LeakLiquid"); L = nt.links.new; M = lambda *q, **k: pr.mth(nt, *q, **k); wh = attr(nt, "wh"); po = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]; n1 = noise(nt, po, 46., 3, .6); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .40; fa = lw.outputs["Facing"]
    air = rng(nt, M("ADD", wh, M("MULTIPLY", M("SUBTRACT", n1, .5), 1.1)), .34, .86); c = mix(nt, air, mix(nt, fa, "#5FA3B4", "#DCEFF4"), "#F3F8F9"); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .12; L(rng(nt, air, 0, 1, .04, .45), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.9)
    L(M("MAXIMUM", rng(nt, air, 0, 1, .30, .88), rng(nt, fa, .15, .85, .0, .95), clamp=True), b.inputs["Alpha"]); bump(nt, b, n1, .35, .012); m.surface_render_method = "DITHERED"; return m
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
    c = mix(nt, rng(nt, dep, .0, .34), "#5FA9AE", "#1C7391"); c = mix(nt, rng(nt, n1, .45, .75, 0., .30), c, "#7FC6CC"); c = mix(nt, mask, c, mix(nt, rng(nt, small, .2, .8), "#BBD5DB", "#F6FAFA")); L(c, b.inputs["Base Color"]); L(c, b.inputs["Emission Color"]); L(M("ADD", .03, M("MULTIPLY", mask, .12)), b.inputs["Emission Strength"]); L(rng(nt, mask, 0, 1, .05, .65), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.75)
    al = M("ADD", rng(nt, dep, 0., .36, .16, .58), M("ADD", M("MULTIPLY", fr, .55), M("MULTIPLY", mask, .8)), clamp=True); L(M("MULTIPLY", al, rng(nt, dep, .0004, .0045)), b.inputs["Alpha"]); m.surface_render_method = "DITHERED"; return m
def skin(o, mat, voxel=.0070):
    """parts of water melt into one smooth skin; how white they are is handed over to it"""
    t = pr.Tree(o.name + "GN"); geo = t.i.outputs[0]
    def named(n): q = t.n("GeometryNodeInputNamedAttribute"); q.data_type = "FLOAT"; q.inputs[0].default_value = n; return q.outputs[0]
    mp = t.n("GeometryNodeMeshToPoints"); t.l(geo, mp.inputs["Mesh"]); t.l(named("rad"), mp.inputs["Radius"]); rd = t.n("GeometryNodeInputRadius"); pv = t.n("GeometryNodePointsToVolume"); pr.set_mode(pv, "VOXEL_SIZE", "Size"); pv.name = "Vol"; pv.inputs["Voxel Size"].default_value = voxel; t.l(mp.outputs[0], pv.inputs["Points"]); t.l(rd.outputs[0], pv.inputs["Radius"]); vm = t.n("GeometryNodeVolumeToMesh"); vm.inputs["Threshold"].default_value = .10; t.l(pv.outputs[0], vm.inputs[0])
    bl = t.n("GeometryNodeBlurAttribute", data_type="FLOAT_VECTOR"); bl.inputs["Iterations"].default_value = 3; t.l(t.n("GeometryNodeInputPosition").outputs[0], next(i for i in bl.inputs if i.type == "VECTOR" and i.enabled)); sp = t.n("GeometryNodeSetPosition"); t.l(vm.outputs[0], sp.inputs["Geometry"]); t.l(next(i for i in bl.outputs if i.enabled), sp.inputs["Position"])
    sn = t.n("GeometryNodeSampleNearest"); t.l(mp.outputs[0], sn.inputs[0]); si = t.n("GeometryNodeSampleIndex", data_type="FLOAT", domain="POINT"); t.l(mp.outputs[0], si.inputs["Geometry"]); t.l(named("wh"), next(i for i in si.inputs if i.name == "Value" and i.enabled)); t.l(sn.outputs[0], si.inputs["Index"]); st = t.n("GeometryNodeStoreNamedAttribute", data_type="FLOAT", domain="POINT"); t.l(sp.outputs[0], st.inputs["Geometry"]); st.inputs["Name"].default_value = "wh"; t.l(si.outputs[0], next(i for i in st.inputs if i.name == "Value" and i.enabled))
    ab = t.n("GeometryNodeBlurAttribute", data_type="FLOAT"); ab.inputs["Iterations"].default_value = 4; t.l(si.outputs[0], next(i for i in ab.inputs if i.type == "VALUE" and i.enabled)); t.l(next(i for i in ab.outputs if i.enabled), next(i for i in st.inputs if i.name == "Value" and i.enabled))
    sm = t.n("GeometryNodeSetShadeSmooth"); t.l(st.outputs[0], sm.inputs[0]); mt = t.n("GeometryNodeSetMaterial"); mt.inputs["Material"].default_value = mat; t.l(sm.outputs[0], mt.inputs[0]); t.l(mt.outputs[0], t.o.inputs[0]); m = o.modifiers.new("gn", "NODES"); m.node_group = t.g
class Leak:
    def __init__(s, Q, par, folder, on=True):
        s.NF = Q["NF"]; s.on = on; s.last = None; key = leak.key(Q); s.dir = f"{folder}_{key}"; os.makedirs(os.path.dirname(folder), exist_ok=True); pickle.dump(Q, open(folder + "_tables.pkl", "wb"))
        if on and not os.path.exists(os.path.join(s.dir, f"w{s.NF:04d}.npz")):
            leak.run(s.dir, Q)
        s.H = [np.load(os.path.join(s.dir, f"w{f:04d}.npz"))["h"] for f in range(1, s.NF + 1)] if on else None
        if not on: return
        nx, ny = len(leak.MX), len(leak.MY); x, y = np.meshgrid(leak.MX, leak.MY, indexing="ij"); s.co = np.stack([x, y, x * 0], -1).astype("f4"); i, j = [q.ravel() for q in np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij")]; F = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1)
        s.pm = pool_mat(); s.pool = pr.mesh("LeakPool", s.co.reshape(-1, 3), F.tolist(), s.pm, par); k = np.arange(nx - 1); s.front = pr.mesh("LeakFront", np.zeros((nx * 3, 3)), np.concatenate([np.stack([(r + 1) * nx + k, (r + 1) * nx + k + 1, r * nx + k + 1, r * nx + k], 1) for r in range(2)]).tolist(), pool_mat(True), par)
        for o, q in ((s.pool, (("foam", "FLOAT"), ("dep", "FLOAT"), ("ua", "FLOAT2"), ("ub", "FLOAT2"))), (s.front, (("dep", "FLOAT"), ("rim", "FLOAT")))): [o.data.attributes.new(n, t, "POINT") for n, t in q]; o.visible_shadow = False
        s.front.data.attributes["rim"].data.foreach_set("value", np.repeat([1., .35, 0.], nx).astype("f4")); s.liq, s.fine = [pr.link(bpy.data.objects.new(n, bpy.data.meshes.new(n)), par) for n in ("LeakLiquid", "LeakFine")]; s.put(s.liq, np.zeros((1, 3)), [.001], [0]); skin(s.liq, liquid_mat()); s.put(s.fine, np.zeros((1, 3)), [.001], [0]); fm = water_mat(); md_ = s.fine.data; [md_.attributes.remove(md_.attributes[n]) for n in ("rad", "wh")]; pr.spray(s.fine, [.001], [0.], fm)
        for o in (s.liq, s.fine): o.visible_shadow = False
        bpy.app.handlers.frame_change_pre.append(s.show)
    def put(s, o, P, rad, wh):
        me = o.data; me.clear_geometry(); me.vertices.add(len(P)); me.vertices.foreach_set("co", np.ascontiguousarray(P, "f4").ravel())
        for n, v in (("rad", rad), ("wh", wh)):
            q = me.attributes.get(n) or me.attributes.new(n, "FLOAT", "POINT"); q.data.foreach_set("value", np.ascontiguousarray(v, "f4"))
        me.update()
    def wave(s, x, y, f): return leak.bil(s.H[f - 1], np.asarray(x), np.asarray(y), leak.GX[0], leak.GY[0], leak.DX) if s.on else 0.
    def show(s, scene=None, *_):
        f = max(1, min(s.NF, int(round(scene.frame_current)) if scene else 1))
        if f == s.last: return
        s.last = f; d = np.load(os.path.join(s.dir, f"w{f:04d}.npz")); P, D, z = d["P"], d["D"], d["z"]; tri = 1 - abs(2 * ((f % 60) / 60.) - 1); nt = s.pm.node_tree.nodes; nt["wa"].outputs[0].default_value = tri; nt["wb"].outputs[0].default_value = 1 - tri; dry = float(z.max()) < .0003
        s.co[..., 2] = np.maximum(z, -.004); me = s.pool.data; me.vertices.foreach_set("co", s.co.ravel()); A = me.attributes; A["foam"].data.foreach_set("value", d["foam"].ravel()); A["dep"].data.foreach_set("value", np.maximum(z, 0).ravel()); [A[n].data.foreach_set("vector", d[n].ravel()) for n in ("ua", "ub")]; me.update(); nx = len(z); e = np.maximum(z[:, 0], 0); x, y = s.co[:, 0, 0], s.co[:, 0, 1] - .002; me = s.front.data; me.vertices.foreach_set("co", np.concatenate([np.stack([x, y, q], -1) for q in (e, np.maximum(e - .016, 0), e * 0)]).astype("f4").ravel()); me.attributes["dep"].data.foreach_set("value", np.tile(e, 3).astype("f4")); me.update()
        for o in (s.pool, s.front): o.hide_render = dry
        s.liq.modifiers["gn"].node_group.nodes["Vol"].inputs["Voxel Size"].default_value = .0070 if len(P) == 0 or float(np.quantile(P[:, 6], .95)) < .0145 else .0125         # the flood is seen from far away
        if len(P): v = P[:, 3:6] / 30 * .26; K = np.array([-1., 0., 1.]); s.put(s.liq, (P[:, None, :3] + v[:, None] * K[None, :, None]).reshape(-1, 3), np.repeat(P[:, 6], 3) * np.tile([.92, 1., .92], len(P)), np.repeat(P[:, 7], 3))
        else: s.put(s.liq, np.array([[0, 0, -900.]]), [.001], [0.])
        if len(D): v = D[:, 3:6] / 30 * .30; K = np.linspace(-1, 1, 4); s.put(s.fine, (D[:, None, :3] + v[:, None] * K[None, :, None]).reshape(-1, 3), np.repeat(D[:, 6], 4) * np.tile([.6, 1., .95, .7], len(D)), np.full(len(D) * 4, .8))
        else: s.put(s.fine, np.array([[0, 0, -900.]]), [.001], [0.])
