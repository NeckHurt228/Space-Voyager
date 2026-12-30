# ---------------------------------------------------------------- world.py : the army base (runs inside checkpoint.py in place of its "set" block)
TEX = os.path.join(HERE, "tex"); wr = random.Random(21); D2 = math.radians
def img(n): return bpy.data.images.load(os.path.join(TEX, n), check_existing=True)
def link(o, par=None): sc.collection.objects.link(o); o.parent = par; return o
class Geo:
    """collects many boxes and sheets into one mesh; every part gets its own shade in the colour layer and a UV along its length"""
    def __init__(s): s.v, s.f, s.uv, s.c, s.t = [], [], [], [], []
    def quad(s, P4, uv, c):
        o = len(s.v); s.v += [tuple(p) for p in P4]; s.uv += uv; s.c += [c] * 4 if isinstance(c, float) else c; s.f.append((o, o + 1, o + 2, o + 3))
    def beam(s, p, q, w, h, up=(0, 0, 1), c=None):
        """box from p to q, w wide and h thick (h along `up`)"""
        p, q = Vector(p), Vector(q); d = (q - p); n = d.length; d.normalize(); x = d.cross(Vector(up)); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); z = x.cross(d); a, b = x * w / 2, z * h / 2; c = wr.uniform(.80, 1.14) if c is None else c; r = wr.uniform(0, 9)
        E = [p - a - b, p + a - b, p + a + b, p - a + b]; G = [e + d * n for e in E]
        for i, k in ((0, w), (1, h), (2, w), (3, h)): j = (i + 1) % 4; s.quad((E[i], E[j], G[j], G[i]), [(r, r), (r + k, r), (r + k, r + n), (r, r + n)], c)
        s.quad((E[3], E[2], E[1], E[0]), [(r, r), (r + w, r), (r + w, r + h), (r, r + h)], c * .9); s.quad(G, [(r, r), (r + w, r), (r + w, r + h), (r, r + h)], c * .9)
    def grid(s, fn, nu, nv, uv=(1, 1), c=1.):
        """sheet: fn(u, v) -> point, u and v from 0 to 1; c may be a function too"""
        o = len(s.v)
        for i in range(nu + 1):
            for j in range(nv + 1): u, v = i / nu, j / nv; s.v.append(tuple(fn(u, v))); s.uv.append((u * uv[0], v * uv[1])); s.c.append(c(u, v) if callable(c) else c)
        s.f += [(o + i * (nv + 1) + j, o + (i + 1) * (nv + 1) + j, o + (i + 1) * (nv + 1) + j + 1, o + i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
    def obj(s, name, mat, par=None, bev=0., smooth=False, thick=0., nrm=None, mesh_only=False):
        me = bpy.data.meshes.new(name); V = np.array(s.v, "f4"); Q = np.array(s.f, "i4").reshape(-1, 4); T3 = np.array(s.t, "i4").reshape(-1, 3); lp = np.concatenate([Q.ravel(), T3.ravel()]); np_ = len(Q) + len(T3); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(len(lp)); me.loops.foreach_set("vertex_index", lp); me.polygons.add(np_); me.polygons.foreach_set("loop_start", np.concatenate([np.arange(len(Q)) * 4, Q.size + np.arange(len(T3)) * 3])); me.polygons.foreach_set("use_smooth", np.full(np_, smooth)); me.update(calc_edges=True)
        ul = me.uv_layers.new(name="UVMap"); ul.data.foreach_set("uv", np.array(s.uv, "f4")[lp].ravel()); c = np.array(s.c, "f4"); c = np.repeat(c[:, None], 3, 1) if c.ndim == 1 else c; at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[c, np.ones(len(c))].astype("f4").ravel()); me.materials.append(mat)
        if nrm is not None: nn = np.array(nrm, "f4"); me.normals_split_custom_set_from_vertices((nn / np.linalg.norm(nn, axis=1, keepdims=True)).tolist())
        if mesh_only: return me
        o = link(bpy.data.objects.new(name, me), par)
        if thick: t = o.modifiers.new("t", "SOLIDIFY"); t.thickness = thick
        if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"; o.modifiers.new("wn", "WEIGHTED_NORMAL"); [setattr(p, "use_smooth", True) for p in me.polygons]
        return o
    def spray(s, key, fn, col, nrm, nn, flip=False):
        """one leaf spray, cut out along the outline of the photo: fn(u, v), col(u, v), nrm(u, v) take whole arrays"""
        U, T_ = CUTS[key]; o = len(s.v); uu = 1 - U[:, 0] if flip else U[:, 0]; s.v += fn(uu, U[:, 1]).tolist(); s.uv += U.tolist(); s.c += np.broadcast_to(col(uu, U[:, 1]), len(U)).tolist(); nn += np.broadcast_to(nrm(uu, U[:, 1]), (len(U), 3)).tolist(); s.t += (T_ + o).tolist()
from mathutils.geometry import delaunay_2d_cdt
CUTS = {}; _z = np.load(os.path.join(TEX, "outline.npz"))
for k_ in {n[:-2] for n in _z.files}: r_ = delaunay_2d_cdt([Vector(p) for p in _z[k_ + "_p"].tolist()], _z[k_ + "_e"].tolist(), [], 1, 1e-5); CUTS[k_] = (np.array([tuple(p) for p in r_[0]], "f4"), np.array([t for t in r_[2] if len(t) == 3], "i4"))
def slim(o, ratio):
    """fewer triangles, same shape: the sculpted meshes are far denser than any pixel here"""
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = ratio; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; return o
for o in list(bpy.data.objects):
    if o.name in ("sgt_vest", "sgt_helmet", "sgt_strap"): slim(o, .28)
# ------------------------------------------------ surfaces
def uvs(nt, scale=(1, 1, 1)): mp = N(nt, "ShaderNodeMapping", _Scale=scale); L(nt, N(nt, "ShaderNodeTexCoord").outputs["UV"], mp.inputs[0]); return mp.outputs[0]
def photo(nt, name, vec, ext="REPEAT"): t = N(nt, "ShaderNodeTexImage", image=img(name), extension=ext); L(nt, vec, t.inputs[0]); return t
def maprange(nt, v, a_, b_, c_=0., d_=1.): r = N(nt, "ShaderNodeMapRange", _From_Min=a_, _From_Max=b_, _To_Min=c_, _To_Max=d_); L(nt, v, r.inputs[0]); return r.outputs[0]
def shade(nt, c, f):          # colour times a grey factor (socket)
    m = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); m.inputs[0].default_value = 1; L(nt, c, m.inputs[6]) if hasattr(c, "is_linked") else setattr(m.inputs[6], "default_value", kit.rgb(c)); L(nt, f, m.inputs[7]); return m.outputs[2]
def wz(nt): s = N(nt, "ShaderNodeSeparateXYZ"); L(nt, coords(nt, True), s.inputs[0]); return s.outputs
def m_board(name, c1, c2, paint=None, wear=.5, rough=.72):
    """planks: grain along the length, one shade per plank, optional worn paint, mud near the ground"""
    m, nt, b = nodes(name); g = noise(nt, uvs(nt, (22, 1.6, 1)), 2.6, 7, .62); c = ramp(nt, g, [(.30, c1), (.70, c2)]); co = coords(nt, True)
    if paint: chip = maprange(nt, noise(nt, uvs(nt, (9, 1.5, 1)), 3., 8, .72), wear + .10, wear + .15); c = mixc(nt, math_(nt, "MULTIPLY", chip, .85), mixc(nt, .5, paint, ramp(nt, g, [(.25, "#6A6A6A"), (.75, "#FFFFFF")]), "OVERLAY"), c)
    c = shade(nt, c, vcol(nt)); mud = math_(nt, "MULTIPLY", maprange(nt, math_(nt, "ADD", wz(nt)["Z"], math_(nt, "MULTIPLY", noise(nt, co, 5, 5), .5)), .75, .20), .55); c = mixc(nt, mud, c, "#7A6547"); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=rough, Specular_IOR_Level=.3); bump(nt, b, g, .35, .004); return m
def m_tin(name, col, rust=.55, metal=.0):
    """corrugated sheet: rain streaks and rust running down the slope"""
    m, nt, b = nodes(name); s = noise(nt, uvs(nt, (16, 1.1, 1)), 2.2, 6, .6); c = mixc(nt, .55, col, ramp(nt, s, [(.3, "#4A4A4A"), (.7, "#FFFFFF")]), "OVERLAY"); r = maprange(nt, noise(nt, uvs(nt, (7, 1.6, 1)), 2.7, 9, .72), rust, rust + .10); c = mixc(nt, math_(nt, "MULTIPLY", r, .8), c, "#7A4A2B"); c = shade(nt, c, vcol(nt)); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.5, Specular_IOR_Level=.45, Metallic=metal); return m
def m_canvas(name, col):
    m, nt, b = nodes(name); co = coords(nt, True); c = mixc(nt, .34, col, ramp(nt, noise(nt, co, 2.1, 8, .62), [(.3, "#3A3A3A"), (.7, "#FFFFFF")]), "OVERLAY"); s = N(nt, "ShaderNodeSeparateXYZ"); L(nt, uvs(nt), s.inputs[0]); fr = math_(nt, "FRACT", s.outputs["Y"], 0); seam = math_(nt, "GREATER_THAN", fr, .955); c = mixc(nt, math_(nt, "MULTIPLY", seam, .45), c, "#3F3D28")
    st_ = ramp(nt, noise(nt, uvs(nt, (1.2, 9, 1)), 2.4, 6, .6), [(.52, "#000000"), (.72, "#FFFFFF")]); c = mixc(nt, math_(nt, "MULTIPLY", st_, .28), c, "#55492F"); mud = math_(nt, "MULTIPLY", maprange(nt, math_(nt, "ADD", wz(nt)["Z"], math_(nt, "MULTIPLY", noise(nt, co, 3, 5), .6)), .85, .25), .6); c = mixc(nt, mud, c, "#6F5B3F"); c = shade(nt, c, vcol(nt)); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.95, Specular_IOR_Level=.12); h = bump(nt, b, noise(nt, co, 3.2, 5), .5, .05); bump(nt, b, noise(nt, co, 210, 2), .25, .003, h); return m
def m_leaf(name, png, tint, amt, val=1., cut=.40, var=.16):
    """photo branch on a card. The shading normal points out of the crown on both sides, so a tree is lit like a volume and not like paper"""
    m, nt, b = nodes(name); t = photo(nt, png, uvs(nt), "CLIP"); c = mixc(nt, amt, t.outputs["Color"], tint, "MULTIPLY"); oi = N(nt, "ShaderNodeObjectInfo").outputs["Random"]; hs = N(nt, "ShaderNodeHueSaturation"); L(nt, c, hs.inputs["Color"]); L(nt, maprange(nt, oi, 0, 1, .485, .515), hs.inputs["Hue"]); L(nt, maprange(nt, oi, 0, 1, val * (1 - var), val * (1 + var)), hs.inputs["Value"]); L(nt, shade(nt, hs.outputs[0], vcol(nt)), b.inputs["Base Color"])
    P(b, Roughness=.75, Specular_IOR_Level=.18); ge = N(nt, "ShaderNodeNewGeometry"); vm = N(nt, "ShaderNodeVectorMath", operation="SCALE"); L(nt, ge.outputs["Normal"], vm.inputs[0]); L(nt, maprange(nt, ge.outputs["Backfacing"], 0, 1, 1, -1), vm.inputs["Scale"]); L(nt, vm.outputs[0], b.inputs["Normal"]); return m
def m_bark(name, jpg, rep, tint="#FFFFFF"): m, nt, b = nodes(name); t = photo(nt, jpg, uvs(nt, (rep[0], rep[1], 1))); L(nt, mixc(nt, 1., t.outputs["Color"], tint, "MULTIPLY"), b.inputs["Base Color"]); P(b, Roughness=.92, Specular_IOR_Level=.12); bump(nt, b, t.outputs["Color"], .7, .02); return m
def m_vtx(name, rough=.85, flip=True):
    m, nt, b = nodes(name); hs = N(nt, "ShaderNodeHueSaturation"); L(nt, vcol(nt), hs.inputs["Color"]); L(nt, maprange(nt, N(nt, "ShaderNodeObjectInfo").outputs["Random"], 0, 1, .84, 1.14), hs.inputs["Value"]); L(nt, hs.outputs[0], b.inputs["Base Color"]); P(b, Roughness=rough, Specular_IOR_Level=.15)
    if flip: ge = N(nt, "ShaderNodeNewGeometry"); vm = N(nt, "ShaderNodeVectorMath", operation="SCALE"); L(nt, ge.outputs["Normal"], vm.inputs[0]); L(nt, maprange(nt, ge.outputs["Backfacing"], 0, 1, 1, -1), vm.inputs["Scale"]); L(nt, vm.outputs[0], b.inputs["Normal"])
    return m
def m_pad():
    """poured concrete: big panels, dark joints, hairline cracks, stains, blown-in dirt"""
    m, nt, b = nodes("Pad"); co = coords(nt, True); mp = N(nt, "ShaderNodeMapping", _Rotation=(0, 0, D2(24)), _Location=(.55, .3, 0)); L(nt, co, mp.inputs[0]); br = N(nt, "ShaderNodeTexBrick", offset=.5, _Scale=1., _Mortar_Size=.012, _Mortar_Smooth=.35, _Brick_Width=1.9, _Row_Height=1.35, _Bias=0.); L(nt, mp.outputs[0], br.inputs["Vector"])
    for k, c in (("Color1", "#CDC0A8"), ("Color2", "#BDB098"), ("Mortar", "#6E6250")): br.inputs[k].default_value = kit.rgb(c)
    big = noise(nt, co, .9, 9, .62); c = mixc(nt, .36, br.outputs["Color"], ramp(nt, big, [(.32, "#4E4E4E"), (.68, "#F4F4F4")]), "OVERLAY"); gr = photo(nt, "dirt.jpg", N(nt, "ShaderNodeVectorMath", operation="SCALE").outputs[0]); sv = gr.inputs[0].links[0].from_node; L(nt, co, sv.inputs[0]); sv.inputs["Scale"].default_value = .9; bw = N(nt, "ShaderNodeRGBToBW"); L(nt, gr.outputs["Color"], bw.inputs[0]); c = mixc(nt, .34, c, ramp(nt, bw.outputs[0], [(.12, "#3A3A3A"), (.62, "#FFFFFF")]), "OVERLAY")
    wob = N(nt, "ShaderNodeVectorMath", operation="ADD"); L(nt, co, wob.inputs[0]); nz = N(nt, "ShaderNodeTexNoise", _Scale=2.6, _Detail=5.); L(nt, co, nz.inputs["Vector"]); ws = N(nt, "ShaderNodeVectorMath", operation="SCALE"); L(nt, nz.outputs["Color"], ws.inputs[0]); ws.inputs["Scale"].default_value = .55; L(nt, ws.outputs[0], wob.inputs[1]); vo = N(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", _Scale=.62); L(nt, wob.outputs[0], vo.inputs["Vector"])
    crk = math_(nt, "MULTIPLY", maprange(nt, vo.outputs["Distance"], .0065, .002), maprange(nt, noise(nt, co, .55, 3), .50, .56)); c = mixc(nt, math_(nt, "MULTIPLY", crk, .6), c, "#4A4135")
    oil = maprange(nt, noise(nt, co, 1.35, 7, .55), .64, .72); c = mixc(nt, math_(nt, "MULTIPLY", oil, .34), c, "#6B6152"); s = wz(nt); ed = math_(nt, "MAXIMUM", maprange(nt, s["Y"], 5.2, 7.1), maprange(nt, math_(nt, "ABSOLUTE", s["X"], 0), 6.2, 8.1)); dm = maprange(nt, math_(nt, "ADD", noise(nt, co, 1.7, 9, .68), math_(nt, "MULTIPLY", ed, .42)), .60, .72); sand = mixc(nt, .75, "#A58B66", gr.outputs["Color"], "OVERLAY"); c = mixc(nt, math_(nt, "MULTIPLY", dm, .8), c, sand)
    L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.86, Specular_IOR_Level=.22); h = bump(nt, b, br.outputs["Fac"], -.7, .010); h = bump(nt, b, crk, -.6, .008, h); bump(nt, b, bw.outputs[0], .35, .006, h); return m
def m_field():
    """meadow floor: photo grass, worn earth by the concrete, on the track and under the trees"""
    m, nt, b = nodes("Field"); co = coords(nt, True)
    def ph(n, k): sv = N(nt, "ShaderNodeVectorMath", operation="SCALE"); L(nt, co, sv.inputs[0]); sv.inputs["Scale"].default_value = k; return photo(nt, n, sv.outputs[0]).outputs["Color"]
    g = mixc(nt, .5, ph("grass.jpg", .55), ph("grass.jpg", .13)); g = mixc(nt, .55, g, ramp(nt, noise(nt, co, .22, 7, .62), [(.30, "#3F7A22"), (.52, "#7DB43C"), (.72, "#B9BE5A")]), "OVERLAY"); g = mixc(nt, .42, g, "#5FA52E"); d = mixc(nt, .35, ph("dirt.jpg", .45), "#A98A62"); s = wz(nt); n1 = noise(nt, co, .8, 8, .65)
    edge = math_(nt, "MAXIMUM", math_(nt, "SUBTRACT", math_(nt, "ABSOLUTE", s["X"], 0), 8.), math_(nt, "SUBTRACT", s["Y"], 7.)); e1 = maprange(nt, edge, 1.1, 0.); tr = maprange(nt, math_(nt, "ABSOLUTE", math_(nt, "ADD", s["X"], math_(nt, "ADD", 1.0, math_(nt, "MULTIPLY", math_(nt, "SINE", math_(nt, "MULTIPLY", s["Y"], .16), 0), 1.2))), 0), 1.9, .7); wood = math_(nt, "MULTIPLY", maprange(nt, s["Y"], 17, 24), .55); k = math_(nt, "MAXIMUM", math_(nt, "MAXIMUM", e1, tr), wood); f = maprange(nt, math_(nt, "ADD", math_(nt, "MULTIPLY", k, .62), math_(nt, "MULTIPLY", n1, .75)), .60, .78)
    L(nt, mixc(nt, f, g, d), b.inputs["Base Color"]); P(b, Roughness=.95, Specular_IOR_Level=.08); bump(nt, b, n1, .8, .06); return m
def m_burlap():
    m, nt, b = nodes("Burlap"); co = coords(nt); r = N(nt, "ShaderNodeObjectInfo").outputs["Random"]; c = mixc(nt, r, "#B99A69", "#CDB385"); c = mixc(nt, .42, c, ramp(nt, noise(nt, co, 5, 7, .6), [(.3, "#3E3E3E"), (.7, "#FFFFFF")]), "OVERLAY"); w1 = N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", _Scale=58., _Distortion=1.2, _Detail=1.); L(nt, co, w1.inputs["Vector"]); w2 = N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", _Scale=58., _Distortion=1.2, _Detail=1.); L(nt, co, w2.inputs["Vector"]); wv = math_(nt, "MULTIPLY", w1.outputs["Fac"], w2.outputs["Fac"]); c = mixc(nt, .22, c, ramp(nt, wv, [(.1, "#2A2A2A"), (.8, "#FFFFFF")]), "OVERLAY")
    st_ = ramp(nt, noise(nt, co, 9, 8, .7), [(.56, "#000000"), (.70, "#FFFFFF")]); c = mixc(nt, math_(nt, "MULTIPLY", st_, .4), c, "#6E5638"); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.96, Specular_IOR_Level=.08); h = bump(nt, b, noise(nt, co, 15, 5), .55, .012); bump(nt, b, wv, .4, .003, h); return m
# ------------------------------------------------ ground
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.5, 0)); g1 = bpy.context.object; g1.scale = (16, 11, 1); g1.data.materials.append(m_pad())
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -.05)); bpy.context.object.data.materials.append(m_field())
g_ = Geo(); [g_.beam(p_, q_, .16, .12, c=1.) for p_, q_ in (((-8.05, 7.05, -.02), (8.05, 7.05, -.02)), ((-8.05, -4, -.02), (-8.05, 7.1, -.02)), ((8.05, -4, -.02), (8.05, 7.1, -.02)))]
conc = m_plain("Concrete", "#A9A59B", .9, var=.45, grime=.35, bs=.5, bscale=26, spec=.2); g_.obj("Kerb", conc, bev=.02)
# ------------------------------------------------ sandbags
bagm = m_burlap(); bag = slim(load("bag", bagm), .15); bag.location = (0, 0, -9); rr = random.Random(3)
def bags(x0, y0, rz, n, rows):
    R = Matrix.Rotation(D2(rz), 4, "Z")
    for r_ in range(rows):
        for i in range(n - (r_ % 2 if r_ else 0)):
            o = link(bpy.data.objects.new("Bag", bag.data)); p = R @ Vector((i * .50 + (r_ % 2) * .25, rr.uniform(-.02, .02), .062 + r_ * .108)); o.location = Vector((x0, y0, 0)) + p; o.rotation_euler = (rr.uniform(-.05, .05), rr.uniform(-.05, .05), D2(rz) + rr.uniform(-.07, .07)); s_ = rr.uniform(.96, 1.05); o.scale = (s_, s_, s_ * rr.uniform(.95, 1.08))
bags(-1.75, 1.25, 0, 4, 9); bags(1.05, 2.1, -6, 5, 7)
# ------------------------------------------------ guard hut: boards, framed window, tin roof on rafters, lamp on a bracket
grn = m_board("Booth", "#6A5236", "#9A7D55", "#5F7A3C", .56); dkgrn = m_plain("BoothD", "#3C4728", .6, var=.3, grime=.3); raw = m_board("Raw", "#6B4A2C", "#A9814F"); tinm = m_tin("Tin", "#5C6B4C", .57); steel = m_plain("Steel", "#8E9498", .4, .7, var=.3, grime=.3); wht = m_board("FrameW", "#7A6A50", "#A99A7C", "#ECE7DA", .60)
bh = emp((-1.35, 3.0, 0), 14); box((0, 0, .10), (1.04, .84, .10), conc, par=bh); g_ = Geo()
for i in range(12): x = -.84 + i * .1535; g_.beam((x, -.62, .20), (x, -.62, 2.36), .148, .035, (0, 1, 0))
for i in range(9): y = -.555 + i * .148; g_.beam((.90, y, .20), (.90, y, 2.36), .143, .035, (1, 0, 0))
for x, y in ((-.92, -.63), (.905, -.635), (.905, .72)): g_.beam((x, y, .20), (x, y, 2.38), .085, .085, (0, 1, 0), 1.06)
g_.beam((-.95, -.645, .27), (.95, -.645, .27), .03, .13, c=.92); g_.beam((.925, -.66, .27), (.925, .72, .27), .03, .13, c=.92); g_.obj("HutWall", grn, bh, bev=.006); box((0, .1, 1.28), (.87, .60, 1.06), dkgrn, par=bh, bev=0)
def tin(w, l, amp=.016, pitch=.085, c=1.):
    n = int(w / pitch * 6); return lambda u, v: Vector(((u - .5) * w, (v - .5) * l, amp * math.sin(u * w / pitch * 2 * math.pi)))
rfE = emp((0, -.02, 2.50), 0, bh, rx=-5.); g_ = Geo(); T0 = tin(2.34, 2.0); g_.grid(T0, 168, 6, (2.34, 2.0), c=lambda u, v: .92 + .10 * math.sin(u * 40) * .5); g_.obj("HutRoof", tinm, rfE, smooth=True, thick=.006)
g_ = Geo(); g_.beam((-1.13, -.955, -.075), (1.13, -.955, -.075), .028, .115, c=.95); g_.beam((-1.13, .955, -.075), (1.13, .955, -.075), .028, .115); [g_.beam((x, -.94, -.055), (x, .94, -.055), .045, .075) for x in (-1.12, -.56, 0, .56, 1.12)]; g_.obj("HutFrame", wht if False else raw, rfE, bev=.004)
# window: frame, sill, bars, glass over a dark room with a lit lamp inside
g_ = Geo(); Wx, Wz, Wh, Ww = .10, 1.62, .34, .47
for s_ in (-1, 1): g_.beam((Wx + s_ * Ww, -.655, Wz - Wh - .03), (Wx + s_ * Ww, -.655, Wz + Wh + .03), .055, .045, (0, 1, 0), 1.); g_.beam((Wx - Ww - .03, -.655, Wz + s_ * Wh), (Wx + Ww + .03, -.655, Wz + s_ * Wh), .045, .055, c=1.)
g_.beam((Wx, -.650, Wz - Wh), (Wx, -.650, Wz + Wh), .026, .026, (0, 1, 0), .97); g_.beam((Wx - Ww, -.650, Wz + .08), (Wx + Ww, -.650, Wz + .08), .026, .022, c=.97); g_.beam((Wx - Ww - .07, -.685, Wz - Wh - .045), (Wx + Ww + .07, -.685, Wz - Wh - .045), .11, .028, c=1.05); g_.obj("HutWindow", wht, bh, bev=.004)
m, nt, b = nodes("Glass"); s_ = N(nt, "ShaderNodeSeparateXYZ"); L(nt, coords(nt), s_.inputs[0]); gl = ramp(nt, math_(nt, "ADD", math_(nt, "MULTIPLY", s_.outputs["Z"], 1.1), math_(nt, "MULTIPLY", noise(nt, coords(nt, scale=(3, 3, 1.4)), 1.6, 3), .9)), [(.18, "#1B2A33"), (.50, "#3E5E72"), (.72, "#A9C6D8")]); L(nt, gl, b.inputs["Base Color"]); P(b, Roughness=.07, Specular_IOR_Level=.8, Coat_Weight=1.); glass = m; box((Wx, -.640, Wz), (Ww, .004, Wh), glass, par=bh, bev=0)
# lamp on a bracket under the eave, meter box, pipe, stencil number
fl_ = emp((.66, -.80, 2.13), 0, bh); g_ = Geo(); g_.beam((0, .17, .05), (0, -.01, .05), .022, .022, c=1.); g_.beam((-.05, .165, .05), (.05, .165, .05), .02, .13, c=1.); g_.obj("LampArm", steel, fl_); box((0, -.02, -.015), (.115, .045, .072), M["black"], par=fl_, rx=-28); lm = m_plain("Lamp", "#FFF6DC", .2); box((0, -.066, -.038), (.098, .005, .055), lm, par=fl_, rx=-28, bev=0)
box((.955, .30, 1.45), (.045, .12, .17), steel, par=bh, bev=.01); cyl((.955, .30, 1.62), (.955, .30, 2.42), .014, steel, bh); cyl((.955, .20, .2), (.955, .20, 1.28), .012, steel, bh); label("07", (-.62, -.642, 1.86), .26, "#E9E3CF", par=bh, ex=.0006); cyl((-.55, .35, 2.45), (-.55, .35, 3.05), .055, steel, bh); cyl((-.55, .35, 3.05), (-.55, .35, 3.12), .10, steel, bh, r2=.03)
# ------------------------------------------------ warning sign (moved clear of the gate bar), gate
SGY = 1.66; sg = emp((1.02, SGY, 0), -7); galv = m_plain("Galv", "#9AA0A4", .35, .8, var=.2, grime=.2)
for s_ in (-1, 1): cyl((s_ * .30, .035, 0), (s_ * .30, .035, 2.52), .026, galv, sg); cyl((s_ * .30, .035, 2.52), (s_ * .30, .035, 2.535), .030, galv, sg); [cyl((s_ * .30, -.0135, z_), (s_ * .30, -.0175, z_), .011, steel, sg, v=8) for z_ in (1.90, 2.47)]; box((s_ * .30, .035, .012), (.075, .075, .012), conc, par=sg, bev=.004)
box((0, 0, 2.18), (.44, .012, .33), m_plain("SignW", "#F2EFE6", .4, var=.10, grime=.28), par=sg, bev=.008); box((0, -.013, 2.40), (.425, .004, .095), m_plain("SignR", "#D3161C", .35, var=.1, grime=.12), par=sg, bev=0); label("RESTRICTED", (0, -.020, 2.40), .150, "#FFFFFF", par=sg, spacing=1.05); label("REAL SOLDIERS", (0, -.016, 2.205), .145, "#17181A", par=sg); label("ONLY", (0, -.016, 1.985), .205, "#17181A", par=sg, spacing=1.1)
ylw = m_stripes("Hazard", "#F2B90F", "#1B1B1C", .16, "Z", 1.); st = m_stripes("Boom", "#D8141B", "#F5F3EE", .62, "X"); bp_ = emp((-1.12, 1.98, 0), 3); box((0, 0, .50), (.13, .13, .50), ylw, par=bp_, bev=.015); box((0, 0, 1.03), (.15, .15, .03), M["black"], par=bp_); boom = box((1.75, -.17, .94), (1.85, .022, .050), st, par=bp_, bev=.008); box((-.24, -.17, .94), (.14, .05, .10), conc, par=bp_, bev=.015); cyl((0, -.20, .94), (0, -.12, .94), .05, M["black"], bp_)
cyl((3.42, -.17, 0), (3.42, -.17, .86), .035, steel, bp_); box((3.42, -.17, .88), (.05, .045, .012), steel, par=bp_, bev=.004)      # rest for the end of the bar
# ------------------------------------------------ tents: sagging canvas, open door flaps, poles, guy ropes
tan = m_canvas("Tent", "#9A9765"); tanD = m_plain("TentIn", "#6E6A45", .95, var=.3); tb_ = next(n for n in tanD.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); tb_.inputs["Emission Color"].default_value = kit.rgb("#C9A86A"); tb_.inputs["Emission Strength"].default_value = .05
def tent(x, y, s, rz):
    e = emp((x, y, 0), rz, s=s); w, l, h, ev = 1.75, 2.6, 2.45, 1.35; bay = 3; r_ = random.Random(x); ph = r_.uniform(0, 6)
    def prof(k):           # 0..1 across: wall, roof, roof, wall
        if k < .2: return (-w - .05 * math.sin(k / .2 * math.pi), ev * k / .2, 0.)
        if k > .8: return (w + .05 * math.sin((1 - k) / .2 * math.pi), ev * (1 - k) / .2, 0.)
        t = (k - .2) / .3 if k <= .5 else (.8 - k) / .3; return ((-1 if k <= .5 else 1) * w * (1 - t), ev + (h - ev) * t, t)
    def skin(u, k): px, pz, t = prof(k); f_ = (u * bay) % 1; sg_ = math.sin(math.pi * f_) ** 2; return Vector((px * (1 - .015 * sg_), -l + 2 * l * u, pz - (.09 * math.sin(math.pi * min(1, t * .95 + .05)) + .05 * (t > .9)) * sg_ * (pz > ev * .98) + .012 * math.sin(u * 37 + k * 23 + ph)))
    g = Geo(); g.grid(skin, 48, 40, (5.8, 5.2), c=lambda u, k: .96 + .06 * math.sin(u * 19 + k * 7))
    top = lambda q: h - (h - ev) * abs(q) / w - .015
    for a0, a1, zb in ((-w, -.52, 0.), (.52, w, 0.), (-.52, .52, 1.78)): g.grid(lambda u, v, a0=a0, a1=a1, zb=zb: Vector((a0 + (a1 - a0) * u, -l + .04 + .028 * math.sin((a0 + (a1 - a0) * u) * 9 + ph) * (1 - v * .6), zb + (top(a0 + (a1 - a0) * u) - zb) * v)), 14, 10, ((a1 - a0) * 1.1, 2.2), c=lambda u, v: .84 + .16 * v)
    g.grid(lambda u, v: Vector((-w + 2 * w * u, l - .04, top(-w + 2 * w * u) * v)), 20, 8, (3.6, 2.2), c=.9)      # back wall
    for s_ in (-1, 1):     # door flaps, gathered and tied back at waist height
        def flap(u, v, s_=s_): z = 1.78 * (1 - v); tie = math.exp(-((z - .95) / .55) ** 2); inner = .50 - .46 * (1 - tie) * (z > .95) - .20 * (1 - tie) * (z <= .95); q = .54 + (inner - .54) * u; return Vector((s_ * q, -l - .02 - .05 * math.sin(u * 15 + 1) * (.4 + tie) - .05 * tie, z))
        g.grid(flap, 18, 20, (.6, 1.9), c=lambda u, v: .90 + .16 * math.sin(u * 15 + 1))
        g.grid(lambda u, v, s_=s_: Vector((s_ * (w + .03 + .07 * v), -l - .05 + (2 * l + .1) * u, ev + .02 - .24 * v - .02 * math.sin(u * 60) * v)), 60, 3, (5.8, .3), c=1.03)
    g.grid(lambda u, v: Vector(((u - .5) * 2 * w * 1.02, -l - .10 * v, h - (h - ev) * abs(u - .5) * 2 + .012 - .03 * v)), 24, 2, (2, .2), c=1.02); g.obj("Tent", tan, e, smooth=True)
    g = Geo(); [g.beam((s_ * .53, -l - .01, 0), (s_ * .53, -l - .01, 1.80), .05, .05, (0, 1, 0)) for s_ in (-1, 1)]; g.beam((0, -l - .16, h + .0), (0, l + .1, h + .0), .05, .05); g.beam((0, l - .1, 0), (0, l - .1, h), .06, .06, (0, 1, 0))
    for i in range(bay + 1):
        for s_ in (-1, 1): y_ = -l + 2 * l * i / bay; g.beam((s_ * w, y_, ev), (s_ * (w + .85), y_ + (.0 if 0 < i < bay else (-.35 if i == 0 else .35)), .04), .014, .014, c=1.35); g.beam((s_ * (w + .84), y_ + (.0 if 0 < i < bay else (-.35 if i == 0 else .35)), -.05), (s_ * (w + .90), y_ + (.0 if 0 < i < bay else (-.37 if i == 0 else .37)), .16), .03, .03)
    g.obj("TentWood", raw, e); box((0, .2, .02), (w - .05, l - .1, .02), tanD, par=e, bev=0); box((0, l - .5, .85), (.95, .02, .80), tanD, par=e, bev=0); box((-.75, -l + 1.3, .40), (.35, .8, .06), M["olive"], par=e); return e
tent(2.75, 11.6, 1.0, -18); tent(7.0, 13.6, 1.05, -12); tent(-8.2, 12.5, 1.0, 22)
# ------------------------------------------------ watchtower: roof square on its posts, braced on all four sides, plank cabin, ladder, searchlight
TX = .25; tw = emp((TX, 15.5, 0), 20); g_ = Geo(); DK = 4.55; leg = lambda sx, sy, z: Vector((sx * (1.42 - .42 * z / DK), sy * (1.42 - .42 * z / DK), z)); CR = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
for c_ in CR: g_.beam(leg(*c_, 0), leg(*c_, DK), .17, .17, (c_[0], c_[1], 0)); g_.beam((c_[0] * 1.0, c_[1] * 1.0, DK), (c_[0] * 1.0, c_[1] * 1.0, 6.86), .12, .12, (0, 1, 0)); box((*leg(*c_, 0).xy, .06), (.20, .20, .10), conc, par=tw)
for i in range(4):
    p_, q_ = CR[i], CR[(i + 1) % 4]; out = Vector(((p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2, 0)) * .10
    for z_ in (.55, 2.45, 4.35): g_.beam(leg(*p_, z_) + out, leg(*q_, z_) + out, .06, .13)
    for z0, z1 in ((.60, 2.40), (2.50, 4.30)): g_.beam(leg(*p_, z0) + out * 1.5, leg(*q_, z1) + out * 1.5, .05, .10); g_.beam(leg(*q_, z0) + out * 2.1, leg(*p_, z1) + out * 2.1, .05, .10)
for i in range(6): g_.beam((-1.32, -1.2 + i * .48, DK - .06), (1.32, -1.2 + i * .48, DK - .06), .07, .13)
for i in range(14): x = -1.27 + i * .195; g_.beam((x, -1.36 + wr.uniform(-.03, .03), DK + .025), (x, 1.36 + wr.uniform(-.03, .03), DK + .025), .185, .04)
for s_ in (-1, 1): g_.beam((-1.10, s_ * 1.06, 5.62), (1.10, s_ * 1.06, 5.62), .16, .05, c=1.1); g_.beam((s_ * 1.06, -1.10, 5.62), (s_ * 1.06, 1.10, 5.62), .16, .05, c=1.1); g_.beam((-1.36, s_ * 1.0, 6.80), (1.36, s_ * 1.0, 6.80), .09, .13); g_.beam((s_ * 1.0, -1.36, 6.72), (s_ * 1.0, 1.36, 6.72), .09, .10)
for sx, sy in CR: g_.beam((sx * 1.44, sy * 1.44, 6.80), (0, 0, 7.72), .07, .10)       # hip rafters, corner to peak
for i in range(4):
    p_, q_ = Vector((*CR[i], 0)) * 1.40, Vector((*CR[(i + 1) % 4], 0)) * 1.40; [g_.beam(p_.lerp(q_, t_) + Vector((0, 0, 6.82)), (p_.lerp(q_, t_) * (1 - 2 * min(t_, 1 - t_)) * 1. + Vector((0, 0, 6.82 + .88 * 2 * min(t_, 1 - t_)))), .05, .07) for t_ in (.25, .5, .75)]; g_.beam(p_ * 1.045 + Vector((0, 0, 6.79)), q_ * 1.045 + Vector((0, 0, 6.79)), .03, .13, c=.9)
for s_ in (-1, 1): g_.beam((-.95 + s_ * .19, -1.98, 0), (-.95 + s_ * .19, -1.24, DK + 1.0), .05, .07)
for i in range(15): t_ = (i + .6) / 17.5; g_.beam((-1.16, -1.98 + .74 * t_, t_ * (DK + 1.)), (-.74, -1.98 + .74 * t_, t_ * (DK + 1.)), .045, .045)
g_.obj("TowerWood", raw, tw); g_ = Geo()
for i in range(4):
    p_, q_ = Vector((*CR[i], 0)) * 1.075, Vector((*CR[(i + 1) % 4], 0)) * 1.075; o_ = ((p_ + q_) / 2).normalized()
    for k in range(11):
        if i == 0 and k in (0, 1): continue          # gap for the ladder
        t_ = (k + .5) / 11; b_ = p_.lerp(q_, t_); g_.beam(b_ + Vector((0, 0, DK + .05)), b_ + Vector((0, 0, 5.58 + wr.uniform(-.015, .015))), .185, .035, o_)
g_.obj("TowerWall", grn, tw); g_ = Geo(); hb, ht, hw_ = 6.80, 7.80, 1.56
for i in range(4):          # four sheets of corrugated tin, each one square above its own wall
    an = i * math.pi / 2; ca_, sa_ = math.cos(an), math.sin(an)
    def face(u, v, ca_=ca_, sa_=sa_): q = (u * 2 - 1) * hw_ * (1 - v) ; y = -hw_ * (1 - v); z = hb + (ht - hb) * v + .020 * math.sin(q * 2 * math.pi / .16) * min(1, (1 - v) * 6) + .03; return Vector((q * ca_ - y * sa_, q * sa_ + y * ca_, z))
    g_.grid(face, 150, 14, (3.1, 1.8), c=.98 + .05 * (i % 2))
g_.obj("TowerRoof", tinm, tw, smooth=True, thick=.012); g_ = Geo(); [g_.beam((sx * 1.60, sy * 1.60, hb + .035), (0, 0, ht + .055), .13, .035, c=.8) for sx, sy in CR]; g_.obj("TowerRidge", tinm, tw); cyl((0, 0, ht - .02), (0, 0, ht + .16), .13, steel, tw, r2=.03); cyl((0, 0, ht + .1), (0, 0, ht + 1.15), .014, M["black"], tw, v=8)
sl = emp((.95, -1.15, 5.72), -35, tw, rx=18); cyl((0, 0, -.08), (0, 0, .10), .025, steel, sl); cyl((0, .14, .22), (0, -.12, .22), .15, M["black"], sl, r2=.19); cyl((0, -.12, .22), (0, -.13, .22), .172, lm, sl)
# ------------------------------------------------ trees
PINE = m_leaf("Needles", "pine.png", "#8CC892", .66, 1.42); LEAF = m_leaf("Leaves", "oak.png", "#CFEFA0", .35, 1.0); BLEAF = m_leaf("BirchLeaves", "birch.png", "#E6F2B0", .25, 1.05); BUSH = m_leaf("BushLeaves", "ash.png", "#D8F0B0", .30, 1.0); BARK = m_bark("BarkP", "bark_pine.jpg", (3, 1), "#A39A90"); BARKB = m_bark("BarkB", "bark_birch.jpg", (2, 1), "#E9E6E0")
def pine(h, seed, lod=0):
    """spruce: whorls of photo branches that droop and lift at the tip, thinner towards the top, dead stubs below"""
    r = random.Random(seed); g = Geo(); nn = []; lay = (30, 24, 14)[lod]; lean = (r.uniform(-.02, .02), r.uniform(-.02, .02)); wide = r.uniform(.17, .215); bare = r.uniform(.06, .13)
    def card(p, d, Lb, wd, e, roll, sh):
        p_, d_, up = np.array(p), np.array(d), np.array((0., 0., 1.)); sd = np.array((-d.y, d.x, 0)) * math.cos(roll) + up * math.sin(roll); q = lambda u: (2 * u - 1)[:, None]
        g.spray(f"pine{lod}", lambda u, t: p_ + d_ * (Lb * t)[:, None] + up * (Lb * (e * t - .34 * t * t + .20 * t ** 4) - wd * .13 * abs(2 * u - 1))[:, None] + sd * q(u) * wd * .5, lambda u, t: sh * (.50 + .62 * t), lambda u, t: d_ * (.35 + .5 * t)[:, None] + up * .72 + sd * q(u) * .22, nn, r.random() < .5)
    for k in range(lay):
        u = (k + r.uniform(-.25, .25)) / (lay - 1); u = min(max(u, 0), 1); z0 = h * (bare + (.965 - bare) * u ** .94); R_ = h * wide * (1 - u) ** .82 + .034 * h; n = max(4, round(((9, 8, 6)[lod]) * (.55 + .45 * (1 - u)))); tw_ = r.uniform(0, 6.3); e = .02 + .75 * u ** 2.2 - .10 * (1 - u)
        for i in range(n):
            an = tw_ + 2 * math.pi * (i + r.uniform(-.28, .28)) / n; d = Vector((math.cos(an), math.sin(an), 0)); Lb = R_ * r.uniform(.66, 1.12); p = Vector((lean[0] * z0, lean[1] * z0, z0 + r.uniform(-.02, .02) * h)); sh = (.74 + .36 * u) * r.uniform(.86, 1.12); card(p, d, Lb, Lb * r.uniform(.66, .86) * (1., 1.15, 1.25)[lod], e, r.uniform(-.25, .25), sh)
            if lod == 0: card(p + d * Lb * .12, d, Lb * .78, Lb * .60, e - .10, r.choice((-1, 1)) * r.uniform(.6, 1.0), sh * .86)
    for i in range((5, 4, 3)[lod]): an = i * (6.2832 / (5, 4, 3)[lod]) + r.uniform(0, .5); card(Vector((lean[0] * h, lean[1] * h, h * (.885 + .012 * i))), Vector((math.cos(an) * .20, math.sin(an) * .20, 0)), h * .118, h * .085, 1.08, 0, 1.12)
    me = g.obj("PineTree", PINE, nrm=nn, smooth=True, mesh_only=True); t = Geo(); sides = (10, 6, 4)[lod]; r0 = h * .0135
    t.grid(lambda u, v: Vector((lean[0] * v * h + math.cos(u * 6.2832) * r0 * (1 - v * .93) * (1 + .5 * max(0, .04 - v) / .04), lean[1] * v * h + math.sin(u * 6.2832) * r0 * (1 - v * .93) * (1 + .5 * max(0, .04 - v) / .04), v * h * .915)), sides, (8, 4, 2)[lod], (1, h / 1.6), c=1.); return me, t.obj("PineTrunk", BARK, smooth=True, mesh_only=True)
def leafy(h, seed, mat, bark, size=1., crown=(.30, 1.), rad=.30, n=300, kind="oak1"):
    """broad-leaved tree or bush: trunk with limbs, leaf sprays packed in lumpy clouds"""
    r = random.Random(seed); g = Geo(); nn = []; blobs = []
    for i in range(7): an = i * 2.4 + r.uniform(-.4, .4); k = r.uniform(.15, .95); rr_ = h * rad * r.uniform(.25, .75) * (1 - .35 * abs(k - .45)); blobs.append((Vector((math.cos(an) * rr_, math.sin(an) * rr_, h * (crown[0] + (crown[1] - crown[0]) * k * .86))), h * rad * r.uniform(.48, .72)))
    zc = h * (crown[0] + crown[1]) / 2
    for i in range(n):
        c_, br = blobs[i % len(blobs)]; d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.15, .9))).normalized(); p = c_ + d * br * r.uniform(.55, 1.05); s_ = size * r.uniform(.75, 1.2); y_ = (d * .8 + Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(-.1, .7)))).normalized(); x_ = y_.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))).normalized(); lit = .62 + .30 * (d.z * .5 + .5) + .22 * min(1, max(0, (p.z - h * crown[0]) / (h * (crown[1] - crown[0])))); nr = (d * .8 + (p - Vector((0, 0, zc))).normalized() * .5 + Vector((0, 0, .45)))
        x_, y_, p_ = np.array(x_), np.array(y_), np.array(p); nr = np.array(nr); g.spray(kind, lambda u, v: p_ + x_ * ((u - .5) * s_)[:, None] + y_ * ((v - .35) * s_)[:, None], lambda u, v: lit * r.uniform(.9, 1.08) * (.8 + .3 * v), lambda u, v: nr[None], nn)
    me = g.obj("LeafCrown", mat, nrm=nn, smooth=True, mesh_only=True); t = Geo(); r0 = h * .017
    if bark:
        bd = (r.uniform(-.05, .05) * h, r.uniform(-.05, .05) * h); ax = lambda v: Vector((bd[0] * math.sin(v * 2.6), bd[1] * math.sin(v * 2.1), v * h * .82)); t.grid(lambda u, v: ax(v) + Vector((math.cos(u * 6.2832), math.sin(u * 6.2832), 0)) * r0 * (1 - .8 * v), 8, 8, (1, h / 1.4), c=1.)
        for c_, br in blobs: a_ = ax(max(.25, min(.9, c_.z / h - .18))); t.beam(a_, a_.lerp(c_, .9), r0 * .7, r0 * .7, c=1.)
        return me, t.obj("LeafTrunk", bark, smooth=True, mesh_only=True)
    return me, None
def plant(pair, x, y, s=1., rz=None, z=-.05, far=False):
    for me in pair:
        if me: o = link(bpy.data.objects.new(me.name.split(".")[0], me)); o.location = (x, y, z); o.rotation_euler[2] = wr.uniform(0, 6.3) if rz is None else rz; o.scale = (s, s, s); o.visible_shadow = not far
P0 = [pine(9., s_, 0) for s_ in (1, 5, 9)]; P1 = [pine(10., s_, 1) for s_ in (2, 6, 13)]; P2 = [pine(10., s_, 2) for s_ in (3, 7)]; BI = [leafy(8., s_, BLEAF, BARKB, .95, (.28, 1.), .22, 300, "birch1") for s_ in (4, 8)]; OK_ = [leafy(8.5, 12, LEAF, BARK, 1.15, (.26, 1.), .34, 330)]; BS = [leafy(1.3, s_, BUSH, None, .55, (.05, 1.), .55, 70, "ash1") for s_ in (1, 2)] + [leafy(1.1, 3, LEAF, None, .5, (.05, 1.), .6, 60)]
for i, (x, y, h) in enumerate(((-3.7, 9.8, 8.2), (-2.4, 14.6, 9.6), (-5.6, 13.2, 10.4), (-.9, 21, 11), (3.9, 20.5, 11.6), (5.6, 18.6, 9.8), (-3.9, 21.5, 12.4), (2.0, 24, 12))): plant(P0[i % 3], x, y, h / 9.)
for i, (x, y, s_) in enumerate(((-1.5, 18.6, .92), (4.6, 23, 1.15), (9.5, 19.5, 1.0), (-7.2, 17.5, 1.05), (13.5, 16, .95), (-12.5, 14, 1.))): plant(BI[i % 2], x, y, s_)
for x, y, s_ in ((8.0, 22.5, 1.15), (-6.0, 24, 1.2), (-14, 19, 1.15), (15, 21, 1.1), (-10.5, 9.5, .85), (12, 10.5, .85)): plant(OK_[0], x, y, s_)
def ring(n, r0, r1, a1, pool, s0, s1, seed, gap=1.6):
    """scatter in front of the camera, -a1..a1 degrees around it, never closer together than gap"""
    r = random.Random(seed); got = []; k = 0
    while len(got) < n and k < n * 40:
        k += 1; an = D2(r.uniform(-a1, a1)); d = math.sqrt(r.uniform(r0 * r0, r1 * r1)); x, y = .4 + d * math.sin(an), -3 + d * math.cos(an)
        if any((x - p) ** 2 + (y - q) ** 2 < gap * gap for p, q in got) or (abs(x - TX) < 2.6 and abs(y - 15.5) < 2.6) or (y < 17.5 and -9.5 < x < 9.5 and d < 24): continue
        got.append((x, y)); plant(r.choice(pool), x, y, r.uniform(s0, s1), far=r0 > 30)
ring(46, 21, 34, 80, P1, .85, 1.35, 5, 2.0); ring(120, 33, 62, 82, P2, 1.0, 1.6, 6, 2.2)
for i in range(46): x = wr.uniform(-16, 16); y = wr.uniform(16.8, 21) if abs(x) < 9.5 else wr.uniform(8.5, 18); plant(wr.choice(BS), x, y, wr.uniform(.6, 1.35)) if not (abs(x - TX) < 1.9 and abs(y - 15.5) < 2.2) else None
for x, y, s_ in ((-3.0, 7.9, .75), (-4.4, 8.6, 1.), (5.1, 9.4, .7), (-1.9, 12.6, .7), (4.9, 15.8, .9), (-.9, 16.9, .8)): plant(wr.choice(BS), x, y, s_)
# ------------------------------------------------ grass, weeds, stones, fallen needles
def blades(n, R_, h0, h1, seed, wd=.010):
    r = random.Random(seed); g = Geo(); nn = []
    for _ in range(n):
        an, d = r.uniform(0, 6.3), R_ * math.sqrt(r.random()); x, y = d * math.cos(an), d * math.sin(an); h = r.uniform(h0, h1); a2 = r.uniform(0, 6.3); dx, dy = math.cos(a2) * wd, math.sin(a2) * wd; bx_, by_ = r.gauss(0, .32) * h, r.gauss(0, .32) * h; dry = r.random() < .16; c0 = (.055, .115, .022) if not dry else (.20, .17, .07); c1 = (r.uniform(.17, .27), r.uniform(.40, .52), .055) if not dry else (.55, .47, .20); o = len(g.v)
        for t, w_ in ((0, 1.), (.55, .8), (1., .12)): z = h * t; q = t ** 1.8; g.v += [(x - dx * w_ + bx_ * q, y - dy * w_ + by_ * q, z), (x + dx * w_ + bx_ * q, y + dy * w_ + by_ * q, z)]; g.uv += [(0, t), (1, t)]; c = tuple(a_ + (b_ - a_) * t for a_, b_ in zip(c0, c1)); g.c += [c, c]; nn += [(bx_ * 1.2, by_ * 1.2, .8)] * 2
        g.f += [(o, o + 1, o + 3, o + 2), (o + 2, o + 3, o + 5, o + 4)]
    return g.obj("GrassPatch", GM, nrm=nn, smooth=True, mesh_only=True)
GM = m_vtx("GrassBlades"); GP = [blades(210, .75, .10, .30, s_) for s_ in (1, 2, 3)]; GF = [blades(90, .95, .16, .42, s_, .017) for s_ in (4, 5)]; WD = [blades(16, .07, .05, .15, s_, .006) for s_ in (6, 7)]
def sprout(me, x, y, s=1., z=-.05): o = link(bpy.data.objects.new("Grass", me)); o.location = (x, y, z); o.rotation_euler[2] = wr.uniform(0, 6.3); o.scale = (s, s, s * wr.uniform(.8, 1.2))
for i in range(150): x = wr.uniform(-8.5, 9); y = 7.35 + abs(wr.gauss(0, 1.5)); (abs(x + 1.0) < 1.0 and wr.random() < .8) or sprout(wr.choice(GP), x, y, wr.uniform(.7, 1.15))
for i in range(190): x = wr.uniform(-15, 15); y = wr.uniform(9, 20); (abs(x + 1.0) < 1.1 and wr.random() < .8) or sprout(wr.choice(GF), x, y, wr.uniform(.8, 1.4))
for s_ in (-1, 1): [sprout(wr.choice(GF), s_ * (8.5 + abs(wr.gauss(0, 2.6))), wr.uniform(-1, 11), wr.uniform(.8, 1.3)) for _ in range(46)]
for x, y in ((-1.95, 1.05), (-.05, 1.12), (.75, 2.05), (3.1, 1.75), (-.28, 2.42), (-.30, 2.75), (.68, 1.70), (1.36, 1.60), (-1.6, 2.12), (-2.2, 1.35), (.95, 1.78), (2.2, 2.35), (1.75, 1.72)): sprout(wr.choice(WD), x + wr.uniform(-.05, .05), y, wr.uniform(.8, 1.5), 0)
def stones(n, area, r0, r1, seed, z=0.):
    r = random.Random(seed); g = Geo()
    for _ in range(n):
        x, y = area(r); s_ = r.uniform(r0, r1) * (1 if r.random() < .85 else 1.7); c = r.uniform(.30, .62); cc = (c, c * .93, c * .80); q = [(math.cos(i * 1.05 + r.uniform(-.2, .2)) * s_ * r.uniform(.7, 1.1), math.sin(i * 1.05 + r.uniform(-.2, .2)) * s_ * r.uniform(.7, 1.1)) for i in range(6)]; o = len(g.v); g.v += [(x + a_, y + b_, z) for a_, b_ in q] + [(x + a_ * .62, y + b_ * .62, z + s_ * r.uniform(.45, .8)) for a_, b_ in q]; g.uv += [(0, 0)] * 12; g.c += [tuple(v * .7 for v in cc)] * 6 + [cc] * 6; g.f += [(o + i, o + (i + 1) % 6, o + 6 + (i + 1) % 6, o + 6 + i) for i in range(6)] + [(o + 6, o + 7, o + 8, o + 9), (o + 6, o + 9, o + 10, o + 11)]
    return g.obj("Stones", STN, smooth=False)
STN = m_vtx("StoneV", .9, False); stones(260, lambda r: (r.uniform(-7.6, 7.6), 6.6 + abs(r.gauss(0, .45))), .012, .035, 1); stones(150, lambda r: (r.uniform(-3, 3.6), r.choice((1.05, 1.95, 2.25)) + r.gauss(0, .18)), .006, .016, 2); stones(110, lambda r: (r.uniform(-3, 3.5), r.uniform(-1.6, 4.5)), .004, .011, 3); stones(60, lambda r: (r.uniform(-9, 9), r.uniform(8, 16)), .05, .16, 4, -.06)
# ------------------------------------------------ props that say "army camp"
drum = m_plain("Drum", "#5B6B38", .5, var=.35, grime=.5, bs=.15, bscale=40); drumr = m_plain("DrumR", "#4E6472", .5, var=.35, grime=.5, bs=.15, bscale=40)
def barrel(x, y, mat, s=1., par=None):
    e = emp((x, y, 0), wr.uniform(0, 90), par, s=s); g = Geo(); pr = [(.0, .0), (.285, .0), (.295, .012), (.295, .03), (.283, .04), (.283, .27), (.297, .285), (.297, .305), (.283, .32), (.283, .56), (.297, .575), (.297, .595), (.283, .61), (.283, .84), (.295, .85), (.295, .872), (.280, .872), (.276, .85), (0, .85)]
    n_ = len(pr) - 1; g.grid(lambda u, v: Vector((math.cos(u * 6.2832) * pr[round(v * n_)][0], math.sin(u * 6.2832) * pr[round(v * n_)][0], pr[round(v * n_)][1])), 32, n_, (1.8, .9)); o = g.obj("Drum", mat, e, smooth=True); o.data.set_sharp_from_angle(angle=D2(35)); cyl((.15, .05, .85), (.15, .05, .865), .035, steel, e, v=12)
barrel(1.95, 4.75, drum); barrel(2.58, 4.60, drumr); barrel(2.28, 5.25, drum); barrel(-.10, 5.6, drum); barrel(3.9, 8.3, drum)
def jerry(x, y, rz, par=None): e = emp((x, y, 0), rz, par); box((0, 0, .21), (.165, .070, .20), M["olive"], par=e, bev=.03); [box((s_ * .05, 0, .445), (.010, .045, .022), M["olive"], par=e, bev=.004) for s_ in (-1, 0, 1)]; box((0, 0, .468), (.075, .018, .008), M["olive"], par=e, bev=.004); cyl((.115, 0, .40), (.150, 0, .455), .026, M["black"], e, v=12); g = Geo(); [g.beam((-.11, s_ * .072, .08), (.11, s_ * .072, .34), .02, .006, (0, 1, 0), 1.) for s_ in (-1, 1)]; [g.beam((.11, s_ * .072, .08), (-.11, s_ * .072, .34), .02, .006, (0, 1, 0), 1.) for s_ in (-1, 1)]; g.obj("JerryX", dkgrn, e)
jerry(-.02, 3.15, 78); jerry(.02, 3.42, 84); jerry(1.55, 5.0, 20)
cw = m_board("Crate", "#5C4A2C", "#8C7347", "#667044", .52); cr = emp((-.42, 1.62, 0), 9)
def crate(e, w, d, h, words=None):
    g = Geo(); n_ = max(2, round(h / .12)); [g.beam((-w, s_ * d, (i + .5) * h / n_), (w, s_ * d, (i + .5) * h / n_), .022, h / n_ * .93) for i in range(n_) for s_ in (-1, 1)]; [g.beam((s_ * w, -d, (i + .5) * h / n_), (s_ * w, d, (i + .5) * h / n_), .022, h / n_ * .93) for i in range(n_) for s_ in (-1, 1)]; [g.beam((-w - .012, -d + (j + .5) * 2 * d / 4, h + .008), (w + .012, -d + (j + .5) * 2 * d / 4, h + .008), 2 * d / 4 * .94, .02) for j in range(4)]; [g.beam((s_ * w * .82, q_ * (d + .018), 0), (s_ * w * .82, q_ * (d + .018), h), .055, .018, (0, 1, 0), 1.08) for s_ in (-1, 1) for q_ in (-1, 1)]; g.obj("Crate", cw, e, bev=.003); box((0, 0, h * .48), (w - .02, d - .02, h * .47), dkgrn, par=e, bev=0)
    if words: label(words, (0, -d - .014, h * .52), .085, "#E8E2C8", par=e, ex=.0006)
crate(cr, .36, .20, .44, "9MM BB")
for x, y, z, rz, w_, d_, h_, t_ in ((3.25, 5.6, 0, -14, .45, .30, .42, "MRE"), (3.28, 5.62, .45, -8, .42, .28, .38, "TOP SHELF"), (2.95, 6.4, 0, 6, .40, .30, .40, None), (3.75, 6.3, 0, 22, .45, .30, .42, "SOCKS"), (-2.9, 6.3, 0, 12, .45, .3, .45, None)): e_ = emp((x, y, z), rz); crate(e_, w_, d_, h_, t_)
def tyre(x, y, z, r=.36, rx=0., rz=0.):
    e = emp((x, y, z), rz, rx=rx); g = Geo(); g.grid(lambda u, v: Vector(((r - .11 + .11 * math.cos(v * 6.2832) * (1 + .15 * math.cos(v * 12.566))) * math.cos(u * 6.2832), (r - .11 + .11 * math.cos(v * 6.2832) * (1 + .15 * math.cos(v * 12.566))) * math.sin(u * 6.2832), .095 * math.sin(v * 6.2832) + (.008 if int(u * 72) % 2 else 0) * (math.cos(v * 6.2832) > .5))), 72, 14, (1, 1)); g.obj("Tyre", M["rubber"], e, smooth=True)
[tyre(.42 + dx_, 5.05 + dy_, .10 + i * .195) for i, (dx_, dy_) in enumerate(((0, 0), (.03, -.02), (-.02, .03), (.02, .0)))]; tyre(-3.05, 2.2, .34, rx=80, rz=20)
# power line: two poles and a wire to the hut
g_ = Geo(); PL = [(-4.9, 11.2, 7.2), (6.2, 24.5, 8.6), (-15, 7.5, 7.2)]
for x, y, h_ in PL: g_.beam((x, y, 0), (x + .05, y, h_), .19, .19, (0, 1, 0)); g_.beam((x - .75, y, h_ - .45), (x + .75, y, h_ - .45), .10, .12); g_.beam((x, y, h_ - 1.1), (x + .55, y, h_ - .50), .05, .05); g_.beam((x, y, h_ - 1.1), (x - .55, y, h_ - .50), .05, .05)
g_.obj("Pole", raw); w_ = Geo()
def wire(p, q, sag):
    P_ = [Vector(p).lerp(Vector(q), i / 14) - Vector((0, 0, sag * 4 * (i / 14) * (1 - i / 14))) for i in range(15)]; [w_.beam(P_[i], P_[i + 1], .022, .022, c=1.) for i in range(14)]
for s_ in (-.68, .68): wire((PL[0][0] + s_, PL[0][1], PL[0][2] - .30), (PL[1][0] + s_, PL[1][1], PL[1][2] - .30), .7); wire((PL[0][0] + s_, PL[0][1], PL[0][2] - .30), (PL[2][0] + s_, PL[2][1], PL[2][2] - .30), .5)
wire((PL[0][0], PL[0][1], PL[0][2] - .4), (-1.9, 3.7, 2.62), .35); w_.obj("Wire", M["black"]); [cyl((x + s_, y, h_ - .40), (x + s_, y, h_ - .27), .045, M["white"], v=10) for x, y, h_ in PL for s_ in (-.68, .68)]
# cone, laundry line at the tent for a bit of life
org = m_plain("ConeO", "#F2600C", .45, var=.1, grime=.25); cn = emp((-.93, -.42, 0), 12); box((0, 0, .015), (.13, .13, .015), org, par=cn, bev=.008); cyl((0, 0, .03), (0, 0, .44), .095, org, cn, r2=.018); cyl((0, 0, .20), (0, 0, .30), .0615, M["white"], cn, r2=.042)
# ------------------------------------------------ hills with real tree lines
hz_ = lambda an, d: (16 * math.sin(an * 2.9 + 1.1) + 9 * math.sin(an * 7.3 + .4) + 4 * math.sin(an * 17. + 2) + 27) * math.sin(math.pi * min(1, max(0, (d - 78) / 75))) ** .85 * .60
def hillp(an, d): return Vector((.4 + d * math.sin(an), -3 + d * math.cos(an), hz_(an, d) - .2))
g_ = Geo(); g_.grid(lambda u, v: hillp(D2(-100 + 200 * u), 78 + 75 * v), 120, 16, (40, 8), c=1.); m, nt, b = nodes("Hill"); co = coords(nt, True); L(nt, ramp(nt, noise(nt, co, .09, 8, .7), [(.35, "#2F5B2B"), (.55, "#4B7F35"), (.72, "#86A44E")]), b.inputs["Base Color"]); P(b, Roughness=.95, Specular_IOR_Level=.05); hill = m; g_.obj("Hill", hill, smooth=True); g_ = Geo(); nn_ = []
for _ in range(1500):
    an, d = D2(wr.uniform(-92, 92)), wr.uniform(80, 116); p = hillp(an, d); h_ = wr.uniform(4.2, 7.6); r_ = h_ * wr.uniform(.17, .24); o = len(g_.v); c = wr.uniform(.75, 1.2); cc = (.040 * c, .125 * c, .038 * c); a0 = wr.uniform(0, 6)
    for lv, (z_, q_) in enumerate(((.05, 1.), (.45, .55), (.38, .74), (1., .02))):
        for k in range(5): a_ = a0 + k * 1.2566; g_.v.append((p.x + math.cos(a_) * r_ * q_, p.y + math.sin(a_) * r_ * q_, p.z + h_ * z_)); g_.uv.append((0, 0)); g_.c.append(tuple(x_ * (.8 + .5 * z_) for x_ in cc)); nn_.append((math.cos(a_), math.sin(a_), .6))
    g_.f += [(o + b_ + k, o + b_ + (k + 1) % 5, o + b_ + 5 + (k + 1) % 5, o + b_ + 5 + k) for b_ in (0, 10) for k in range(5)]
g_.obj("HillTrees", m_vtx("HillTreeV", .95), nrm=nn_, smooth=True)
# ------------------------------------------------ sky: lit clouds for the camera, a calmer and greyer sky as the light source (keeps shadows from turning blue)
def sky_real(horizon, zenith, sun, cloud="#FFFFFF", shade_="#A9BBD2", cover=.52, amb=("#D6DEE8", "#B4C4DA"), amb_k=.85, strength=1.):
    w = sc.world; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD"); tc = N(nt, "ShaderNodeTexCoord").outputs["Generated"]; sp = N(nt, "ShaderNodeSeparateXYZ"); L(nt, tc, sp.inputs[0]); z = sp.outputs["Z"]; col = ramp(nt, z, [(0, horizon), (.12, mixhex(horizon, zenith, .45)), (.5, zenith)])
    dv = math_(nt, "ADD", math_(nt, "MAXIMUM", z, 0.), .16); cb_ = N(nt, "ShaderNodeCombineXYZ"); L(nt, math_(nt, "DIVIDE", sp.outputs["X"], dv), cb_.inputs[0]); L(nt, math_(nt, "DIVIDE", sp.outputs["Y"], dv), cb_.inputs[1]); L(nt, math_(nt, "MULTIPLY", z, 1.2), cb_.inputs[2])
    def fbm(off, k=1.05, det=9.): mp = N(nt, "ShaderNodeMapping", _Location=off, _Scale=(k, k * 1.25, 1)); L(nt, cb_.outputs[0], mp.inputs[0]); return noise(nt, mp.outputs[0], 1., det, .56)
    n1 = fbm((3.1, 1.7, 0)); s_ = Vector(sun).normalized(); n2 = fbm((3.1 + s_.x * .16, 1.7 + s_.y * .16, .10), det=5.); den = maprange(nt, n1, cover, cover + .085); thick = maprange(nt, n1, cover + .02, cover + .22); lit = maprange(nt, math_(nt, "SUBTRACT", n1, n2), -.035, .055); lit = math_(nt, "MAXIMUM", lit, math_(nt, "SUBTRACT", 1., math_(nt, "MULTIPLY", thick, 1.6)))
    cc_ = mixc(nt, lit, shade_, cloud); den = math_(nt, "MULTIPLY", den, maprange(nt, z, .015, .10)); col = mixc(nt, math_(nt, "MULTIPLY", den, .96), col, cc_); L(nt, col, bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    bg2 = N(nt, "ShaderNodeBackground"); L(nt, ramp(nt, z, [(0, amb[0]), (.6, amb[1])]), bg2.inputs["Color"]); bg2.inputs["Strength"].default_value = amb_k; mx = N(nt, "ShaderNodeMixShader"); L(nt, N(nt, "ShaderNodeLightPath").outputs["Is Camera Ray"], mx.inputs[0]); L(nt, bg2.outputs[0], mx.inputs[1]); L(nt, bg.outputs[0], mx.inputs[2]); L(nt, mx.outputs[0], out.inputs["Surface"])
def mixhex(a_, b_, t): A_, B__ = [[int(h_[i:i + 2], 16) for i in (1, 3, 5)] for h_ in (a_, b_)]; return "#%02X%02X%02X" % tuple(round(p + (q - p) * t) for p, q in zip(A_, B__))
# ---------------------------------------------------------------- per frame, leave out the plants outside the picture
def off_camera(names, frames, cam=None, sun=(-2.9, -3.9, 5.2), margin=1.06):
    """hides a piece of scenery when neither it nor its shadow on the ground is inside the view cone (bounding spheres and one spare frame on both sides, so it errs on the safe side)"""
    ob = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in names and not o.animation_data and not o.hide_render]      # what a scene hides on purpose stays hidden
    bpy.context.view_layer.update(); P, R = [], []; cam = cam or sc.camera or globals()["cam"]
    for o in ob: bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; m = sum(bb, Vector()) / 8; P.append(m); R.append(max((q - m).length for q in bb))
    P, R = np.array(P), np.array(R); sd = -np.array(sun) / sun[2]; W_, H_ = sc.render.resolution_x, sc.render.resolution_y; k = cam.data.sensor_width / 2 / cam.data.lens; tx, ty = (k * W_ / max(W_, H_) * margin, k * H_ / max(W_, H_) * margin); frames = list(frames); seen = np.zeros((len(frames), len(ob)), bool)
    cast = np.array([o.visible_shadow for o in ob]); pts = [P] + [P + sd * (P[:, 2:3] * u) for u in (.2, .4, .6, .8, 1.)]      # the thing itself, then along its shadow down to the ground
    for i, f in enumerate(frames):
        sc.frame_set(f); M = np.array(cam.matrix_world.inverted())
        for qi, q in enumerate(pts):
            c = q @ M[:3, :3].T + M[:3, 3]; seen[i] |= (c[:, 2] < R) & (abs(c[:, 0]) + c[:, 2] * tx < R * math.hypot(1, tx)) & (abs(c[:, 1]) + c[:, 2] * ty < R * math.hypot(1, ty)) & (cast | (qi == 0))
    show = seen.copy(); show[1:] |= seen[:-1]; show[:-1] |= seen[1:]; fc = np.array([len(o.data.polygons) for o in ob])
    for j, o in enumerate(ob):
        v = show[:, j]; o.hide_render = not v[0]
        if v.all() or not v.any(): continue
        for i in [0] + [i for i in range(1, len(frames)) if v[i] != v[i - 1]]: o.hide_render = not v[i]; o.keyframe_insert("hide_render", frame=frames[i])
        for c in curves(o):
            for k_ in c.keyframe_points: k_.interpolation = "CONSTANT"
    print("KITC scenery faces drawn per frame, average", int((show * fc).sum(1).mean()), "of", fc.sum(), flush=True)
SCENERY = ("PineTree", "PineTrunk", "LeafCrown", "LeafTrunk", "Grass", "HillTrees", "Bag", "Stones", "Tyre", "Tent", "Barrel", "Crate")
