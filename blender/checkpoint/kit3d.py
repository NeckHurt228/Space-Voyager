"""kit3d.py: the few helpers every scene needs inside Blender: orders from outside, a clean start, colours, lettering, camera, keyframes, sky, haze and glow.
Our own code, needs nothing but Blender 5 and the fonts in ../fonts. Scenes use it as  `import kit3d as kit`.

The orders come after "--" on the command line (scripts/run_scene.py passes them on):
  --frames 120 --fps 30 --size 1080x1920 --samples 1 --arg name=value (as often as you like; read with a.get("name", default))"""
import argparse, math, os, random, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = next((p for p in (os.environ.get("KITFONTS", ""), os.path.join(HERE, "..", "fonts"), os.path.join(HERE, "fonts")) if p and os.path.isdir(p)), HERE)
SEED = 11


# ---------------------------------------------------------------- orders from outside
class Orders:
    """a.frames, a.fps, a.size, a.samples, a.out_dir and every own  --arg name=value  through a.get(name, default, type)"""
    def __init__(s, o):
        s.frames, s.fps, s.samples, s.out_dir, s.alpha = o.frames, o.fps, o.samples, o.out_dir, False
        s.width, s.height = s.size = tuple(int(v) for v in o.size.lower().split("x")); s.extra = dict(q.split("=", 1) if "=" in q else (q, "1") for q in o.arg)

    def get(s, name, default=None, cast=None):
        v = s.extra.get(name)
        if v in (None, ""): return default
        return cast(v) if cast else v


_orders = None
def args():
    global _orders
    if _orders is None:
        p = argparse.ArgumentParser(prog="scene"); p.add_argument("--frames", type=int, default=120); p.add_argument("--fps", type=int, default=30); p.add_argument("--size", default="1080x1920")
        p.add_argument("--samples", type=int, default=1); p.add_argument("--out-dir", dest="out_dir", default=""); p.add_argument("--arg", action="append", default=[])
        _orders = Orders(p.parse_known_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])[0]); random.seed(SEED)
    return _orders


# ---------------------------------------------------------------- neighbours (Blender's own Python has numpy but no scipy)
def pairs(P, r):
    """all pairs of points on a plane that are at most r apart, as an array of (i, j) with i < j"""
    import numpy as np
    c = np.floor((P - P.min(0)) / r).astype(np.int64) + 1; W = c[:, 0].max() + 2; k = c[:, 0] + W * c[:, 1]; o = np.argsort(k, kind="stable"); ks = k[o]; R = []
    for dx, dy in ((0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):
        lo, hi = np.searchsorted(ks, k + dx + W * dy, "left"), np.searchsorted(ks, k + dx + W * dy, "right"); n = hi - lo; i = np.repeat(np.arange(len(P)), n); j = o[np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + np.repeat(lo, n)]
        m = (i < j) if dx == dy == 0 else np.ones(len(i), bool); R.append(np.stack([i[m], j[m]], 1))
    R = np.concatenate(R); R = R[np.linalg.norm(P[R[:, 0]] - P[R[:, 1]], axis=1) <= r]; R.sort(1); return R[np.lexsort((R[:, 1], R[:, 0]))]


# ---------------------------------------------------------------- colours and a clean start
def rgb(c, alpha=1.):
    """'#RRGGBB' or (r, g, b) as seen on screen -> the linear colour Blender calculates with"""
    if isinstance(c, str): c = [int(c.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c[:3]), c[3] if len(c) > 3 else alpha)


def _put(o): bpy.context.scene.collection.objects.link(o); return o


def quality(sc=None):
    """the same picture settings whatever a scene did in between: real-time engine, the ordered size and number of samples"""
    a, sc = args(), sc or bpy.context.scene; r = sc.render; names = [e.identifier for e in r.bl_rna.properties["engine"].enum_items]
    r.engine = next(n for n in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if n in names); r.resolution_x, r.resolution_y, r.resolution_percentage = a.width, a.height, 100; sc.eevee.taa_render_samples = max(1, a.samples)
    for l in sc.view_layers: l.samples = 0                          # 0 = take the number of the scene
    return sc


def world(color, strength=1.):
    """one colour all around"""
    sc = bpy.context.scene; w = sc.world = sc.world or bpy.data.worlds.new("World"); t = w.node_tree; bg = next((n for n in t.nodes if n.type == "BACKGROUND"), None)
    if bg is None: bg = t.nodes.new("ShaderNodeBackground"); t.links.new(bg.outputs[0], (next((n for n in t.nodes if n.type == "OUTPUT_WORLD"), None) or t.nodes.new("ShaderNodeOutputWorld")).inputs[0])
    bg.inputs["Color"].default_value = rgb(color); bg.inputs["Strength"].default_value = strength; return bg


def setup(view="Standard", look=None, bloom=0, motion_blur=0, **_):
    """empties Blender's start scene and sets size, clock and colours. Motion blur, glow and haze come later (finish() and the film program)"""
    if bpy.app.version < (5, 0, 0): raise RuntimeError("these scenes need Blender 5.0 or newer (built and tested with 5.2), this is " + bpy.app.version_string)
    a = args(); sc = bpy.context.scene; random.seed(SEED)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for pile in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials):
        for q in [q for q in pile if not q.users]: pile.remove(q)
    quality(sc); r = sc.render; r.fps, r.fps_base = a.fps, 1.; sc.frame_start, sc.frame_end = 1, a.frames; sc.frame_set(1); r.film_transparent = False; r.use_motion_blur = bool(motion_blur); r.use_lock_interface = True; r.use_compositing = False
    sc.eevee.use_raytracing, sc.eevee.use_shadows = False, True; sc.view_settings.view_transform = view; sc.view_settings.exposure = 0.; world("#06080B"); return sc


# ---------------------------------------------------------------- things
def emission(color="#FFFFFF", strength=1., name="Emission"):
    """a surface that shines by itself, exactly this colour"""
    m = bpy.data.materials.new(name); t = m.node_tree; t.nodes.clear(); e, o = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    e.inputs["Color"].default_value, e.inputs["Strength"].default_value = rgb(color), strength; t.links.new(e.outputs[0], o.inputs["Surface"]); return m


def font(name):
    p = name if os.path.isfile(name) else next((q for q in (os.path.join(FONTS, name + e) for e in ("", ".ttf", ".otf")) if os.path.isfile(q)), None)
    if not p: raise FileNotFoundError(f"font {name} is not in {FONTS}")
    return bpy.data.fonts.load(p, check_existing=True)


def text(body, font="Anton-Regular", size=1., extrude=0., bevel=0., color="#FFFFFF", align="CENTER", material=None, loc=(0, 0, 0), rot=(90, 0, 0), spacing=1., name="Text"):
    """lettering that stands upright and faces -Y; loc is its middle"""
    c = bpy.data.curves.new(name, "FONT"); c.body, c.size, c.font = body, size, globals()["font"](font); c.extrude, c.bevel_depth, c.bevel_resolution = extrude, bevel, 3; c.align_x, c.align_y, c.space_character = align.upper(), "CENTER", spacing
    o = _put(bpy.data.objects.new(name, c)); o.location = loc; o.rotation_euler = [math.radians(v) for v in rot]; c.materials.append(material or emission(color, 1., name)); return o


def camera(loc=(0, -5, 1), look_at=(0, 0, 1), lens=30., name="Camera"):
    """a camera that looks at an empty. Scenes with their own flight clear the constraint and key place and turn for every picture"""
    d = bpy.data.cameras.new(name); d.lens = lens; d.clip_start, d.clip_end = .05, 500; o = _put(bpy.data.objects.new(name, d)); o.location = loc; t = _put(bpy.data.objects.new(name + "Aim", None)); t.location = look_at
    k = o.constraints.new("TRACK_TO"); k.target = t; k.track_axis, k.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"; bpy.context.scene.camera = o; return o


# ---------------------------------------------------------------- keyframes
WAYS = dict(linear=("LINEAR", "AUTO"), smooth=("BEZIER", "AUTO"), hold=("CONSTANT", "AUTO"), in_out=("SINE", "EASE_IN_OUT"), out=("CUBIC", "EASE_OUT"), expo=("EXPO", "EASE_OUT"), back=("BACK", "EASE_OUT"), bounce=("BOUNCE", "EASE_OUT"))
WAYS["in"] = ("CUBIC", "EASE_IN")
def _fcurves(idb):
    """all animation curves of a thing (since Blender 4.4 they lie in the slot of a layered action)"""
    d = idb.animation_data
    if not d or not d.action or not d.action_slot: return []
    return [c for l in d.action.layers for s in l.strips for b in [s.channelbag(d.action_slot)] if b for c in b.fcurves]


def key(o, path, keys, ease="smooth", index=-1):
    """keys = [(picture, value) or (picture, value, ease), ...]. index = one axis only. The ease belongs to the way from this key to the next"""
    way = {}
    for f, v, *e in keys:
        if index < 0: setattr(o, path, v)
        else: getattr(o, path)[index] = v
        o.keyframe_insert(path, index=index, frame=f); way[round(f)] = e[0] if e else ease
    full = o.path_from_id(path)
    for c in _fcurves(o.id_data):
        if c.data_path != full or index not in (-1, c.array_index): continue
        for p in c.keyframe_points:
            w = way.get(round(p.co[0]))
            if w: p.interpolation, p.easing = WAYS[w]
            if w == "back": p.back = 1.4
        c.update()


# ---------------------------------------------------------------- sky, haze, glow
def sky_world(horizon="#D3E9FB", zenith="#3C93EE", clouds=True, cloud_shade="#DCE8F4", cloud_cover=.50, strength=1.):
    """day sky: from the horizon colour up to the zenith colour, soft clouds that stay in place when the camera turns"""
    world(horizon, strength); w = bpy.context.scene.world; t = w.node_tree; N = lambda k: t.nodes.new(k); L = t.links.new; bg = next(n for n in t.nodes if n.type == "BACKGROUND")
    way = N("ShaderNodeTexCoord").outputs["Generated"]; z = N("ShaderNodeSeparateXYZ"); L(way, z.inputs[0]); r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0., rgb(horizon), .5, rgb(zenith); L(z.outputs["Z"], r.inputs["Fac"]); col = r.outputs["Color"]
    if clouds:
        def span(x, lo, hi): m = N("ShaderNodeMapRange"); m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = lo, hi; L(x, m.inputs["Value"]); return m.outputs[0]
        def blend(k, p, q):
            m = N("ShaderNodeMix"); m.data_type = "RGBA"; L(k, m.inputs["Factor"])
            for i, v in ((6, p), (7, q)): L(v, m.inputs[i]) if hasattr(v, "links") else setattr(m.inputs[i], "default_value", v)
            return m.outputs[2]
        s = N("ShaderNodeMapping"); s.inputs["Scale"].default_value = (1.6, 1.6, 5.); L(way, s.inputs["Vector"]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = 2.4, 6., .55; L(s.outputs[0], n.inputs["Vector"]); n = n.outputs["Fac"]
        k = N("ShaderNodeMath"); k.operation = "MULTIPLY"; L(span(n, cloud_cover, cloud_cover + .11), k.inputs[0]); L(span(z.outputs["Z"], .02, .16), k.inputs[1]); col = blend(k.outputs[0], col, blend(n, rgb(cloud_shade), rgb("#FFFFFF")))
    L(col, bg.inputs["Color"]); return w


def finish(bloom=.12, haze=0., haze_color="#CDE4F8", haze_start=16., haze_depth=260., **_):
    """after the picture is calculated: haze that grows with the distance, then a soft glow around bright spots"""
    sc = bpy.context.scene; old = sc.compositing_node_group
    if old: bpy.data.node_groups.remove(old)
    t = bpy.data.node_groups.new("Finish", "CompositorNodeTree"); t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); sc.compositing_node_group = t; sc.render.use_compositing = True; N = t.nodes.new; L = t.links.new
    if haze: bpy.context.view_layer.use_pass_mist = True; m = sc.world.mist_settings; m.start, m.depth, m.falloff = haze_start, haze_depth, "QUADRATIC"
    pic = N("CompositorNodeRLayers"); im = pic.outputs["Image"]
    if haze: k = N("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = haze; L(pic.outputs["Mist"], k.inputs[0]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.clamp_result = False; L(k.outputs[0], x.inputs[0]); L(im, x.inputs[6]); x.inputs[7].default_value = rgb(haze_color); im = x.outputs[2]
    if bloom:
        g = N("CompositorNodeGlare")
        for n, v in (("Type", "Bloom"), ("Quality", "Medium"), ("Threshold", .9), ("Strength", bloom), ("Size", .7)): g.inputs[n].default_value = v
        L(im, g.inputs["Image"]); im = g.outputs["Image"]
    L(im, N("NodeGroupOutput").inputs[0]); return t
