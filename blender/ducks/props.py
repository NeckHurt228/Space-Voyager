"""props.py: things in the duck shot: rubber duck, wet cardboard box, container, cargo net, sea, light shafts, and the node trees that place thousands of them."""
import os, math, random
import numpy as np, bpy, bmesh
import blender_kit as kit
from mathutils import Matrix, Vector, Euler
import cast
from cast import nodes, mix, rng, noise, bump, setp, plain

sc = lambda: bpy.context.scene


def link(o, par=None): sc().collection.objects.link(o); o.parent = par; return o


def empty(loc=(0, 0, 0), rot=(0, 0, 0), par=None, name="E"):
    e = link(bpy.data.objects.new(name, None), par); e.location = loc; e.rotation_euler = [math.radians(v) for v in rot]; return e


def mesh(name, v, f, mats, par=None, smooth=True, index=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(int(i) for i in q) for q in f]); [me.materials.append(m) for m in (mats if isinstance(mats, (list, tuple)) else [mats])]
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if index is not None: me.polygons.foreach_set("material_index", index)
    me.update(); return link(bpy.data.objects.new(name, me), par)


def slab(c, h, mat, par=None, bev=.004, name="Slab"):
    """a box from its middle and half sizes"""
    v = [(c[0] + x * h[0], c[1] + y * h[1], c[2] + z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; o = mesh(name, v, [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5)], mat, par, bool(bev))
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"; o.modifiers.new("wn", "WEIGHTED_NORMAL")
    return o


# ---------------------------------------------------------------- the duck
def ball(c, r, rot=(0, 0, 0), seg=20, ring=14):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.); M = Matrix.LocRotScale(Vector(c), Euler([math.radians(x) for x in rot]), Vector(r)); bmesh.ops.transform(bm, matrix=M, verts=bm.verts); v = [q.co[:] for q in bm.verts]; f = [[q.index for q in p.verts] for p in bm.faces]; bm.free(); return v, f


def duck_mats():
    m, nt, b = nodes("DuckYellow"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .30; c = mix(nt, lw.outputs["Facing"], "#FFC60A", "#FF9A00"); nt.links.new(c, b.inputs["Base Color"]); nt.links.new(c, b.inputs["Emission Color"]); setp(b, Roughness=.24, Specular_IOR_Level=.5, Emission_Strength=.10, Coat_Weight=.25)
    return [m, plain("DuckBeak", "#FF5A12", .3, .5), plain("DuckEye", "#0B0B0D", .12, .6), plain("DuckGlint", "#FFFFFF", .3, .5)]


def duck(mats):
    """three versions of one rubber duck (1 long, sits on z = 0, looks to +X): close, middle, far"""
    mb = bpy.data.metaballs.new("DuckMB"); mb.resolution = mb.render_resolution = .045; mb.threshold = .6; o = link(bpy.data.objects.new("DuckMB", mb))
    def el(c, r, rot=0.):
        e = mb.elements.new(type="ELLIPSOID"); e.co = c; e.radius = 1.; e.size_x, e.size_y, e.size_z = [v * 1.30 for v in r]; e.rotation = Euler((0, math.radians(rot), 0)).to_quaternion(); e.stiffness = 2.
    el((0, 0, .27), (.40, .32, .25)); el((.16, 0, .30), (.25, .27, .24)); el((-.33, 0, .37), (.20, .17, .13), 30); el((-.47, 0, .50), (.12, .09, .08), 48); el((.20, 0, .67), (.245, .235, .235)); el((.17, 0, .47), (.17, .17, .15))
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); body = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); V = [v.co[:] for v in body.vertices]; F = [p.vertices[:] for p in body.polygons]; bpy.data.objects.remove(o); A = np.array(V); nb = [set() for _ in V]
    for q in F: [nb[q[i]].update((q[i - 1], q[(i + 1) % len(q)])) for i in range(len(q))]
    for k in range(16): A = A + (.55 if k % 2 == 0 else -.57) * (np.array([A[list(n)].mean(0) for n in nb]) - A)      # irons out the lumps without shrinking
    V = A.tolist(); z0 = min(v[2] for v in V); V = [(x, y, z - z0) for x, y, z in V]; print("duck size", [round(max(v[i] for v in V) - min(v[i] for v in V), 2) for i in range(3)])
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons(V, F)
    def on(p, d): h = bvh.ray_cast(Vector(p) - Vector(d).normalized() * 2, Vector(d).normalized())[0]; return h
    out = []; hc = Vector((.20, 0, max(v[2] for v in V) - .20)); bk = on((0, 0, hc.z - .035), (-1, 0, 0))
    for lod, (seg, rg, keep) in enumerate(((20, 14, 1.), (10, 7, .20), (6, 4, .045))):
        parts = [((V, F), 0)]
        for s in (-1, 1):
            w = on((-.07, 0, .30), (0, -s, 0)); parts.append((ball((w.x, w.y - s * .012, w.z), (.20, .050, .125), (0, 18, s * 9), seg, rg), 0))
            e = on(hc, (-1, -s * .62, -.30)); g = on(hc, (-1, -s * .56, -.42))
            if lod < 2: parts.append((ball(e, (.022, .036, .046), (0, 0, s * 32), seg // 2 + 2, rg // 2 + 2), 2))
            if lod < 1: parts.append((ball(g + Vector((.014, s * .008, .0)), (.010, .013, .015), (0, 0, 0), 8, 6), 3))
        parts += [(ball((bk.x + .045, 0, bk.z + .016), (.115, .110, .034), (0, -12, 0), seg, rg), 1), (ball((bk.x + .030, 0, bk.z - .022), (.090, .088, .026), (0, 10, 0), seg, rg), 1)] if lod < 2 else [(ball((bk.x + .04, 0, bk.z), (.115, .11, .05), (0, 0, 0), 6, 4), 1)]
        v, f, ix = [], [], []
        for (a, b), m in parts: k = len(v); v += list(a); f += [[i + k for i in q] for q in b]; ix += [m] * len(b)
        d = mesh(f"Duck{lod}", v, f, mats, None, True, ix)
        if keep < 1:
            dm = d.modifiers.new("d", "DECIMATE"); dm.ratio = keep if lod == 1 else .10; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(d.evaluated_get(bpy.context.evaluated_depsgraph_get())); d.modifiers.clear(); d.data = me; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        d.data.calc_loop_triangles(); print("duck", lod, "triangles", len(d.data.loop_triangles)); out.append(d)
    col = bpy.data.collections.new("Ducks")
    for d in out: sc().collection.objects.unlink(d); col.objects.link(d)
    return col


# ---------------------------------------------------------------- node trees
class Tree:
    def __init__(s, name): s.g = bpy.data.node_groups.new(name, "GeometryNodeTree"); s.g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); s.g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); s.i = s.n("NodeGroupInput"); s.o = s.n("NodeGroupOutput")
    def n(s, kind, **kw):
        q = s.g.nodes.new(kind); [setattr(q, k, v) for k, v in kw.items()]; return q
    def l(s, a, b): s.g.links.new(a, b)
    def m(s, op, a, b, kind="ShaderNodeMath"):
        q = s.n(kind, operation=op)
        for i, v in enumerate((a, b)):
            if hasattr(v, "is_linked"): s.l(v, q.inputs[i])
            elif v is not None: q.inputs[i].default_value = v
        return q.outputs["Value"] if op == "LENGTH" else q.outputs[0]
    def sample(s, geo, idx, kind="FLOAT_VECTOR"):
        q = s.n("GeometryNodeSampleIndex", data_type=kind, domain="POINT"); s.l(geo, q.inputs["Geometry"]); s.l(s.n("GeometryNodeInputPosition").outputs[0], q.inputs["Value"]); s.l(idx, q.inputs["Index"]); return q.outputs[0]


def cached(name, X, folder, sea):
    """a mesh of loose points that reads its places from a file, picture by picture"""
    p = os.path.join(folder, name + ".pc2"); sea.pc2(p, X); me = bpy.data.meshes.new(name); me.vertices.add(X.shape[1]); me.vertices.foreach_set("co", np.asarray(X[0], "f4").ravel()); o = link(bpy.data.objects.new(name, me)); cache_mod(o, p); return o


def cache_mod(o, p): m = o.modifiers.new("cache", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = p; m.interpolation = "NONE"; m.frame_start = 1; m.deform_mode = "OVERWRITE"; return m


def scatter(o, col, count, lods=1):
    """puts a model on every triad of points (see sea.triads)"""
    t = Tree(o.name + "GN"); geo = t.i.outputs[0]; pts = t.n("GeometryNodePoints"); pts.inputs["Count"].default_value = count; i3 = t.m("MULTIPLY", t.n("GeometryNodeInputIndex").outputs[0], 3.); p0 = t.sample(geo, i3); p1 = t.sample(geo, t.m("ADD", i3, 1.)); p2 = t.sample(geo, t.m("ADD", i3, 2.))
    fw = t.m("SUBTRACT", p1, p0, "ShaderNodeVectorMath"); up = t.m("SUBTRACT", p2, p0, "ShaderNodeVectorMath"); s = t.m("LENGTH", fw, None, "ShaderNodeVectorMath"); lod = t.m("SUBTRACT", t.m("LENGTH", up, None, "ShaderNodeVectorMath"), .75)
    sp = t.n("GeometryNodeSetPosition"); t.l(pts.outputs[0], sp.inputs[0]); t.l(p0, sp.inputs["Position"]); ax = t.n("FunctionNodeAxesToRotation", primary_axis="Z", secondary_axis="X"); t.l(up, ax.inputs[0]); t.l(fw, ax.inputs[1]); ci = t.n("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = col; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    ip = t.n("GeometryNodeInstanceOnPoints"); t.l(sp.outputs[0], ip.inputs["Points"]); t.l(t.m("GREATER_THAN", s, .0005), ip.inputs["Selection"]); t.l(ci.outputs[0], ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value = True; t.l(t.m("FLOOR", lod, None), ip.inputs["Instance Index"]); t.l(ax.outputs[0], ip.inputs["Rotation"]); t.l(s, ip.inputs["Scale"]); t.l(ip.outputs[0], t.o.inputs[0]); m = o.modifiers.new("gn", "NODES"); m.node_group = t.g; return o


def fluid(o, count, mat, voxel=.030):
    """drops melt into one skin: points -> volume -> surface"""
    t = Tree(o.name + "GN"); geo = t.i.outputs[0]; pts = t.n("GeometryNodePoints"); pts.inputs["Count"].default_value = count; i2 = t.m("MULTIPLY", t.n("GeometryNodeInputIndex").outputs[0], 2.); p0 = t.sample(geo, i2); p1 = t.sample(geo, t.m("ADD", i2, 1.)); r = t.m("LENGTH", t.m("SUBTRACT", p1, p0, "ShaderNodeVectorMath"), None, "ShaderNodeVectorMath"); t.l(p0, pts.inputs["Position"]); t.l(r, pts.inputs["Radius"])
    dl = t.n("GeometryNodeDeleteGeometry", domain="POINT"); t.l(pts.outputs[0], dl.inputs[0]); rd = t.n("GeometryNodeInputRadius"); t.l(t.m("LESS_THAN", rd.outputs[0], .004), dl.inputs["Selection"]); pv = t.n("GeometryNodePointsToVolume"); set_mode(pv, "VOXEL_SIZE", "Size"); pv.inputs["Voxel Size"].default_value = voxel; t.l(dl.outputs[0], pv.inputs["Points"]); t.l(rd.outputs[0], pv.inputs["Radius"]); vm = t.n("GeometryNodeVolumeToMesh"); vm.inputs["Threshold"].default_value = .08; vm.inputs["Adaptivity"].default_value = .0; t.l(pv.outputs[0], vm.inputs[0])
    sm = t.n("GeometryNodeSetShadeSmooth"); t.l(vm.outputs[0], sm.inputs[0]); mt = t.n("GeometryNodeSetMaterial"); mt.inputs["Material"].default_value = mat; t.l(sm.outputs[0], mt.inputs[0]); t.l(mt.outputs[0], t.o.inputs[0]); m = o.modifiers.new("gn", "NODES"); m.node_group = t.g; return o


def spray(o, rad, white, mat):
    """every point of o becomes a tiny ball of water. rad and white = one number per point (radius in metres; 0 clear .. 1 white)"""
    me = o.data
    for n, v in (("rad", rad), ("wh", white)): me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, "f4"))
    t = Tree(o.name + "GN"); q = t.n("GeometryNodeInputNamedAttribute"); q.data_type = "FLOAT"; q.inputs[0].default_value = "rad"; m = t.n("GeometryNodeMeshToPoints"); t.l(t.i.outputs[0], m.inputs["Mesh"]); t.l(q.outputs[0], m.inputs["Radius"]); mt = t.n("GeometryNodeSetMaterial"); mt.inputs["Material"].default_value = mat; t.l(m.outputs[0], mt.inputs[0]); t.l(mt.outputs[0], t.o.inputs[0]); g = o.modifiers.new("gn", "NODES"); g.node_group = t.g; return o


def puffs(o, count, mat):
    """soft clouds of mist: three points each = place, place + (radius, 0, 0), place + (density, 0, 0)"""
    t = Tree(o.name + "GN"); geo = t.i.outputs[0]; pts = t.n("GeometryNodePoints"); pts.inputs["Count"].default_value = count; i3 = t.m("MULTIPLY", t.n("GeometryNodeInputIndex").outputs[0], 3.); p = [t.sample(geo, t.m("ADD", i3, float(k))) for k in range(3)]; ln = [t.m("LENGTH", t.m("SUBTRACT", p[k], p[0], "ShaderNodeVectorMath"), None, "ShaderNodeVectorMath") for k in (1, 2)]; t.l(p[0], pts.inputs["Position"]); t.l(ln[0], pts.inputs["Radius"]); st = t.n("GeometryNodeStoreNamedAttribute"); st.data_type = "FLOAT"; st.domain = "POINT"; t.l(pts.outputs[0], st.inputs[0]); st.inputs["Name"].default_value = "al"; t.l(ln[1], st.inputs["Value"]); mt = t.n("GeometryNodeSetMaterial"); mt.inputs["Material"].default_value = mat; t.l(st.outputs[0], mt.inputs[0]); t.l(mt.outputs[0], t.o.inputs[0]); g = o.modifiers.new("gn", "NODES"); g.node_group = t.g; return o


def set_mode(n, prop, label):
    """older builds keep this choice on the node, newer ones in a menu socket"""
    if hasattr(n, "resolution_mode"):
        try: n.resolution_mode = prop; return
        except Exception: pass
    n.inputs["Resolution Mode"].default_value = label


# ---------------------------------------------------------------- cardboard, container, net
def card_mat(name="WetCard", col="#9A6A3A", dark="#6B431F"):
    m, nt, b = nodes(name); g = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]; c = mix(nt, rng(nt, noise(nt, g, 5, 5), .35, .68), col, dark); c = mix(nt, rng(nt, noise(nt, g, 4, 2, .5, (2, 2, 60)), .4, .6, 0, .18), c, "#4A2C12"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.48, Specular_IOR_Level=.35); bump(nt, b, noise(nt, g, 3, 2, .5, (3, 3, 70)), .3, .003); return m


class Carton:
    """a cardboard box whose walls can fold down. half = half sizes; origin = middle of the bottom"""
    def __init__(s, half, mats, par=None, stamp=None):
        s.root = empty(par=par, name="Carton"); hx, hy, hz = s.h = half; th = .005; slab((0, 0, th), (hx, hy, th), mats[0], s.root, .002); s.wall, s.flap = [], []
        for i, (ax, w, d) in enumerate((("x", hy, hx), ("x", hy, hx), ("y", hx, hy), ("y", hx, hy))):
            sg = -1 if i % 2 else 1; yaw = (0 if sg > 0 else 180) if ax == "x" else (90 if sg > 0 else -90); loc = (sg * d, 0, 0) if ax == "x" else (0, sg * d, 0); e = empty(loc, (0, 0, yaw), s.root); hinge = empty((0, 0, 0), par=e); slab((-th, 0, hz), (th, w, hz), mats[0], hinge, .002); slab((.0006, 0, hz * 1.62), (th * .3, w * 1.001, .028), mats[1], hinge, 0)
            if stamp and ax == "y": stamp(hinge, hz)
            f = empty((-th, 0, 2 * hz), par=hinge); slab((0, 0, d * .48), (th * .8, w * .985, d * .48), mats[0], f, .002); s.wall.append(hinge); s.flap.append(f)
    def key(s, f, open_, flap, wob=0.):
        """open_ = how far the walls have fallen (0 to 1 each), flap = angle of the lids"""
        for i, (w, l) in enumerate(zip(s.wall, s.flap)):
            w.rotation_euler = (0, math.radians(96 * open_[i] + wob * (-1) ** i), 0); w.keyframe_insert("rotation_euler", frame=f); l.rotation_euler = (0, math.radians(flap[i]), 0); l.keyframe_insert("rotation_euler", frame=f)


def container(mats):
    """a six metre freight box, cut from ribbed steel, doors open on the -Y end; origin = middle"""
    root = empty(name="Container"); L, Wd, H = 3.0, 1.22, 1.3; red, dark, inner = mats
    def ribbed(n, a, b, at, nrm, u, d=.045):
        """wavy sheet: a = half length along u, b = half height"""
        prof = []; x = -a; per = .28
        while x < a: prof += [(x, 0), (x + per * .30, 0), (x + per * .5, -d), (x + per * .80, -d)]; x += per
        prof.append((a, 0)); v = []; at, nrm, u = map(np.array, (at, nrm, u)); up = np.cross(nrm, u)
        for x, q in prof: v += [at + u * min(x, a) + nrm * q - up * b, at + u * min(x, a) + nrm * q + up * b]
        o = mesh(n, v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(prof) - 1)], red, root, False); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .02; s.offset = 0; return o
    for s in (-1, 1): ribbed("Side", L, H, (s * Wd, 0, 0), (s, 0, 0), (0, 1, 0))
    ribbed("Top", L, Wd, (0, 0, H), (0, 0, 1), (0, 1, 0), .025); ribbed("Back", Wd, H, (0, L, 0), (0, 1, 0), (1, 0, 0)); slab((0, 0, -H), (Wd, L, .05), inner, root)
    for x in (-Wd, Wd):
        for y in (-L, L): slab((x, y, 0), (.07, .07, H + .06), dark, root, .01)
        for z in (-H, H): slab((x, 0, z), (.06, L, .06), dark, root, .01)
    for y in (-L, L):
        for z in (-H, H): slab((0, y, z), (Wd, .06, .06), dark, root, .01)
    for s in (-1, 1):
        e = empty((s * Wd, -L, 0), (0, 0, s * 118), root); slab((-s * Wd * .5, 0, 0), (Wd * .49, .035, H * .96), red, e, .01)
        for k in (.28, .72): slab((-s * Wd * k, -.05, 0), (.018, .018, H * .95), dark, e, 0)
    return root


def net(n, size, mat):
    """square rope net, lying flat, made of thin square strands"""
    v, f = [], []; w = .011
    def strand(p, q):
        p, q = np.array(p), np.array(q); d = (q - p) / np.linalg.norm(q - p); s = np.cross(d, [0, 0, 1.]) * w; u = np.array([0, 0, w]); seg = 40; k = len(v)
        for i in range(seg + 1): c = p + (q - p) * i / seg; v.extend([c - s - u, c + s - u, c + s + u, c - s + u])
        for i in range(seg):
            for j in range(4): f.append((k + i * 4 + j, k + i * 4 + (j + 1) % 4, k + i * 4 + 4 + (j + 1) % 4, k + i * 4 + 4 + j))
    for i in range(n + 1): t = -size + 2 * size * i / n; strand((t, -size, 0), (t, size, 0)); strand((-size, t, 0), (size, t, 0))
    return mesh("CargoNet", v, f, mat)


# ---------------------------------------------------------------- the sea
def sea_mesh(sea, folder, first=40):
    """round sheet, fine in the middle, coarse at the horizon"""
    R = np.concatenate([[0.], np.geomspace(.10, 16, 118), np.geomspace(17.5, 420, 34)]); S = 168; th = np.arange(S) * 2 * math.pi / S; x = np.outer(R[1:], np.cos(th)).ravel(); y = np.outer(R[1:], np.sin(th)).ravel(); x, y = np.r_[0, x], np.r_[0, y]; far = np.clip(1.25 - np.sqrt(x * x + y * y) / 90, 0, 1)
    f = [(0, 1 + i, 1 + (i + 1) % S) for i in range(S)] + [(1 + r * S + i, 1 + (r + 1) * S + i, 1 + (r + 1) * S + (i + 1) % S, 1 + r * S + (i + 1) % S) for r in range(len(R) - 2) for i in range(S)]; import hashlib; tag = hashlib.sha1(open(sea.__file__).read().encode()).hexdigest()[:10]; p = os.path.join(folder, f"sea_{tag}.pc2")
    if not os.path.exists(p): sea.pc2(p, np.stack([np.stack([x, y, sea.height(x, y, k) * far], 1) for k in range(1, sea.NF + 1)]).astype("f4"))
    o = mesh("Sea", np.stack([x, y, 0 * x], 1), f, sea_mat()); cache_mod(o, p); return o


def val(nt, v, name): n = nt.nodes.new("ShaderNodeValue"); n.outputs[0].default_value = v; n.name = n.label = name; return n.outputs[0]


def mth(nt, op, *a, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate(a):
        if hasattr(v, "is_linked"): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]


FOAM = "#DCE9EF"
SURF = next((q for q in (os.environ.get("DUCKSURF", ""), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "surfaces"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "surfaces")) if q and os.path.isdir(q)), None)
def sea_mat(level=0., gain=.55, light=(-.05, .33), far=1., size=1., colors=("#0A4E9C", "#17A5CF", "#063C86"), center=(0., 0.)):
    """from above: deep blue with sky on it, turquoise where the water is thin, foam rings. From below: a bright moving window"""
    m, nt, b = nodes("Sea"); L = nt.links.new; geo = nt.nodes.new("ShaderNodeNewGeometry"); pos = geo.outputs["Position"]; sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(pos, sp.inputs[0]); t = val(nt, 0., "time"); sc_ = nt.nodes.new("ShaderNodeCombineXYZ"); L(t, sc_.inputs[2]); ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"
    flat = nt.nodes.new("ShaderNodeVectorMath"); flat.operation = "MULTIPLY"; L(pos, flat.inputs[0]); flat.inputs[1].default_value = (1 / size, 1 / size, 0); Z = mth(nt, "SUBTRACT", sp.outputs["Z"], level); L(flat.outputs[0], ad.inputs[0]); L(sc_.outputs[0], ad.inputs[1]); p3 = ad.outputs[0]; n1 = noise(nt, p3, 2.6, 5, .58); n2 = noise(nt, p3, 9., 3, .5); h = mth(nt, "ADD", mth(nt, "MULTIPLY", n1, .75), mth(nt, "MULTIPLY", n2, .25)); bn = bump(nt, b, h, .55, .16)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; L(bn, lw.inputs["Normal"]); up = mth(nt, "SUBTRACT", 1., lw.outputs["Facing"]); crest = rng(nt, mth(nt, "ADD", Z, mth(nt, "MULTIPLY", n1, .18 * size)), *light); c = mix(nt, crest, colors[0], colors[1]); c = mix(nt, rng(nt, up, .35, 1., 0, .55), c, colors[2])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; cn = nt.nodes.new("ShaderNodeVectorMath"); cn.operation = "SUBTRACT"; L(flat.outputs[0], cn.inputs[0]); cn.inputs[1].default_value = (center[0] / size, center[1] / size, 0); L(cn.outputs[0], ln.inputs[0]); r = mth(nt, "MULTIPLY", ln.outputs["Value"], size); vd = nt.nodes.new("ShaderNodeCameraData").outputs["View Distance"]; near = rng(nt, vd, 5. * far, 26. * far, 1., 0.); bp = next(n for n in nt.nodes if n.type == "BUMP"); L(mth(nt, "MULTIPLY", mth(nt, "MAXIMUM", near, .10), .55), bp.inputs["Strength"]); foam = None
    for k in ("1", "2"):
        R, S = val(nt, 0., "ringR" + k), val(nt, 0., "ringS" + k); inside = mth(nt, "SUBTRACT", 1., mth(nt, "DIVIDE", r, mth(nt, "MAXIMUM", R, .01)), clamp=True); band = mth(nt, "MULTIPLY", mth(nt, "MINIMUM", mth(nt, "MULTIPLY", inside, 5.), 1.), S); foam = band if foam is None else mth(nt, "MAXIMUM", foam, band)
    # foam: a lace picture laid over the water twice (big and small), cut lower where there is more foam
    dr = nt.nodes.new("ShaderNodeCombineXYZ"); L(mth(nt, "MULTIPLY", t, .10), dr.inputs[0]); L(mth(nt, "MULTIPLY", t, -.06), dr.inputs[1]); wob = nt.nodes.new("ShaderNodeVectorMath"); wob.operation = "SCALE"; ws = nt.nodes.new("ShaderNodeCombineXYZ"); L(n1, ws.inputs[0]); L(n2, ws.inputs[1]); L(ws.outputs[0], wob.inputs[0]); wob.inputs[3].default_value = .16
    def lace(k, off):
        q = nt.nodes.new("ShaderNodeVectorMath"); q.operation = "MULTIPLY_ADD"; L(pos, q.inputs[0]); q.inputs[1].default_value = (k / size, k / size, 0); q.inputs[2].default_value = (off, off * .7, 0); u = nt.nodes.new("ShaderNodeVectorMath"); L(q.outputs[0], u.inputs[0]); L(dr.outputs[0], u.inputs[1]); w_ = nt.nodes.new("ShaderNodeVectorMath"); L(u.outputs[0], w_.inputs[0]); L(wob.outputs[0], w_.inputs[1]); im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(SURF, "foam.png"), check_existing=True); im.image.colorspace_settings.name = "Non-Color"; L(w_.outputs[0], im.inputs[0]); q = nt.nodes.new("ShaderNodeSeparateColor"); L(im.outputs[0], q.inputs[0]); return q.outputs
    A, B_ = lace(.30, 0.), lace(.83, .37); tex = mth(nt, "ADD", mth(nt, "MULTIPLY", A[0], .62), mth(nt, "MULTIPLY", B_[0], .38)); lift = mth(nt, "ADD", mth(nt, "MULTIPLY", Z, gain), mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", n1, .5), .9)); caps = mth(nt, "MULTIPLY", rng(nt, lift, .14, .62, 0., .62), rng(nt, vd, 6. * far, 22. * far, 1., .25)); amt = mth(nt, "MAXIMUM", mth(nt, "MULTIPLY", mth(nt, "MINIMUM", foam, 1.), .86), caps); lev = mth(nt, "SUBTRACT", 1.02, amt); mask = mth(nt, "MULTIPLY", rng(nt, mth(nt, "SUBTRACT", tex, lev), .0, .16), rng(nt, amt, .02, .10)); thick = mth(nt, "MULTIPLY", mask, rng(nt, B_[2], 0, 1, .62, 1.)); milk = rng(nt, amt, .10, .9, 0., .42); c = mix(nt, milk, c, "#4FA9BC"); c = mix(nt, thick, c, FOAM); L(c, b.inputs["Base Color"]); L(mth(nt, "MAXIMUM", rng(nt, mask, 0, 1, .07, .65), rng(nt, vd, 4. * far, 15. * far, .07, .36)), b.inputs["Roughness"]); setp(b, Specular_IOR_Level=.5); L(c, b.inputs["Emission Color"]); L(rng(nt, mask, 0, 1, .10, .20), b.inputs["Emission Strength"]); bf = nt.nodes.new("ShaderNodeBump"); bf.inputs["Distance"].default_value = .05 * size; bf.inputs["Strength"].default_value = .6; L(thick, bf.inputs["Height"]); L(bn, bf.inputs["Normal"]); L(bf.outputs[0], b.inputs["Normal"])
    # seen from below
    inc = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Incoming"], inc.inputs[0]); down = mth(nt, "ABSOLUTE", inc.outputs[2]); rip = mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", noise(nt, p3, 1.7, 4, .55), .5), .75); w = rng(nt, mth(nt, "ADD", down, rip), .52, .86); web = noise(nt, p3, 1.5, 2, .5); web = mth(nt, "POWER", rng(nt, mth(nt, "ABSOLUTE", mth(nt, "SUBTRACT", web, .5)), .0, .07, 1., 0.), 2.); web = mth(nt, "MULTIPLY", web, rng(nt, down, .12, .6, .1, 1.)); cc = mix(nt, w, "#0F7FA8", "#A6F0FF"); cc = mix(nt, mth(nt, "MULTIPLY", web, .45), cc, "#F2FFFF"); em = nt.nodes.new("ShaderNodeEmission"); L(cc, em.inputs[0]); em.inputs[1].default_value = 1.05
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); ms = nt.nodes.new("ShaderNodeMixShader"); L(geo.outputs["Backfacing"], ms.inputs[0]); L(b.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2]); L(ms.outputs[0], out.inputs["Surface"]); al = mth(nt, "MAXIMUM", rng(nt, up, .45, 1., 1., .90), mask); L(al, b.inputs["Alpha"]); blend(m); return m


def blend(m, shadow=False):
    if hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"
    if hasattr(m, "use_transparent_shadow"): m.use_transparent_shadow = True
    if hasattr(m, "show_transparent_back"): m.show_transparent_back = False


def glow(name, col, fn, k=1.):
    """light that adds itself to the picture: shafts, bubble rims. fn(nt) -> strength 0..1"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = kit.rgb(col); e.inputs[1].default_value = k; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(fn(nt), mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); blend(m); m.show_transparent_back = True; m.use_backface_culling = name != "Shaft"; return m


def shafts(n=11, seed=4):
    """sun rays under water: tall cards that fade at both ends"""
    r = random.Random(seed); out = []
    def fade(nt):
        uv = nt.nodes.new("ShaderNodeUVMap"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], s.inputs[0]); u = mth(nt, "SUBTRACT", 1., mth(nt, "ABSOLUTE", mth(nt, "SUBTRACT", mth(nt, "MULTIPLY", s.outputs[0], 2.), 1.))); v = s.outputs[1]; oi = nt.nodes.new("ShaderNodeObjectInfo"); st = noise(nt, uv.outputs[0], 1., 2., .5, (7, .25, 1)); return mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", mth(nt, "POWER", u, 1.6), mth(nt, "POWER", v, 1.5)), mth(nt, "MULTIPLY", rng(nt, st, .3, .7, .35, 1.), mth(nt, "ADD", mth(nt, "MULTIPLY", oi.outputs["Random"], .16), .07)))
    m = glow("Shaft", "#BDF4FF", fade)
    for i in range(n):
        w = r.uniform(.35, 1.3); h = r.uniform(6, 9.5); x, y = r.uniform(-4.2, 4.2), r.uniform(-.4, 5.5); lean = .24; me = bpy.data.meshes.new("Shaft"); me.from_pydata([(x - w + lean * h, y, -h), (x + w + lean * h, y, -h), (x + w * .55, y, 0), (x - w * .55, y, 0)], [], [(0, 1, 2, 3)]); me.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(m); o = link(bpy.data.objects.new("Shaft", me)); o.visible_shadow = False; out.append(o)
    return out


def bubble_col():
    def rim(nt): lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; g = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"], s.inputs[0]); return mth(nt, "ADD", mth(nt, "MULTIPLY", mth(nt, "POWER", lw.outputs["Facing"], 2.2), .85), mth(nt, "ADD", rng(nt, s.outputs[2], .75, .92, 0, .7), .06), clamp=True)
    v, f = ball((0, 0, 0), (.5, .5, .5), seg=14, ring=9); o = mesh("Bubble", v, f, glow("BubbleRim", "#DFFBFF", rim, 1.1)); o.visible_shadow = False; col = bpy.data.collections.new("Bubbles"); sc().collection.objects.unlink(o); col.objects.link(o); return col


def drop_col(mat):
    """one flying drop, 1 long, thin, pointing to +X"""
    v, f = ball((0, 0, 0), (.5, .20, .20), seg=8, ring=6); o = mesh("Drop", v, f, mat); col = bpy.data.collections.new("Drops"); sc().collection.objects.unlink(o); col.objects.link(o); return col


def deep_group(start=2., depth=15.):
    """the colour of deep water in every direction, and how much of it lies between the camera and a thing"""
    g = bpy.data.node_groups.new("DeepWater", "ShaderNodeTree"); g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor"); g.interface.new_socket("Fac", in_out="OUTPUT", socket_type="NodeSocketFloat"); out = g.nodes.new("NodeGroupOutput"); q = g.nodes.new("ShaderNodeNewGeometry"); s = g.nodes.new("ShaderNodeSeparateXYZ"); g.links.new(q.outputs["Incoming"], s.inputs[0]); z = mth(g, "MULTIPLY", s.outputs[2], -1.); r = g.nodes.new("ShaderNodeValToRGB"); cr = r.color_ramp; st = [(.0, "#01101F"), (.22, "#03294A"), (.42, "#07507A"), (.56, "#0C7BA6"), (.74, "#23A3C6"), (1., "#7FE0F0")]
    while len(cr.elements) < len(st): cr.elements.new(.5)
    for e, (p, c) in zip(cr.elements, st): e.position = p; e.color = kit.rgb(c)
    g.links.new(rng(g, z, -1, 1), r.inputs[0]); g.links.new(r.outputs[0], out.inputs[0]); d = g.nodes.new("ShaderNodeCameraData").outputs["View Distance"]; k = val(g, 1., "wet"); g.links.new(mth(g, "MULTIPLY", mth(g, "POWER", rng(g, d, start, start + depth), .85), k), out.inputs[1]); return g


def hazed(m, g):
    """lays the water colour over a material, more with distance"""
    nt = m.node_tree; o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output); src = o.inputs[0].links[0].from_socket; n = nt.nodes.new("ShaderNodeGroup"); n.node_tree = g; e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(n.outputs[0], e.inputs[0]); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(n.outputs[1], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])


def dome(cam, g):
    """deep water all around the camera"""
    m = bpy.data.materials.new("Deep"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = nt.nodes.new("ShaderNodeGroup"); n.node_tree = g; e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(n.outputs[0], e.inputs[0]); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); v, f = ball((0, 0, 0), (70, 70, 70), seg=32, ring=20); d = mesh("Dome", v, f, m, cam); d.visible_shadow = False; return d


def caustics(mats, name="caustic"):
    """the net of light that dances on everything under water; strength is one number that can be keyed"""
    out = []
    for m in mats:
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None or b.inputs["Emission Color"].is_linked: continue
        g = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], s.inputs[0]); nz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"], nz.inputs[0]); t = val(nt, 0., "time"); cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(mth(nt, "ADD", s.outputs[0], mth(nt, "MULTIPLY", s.outputs[2], .35)), cb.inputs[0]); nt.links.new(mth(nt, "ADD", s.outputs[1], mth(nt, "MULTIPLY", s.outputs[2], .3)), cb.inputs[1]); nt.links.new(t, cb.inputs[2])
        n = noise(nt, cb.outputs[0], 2.5, 2, .5); web = rng(nt, mth(nt, "ABSOLUTE", mth(nt, "SUBTRACT", n, .5)), 0., .06, 1., 0.); web = mth(nt, "MULTIPLY", mth(nt, "POWER", web, 2.2), rng(nt, nz.outputs[2], -.35, .5)); k = val(nt, 0., name); st = mth(nt, "MULTIPLY", web, k); bc = b.inputs["Base Color"]; col = mix(nt, .35, bc.links[0].from_socket if bc.is_linked else tuple(bc.default_value), "#CFFBFF"); nt.links.new(col, b.inputs["Emission Color"]); nt.links.new(st, b.inputs["Emission Strength"]); out.append(m)
    return out
