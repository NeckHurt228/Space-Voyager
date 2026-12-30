"""Checkpoint beat 2: salute -> whip -> guard says no -> whip back -> barrier flattens the cardboard base. 90 frames, 30 fps.
Whip blur, dust, bursts, emojis and captions are added by finish2.py from the track file this scene writes."""
import os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "checkpoint.py")).read().split("# ---------------------------------------------------------------- motion")[0]
for x, y in (("#4C7A2A", "#3E8F22"), ("#6F9E3A", "#55B02C"), ("#9DB455", "#86C840"), ('"#5C8A2F"', '"#4FA02A"'), ('"#2F5A2C"', '"#2E7030"'), ('"#6E8B5C"', '"#6FA85C"'), ('"#5E6B3E"', '"#5F7A3C"'), ('"#BE8A52"', '"#C98F50"')): src = src.replace(x, y)
c0 = src.index("# ---------------------------------------------------------------- characters"); c1 = src.index("# ---------------------------------------------------------------- wagon"); src = src[:c0] + open(os.path.join(HERE, "people.py")).read() + src[c1:]
src = src[:src.index("# ---------------------------------------------------------------- set")] + open(os.path.join(HERE, "world.py")).read()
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
k0 = s0 = 0.; r1 = math.degrees(sgt.rotation_euler[2])
# ---------------------------------------------------------------- acting
ROPE = dict(fL=(.05, .05, -1), mL=(-1, .1, 0), gL="fist", eL=(.4, -1, 0)); rope_ = lambda q, f: KID.grab(q, "L", (.236, -.062, .640)) if f < K_HIT else q
proud = PO(**ROPE, spine=(-5, 0, 0), head=(-4, 0, -20), eye=(-12, 3), face=FC["smile"], hR=(.20, .16, -.88)); sal = PO(proud, **SAL, spine=(-9, 0, -4), head=(-6, 2, -16), hip=(0, 0, .004), face=FC["grin"]); nod = PO(sal, spine=(-3, 0, -6), head=(8, -3, -18), hip=(0, 0, -.02))
look = PO(proud, hR=(.42, .34, -.45), fR=(.3, .7, .2), mR=(0, .4, -1), gR="splay", spine=(-8, 0, 6), head=(-26, 4, 14), eye=(10, 14), face=FC["awe"])
fli = PO(**SHLD, spine=(14, -10, -22), head=(14, -6, -10), hip=(-.05, -.07, -.13), kn=(.25, .25), shrug=(1, 1), face=FC["flinch"]); hands = PO(**HEAD, spine=(4, 0, 6), head=(4, 0, 12), eye=(10, -14), hip=(-.02, -.02, -.05), kn=(.25, .3), face=FC["shock"]); hands2 = PO(hands, spine=(8, 4, 10), head=(9, 6, 14), hip=(.02, -.02, -.07))
act.play(KID, [(1, 0, proud), (3, 5, sal), (12, 4, nod), (16, 5, sal), (54, 5, look), (K_HIT - 1, 3, fli), (K_HIT + 6, 5, hands), (K_HIT + 13, 6, hands2)], F_, blinks=(15,), seed=1.3, fixed=FIXK, fix=rope_)
idle = PO(**HOLD, spine=(-2, 0, 0), head=(6, 0, 4), eye=(6, -6), face=FC["stern"], hL=(.20, .10, -.90), gL="fist"); stop_ = PO(idle, hL=(.12, .74, .16), eL=(.5, -.2, -1), fL=(-.05, .12, 1), mL=(-.12, 1, 0), gL="flat", spine=(7, 0, -10), head=(9, 0, 8), hip=(0, .05, -.02), face=FC["shout"])
def wag_(s_, fc): return PO(idle, hL=(.06 + .05 * s_, .50, .10), eL=(.55, -.2, -1), fL=(.42 * s_, .12, 1), mL=(-.1, 1, 0), gL="point", spine=(5, 0, -6), head=(8, -4 * s_, 8 + 13 * s_), hip=(0, .03, -.01), face=FC[fc])
act.play(SGT, [(1, 0, idle), (K_B - 3, 4, stop_), (41, 4, wag_(1, "oo")), (45, 3, wag_(-1, "angry")), (48, 3, wag_(1, "shout")), (51, 3, wag_(-1, "angry")), (54, 3, wag_(1, "angry")), (58, 5, idle)], F_, blinks=(12, 43), seed=4.1, fixed=FIXS, fix=board)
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
sky_real("#D3E9FB", "#3C93EE", (-2.9, -3.9, 5.2))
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
# ---------------------------------------------------------------- per frame, leave out the plants outside the picture
def off_camera(names, frames, sun=(-2.9, -3.9, 5.2), margin=1.06):
    """hides a plant when neither it nor its shadow on the ground is inside the view cone (bounding spheres and one spare frame on both sides, so it errs on the safe side)"""
    ob = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in names and not o.animation_data]; bpy.context.view_layer.update(); P, R = [], []
    for o in ob: bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; m = sum(bb, Vector()) / 8; P.append(m); R.append(max((q - m).length for q in bb))
    P, R = np.array(P), np.array(R); sd = -np.array(sun) / sun[2]; W_, H_ = sc.render.resolution_x, sc.render.resolution_y; k = cam.data.sensor_width / 2 / cam.data.lens; tx, ty = (k * W_ / max(W_, H_) * margin, k * H_ / max(W_, H_) * margin); frames = list(frames); seen = np.zeros((len(frames), len(ob)), bool)
    pts = [P] + [P + sd * (P[:, 2:3] * u) for u in (.25, .5, .75, 1.)]      # the plant, then along its shadow down to the ground
    for i, f in enumerate(frames):
        sc.frame_set(f); M = np.array(cam.matrix_world.inverted())
        for q in pts:
            c = q @ M[:3, :3].T + M[:3, 3]; seen[i] |= (c[:, 2] < R) & (abs(c[:, 0]) + c[:, 2] * tx < R * math.hypot(1, tx)) & (abs(c[:, 1]) + c[:, 2] * ty < R * math.hypot(1, ty))
    show = seen.copy(); show[1:] |= seen[:-1]; show[:-1] |= seen[1:]; fc = np.array([len(o.data.polygons) for o in ob])
    for j, o in enumerate(ob):
        v = show[:, j]; o.hide_render = not v[0]
        if v.all() or not v.any(): continue
        for i in [0] + [i for i in range(1, len(frames)) if v[i] != v[i - 1]]: o.hide_render = not v[i]; o.keyframe_insert("hide_render", frame=frames[i])
        for c in curves(o):
            for k_ in c.keyframe_points: k_.interpolation = "CONSTANT"
    print("KITC plant faces drawn per frame, average", int((show * fc).sum(1).mean()), "of", fc.sum(), "| frames 20, 45, 78:", [int((show[f - 1] * fc).sum()) for f in (20, 45, 78)], flush=True)
if not a.get("allplants"): off_camera(("PineTree", "PineTrunk", "LeafCrown", "LeafTrunk", "Grass", "HillTrees"), range(1, 85))
sb.finish(bloom=.10, vignette=0, grain=0, haze=.20, haze_color="#CDE4F8", haze_start=9, haze_depth=60)
# ---------------------------------------------------------------- tracks for the 2D layer
if a.get("tracks"):
    T = []; fp = None
    for f in range(1, F_ + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); s = lambda q: [round(x, 4) for x in ((lambda c: (c.x, 1 - c.y, c.z))(world_to_camera_view(sc, cam, Vector(q))))]
        mw = bar.matrix_world; cs = [s(mw @ Vector((x, y, z))) for x in (-.43, .43) for y in (-.21, .21) for z in (0, .56)]
        T.append(dict(f=f, yaw=yaws[f][0], pit=yaws[f][1], kid=s(KH.matrix_world @ Vector((0, 0, .19))), sgt=s(SH.matrix_world @ Vector((0, 0, .21))), hand=s(sgt.matrix_world @ Vector((.25, -.47, 1.56))), bar=cs, land=s((wp.x, wp.y - .22, .20)), gl=s((wp.x - .42, wp.y - .22, .02)), gr=s((wp.x + .42, wp.y - .25, .02)), foot=s((kid.location[0], kid.location[1], 0))))
    json.dump(dict(fx=cam.data.lens / cam.data.sensor_width, fit=cam.data.sensor_fit, frames=T, cuts=[K_CUT1, K_CUT2], hit=K_HIT), open(os.path.join(HERE, "tracks.json"), "w")); print("tracks written")
