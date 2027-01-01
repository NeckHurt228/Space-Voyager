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
def skin(img, tint="#FFFFFF", sat=1.05, val=1., rough=.46, spec=.35, blush="#FF8A78", edge=("#D9583A", .45), beard=None, pore=.05):
    """smooth skin: the photo texture, a warm edge and a soft sheen"""
    m, nt, b = nodes("Skin"); c = tex(nt, img).outputs[0]; h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val; nt.links.new(c, h.inputs["Color"]); c = mix(nt, 1., h.outputs[0], tint, "MULTIPLY"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; c = mix(nt, rng(nt, lw.outputs["Facing"], .2, 1., 0, edge[1]), c, edge[0], "SOFT_LIGHT"); at = lambda n: (lambda q: (setattr(q, "attribute_name", n), q.outputs["Fac"])[1])(nt.nodes.new("ShaderNodeAttribute")); bl = nt.nodes.new("ShaderNodeAttribute"); bl.attribute_name = "blush"; c = mix(nt, bl.outputs["Fac"], c, mix(nt, 1., c, blush, "MULTIPLY"))
    if beard:      # a grown man: darker folds, lighter ridges, stubble that breaks up into dots
        c = mix(nt, rng(nt, at("fold"), 0, 1, 0, .85), c, mix(nt, 1., c, "#7E4A38", "MULTIPLY")); c = mix(nt, rng(nt, at("ridge"), 0, 1, 0, .30), c, "#E8B48A", "SOFT_LIGHT"); dots = rng(nt, noise(nt, rest(nt), 620, 1), .38, .62, .45, 1.); m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; nt.links.new(at("stubble"), m2.inputs[0]); nt.links.new(dots, m2.inputs[1]); c = mix(nt, rng(nt, m2.outputs[0], 0, 1, 0, .62), c, beard)
    nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=rough, Specular_IOR_Level=spec); bump(nt, b, noise(nt, rest(nt), 260, 2), pore, .001); return m
def cutout(img, tint=None, rough=.5, lo=.35, gain=1., name="Hair"):
    m, nt, b = nodes(name); t = tex(nt, img); c = t.outputs[0]
    if tint: c = mix(nt, 1., c, tint, "MULTIPLY"); h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value = gain; nt.links.new(c, h.inputs["Color"]); c = h.outputs[0]
    nt.links.new(c, b.inputs["Base Color"]); g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = lo; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Alpha"]); setp(b, Roughness=rough, Specular_IOR_Level=.4); return m
def short_hair(img):
    """clipped hair: dark brown-black, matte, with fine speckle"""
    m, nt, b = nodes("Clipped"); t = tex(nt, img); g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .3; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Alpha"]); nt.links.new(mix(nt, rng(nt, noise(nt, rest(nt), 420, 2), .35, .7), "#140D09", "#3A281D"), b.inputs["Base Color"]); setp(b, Roughness=.95, Specular_IOR_Level=.05); return m
def bristle(a_, b_):
    """thick brows: dark with lighter single hairs along the brow"""
    m, nt, b = nodes("Bristle"); uv = nt.nodes.new("ShaderNodeUVMap"); n = noise(nt, uv.outputs[0], 1., 2., .6, (26, 120, 1)); nt.links.new(mix(nt, rng(nt, n, .42, .72), a_, b_), b.inputs["Base Color"]); bump(nt, b, n, .5, .0015); setp(b, Roughness=.8, Specular_IOR_Level=.12); return m
def plaincut(img, col, lo):
    """one flat colour, cut to the shape of the picture (brows, lashes)"""
    m, nt, b = nodes("Brow"); t = tex(nt, img); g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = lo; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Alpha"]); b.inputs["Base Color"].default_value = kit.rgb(col); setp(b, Roughness=.75, Specular_IOR_Level=.2); return m
def teeth():
    """clean warm white, lit a little from inside so they never go blue in the shade of the lips"""
    m = cutout("teeth_teeth_base.png", "#FFF0DC", .35, .2, 1.25, name="Teeth"); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22; return m
def flat(name, col, rough=.75, spec=.15): return plain(name, col, rough, spec)
def tooth(col="#F7EFE2", glow=.16):
    """solid teeth: one clean warm white, a little light of their own so they never go blue in the shade of the lips"""
    m = plain("Teeth", col, .28, .45); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = kit.rgb("#F7E9D6"); nt = m.node_tree; a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "inner"      # the side teeth sink into the dark of the mouth
    nt.links.new(mix(nt, a.outputs["Fac"], col, "#A98873"), b.inputs["Base Color"]); nt.links.new(rng(nt, a.outputs["Fac"], 0, 1., glow, glow * .35), b.inputs["Emission Strength"]); return m
def gums(pos, faces): r = comp(pos, faces); n = np.bincount(r); big = int(n.argmax()); return [1 if r[f[0]] == big else 0 for f in faces]
def hairm(col, tip, rough=.42):
    """locks: dark at the root, lighter at the tip, fine strands along the lock"""
    m, nt, b = nodes("HairLock"); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "shade"; uv = nt.nodes.new("ShaderNodeUVMap"); st = noise(nt, uv.outputs[0], 1., 2., .6, (6, .5, 1)); f = nt.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY_ADD"; nt.links.new(st, f.inputs[0]); f.inputs[1].default_value = .55; nt.links.new(rng(nt, a.outputs["Fac"], .35, 1.15, -.28, .62), f.inputs[2]); nt.links.new(mix(nt, f.outputs[0], col, tip), b.inputs["Base Color"]); setp(b, Roughness=.62, Specular_IOR_Level=.22); return m
def folds(nt, b, co, k=1., weave=True, prev=None):
    """soft folds: a stretched, warped noise, then fine fabric grain"""
    n = bump(nt, b, noise(nt, co, 7.5, 2.2, .5, (1.5, 1.5, .8)), .55 * k, .05, prev); n = bump(nt, b, noise(nt, co, 17, 3, .55, (1, 1, .55)), .35 * k, .015, n); return bump(nt, b, noise(nt, co, 620, 1), .14, .001, n) if weave else n
TEE = "#C21D24"      # the shirt; a scene with a stronger sun sets a deeper red before it builds the boy
def tee(col, stripe="#F6F3EC", z=(0, 0), trim=None):
    m, nt, b = nodes("Tee"); co = rest(nt); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(co, s.inputs[0]); c = kit.rgb(col)
    if stripe:
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; nt.links.new(rng(nt, s.outputs[2], z[0] - .001, z[0] + .001), a.inputs[0]); nt.links.new(rng(nt, s.outputs[2], z[1] - .001, z[1] + .001, 1, 0), a.inputs[1]); ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(s.outputs[0], ab.inputs[0]); a2 = nt.nodes.new("ShaderNodeMath"); a2.name = "Stripe"; a2.operation = "MULTIPLY"; nt.links.new(a.outputs[0], a2.inputs[0]); nt.links.new(rng(nt, ab.outputs[0], .158, .160, 1, 0), a2.inputs[1]); c = mix(nt, a2.outputs[0], col, stripe)     # chest only, not the sleeves
    c = mix(nt, .10, c, rng(nt, noise(nt, co, 8), .3, .7), "OVERLAY"); at = lambda n: (lambda q: (setattr(q, "attribute_name", n), q.outputs["Fac"])[1])(nt.nodes.new("ShaderNodeAttribute")); band = lambda d, x, w_: rng(nt, (lambda q: (nt.links.new(d, q.inputs[0]), q.inputs[1].__setattr__("default_value", x), setattr(q.inputs[2], "default_value", w_), setattr(q, "operation", "COMPARE"), q.outputs[0])[-1])(nt.nodes.new("ShaderNodeMath")), 0, 1)
    dn, ds, dh = at("dneck"), at("dsleeve"), at("dhem"); c = mix(nt, rng(nt, dn, .0165, .0175, .30, 0), c, "#5E0A10"); c = mix(nt, band(dn, .0185, .0011), c, "#7A0E15")      # collar band and its seam
    for d_, x_ in ((ds, .0175), (dh, .0185)): c = mix(nt, band(d_, x_, .0009), c, "#A8161E")      # stitched hems
    nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.84, Specular_IOR_Level=.22, Sheen_Weight=.18, Sheen_Roughness=.5); folds(nt, b, co, .30, False); return m
def plain(name, col, rough=.6, spec=.4, fold=0., coat=0.):
    m, nt, b = nodes(name); b.inputs["Base Color"].default_value = kit.rgb(col); setp(b, Roughness=rough, Specular_IOR_Level=spec, Coat_Weight=coat)
    if fold: folds(nt, b, rest(nt), fold)
    return m
def cordura(name, col):
    """nylon plate-carrier cloth: a coarse weave you can see, worn a little lighter in places, no pixel noise"""
    m, nt, b = nodes(name); g = nt.nodes.new("ShaderNodeTexCoord"); co = g.outputs["Object"]; c = mix(nt, rng(nt, noise(nt, co, 9, 3), .35, .7, 0, .55), col, "#B79C6E"); c = mix(nt, rng(nt, noise(nt, co, 26, 2), .55, .75, 0, .35), c, "#6E5835"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.86, Specular_IOR_Level=.18, Sheen_Weight=.1)
    w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = "Z"; w.inputs["Scale"].default_value = 28; nt.links.new(co, w.inputs[0]); bump(nt, b, w.outputs["Fac"], .10, .002); return m
def denim(img, nm, col, k=.9):
    m, nt, b = nodes("Denim"); t = tex(nt, img); c = mix(nt, 1., t.outputs[0], col, "MULTIPLY"); nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.85, Specular_IOR_Level=.22, Sheen_Weight=.12); nmap(nt, b, nm, k); return m
def camo(cols, s=9., dye=None, nm=None, k=1.):
    """four-colour camouflage that sticks to the cloth, over the seams and folds of the real garment"""
    m, nt, b = nodes("Camo"); co = rest(nt); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 1.45); nt.links.new(co, mp.inputs[0]); c = kit.rgb(cols[0])
    for i, (col, th, q) in enumerate(((cols[1], .52, 1.), (cols[2], .57, 1.25), (cols[3], .615, 1.7))):
        o = nt.nodes.new("ShaderNodeMapping"); o.inputs["Location"].default_value = (i * 7.3, i * 3.1, i * 5.7); nt.links.new(mp.outputs[0], o.inputs[0]); c = mix(nt, rng(nt, noise(nt, o.outputs[0], s * q, 3.2, .52), th, th + .01), c, col)
    if dye: t = tex(nt, dye, True); c = mix(nt, .85, c, rng(nt, t.outputs[0], .35, .92, .30, 1.0), "MULTIPLY")
    nt.links.new(c, b.inputs["Base Color"]); setp(b, Roughness=.88, Specular_IOR_Level=.2, Sheen_Weight=.12); p = nmap(nt, b, nm, k) if nm else None; folds(nt, b, co, .45, True, p); return m
def eyes(col, sat=1., val=1.):
    """eyeball and iris; the clear shell over them is cut away by the picture's own transparency"""
    m, nt, b = nodes("Eyes"); t = tex(nt, f"eyes_{col}.png"); gm = nt.nodes.new("ShaderNodeGamma"); gm.inputs[1].default_value = 1.55; hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val; nt.links.new(t.outputs[0], hs.inputs["Color"]); nt.links.new(hs.outputs[0], gm.inputs[0]); nt.links.new(mix(nt, 1., gm.outputs[0], (2.1, 1.98, 1.85, 1), "MULTIPLY"), b.inputs["Base Color"]); g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .5; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs["Alpha"]); setp(b, Roughness=.07, Specular_IOR_Level=.55); return m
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
    V = mh.shape({"head/head-round": .35, "head/head-scale-horiz-incr": .30, "head/head-scale-vert-incr": .28, "head/head-scale-depth-incr": .30, "nose/nose-scale-vert-decr": .25, "nose/nose-point-up": .35, **sym({("eyes", "eye-scale-incr"): .85, ("cheek", "cheek-volume-incr"): .35})}, sex="male", age=.235, muscle=.45, weight=.52, prop=.75, race=dict(caucasian=1.))
    def cloth(pos, faces): r = comp(pos, faces); z = {k: pos[r == k][:, 2].mean() for k in np.unique(r)}; top = max(z, key=z.get); return [0 if r[f[0]] == top else 1 for f in faces]
    def shoe(pos, faces): return [2 if pos[list(f), 2].min() > .085 else (0 if np.median(pos[list(f), 2]) > .031 else 1) for f in faces]
    b = mh.bw(V); z0 = b[:13380, 2].min(); H = b[:13380, 2].max() - z0; T = "outfit_male_casualsuit04"
    mats = {T: ([tee(TEE, z=(H * .690, H * .728)), denim(T + "_dye.jpg", T + "_normal.jpg", "#3D5F96")], cloth), "shoes_shoes05": ([plain("Shoe", "#F4C21B", .45, coat=.15), plain("Sole", "#F3F1EC", .5), plain("Sock", "#F3F1EC", .85, .2)], shoe),
            "hair_short02": cutout("hair_short02_dye.png", "#6B3F1F", .45, .3, 1.35), "eyebrows_eyebrow001": flat("Brow", "#4E2E15"), "eyelashes_eyelashes01": flat("Lash", "#24150C"), "eyes_high-poly": eyes("blue"), "teeth_teeth_base": ([tooth(), plain("Gum", "#B9545A", .4)], gums), "tongue_tongue01": plain("Tongue", "#C9525A", .35)}
    SOL = {"eyebrows_eyebrow001": dict(img="eyebrows_eyebrow001.png", r=5, th=.35), "eyelashes_eyelashes01": dict(img="eyelashes_eyelashes01.png", r=8, th=.24, lift=.0005, upper=True)}
    return Human("kid", V, skin("skin_young_caucasian_male.jpg", "#FFF1E6"), list(mats), mats, parent, scale, face_gain=.86, solid=SOL)
def sgt(parent, scale=.95):
    """the guard: big, square-jawed, camo field jacket and trousers, desert boots"""
    V = mh.shape({"head/head-square": 1., "head/head-scale-horiz-incr": .18, "chin/chin-width-incr": 1., "chin/chin-prominent-incr": .75, "chin/chin-height-incr": .30, "chin/chin-jaw-drop-incr": .30, "chin/chin-bones-incr": .6, "chin/chin-cleft-incr": .7, "nose/nose-scale-horiz-incr": .55, "nose/nose-hump-incr": .35, "nose/nose-volume-incr": .30, "eyebrows/eyebrows-trans-down": .20, "eyebrows/eyebrows-trans-forward": .55, "mouth/mouth-laugh-lines-in": .5, "neck/neck-scale-horiz-incr": .70, **sym({("cheek", "cheek-bones-incr"): .8, ("eyes", "eye-scale-incr"): .95, ("eyes", "eye-bag-incr"): .3})}, sex="male", age=.60, muscle=.92, weight=.62, height=.62, prop=.9, race=dict(caucasian=.45, african=.55))
    T = "outfit_male_casualsuit05"
    def cloth(pos, faces):
        r = comp(pos, faces); ks = np.unique(r); z = {k: pos[r == k][:, 2].mean() for k in ks}; w = {k: np.ptp(pos[r == k][:, 0]) for k in ks}; low = min(z, key=z.get); jk = max(w, key=w.get); return [0 if r[f[0]] == jk else (1 if r[f[0]] == low else 2) for f in faces]
    def boot(pos, faces): return [0 if pos[list(f), 2].mean() > .03 else 1 for f in faces]
    cm = lambda: camo(CAMO, 9., T + "_dye.jpg", T + "_normal.jpg", 1.)
    mats = {T: ([cm(), cm(), plain("Under", "#4B5136", .85, .2, .5)], cloth), "shoes_shoes03": ([plain("Boot", "#8A6B43", .7, .3, .4), plain("BootSole", "#2A2622", .7)], boot), "hair_short04": short_hair("hair_short04_dye.png"), "eyebrows_eyebrow009": bristle("#120B07", "#45301F"), "eyelashes_eyelashes01": flat("Lash", "#120C08"), "eyes_high-poly": eyes("brownlight", 1.25, 1.05), "teeth_teeth_base": ([tooth("#D9CBB4", .04), plain("Gum", "#B9545A", .4)], gums), "tongue_tongue01": plain("Tongue", "#C9525A", .35)}
    SOL = {"eyebrows_eyebrow009": dict(img="eyebrows_eyebrow009.png", r=8, th=.17, lift=.0055), "eyelashes_eyelashes01": dict(img="eyelashes_eyelashes01.png", r=8, th=.24, lift=.0005, upper=True)}
    return Human("sgt", V, skin("skin_middleage_african_male.jpg", "#FFF0D6", .82, 1.92, .50, .36, "#F2A08C", edge=("#C98A5E", .30), beard="#2A1D17", pore=.16), list(mats), mats, parent, scale, face_gain=1.2, solid=SOL)
