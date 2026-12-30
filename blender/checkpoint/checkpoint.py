"""Checkpoint refusal, in the glossy everyday-3D explainer Short look. Vertical 1080x1920.
  render_blender.py shots/checkpoint/checkpoint.py --out shots/checkpoint/checkpoint.mp4 --size 1080x1920 --frames 90 --stills 45"""
import os, math, random
import numpy as np
import bpy, bmesh
import blender_kit as kit
import style_blocks as sb
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); a = kit.args(); random.seed(4)
view = a.get("cam", "main"); FLAG = a.get("rt", "1")
kit.setup(view="Standard", look=None, bloom=0, motion_blur=0)
sc = bpy.context.scene
# ---------------------------------------------------------------- materials
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); return m, nt, b
def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k[0] == "_": n.inputs[k[1:].replace("_", " ")].default_value = v
        else: setattr(n, k, v)
    return n
def L(nt, a_, b_): nt.links.new(a_, b_)
def coords(nt, world=False, scale=None):
    if world: o = N(nt, "ShaderNodeNewGeometry").outputs["Position"]
    else: o = N(nt, "ShaderNodeTexCoord").outputs["Object"]
    if scale:
        mp = N(nt, "ShaderNodeMapping", _Scale=scale); L(nt, o, mp.inputs[0]); o = mp.outputs[0]
    return o
def noise(nt, co, scale, detail=4., rough=.55):
    n = N(nt, "ShaderNodeTexNoise", _Scale=scale, _Detail=detail, _Roughness=rough); L(nt, co, n.inputs["Vector"]); return n.outputs["Fac"]
def ramp(nt, fac, stops, mode="LINEAR"):
    r = N(nt, "ShaderNodeValToRGB"); cr = r.color_ramp; cr.interpolation = mode
    while len(cr.elements) < len(stops): cr.elements.new(.5)
    for e, (p, c) in zip(cr.elements, stops): e.position, e.color = p, kit.rgb(c)
    L(nt, fac, r.inputs[0]); return r.outputs[0]
def mixc(nt, fac, x, y, blend="MIX"):
    m = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    for s, v in ((m.inputs[0], fac), (m.inputs[6], x), (m.inputs[7], y)):
        if hasattr(v, "is_linked"): L(nt, v, s)
        else: s.default_value = kit.rgb(v) if isinstance(v, str) else v
    return m.outputs[2]
def math_(nt, op, x, y):
    m = N(nt, "ShaderNodeMath", operation=op)
    for s, v in zip(m.inputs, (x, y)):
        if hasattr(v, "is_linked"): L(nt, v, s)
        else: s.default_value = v
    return m.outputs[0]
def bump(nt, b, h, strength, dist=.002, prev=None):
    n = N(nt, "ShaderNodeBump", _Strength=strength, _Distance=dist); L(nt, h, n.inputs["Height"])
    if prev: L(nt, prev, n.inputs["Normal"])
    L(nt, n.outputs[0], b.inputs["Normal"]); return n.outputs[0]
def P(b, **kw):
    for k, v in kw.items():
        k = k.replace("_", " ")
        if k in b.inputs: b.inputs[k].default_value = v
def vcol(nt): return N(nt, "ShaderNodeVertexColor", layer_name="Col").outputs[0]
def m_skin(name="Skin"):
    m, nt, b = nodes(name); lw = N(nt, "ShaderNodeLayerWeight", _Blend=.35); L(nt, mixc(nt, math_(nt, "MULTIPLY", lw.outputs["Facing"], .55), vcol(nt), "#D9694A", "SOFT_LIGHT"), b.inputs["Base Color"]); P(b, Roughness=.44, Specular_IOR_Level=.42, Subsurface_Weight=0., Sheen_Weight=.10, Sheen_Roughness=.4, Coat_Weight=.05, Coat_Roughness=.3); b.inputs["Subsurface Radius"].default_value = (1, .35, .2)
    bump(nt, b, noise(nt, coords(nt), 420, 3), .12, .0006); return m
def m_cloth(name, tint=None, weave=900, rough=.86, mott=.10):
    m, nt, b = nodes(name); c = vcol(nt) if tint is None else None; co = coords(nt); n1 = noise(nt, co, 9)
    c = c if c else mixc(nt, 0., tint, tint); c = mixc(nt, mott, c, ramp(nt, n1, [(.3, "#404040"), (.7, "#FFFFFF")]), "OVERLAY"); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=rough, Specular_IOR_Level=.22, Sheen_Weight=.18, Sheen_Roughness=.5)
    h = bump(nt, b, noise(nt, co, 34, 4), .30, .004); bump(nt, b, noise(nt, co, weave, 1), .30, .0008, h); return m
def m_camo(name, cols, s=6.5):
    m, nt, b = nodes(name); co = coords(nt); wz = coords(nt, scale=(1, 1, 1.5)); c = cols[0]
    for i, (col, th, k) in enumerate(((cols[1], .52, 1.), (cols[2], .57, 1.25), (cols[3], .615, 1.7))):
        mp = N(nt, "ShaderNodeMapping", _Location=(i * 7.3, i * 3.1, i * 5.7)); L(nt, wz, mp.inputs[0]); n = noise(nt, mp.outputs[0], s * k, 3.2, .52); f = N(nt, "ShaderNodeMapRange", _From_Min=th, _From_Max=th + .008); L(nt, n, f.inputs[0]); c = mixc(nt, f.outputs[0], c, col)
    c = mixc(nt, .16, c, ramp(nt, noise(nt, co, 60, 3), [(.3, "#303030"), (.7, "#FFFFFF")]), "OVERLAY"); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.88, Specular_IOR_Level=.2, Sheen_Weight=.12)
    h = bump(nt, b, noise(nt, co, 40, 4), .3, .004); bump(nt, b, noise(nt, co, 850, 1), .35, .0009, h); return m
def m_hair():
    m, nt, b = nodes("Hair"); L(nt, vcol(nt), b.inputs["Base Color"]); P(b, Roughness=.42, Specular_IOR_Level=.5, Anisotropic=.5); return m
def m_plain(name, col, rough=.5, metal=0., spec=.5, coat=0., grime=0., bs=0., bscale=60, var=.0, world=False):
    m, nt, b = nodes(name); P(b, Roughness=rough, Metallic=metal, Specular_IOR_Level=spec, Coat_Weight=coat, Coat_Roughness=.12); b.inputs["Base Color"].default_value = kit.rgb(col); co = coords(nt, world)
    if grime or var:
        c = mixc(nt, var, col, ramp(nt, noise(nt, co, 5, 6), [(.3, "#202020"), (.7, "#FFFFFF")]), "OVERLAY")
        if grime: c = mixc(nt, math_(nt, "MULTIPLY", ramp(nt, noise(nt, co, 11, 8, .7), [(.52, "#000000"), (.70, "#FFFFFF")]), grime), c, "#4A3E30")
        L(nt, c, b.inputs["Base Color"])
    if bs: bump(nt, b, noise(nt, co, bscale, 6), bs, .004)
    return m
def m_wood(name, c1, c2, axis="X", planks=0.):
    m, nt, b = nodes(name); co = coords(nt, scale={"X": (1.2, 14, 14), "Y": (14, 1.2, 14), "Z": (14, 14, 1.2)}[axis]); g = noise(nt, co, 3.4, 9, .65); c = ramp(nt, g, [(.32, c1), (.68, c2)]); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.62, Specular_IOR_Level=.3); bump(nt, b, g, .45, .004); return m
def m_card():
    m, nt, b = nodes("Card"); co = coords(nt); g = noise(nt, coords(nt, scale=(2, 2, 60)), 5, 2); w = noise(nt, co, 7, 6)
    c = mixc(nt, .22, "#BE8A52", ramp(nt, g, [(.35, "#5A3A1C"), (.65, "#FFFFFF")]), "OVERLAY"); c = mixc(nt, .30, c, ramp(nt, w, [(.35, "#6B4726"), (.7, "#F2D3A4")]), "OVERLAY"); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.9, Specular_IOR_Level=.12); bump(nt, b, g, .25, .003); return m
def m_slab():
    m, nt, b = nodes("Slab"); co = coords(nt, True); mp = N(nt, "ShaderNodeMapping", _Rotation=(0, 0, math.radians(31))); L(nt, co, mp.inputs[0])
    br = N(nt, "ShaderNodeTexBrick", offset=.5, _Scale=1., _Mortar_Size=.008, _Mortar_Smooth=.25, _Brick_Width=1.05, _Row_Height=.72, _Bias=0.); L(nt, mp.outputs[0], br.inputs["Vector"])
    for k, c in (("Color1", "#D3BE9C"), ("Color2", "#C2AC8A"), ("Mortar", "#7D6E58")): br.inputs[k].default_value = kit.rgb(c)
    c = mixc(nt, .26, br.outputs["Color"], ramp(nt, noise(nt, co, 1.9, 9, .62), [(.32, "#4A4A4A"), (.68, "#F0F0F0")]), "OVERLAY"); c = mixc(nt, .20, c, ramp(nt, noise(nt, co, 150, 2), [(.35, "#202020"), (.65, "#FFFFFF")]), "OVERLAY")
    st = ramp(nt, noise(nt, co, 3.3, 10, .72), [(.60, "#000000"), (.74, "#FFFFFF")]); c = mixc(nt, math_(nt, "MULTIPLY", st, .35), c, "#8A7355"); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.78, Specular_IOR_Level=.28)
    h = bump(nt, b, br.outputs["Fac"], -.6, .008); bump(nt, b, noise(nt, co, 90, 6), .25, .003, h); return m
def m_grass():
    m, nt, b = nodes("Grass"); co = coords(nt, True); c = ramp(nt, noise(nt, co, 1.1, 8, .7), [(.3, "#4C7A2A"), (.55, "#6F9E3A"), (.75, "#9DB455")]); c = mixc(nt, .45, c, ramp(nt, noise(nt, co, 60, 4), [(.35, "#101010"), (.65, "#FFFFFF")]), "OVERLAY"); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.95, Specular_IOR_Level=.1); bump(nt, b, noise(nt, co, 70, 5), .9, .03); return m
def m_stripes(name, c1, c2, period, axis="X", slant=0.):
    m, nt, b = nodes(name); s = N(nt, "ShaderNodeSeparateXYZ"); L(nt, coords(nt), s.inputs[0]); v = s.outputs[axis]
    if slant: v = math_(nt, "ADD", v, math_(nt, "MULTIPLY", s.outputs["Z" if axis == "X" else "X"], slant))
    w = math_(nt, "FRACT", math_(nt, "DIVIDE", v, period), 0); f = math_(nt, "GREATER_THAN", w, .5); c = mixc(nt, f, c1, c2); c = mixc(nt, math_(nt, "MULTIPLY", ramp(nt, noise(nt, coords(nt), 14, 9, .75), [(.60, "#000000"), (.70, "#FFFFFF")]), .6), c, "#6A5A48"); L(nt, c, b.inputs["Base Color"]); P(b, Roughness=.42, Coat_Weight=.2); return m
CAMO = ("#6F7348", "#47512E", "#8E805A", "#2E3322")
M = dict(skin=m_skin(), cloth=m_cloth("Cloth"), denim=m_cloth("Denim", weave=600, mott=.22), hair=m_hair(), camo=m_camo("Camo", CAMO), camoh=m_camo("CamoHelmet", CAMO, 9),
         olive=m_plain("Olive", "#4B5136", .82, bs=.35, bscale=500, var=.2, spec=.2), coyote=m_plain("Coyote", "#8E7650", .85, bs=.4, bscale=500, var=.25, spec=.2), black=m_plain("Black", "#1C1D1F", .45, var=.1), web=m_plain("Web", "#3A3F2A", .85, bs=.4, bscale=600, spec=.2), rubber=m_plain("Rubber", "#1A1A1B", .7, bs=.2, bscale=200), boot=m_plain("Boot", "#6E5638", .72, var=.3, bs=.4, bscale=260, spec=.3),
         shoe=m_plain("Shoe", "#F4C21B", .5, coat=.15, bs=.12, bscale=500), white=m_plain("White", "#F3F1EC", .5), tooth=m_plain("Tooth", "#F4EFE6", .25), patch=m_plain("Patch", "#D9B23C", .6))
m, nt, b = nodes("Eye"); L(nt, vcol(nt), b.inputs["Base Color"]); P(b, Roughness=.08, Coat_Weight=1., Coat_Roughness=.02, Specular_IOR_Level=.6); M["eye"] = m
# ---------------------------------------------------------------- meshes
def load(name, mat, par=None, loc=(0, 0, 0)):
    z = np.load(os.path.join(HERE, "mesh", name + ".npz")); v, f, c = z["v"], z["f"], z["c"]; me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3)); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.update(calc_edges=True)
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[c, np.ones(len(c))].astype("f4").ravel()); me.materials.append(M[mat] if isinstance(mat, str) else mat)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = loc
    if par: o.parent = par
    return o
def emp(loc, rz=0., par=None, rx=0., ry=0., s=1.):
    e = bpy.data.objects.new("E", None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); e.scale = (s, s, s); e.parent = par; return e
def box(c, h, mat, rz=0., bev=.01, par=None, rx=0., ry=0., name="Box"):
    me = bpy.data.meshes.new(name); hx, hy, hz_ = h; me.from_pydata([(x * hx, y * hy, z * hz_) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [], [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5)]); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = c; o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); me.materials.append(mat); o.parent = par
    if bev:
        bm = o.modifiers.new("b", "BEVEL"); bm.width = min(bev, min(h) * .9); bm.segments = 3; bm.limit_method = "ANGLE"
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    return o
def cyl(p, q, r, mat, par=None, r2=None, v=28):
    p, q = Vector(p), Vector(q); d = q - p; bm_ = bmesh.new(); bmesh.ops.create_cone(bm_, cap_ends=True, cap_tris=False, segments=v, radius1=r, radius2=r if r2 is None else r2, depth=d.length); me = bpy.data.meshes.new("Cone"); bm_.to_mesh(me); bm_.free(); o = bpy.data.objects.new("Cone", me); sc.collection.objects.link(o); o.location = (p + q) / 2; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); me.materials.append(mat); o.parent = par
    for f_ in o.data.polygons: f_.use_smooth = len(f_.vertices) == 4 or r2 is not None and len(f_.vertices) < 5
    return o
def rope(pts, r, mat, par=None):
    cu = bpy.data.curves.new("Rope", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_endpoint_u = True; s.order_u = 4; o = bpy.data.objects.new("Rope", cu); sc.collection.objects.link(o); cu.materials.append(mat); o.parent = par; return o
def label(body, loc, size, col, font="Anton-Regular", rz=0., par=None, rx=90, ex=.002, spacing=1.0, ry=0.):
    fp = font if os.path.isabs(font) else font; t = kit.text(body, font=fp, size=size, extrude=ex, loc=loc, material=m_plain("Lbl" + body[:4], col, .6), spacing=spacing); t.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); t.parent = par; return t
# ---------------------------------------------------------------- characters
kid = emp((.25, .02, 0), a.get("kr", -46., float)); KH = emp((0, -.012, 1.285), a.get("khz", -10., float), kid, rx=-7, s=1.13)
for n_, m_ in (("head", "skin"), ("hair", "hair"), ("cap", "hair"), ("brow", "hair"), ("eyes", "eye"), ("teeth", "tooth")): load("kid_" + n_, m_, KH)
for n_, m_ in (("shirt", "cloth"), ("shorts", "denim"), ("legs", "skin"), ("socks", "cloth"), ("sole", "white"), ("upper", "shoe"), ("lace", "white"), ("armR", "skin"), ("armL", "skin")): load("kid_" + n_, m_, kid)
sgt = emp((-.60, .16, 0), a.get("sr", 44., float)); SH = emp((0, -.012, 1.690), a.get("shz", 16., float), sgt, rx=9, s=1.04)
for n_, m_ in (("head", "skin"), ("brow", "hair"), ("stache", "hair"), ("cap", "hair"), ("eyes", "eye"), ("helmet", "camoh"), ("strap", "web")): load("sgt_" + n_, m_, SH)
for n_, m_ in (("jacket", "camo"), ("pants", "camo"), ("vest", "coyote"), ("radio", "black"), ("patch", "patch"), ("knee", "web"), ("belt", "web"), ("sole", "rubber"), ("upper", "boot"), ("lace", "web"), ("armL", "skin"), ("armR", "skin")): load("sgt_" + n_, m_, sgt)
cb = emp((-.165, -.245, 1.165), -42, sgt, rx=-28, ry=6); box((0, 0, .02), (.115, .004, .155), m_wood("Clip", "#8A5A30", "#B98350", "Z"), par=cb, bev=.003); box((0, -.006, .012), (.100, .0015, .132), M["white"], par=cb, bev=0); box((0, -.010, .163), (.035, .006, .014), m_plain("Chrome", "#C9CDD2", .2, 1.), par=cb, bev=.004)
for i in range(6): box((-.02 + .01 * (i % 2), -.009, .095 - i * .036), (.060, .0008, .0035), M["black"], par=cb, bev=0)
# ---------------------------------------------------------------- wagon + cardboard base (hero prop)
red = m_plain("WagonRed", "#D3161C", .28, coat=.6, var=.12, grime=.25); wag = emp((.655, -.60, 0), a.get("wr", 10., float), s=.84)
for s_ in (-1, 1): box((0, s_ * .225, .25), (.36, .010, .055), red, par=wag, bev=.006); box((s_ * .355, 0, .25), (.010, .225, .055), red, par=wag, bev=.006)
box((0, 0, .20), (.36, .23, .010), red, par=wag, bev=.004)
for x in (-.24, .24):
    cyl((x, -.25, .10), (x, .25, .10), .010, M["black"], wag)
    for s_ in (-1, 1):
        cyl((x, s_ * .245, .10), (x, s_ * .285, .10), .100, M["rubber"], wag, v=40); cyl((x, s_ * .283, .10), (x, s_ * .290, .10), .062, M["white"], wag, v=40); cyl((x, s_ * .288, .10), (x, s_ * .300, .10), .020, red, wag)
card = m_card(); tape = m_plain("Tape", "#D9C08A", .35, coat=.3); bx = emp((.0, 0, .21), 3, wag); W_, D_, H_ = .30, .195, .235
for s_ in (-1, 1): box((0, s_ * D_, H_), (W_, .005, H_), card, par=bx, bev=.002); box((s_ * W_, 0, H_), (.005, D_, H_), card, par=bx, bev=.002)
for (c_, h_, rx_, ry_) in (((0, -D_ - .062, 2 * H_ + .035), (W_, .075, .004), 32, 0), ((0, D_ + .05, 2 * H_ + .055), (W_, .075, .004), -48, 0), ((-W_ - .06, 0, 2 * H_ + .03), (.07, D_, .004), 0, -28), ((W_ + .05, 0, 2 * H_ + .05), (.07, D_, .004), 0, 45)): box(c_, h_, card, par=bx, rx=rx_, ry=ry_, bev=.002)
box((0, 0, .30), (W_ - .01, D_ - .01, .005), m_plain("Dark", "#2A1B0E", .95), par=bx, bev=0); box((.20, -D_ - .006, H_ - .02), (.024, .0015, H_ - .03), tape, par=bx, bev=0)
CF = "/usr/share/fonts/opentype/comic-neue/ComicNeue-Bold.otf"; CF = a.get("cfont", CF)
label("ARMY", (-.045, -D_ - .008, .355), .145, "#1E2A6B", CF, par=bx, ry=-4); label("BAZE", (-.035, -D_ - .008, .232), .145, "#C41E1E", CF, par=bx, ry=3); label("TOP SEKRIT", (-.04, -D_ - .008, .138), .052, "#1E2A6B", CF, par=bx, ry=-2)
cyl((-.12, -.02, .44), (-.34, -.10, .66), .036, card, bx); cyl((.17, .05, .30), (.19, .08, .98), .008, m_wood("Stick", "#7A5530", "#B08A5A", "Z"), bx)
fl = bpy.data.meshes.new("Flag"); g_ = 18; fv = [(-.30 * i / g_, .016 * math.sin(i * .75) * (i / g_), -.19 * j / 10 - .02 * math.sin(i * .5)) for i in range(g_ + 1) for j in range(11)]; fl.from_pydata(fv, [], [(i * 11 + j, i * 11 + j + 1, (i + 1) * 11 + j + 1, (i + 1) * 11 + j) for i in range(g_) for j in range(10)]); fo = bpy.data.objects.new("Flag", fl); sc.collection.objects.link(fo); fo.location = (.187, .075, .97); fo.parent = bx; fl.materials.append(m_cloth("FlagM", "#F5F1E6", 700)); [setattr(p_, "use_smooth", True) for p_ in fl.polygons]
label("HQ", (.045, .062, .868), .125, "#C41E1E", CF, par=bx, ex=.001)
hw = kid.matrix_world if False else Matrix.Translation(kid.location) @ kid.rotation_euler.to_matrix().to_4x4() @ Vector((.236, -.062, .640)); we = Matrix.Translation(wag.location) @ wag.rotation_euler.to_matrix().to_4x4() @ (Vector((-.37, 0, .215)) * .84); rm = m_plain("RopeM", "#CDB58A", .9, bs=.8, bscale=300)
rope([hw + Vector((0, 0, .05)), hw, hw + Vector((.0, -.03, -.12)), (hw + we) / 2 + Vector((-.02, -.02, -.13)), we + Vector((-.05, .0, -.01)), we], .0075, rm)
# ---------------------------------------------------------------- set
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.5, 0)); g1 = bpy.context.object; g1.scale = (16, 11, 1); g1.data.materials.append(m_slab())
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -.03)); bpy.context.object.data.materials.append(m_grass())
bagm = m_plain("Burlap", "#C2A574", .95, var=.45, bs=.9, bscale=420, spec=.1); bag = load("bag", bagm); bag.location = (0, 0, -9); rr = random.Random(3)
def bags(x0, y0, rz, n, rows):
    R = Matrix.Rotation(math.radians(rz), 4, "Z")
    for r_ in range(rows):
        for i in range(n - (r_ % 2 if r_ else 0)):
            o = bpy.data.objects.new("Bag", bag.data); sc.collection.objects.link(o); p = R @ Vector((i * .50 + (r_ % 2) * .25, rr.uniform(-.02, .02), .062 + r_ * .108)); o.location = Vector((x0, y0, 0)) + p; o.rotation_euler = (rr.uniform(-.05, .05), rr.uniform(-.05, .05), math.radians(rz) + rr.uniform(-.07, .07)); s_ = rr.uniform(.96, 1.05); o.scale = (s_, s_, s_ * rr.uniform(.95, 1.08))
bags(-1.75, 1.25, 0, 4, 9); bags(1.05, 2.1, -6, 5, 7)
grn = m_plain("Booth", "#5E6B3E", .68, var=.35, grime=.35, bs=.25, bscale=30); dkgrn = m_plain("BoothD", "#3C4728", .6, var=.3, grime=.3); conc = m_plain("Concrete", "#A9A59B", .9, var=.45, grime=.35, bs=.5, bscale=26, spec=.2)
bh = emp((-1.35, 3.0, 0), 14); box((0, 0, .12), (1.0, .8, .12), conc, par=bh); 
for i in range(9): box((-.80 + i * .20, -.62, 1.30), (.097, .022, 1.08), grn, par=bh, bev=.008)
for i in range(7): box((.92, -.55 + i * .20, 1.30), (.022, .097, 1.08), grn, par=bh, bev=.008)
box((0, .1, 1.3), (.88, .62, 1.05), dkgrn, par=bh); box((0, -.02, 2.46), (1.14, .98, .06), dkgrn, par=bh, bev=.02); box((0, -.02, 2.53), (1.05, .90, .03), conc, par=bh, bev=.02)
glass = m_plain("Glass", "#31506A", .06, spec=.8, coat=1.); box((.10, -.645, 1.62), (.46, .02, .34), M["white"], par=bh, bev=.01); box((.10, -.665, 1.62), (.41, .006, .29), glass, par=bh, bev=0); box((.10, -.672, 1.62), (.012, .008, .29), M["white"], par=bh, bev=0)
sg = emp((1.02, 1.95, 0), -7); 
for s_ in (-1, 1): cyl((s_ * .30, .03, 0), (s_ * .30, .03, 2.52), .028, m_plain("Galv", "#9AA0A4", .35, .8), sg)
box((0, 0, 2.18), (.44, .012, .33), m_plain("SignW", "#F2EFE6", .4, var=.08, grime=.15), par=sg, bev=.008); box((0, -.013, 2.40), (.425, .004, .095), m_plain("SignR", "#D3161C", .35), par=sg, bev=0); label("RESTRICTED", (0, -.020, 2.40), .150, "#FFFFFF", par=sg, spacing=1.05); label("REAL SOLDIERS", (0, -.016, 2.205), .145, "#17181A", par=sg); label("ONLY", (0, -.016, 1.985), .205, "#17181A", par=sg, spacing=1.1)
ylw = m_stripes("Hazard", "#F2B90F", "#1B1B1C", .16, "Z", 1.); st = m_stripes("Boom", "#D8141B", "#F5F3EE", .62, "X"); bp_ = emp((-1.12, 1.98, 0), 3); box((0, 0, .50), (.13, .13, .50), ylw, par=bp_, bev=.015); box((0, 0, 1.03), (.15, .15, .03), M["black"], par=bp_); boom = box((1.75, -.17, .94), (1.85, .022, .050), st, par=bp_, bev=.008); box((-.24, -.17, .94), (.14, .05, .10), conc, par=bp_, bev=.015); cyl((0, -.20, .94), (0, -.12, .94), .05, M["black"], bp_)
tan = m_plain("Tent", "#8C8A5C", .9, var=.3, bs=.3, bscale=14)
def tent(x, y, s, rz):
    me = bpy.data.meshes.new("Tent"); w, l, h = 1.7, 2.6, 2.3; me.from_pydata([(-w, -l, 0), (w, -l, 0), (w, -l, 1.3), (0, -l, h), (-w, -l, 1.3), (-w, l, 0), (w, l, 0), (w, l, 1.3), (0, l, h), (-w, l, 1.3)], [], [(0, 1, 2, 3, 4), (6, 5, 9, 8, 7), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)]); o = bpy.data.objects.new("Tent", me); sc.collection.objects.link(o); o.location = (x, y, 0); o.rotation_euler[2] = math.radians(rz); o.scale = (s, s, s); me.materials.append(tan); d = box((x, y, .9 * s), (.5 * s, .02, .9 * s), m_plain("TentD", "#2E2F22", .9), rz=rz); d.location = Vector((x, y, .9 * s)) + Matrix.Rotation(math.radians(rz), 3, "Z") @ Vector((0, -2.61 * s, 0))
tent(2.6, 11.5, 1.0, -18); tent(6.8, 13.5, 1.05, -12)
tw = emp((.75, 15.5, 0), 20); wd = m_wood("TowerW", "#6B4A2C", "#A47A4C", "Z")
for x in (-.9, .9):
    for y in (-.9, .9): cyl((x * 1.25, y * 1.25, 0), (x, y, 5.4), .09, wd, tw)
for z_ in (1.6, 3.4):
    for s_ in (-1, 1): cyl((-1.1, s_ * 1.1, z_ - .7), (1.1, s_ * 1.1, z_ + .7), .05, wd, tw)
box((0, 0, 4.7), (1.25, 1.25, .08), wd, par=tw); box((0, 0, 5.2), (1.18, 1.18, .42), grn, par=tw); cyl((0, 0, 6.5), (0, 0, 7.4), 1.95, dkgrn, tw, r2=.05, v=4)
for x in (-1.05, 1.05):
    for y in (-1.05, 1.05): cyl((x, y, 5.2), (x, y, 6.55), .06, wd, tw)
pine = m_plain("Pine", "#2F5A2C", .9, var=.5, bs=.9, bscale=9, spec=.1); bark = m_plain("Bark", "#5A4330", .95, bs=.8)
def tree(x, y, h, seed):
    """conifer: ~26 whorls of drooping, ragged branch fans"""
    r_ = random.Random(seed); v, f_ = [], []; layers = 26
    for k in range(layers):
        u = k / (layers - 1); z0 = h * (.10 + .86 * u); R_ = h * .21 * (1 - u) ** .8 + .10; n = max(9, int(20 * (1 - u) + 8)); tw_ = r_.uniform(0, 6.3)
        for i in range(n):
            an = tw_ + 2 * math.pi * (i + r_.uniform(-.3, .3)) / n; Lb = R_ * r_.uniform(.72, 1.12); wb = Lb * r_.uniform(.15, .22); d = Vector((math.cos(an), math.sin(an), 0)); sd_ = Vector((-d.y, d.x, 0)); o = len(v); dr = h * .030 * (1.2 - u)
            z_ = lambda q: z0 + h * .020 - dr * 2.0 * q ** 1.5
            for q, w_ in ((0, .25), (.30, 1.), (.42, .55), (.62, .92), (.72, .42), (.86, .50), (1.0, .0)):
                for sg_ in (-1, 0, 1): p_ = d * (Lb * q) + sd_ * (wb * w_ * sg_ * r_.uniform(.8, 1.2)); v.append((p_.x, p_.y, z_(q) - (abs(sg_) * wb * w_ * .45)))
            for q in range(6): f_ += [(o + q * 3 + s_, o + q * 3 + s_ + 1, o + q * 3 + s_ + 4, o + q * 3 + s_ + 3) for s_ in (0, 1)]
    me = bpy.data.meshes.new("Pine"); me.from_pydata(v, [], f_); o_ = bpy.data.objects.new("Pine", me); sc.collection.objects.link(o_); o_.location = (x, y, 0); me.materials.append(pine); cyl((x, y, 0), (x, y, h * .97), h * .016, bark, r2=.01)
for i, (x, y, h) in enumerate(((-3.6, 9.5, 7.6), (-2.2, 14, 9.2), (-5.4, 13, 10), (-.6, 21, 10.5), (3.6, 21, 11), (5.4, 18.5, 9.4), (8.4, 20, 11.5), (-3.8, 22, 12), (1.9, 25, 11), (10, 26, 12), (-8, 20, 12), (6.6, 27, 13))): tree(x, y, h, i)
hill = m_plain("Hill", "#6E8B5C", .95, var=.4, spec=.05, world=True); n = 60; hv = [(-110 + 220 * i / n, 70 + 60 * j / 10, (16 * math.sin(i * .21 + 1.3) + 9 * math.sin(i * .47) + 17) * math.sin(math.pi * min(1, j / 7.)) ** .8 * .62) for i in range(n + 1) for j in range(11)]; hm = bpy.data.meshes.new("Hill"); hm.from_pydata(hv, [], [(i * 11 + j, (i + 1) * 11 + j, (i + 1) * 11 + j + 1, i * 11 + j + 1) for i in range(n) for j in range(10)]); ho = bpy.data.objects.new("Hill", hm); sc.collection.objects.link(ho); hm.materials.append(hill); [setattr(p_, "use_smooth", True) for p_ in hm.polygons]
# small set dressing: cone, grass tufts along the slab edge, floodlight on the booth, ammo crate
org = m_plain("ConeO", "#F2600C", .45, var=.1, grime=.2); cn = emp((-.93, -.42, 0), 12); box((0, 0, .015), (.13, .13, .015), org, par=cn, bev=.008); cyl((0, 0, .03), (0, 0, .44), .095, org, cn, r2=.018); cyl((0, 0, .20), (0, 0, .30), .0615, M["white"], cn, r2=.042)
cr = emp((-.42, 1.62, 0), 9); cw = m_wood("Crate", "#5C5A32", "#7F7C4A"); [box((0, 0, .06 + i * .115), (.36, .20, .054), cw, par=cr, bev=.006) for i in range(4)]; [box((s_ * .30, -.205, .23), (.025, .010, .225), cw, par=cr, bev=.004) for s_ in (-1, 1)]; label("9MM BB", (0, -.206, .235), .085, "#E8E2C8", par=cr)
gm = m_plain("Tuft", "#5C8A2F", .9, var=.4, spec=.05); gv, gf = [], []; rg = random.Random(9)
for _ in range(2600):
    x, y = rg.uniform(-5.5, 6.5), 6.95 + abs(rg.gauss(0, .5)); h_ = rg.uniform(.05, .17); an = rg.uniform(0, 6.3); w_ = .009; o = len(gv); dx, dy = math.cos(an) * w_, math.sin(an) * w_; lx, ly = rg.uniform(-.05, .05), rg.uniform(-.05, .05); gv += [(x - dx, y - dy, -.03), (x + dx, y + dy, -.03), (x + lx, y + ly, h_)]; gf.append((o, o + 1, o + 2))
gme = bpy.data.meshes.new("Tufts"); gme.from_pydata(gv, [], gf); go = bpy.data.objects.new("Tufts", gme); sc.collection.objects.link(go); gme.materials.append(gm)
fl_ = emp((.72, -1.0, 2.36), 0, bh); box((0, 0, 0), (.13, .05, .08), M["black"], par=fl_, rx=-25); lm = m_plain("Lamp", "#FFF6DC", .2); box((0, -.052, -.024), (.11, .006, .062), lm, par=fl_, rx=-25, bev=0)
# ---------------------------------------------------------------- motion (gentle: push-in, head shake, nods, flag)
F_ = a.frames
def rk(o, ax, keys): kit.key(o, "rotation_euler", [(f_, math.radians(v)) for f_, v in keys], ease="in_out", index=ax)
s0 = math.degrees(SH.rotation_euler[2]); rk(SH, 2, [(1, s0), (24, s0), (32, s0 - 13), (41, s0 + 9), (50, s0 - 10), (59, s0 + 5), (68, s0), (F_, s0 + 1)]); rk(SH, 0, [(1, 6), (24, 9), (F_, 10)])
k0 = math.degrees(KH.rotation_euler[0]); rk(KH, 0, [(1, k0 - 2), (40, k0), (58, k0 + 1), (74, k0 + 8), (F_, k0 + 9)]); s1 = math.degrees(sgt.rotation_euler[2]); rk(sgt, 2, [(1, s1 - 1.5), (34, s1 + 1), (F_, s1)])
# ---------------------------------------------------------------- light, camera, finish
sb.sky_world(horizon="#CFE6F8", zenith="#3F8FDE", clouds=True, cloud_shade="#D5E2F0", cloud_cover=.50, strength=a.get("sky", .95, float))
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = a.get("sun", 3.6, float); sd.color = (1., .925, .80); sd.angle = math.radians(.8); so = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(so); so.rotation_euler = Vector((-2.9, -3.9, 5.2)).to_track_quat("Z", "Y").to_euler()
if hasattr(sd, "use_shadow_jitter"): sd.use_shadow_jitter = False
if FLAG == "1":
    ee = sc.eevee; ee.use_raytracing = True
    for k_, v_ in (("ray_tracing_method", "SCREEN"), ("use_fast_gi", True), ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_distance", 0.), ("fast_gi_ray_count", 2), ("fast_gi_step_count", 8), ("fast_gi_resolution", "2")):
        try: setattr(ee, k_, v_)
        except Exception as ex: print("KIT note:", k_, ex)
CAMS = {"main": ((.10, -3.10, 1.46), (.04, 0, 1.095), 31), "kid": ((-.12, -1.0, 1.42), (.22, 0, 1.24), 50), "sgt": ((-.15, -1.1, 1.72), (-.56, .15, 1.60), 50), "front": ((0, -3.4, 1.1), (0, 0, .95), 40)}
cl, ca, ln_ = CAMS[view]; cam = kit.camera(cl, look_at=ca, lens=ln_)
if view == "main": kit.key(cam, "location", [(1, (cl[0] - .05, cl[1] - .10, cl[2] + .02)), (F_, (cl[0] + .05, cl[1] + .10, cl[2] - .02))], ease="in_out")
sb.finish(bloom=.10, vignette=0, grain=0, haze=.22, haze_color="#C9E0F5", haze_start=9, haze_depth=60)
