"""cast.py: the two original characters of the army-base story, built on human.py"""
import os, math, numpy as np, bpy, mh, human as hu
from human import Human, P, REST, HAND, TX
import blender_kit as kit
def nodes(name): m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
def tex(nt, img, data=False):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TX, img), check_existing=True)
    if data: t.image.colorspace_settings.name = "Non-Color"
    return t
def mix(nt, f, a, b, mode="MIX"):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = mode
    for s, v in ((m.inputs[0], f), (m.inputs[6], a), (m.inputs[7], b)):
        if hasattr(v, "is_linked"): nt.links.new(v, s)
        else: s.default_value = kit.rgb(v) if isinstance(v, str) else v
    return m.outputs[2]
def rng(nt, v, a, b, c=0., d=1.):
    m = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(v, m.inputs[0]); [setattr(m.inputs[i + 1], "default_value", x) for i, x in enumerate((a, b, c, d))]; return m.outputs[0]
def rest(nt): n = nt.nodes.new("ShaderNodeAttribute"); n.attribute_name = "rest"; return n.outputs["Vector"]
def noise(nt, co, s, d=3., r=.55, scale=None):
    if scale: mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; nt.links.new(co, mp.inputs[0]); co = mp.outputs[0]
    n = nt.nodes.new("ShaderNodeTexNoise"); nt.links.new(co, n.inputs["Vector"]); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; n.inputs["Roughness"].default_value = r; return n.outputs["Fac"]
def bump(nt, b, h, k, dist, prev=None):
    n = nt.nodes.new("ShaderNodeBump"); n.inputs["Strength"].default_value = k; n.inputs["Distance"].default_value = dist; nt.links.new(h, n.inputs["Height"])
    if prev is not None: nt.links.new(prev, n.inputs["Normal"])
    nt.links.new(n.outputs[0], b.inputs["Normal"]); return n.outputs[0]
def nmap(nt, b, img, k=1.): n = nt.nodes.new("ShaderNodeNormalMap"); n.inputs[0].default_value = k; nt.links.new(tex(nt, img, True).outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], b.inputs["Normal"]); return n.outputs[0]
def setp(b, **k): [setattr(b.inputs[n.replace("_", " ")], "default_value", v) for n, v in k.items()]
def skin(img, tint="#FFFFFF", sat=1.05, val=1., rough=.46, spec=.35):
    """smooth skin: the photo texture, a warm edge and a soft sheen"""
    m, nt, b = nodes("Skin"); c = tex(nt, img).outputs[0]; h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val; nt.links.new(c, h.inputs["Color"]); c = mix(nt, 1., h.outputs[0], tint, "MULTIPLY"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; c = mix(nt, rng(nt, lw.outputs["Facing"], .2, 1., 0, .45), c, "#D9583A", "SOFT_LIGHT"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=rough, Specular_IOR_Level=spec); return m
def cutout(img, tint=None, rough=.5, lo=.35, gain=1., name="Hair"):
    m, nt, b = nodes(name); t = tex(nt, img); c = t.outputs[0]
    if tint: c = mix(nt, 1., c, tint, "MULTIPLY"); h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value = gain; nt.links.new(c, h.inputs["Color"]); c = h.outputs[0]
    nt.links.new(c, b.inputs["Base Color"]); g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = lo; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Alpha"]); setp(b, Roughness=rough, Specular_IOR_Level=.4); return m
def plaincut(img, col, lo):
    """one flat colour, cut to the shape of the picture (brows, lashes)"""
    m, nt, b = nodes("Brow"); t = tex(nt, img); g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = lo; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Alpha"]); b.inputs["Base Color"].default_value = kit.rgb(col); setp(b, Roughness=.75, Specular_IOR_Level=.2); return m
def teeth():
    """clean warm white, lit a little from inside so they never go blue in the shade of the lips"""
    m = cutout("teeth_teeth_base.png", "#FFF0DC", .35, .2, 1.25, name="Teeth"); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22; return m
def folds(nt, b, co, k=1., weave=True, prev=None):
    """soft folds: a stretched, warped noise, then fine fabric grain"""
    n = bump(nt, b, noise(nt, co, 7.5, 2.2, .5, (1.5, 1.5, .8)), .55 * k, .05, prev); n = bump(nt, b, noise(nt, co, 17, 3, .55, (1, 1, .55)), .35 * k, .015, n); return bump(nt, b, noise(nt, co, 620, 1), .14, .001, n) if weave else n
def tee(col, stripe="#F6F3EC", z=(0, 0), trim=None):
    m, nt, b = nodes("Tee"); co = rest(nt); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(co, s.inputs[0]); c = kit.rgb(col)
    if stripe:
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; nt.links.new(rng(nt, s.outputs[2], z[0] - .001, z[0] + .001), a.inputs[0]); nt.links.new(rng(nt, s.outputs[2], z[1] - .001, z[1] + .001, 1, 0), a.inputs[1]); ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(s.outputs[0], ab.inputs[0]); a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; nt.links.new(a.outputs[0], a2.inputs[0]); nt.links.new(rng(nt, ab.outputs[0], .158, .160, 1, 0), a2.inputs[1]); c = mix(nt, a2.outputs[0], col, stripe)     # chest only, not the sleeves
    c = mix(nt, .10, c, rng(nt, noise(nt, co, 8), .3, .7), "OVERLAY"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.82, Specular_IOR_Level=.25, Sheen_Weight=.15, Sheen_Roughness=.5); folds(nt, b, co); return m
def plain(name, col, rough=.6, spec=.4, fold=0., coat=0.):
    m, nt, b = nodes(name); b.inputs["Base Color"].default_value = kit.rgb(col); setp(b, Roughness=rough, Specular_IOR_Level=spec, Coat_Weight=coat)
    if fold: folds(nt, b, rest(nt), fold)
    return m
def denim(img, nm, col, k=.9):
    m, nt, b = nodes("Denim"); t = tex(nt, img); c = mix(nt, 1., t.outputs[0], col, "MULTIPLY"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.85, Specular_IOR_Level=.22, Sheen_Weight=.12); nmap(nt, b, nm, k); return m
def camo(cols, s=9., dye=None, nm=None, k=1.):
    """four-colour camouflage that sticks to the cloth, over the seams and folds of the real garment"""
    m, nt, b = nodes("Camo"); co = rest(nt); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 1.45); nt.links.new(co, mp.inputs[0]); c = kit.rgb(cols[0])
    for i, (col, th, q) in enumerate(((cols[1], .52, 1.), (cols[2], .57, 1.25), (cols[3], .615, 1.7))):
        o = nt.nodes.new("ShaderNodeMapping"); o.inputs["Location"].default_value = (i * 7.3, i * 3.1, i * 5.7); nt.links.new(mp.outputs[0], o.inputs[0]); c = mix(nt, rng(nt, noise(nt, o.outputs[0], s * q, 3.2, .52), th, th + .01), c, col)
    if dye: t = tex(nt, dye, True); c = mix(nt, .85, c, rng(nt, t.outputs[0], .35, .92, .30, 1.0), "MULTIPLY")
    nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.88, Specular_IOR_Level=.2, Sheen_Weight=.12); p = nmap(nt, b, nm, k) if nm else None; folds(nt, b, co, .45, True, p); return m
def eyes(col):
    """eyeball and iris; the clear shell over them is cut away by the picture's own transparency"""
    m, nt, b = nodes("Eyes"); t = tex(nt, f"eyes_{col}.png"); gm = nt.nodes.new("ShaderNodeGamma"); gm.inputs[1].default_value = 1.55; nt.links.new(t.outputs[0], gm.inputs[0]); nt.links.new(mix(nt, 1., gm.outputs[0], (2.1, 1.98, 1.85, 1), "MULTIPLY"), b.inputs["Base Color"]); g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .5; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Alpha"]); setp(b, Roughness=.16, Specular_IOR_Level=.22); return m
def comp(pos, faces):
    """which separate piece of cloth each vertex belongs to"""
    par = list(range(len(pos)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for q in faces:
        for v in q[1:]: par[f(v)] = f(q[0])
    r = np.array([f(i) for i in range(len(pos))]); return r
CAMO = ("#6F7348", "#47512E", "#8E805A", "#2E3322")
def sym(names): return {f"{d}/{s}-{n}": k for (d, n), k in names.items() for s in "lr"}
def kid(parent, scale=1.036):
    """the boy: about 11, red T-shirt with a white stripe, jeans, yellow trainers"""
    V = mh.shape({"head/head-round": .35, "head/head-scale-horiz-incr": .22, "head/head-scale-vert-incr": .22, "head/head-scale-depth-incr": .22, "nose/nose-scale-vert-decr": .25, "nose/nose-point-up": .35, **sym({("eyes", "eye-scale-incr"): .55, ("cheek", "cheek-volume-incr"): .35})}, sex="male", age=.235, muscle=.45, weight=.52, prop=.75, race=dict(caucasian=1.))
    def cloth(pos, faces): r = comp(pos, faces); z = {k: pos[r == k][:, 2].mean() for k in np.unique(r)}; top = max(z, key=z.get); return [0 if r[f[0]] == top else 1 for f in faces]
    def shoe(pos, faces): return [2 if pos[list(f), 2].min() > .085 else (0 if np.median(pos[list(f), 2]) > .031 else 1) for f in faces]
    b = mh.bw(V); z0 = b[:13380, 2].min(); H = b[:13380, 2].max() - z0; T = "outfit_male_casualsuit04"
    mats = {T: ([tee("#D8232A", z=(H * .690, H * .728)), denim(T + "_dye.jpg", T + "_normal.jpg", "#3D5F96")], cloth), "shoes_shoes05": ([plain("Shoe", "#F4C21B", .45, coat=.15), plain("Sole", "#F3F1EC", .5), plain("Sock", "#F3F1EC", .85, .2)], shoe),
            "hair_short02": cutout("hair_short02_dye.png", "#6B3F1F", .45, .3, 1.35), "eyebrows_eyebrow001": plaincut("eyebrows_eyebrow001.png", "#5A3619", .42), "eyelashes_eyelashes01": plaincut("eyelashes_eyelashes01.png", "#3A2416", .72), "eyes_high-poly": eyes("blue"), "teeth_teeth_base": teeth(), "tongue_tongue01": plain("Tongue", "#C9525A", .35)}
    return Human("kid", V, skin("skin_young_caucasian_male.jpg", "#FFF1E6"), list(mats), mats, parent, scale, face_gain=.86)
def sgt(parent, scale=.95):
    """the guard: big, square-jawed, camo field jacket and trousers, desert boots"""
    V = mh.shape({"head/head-square": .75, "chin/chin-width-incr": .55, "chin/chin-prominent-incr": .5, "chin/chin-jaw-drop-incr": .25, "nose/nose-scale-horiz-incr": .3, "eyebrows/eyebrows-trans-down": .35, "neck/neck-scale-horiz-incr": .45, **sym({("cheek", "cheek-bones-incr"): .4, ("eyes", "eye-scale-incr"): .25})}, sex="male", age=.60, muscle=.92, weight=.62, height=.62, prop=.9, race=dict(caucasian=.45, african=.55))
    T = "outfit_male_casualsuit05"
    def cloth(pos, faces):
        r = comp(pos, faces); ks = np.unique(r); z = {k: pos[r == k][:, 2].mean() for k in ks}; w = {k: np.ptp(pos[r == k][:, 0]) for k in ks}; low = min(z, key=z.get); jk = max(w, key=w.get); return [0 if r[f[0]] == jk else (1 if r[f[0]] == low else 2) for f in faces]
    def boot(pos, faces): return [0 if pos[list(f), 2].mean() > .03 else 1 for f in faces]
    cm = lambda: camo(CAMO, 9., T + "_dye.jpg", T + "_normal.jpg", 1.)
    mats = {T: ([cm(), cm(), plain("Under", "#4B5136", .85, .2, .5)], cloth), "shoes_shoes03": ([plain("Boot", "#8A6B43", .7, .3, .4), plain("BootSole", "#2A2622", .7)], boot), "hair_short04": cutout("hair_short04_dye.png", "#17130F", .6, .3), "eyebrows_eyebrow001": plaincut("eyebrows_eyebrow001.png", "#1B120C", .22), "eyelashes_eyelashes01": plaincut("eyelashes_eyelashes01.png", "#1B120C", .72), "eyes_high-poly": eyes("brown"), "teeth_teeth_base": teeth(), "tongue_tongue01": plain("Tongue", "#C9525A", .35)}
    return Human("sgt", V, skin("skin_middleage_african_male.jpg", "#FFE6D0", 1.05, 1.55, .52, .28), list(mats), mats, parent, scale)
