"""Checkpoint beat 2: salute -> whip -> guard says no -> whip back -> barrier flattens the cardboard base. 90 frames, 30 fps.
Whip blur, dust, bursts, emojis and captions are added by finish2.py from the track file this scene writes."""
import os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "checkpoint.py")).read().split("# ---------------------------------------------------------------- motion")[0]
for x, y in (("#4C7A2A", "#3E8F22"), ("#6F9E3A", "#55B02C"), ("#9DB455", "#86C840"), ('"#5C8A2F"', '"#4FA02A"'), ('"#2F5A2C"', '"#2E7030"'), ('"#6E8B5C"', '"#6FA85C"'), ('"#5E6B3E"', '"#5F7A3C"'), ('"#BE8A52"', '"#C98F50"')): src = src.replace(x, y)
exec(compile(src, "checkpoint.py", "exec"))
from bpy_extras.object_utils import world_to_camera_view
K_WHIP1, K_CUT1, K_B, K_WHIP2, K_CUT2, K_HIT = 25, 30, 35, 56, 60, 67   # frame numbers (1-based)
F_ = 90
# ---------------------------------------------------------------- pose swaps
def swap(base, mat, par, plan):
    """plan: [(first frame, pose)] ; shows exactly one mesh per frame"""
    old = bpy.data.objects.get(base)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    names = sorted({p for _, p in plan}); objs = {p: load(f"{base}_{p}" if p else base, mat, par) for p in names}
    for p, o in objs.items():
        for i, (f, q) in enumerate(plan):
            o.hide_render = o.hide_viewport = q != p; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
KP = [(1, "A0"), (4, "A1"), (6, "A2"), (K_HIT - 2, "B1"), (K_HIT, "B2"), (K_HIT + 1, "B3"), (K_HIT + 3, "B4"), (K_HIT + 5, "B5")]
for n_, m_ in (("shirt", "cloth"), ("armR", "skin"), ("armL", "skin")): swap("kid_" + n_, m_, kid, KP)
for n_, m_ in (("head", "skin"), ("brow", "hair"), ("eyes", "eye")): swap("kid_" + n_, m_, KH, [(1, ""), (K_HIT, "X")])
GP = [(1, "G0"), (K_B, "G1"), (K_B + 1, "G2"), (K_B + 3, "G3"), (43, "W1"), (46, "G3"), (47, "W2"), (50, "G3"), (51, "W1"), (54, "G3")]
for n_, m_ in (("jacket", "camo"), ("armL", "skin")): swap("sgt_" + n_, m_, sgt, GP)
def curves(o):
    ac = o.animation_data.action
    try: return list(ac.fcurves)
    except Exception: return [c for l in ac.layers for st_ in l.strips for b in st_.channelbags for c in b.fcurves]
def stepped(o):
    for c in curves(o):
        if c.data_path.startswith("hide"):
            for k_ in c.keyframe_points: k_.interpolation = "CONSTANT"
for o in list(bpy.data.objects):
    if o.animation_data and o.animation_data.action: stepped(o)
def rk(o, ax, keys, ease="in_out"): kit.key(o, "rotation_euler", [(f_, math.radians(v)) for f_, v in keys], ease=ease, index=ax)
def lk(o, ax, keys, ease="in_out"): kit.key(o, "location", keys, ease=ease, index=ax)
def sk(o, keys, ease="in_out"): kit.key(o, "scale", keys, ease=ease)
k0, k2 = math.degrees(KH.rotation_euler[0]), math.degrees(KH.rotation_euler[2]); s0 = math.degrees(SH.rotation_euler[2]); r1 = math.degrees(sgt.rotation_euler[2])
rk(KH, 0, [(1, k0 + 6), (7, k0 - 4), (12, k0), (K_HIT - 1, k0), (K_HIT + 4, k0 + 17), (F_, k0 + 14)]); rk(KH, 2, [(1, k2 - 6), (8, k2), (K_HIT - 1, k2 + 4), (K_HIT + 4, k2 + 36), (F_, k2 + 32)])
rk(SH, 2, [(1, s0), (K_B + 2, s0), (41, s0 - 15), (45, s0 + 12), (49, s0 - 13), (53, s0 + 9), (58, s0)]); rk(SH, 0, [(1, 6), (K_B, 6), (40, 11), (F_, 9)]); rk(sgt, 2, [(1, r1 + 5), (K_B, r1 + 5), (K_B + 3, r1 - 5), (42, r1), (F_, r1)])
kz = math.degrees(kid.rotation_euler[2]); rk(kid, 2, [(1, kz - 5), (7, kz + 2), (12, kz), (K_HIT, kz), (K_HIT + 4, kz + 16), (F_, kz + 14)])
lk(kid, 2, [(1, 0), (3, -.0), (6, .018), (9, 0), (K_HIT, 0), (K_HIT + 2, .055), (K_HIT + 5, 0), (F_, 0)]); kx, ky = kid.location[0], kid.location[1]; lk(kid, 0, [(1, kx), (K_HIT, kx), (K_HIT + 5, kx - .06), (F_, kx - .06)]); lk(kid, 1, [(1, ky), (K_HIT, ky), (K_HIT + 5, ky + .08), (F_, ky + .08)])
# ---------------------------------------------------------------- rope: held, then slack on the ground
rp = next(o for o in bpy.data.objects if o.name.startswith("Rope")); rp.keyframe_insert("hide_render", frame=1); rp.hide_render = True; rp.keyframe_insert("hide_render", frame=K_HIT)
slack = rope([we, we + Vector((-.06, 0, -.10)), Vector((we.x - .10, we.y, .012)), Vector((we.x - .20, we.y - .10, .010)), Vector((we.x - .30, we.y + .04, .010)), Vector((we.x - .40, we.y - .03, .010))], .0075, rm); slack.hide_render = True; slack.keyframe_insert("hide_render", frame=1); slack.hide_render = False; slack.keyframe_insert("hide_render", frame=K_HIT); stepped(rp); stepped(slack)
# ---------------------------------------------------------------- the barrier
def jersey(L_=.86, H=.56, b0=.21, b1=.085):
    pr = [(-b0, 0), (b0, 0), (b0, .07), (b0 * .66, .20), (b1, H), (-b1, H), (-b0 * .66, .20), (-b0, .07)]; me = bpy.data.meshes.new("Jersey"); n_ = len(pr); v = [(x, y, z) for x in (-L_ / 2, L_ / 2) for y, z in pr]; me.from_pydata(v, [], [tuple(range(n_))[::-1], tuple(range(n_, 2 * n_))] + [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)]); me.update(); return me
cj = m_plain("Jersey", "#B4AFA3", .85, var=.32, grime=.25, bs=.45, bscale=34, spec=.25); bar = emp((0, 0, 0)); jo = bpy.data.objects.new("Jersey", jersey()); sc.collection.objects.link(jo); jo.parent = bar; jo.data.materials.append(cj); bpy.context.view_layer.objects.active = jo
bm_ = jo.modifiers.new("b", "BEVEL"); bm_.width = .016; bm_.segments = 3; bm_.limit_method = "ANGLE"; bm_.angle_limit = math.radians(25); jo.modifiers.new("wn", "WEIGHTED_NORMAL"); [setattr(p_, "use_smooth", True) for p_ in jo.data.polygons]
hz = m_stripes("HazB", "#F7BE12", "#17171A", .17, "X", .8); tilt = math.degrees(math.atan2(.21 * .66 - .085, .36)); box((0, -.0905, .515), (.418, .004, .036), hz, par=bar, rx=-tilt, bev=0)
label("NO KIDS", (0, -.1185, .345), .215, "#D3161C", par=bar, rx=90 - tilt, ex=.003, spacing=1.04)
wp = wag.matrix_basis.translation.copy() if False else Vector(wag.location); bar.rotation_euler[2] = math.radians(10); land = .235; bar.location = (wp.x, wp.y, 4)
lk(bar, 0, [(1, wp.x), (F_, wp.x)]); lk(bar, 1, [(1, wp.y - .01), (F_, wp.y - .01)])
lk(bar, 2, [(K_CUT2, 2.75), (K_CUT2 + 3, 2.05), (K_HIT, land)], "in"); 
for f_, z_ in ((K_HIT + 2, land + .050), (K_HIT + 4, land), (K_HIT + 5, land + .012), (K_HIT + 7, land)): bar.location[2] = z_; bar.keyframe_insert("location", index=2, frame=f_)
rk(bar, 1, [(K_CUT2, 26), (K_HIT, 3), (K_HIT + 2, -3.5), (K_HIT + 4, 1.4), (K_HIT + 7, 0)]); rk(bar, 0, [(K_CUT2, -16), (K_HIT, 0)])
# the box takes the hit: squashed flat and splayed; the wagon bounces on its wheels
sk(bx, [(1, (1, 1, 1)), (K_HIT - 1, (1, 1, 1)), (K_HIT, (1.16, 1.22, .13)), (K_HIT + 2, (1.13, 1.18, .19)), (K_HIT + 4, (1.15, 1.20, .12)), (F_, (1.15, 1.20, .12))]); ws_ = .84
sk(wag, [(1, (ws_,) * 3), (K_HIT - 1, (ws_,) * 3), (K_HIT, (ws_ * 1.07, ws_ * 1.07, ws_ * .74)), (K_HIT + 2, (ws_ * .98, ws_ * .98, ws_ * 1.06)), (K_HIT + 5, (ws_ * 1.02, ws_ * 1.02, ws_ * .90)), (F_, (ws_ * 1.02, ws_ * 1.02, ws_ * .90))])
# ---------------------------------------------------------------- light
sb.sky_world(horizon="#D3E9FB", zenith="#3C93EE", clouds=True, cloud_shade="#DCE8F4", cloud_cover=.50, strength=1.0)
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.75; sd.color = (1., .93, .81); sd.angle = math.radians(.9); so = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(so); so.rotation_euler = Vector((-2.9, -3.9, 5.2)).to_track_quat("Z", "Y").to_euler()
if hasattr(sd, "use_shadow_jitter"): sd.use_shadow_jitter = False
ee = sc.eevee; ee.use_raytracing = True
for k_, v_ in (("ray_tracing_method", "SCREEN"), ("use_fast_gi", True), ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_distance", 0.), ("fast_gi_ray_count", 2), ("fast_gi_step_count", 8), ("fast_gi_resolution", "2")):
    try: setattr(ee, k_, v_)
    except Exception as ex: print("KIT note:", k_, ex)
# ---------------------------------------------------------------- camera: baked per frame so the whips and hidden cuts are exact
A_ = dict(p=(.40, -3.00, 1.30), t=(.40, 0, .80)); B_ = dict(p=(-.18, -2.05, 1.52), t=(-.50, .16, 1.33)); C_ = dict(p=(.36, -3.28, 1.34), t=(.38, 0, .87))
cam = kit.camera(A_["p"], look_at=A_["t"], lens=30); cam.rotation_mode = "XYZ"; cam.constraints.clear()
def aim(p, t, yaw=0., pit=0., roll=0.):
    e = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler("XYZ"); e.x += math.radians(pit); e.z += math.radians(yaw); e.y += math.radians(roll); return e
def lerpv(a_, b_, t): return tuple(x + (y - x) * t for x, y in zip(a_, b_))
yaws = {}
for f in range(1, F_ + 1):
    if f < K_CUT1:     # A: slow push-in, then accelerate left
        u = (f - 1) / (K_CUT1 - 1); p = lerpv(A_["p"], (.40, -2.80, 1.27), u); t = A_["t"]; w = max(0, f - K_WHIP1); yaw = 3.1 * w ** 2.0
    elif f < K_CUT2:   # B: arrive from the right still moving, settle, push in, leave to the right
        u = (f - K_CUT1) / (K_CUT2 - K_CUT1); p = lerpv(B_["p"], (-.22, -1.86, 1.52), u); t = B_["t"]; w = max(0, K_B + 1 - f); yaw = -(2.0 * w ** 1.85); w2 = max(0, f - K_WHIP2); yaw -= 5.0 * w2 ** 1.8
    else:              # C: arrive from the left, hold, get shaken by the hit
        u = (f - K_CUT2) / (F_ - K_CUT2); p = lerpv(C_["p"], (.38, -3.12, 1.30), u); t = C_["t"]; w = max(0, K_CUT2 + 5 - f); yaw = 2.2 * w ** 1.85
    pit = roll = 0.
    if f >= K_HIT: q = f - K_HIT; k = math.exp(-q * .34); pit = 1.5 * k * math.cos(q * 2.3); roll = .9 * k * math.sin(q * 2.0 + .6)
    cam.location = p; cam.rotation_euler = aim(p, t, yaw, pit, roll); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); yaws[f] = (yaw, pit)
for c in curves(cam):
    for k_ in c.keyframe_points: k_.interpolation = "CONSTANT"
sb.finish(bloom=.10, vignette=0, grain=0, haze=.20, haze_color="#CDE4F8", haze_start=9, haze_depth=60)
# ---------------------------------------------------------------- tracks for the 2D layer
if a.get("tracks"):
    T = []; fp = None
    for f in range(1, F_ + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); s = lambda q: [round(x, 4) for x in ((lambda c: (c.x, 1 - c.y, c.z))(world_to_camera_view(sc, cam, Vector(q))))]
        mw = bar.matrix_world; cs = [s(mw @ Vector((x, y, z))) for x in (-.43, .43) for y in (-.21, .21) for z in (0, .56)]
        T.append(dict(f=f, yaw=yaws[f][0], pit=yaws[f][1], kid=s(KH.matrix_world @ Vector((0, 0, .19))), sgt=s(SH.matrix_world @ Vector((0, 0, .21))), hand=s(sgt.matrix_world @ Vector((.25, -.47, 1.56))), bar=cs, land=s((wp.x, wp.y - .22, .20)), gl=s((wp.x - .42, wp.y - .22, .02)), gr=s((wp.x + .42, wp.y - .25, .02)), foot=s((kid.location[0], kid.location[1], 0))))
    json.dump(dict(fx=cam.data.lens / cam.data.sensor_width, fit=cam.data.sensor_fit, frames=T, cuts=[K_CUT1, K_CUT2], hit=K_HIT), open(os.path.join(HERE, "tracks.json"), "w")); print("tracks written")
