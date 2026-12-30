"""Shots 2-4 of the 10 s preview (30 fps).  --arg shot=2|3|4|5 (5 = second half of 4)
2 (63 f): So you turn his barrier into a bunker.   3 (54 f): But he drops a whole TANK on it!   4+5 (41+58 f): So now you own a tank. And the new sign says: NO GUARDS!
Whips, blur, dust, emojis and captions are added by finish3.py from tracks3_<shot>.json."""
import os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "scene1.py")).read()
head, rest = src.split("# ---------------------------------------------------------------- pose swaps"); body = rest
exec(compile(head, "c2head", "exec"))
exec(compile("def curves(o):" + body.split("def curves(o):", 1)[1].split("k0 = s0 = 0.")[0], "c2key", "exec"))           # curves, stepped, rk, lk, sk
PLAY = []
exec(compile("def jersey(" + body.split("def jersey(", 1)[1].split("cj = ")[0], "c2jersey", "exec"))
SHOT = int(a.get("shot", "2")); PART = SHOT; SHOT = min(SHOT, 4); F_ = {2: 63, 3: 54, 4: 99}[SHOT]; OFF = 41 if PART == 5 else 0; NOUT = {2: 63, 3: 54, 4: 41, 5: 58}[PART]; R = random.Random(11)
def vis(o, keys):
    for f_, v in keys: o.hide_render = o.hide_viewport = not v; o.keyframe_insert("hide_render", frame=f_); o.keyframe_insert("hide_viewport", frame=f_)
    stepped(o)
def tree_of(e): return [e] + [c for ch in e.children for c in tree_of(ch)]
def hide(e): [setattr(o, "hide_render", True) for o in tree_of(e) if o.type != "EMPTY"]
def by(n): return [o for o in bpy.data.objects if o.name.split(".")[0] == n]
ropes = [o for o in bpy.data.objects if o.name.startswith("Rope")]; [setattr(o, "hide_render", True) for o in ropes]; hide(wag)
for o in tree_of(bx): o.hide_render = False
def drop(o, f0, f1, z, h=3.2, spin=(0, 0), bounce=.05, x=None, s=1.):
    """tumble down from height h, land at frame f1 with a small bounce, no slow-out"""
    lk(o, 2, [(f0, z + h), (f1, z)], "in"); [(o.location.__setitem__(2, z + b_), o.keyframe_insert("location", index=2, frame=f1 + k_)) for k_, b_ in ((2, bounce), (4, 0), (5, bounce * .25), (6, 0))]
    b0 = [math.degrees(v) for v in o.rotation_euler]
    for ax, sp_ in zip((0, 1), spin):
        if sp_: rk(o, ax, [(f0, b0[ax] + sp_), (f1, b0[ax]), (f1 + 2, b0[ax] - sp_ * .05), (f1 + 5, b0[ax])])
    if f0 > 1: vis_tree(o, [(1, False), (f0, True)])
    MOV.append((o, f0, f1))
MOV = []
def screen_box(o, s):
    q = [s(c.matrix_world @ Vector(b)) for c in tree_of(o) if c.type == "MESH" and not c.hide_render for b in c.bound_box]; q = [v for v in q if v[2] > 0]
    return (min(v[0] for v in q), min(v[1] for v in q), max(v[0] for v in q), max(v[1] for v in q)) if q else None
def vis_tree(e, keys): [vis(o, keys) for o in tree_of(e) if o.type != "EMPTY"]
# ---------------------------------------------------------------- props: barrier, bunker, tank
cj = m_plain("Jersey", "#B4AFA3", .85, var=.32, grime=.25, bs=.45, bscale=34, spec=.25); hz = m_stripes("HazB", "#F7BE12", "#17171A", .17, "X", .8); tilt = math.degrees(math.atan2(.21 * .66 - .085, .36))
def barrier(par, words="NO KIDS", s=1.):
    b_ = emp((0, 0, 0), 0, par, s=s); jo = bpy.data.objects.new("Jersey", jersey()); sc.collection.objects.link(jo); jo.parent = b_; jo.data.materials.append(cj); bm_ = jo.modifiers.new("b", "BEVEL"); bm_.width = .016; bm_.segments = 3; bm_.limit_method = "ANGLE"; bm_.angle_limit = math.radians(25); jo.modifiers.new("wn", "WEIGHTED_NORMAL"); [setattr(p_, "use_smooth", True) for p_ in jo.data.polygons]
    box((0, -.0905, .515), (.418, .004, .036), hz, par=b_, rx=-tilt, bev=0); label(words, (0, -.1185, .345), .215, "#D3161C", par=b_, rx=90 - tilt, ex=.003, spacing=1.04); return b_
BC = (.42, -.10)      # bunker centre
def bunker():
    root = emp((BC[0], BC[1], 0), 4); parts = []; b_ = barrier(root); b_.location = (0, -.62, 0); b_.scale = (1.22, 1.1, 1.15); parts.append(("bar", b_, 0))
    k = 0
    for row in range(6):
        for s_ in (-1, 1):
            for j in range(3):
                an = math.radians(-62 + j * 47 + (row % 2) * 20); x, y = s_ * (.70 + .05 * math.cos(an) * 2), -.40 + j * .30 + (row % 2) * .10; o = bpy.data.objects.new("BBag", bag.data); sc.collection.objects.link(o); o.parent = root; o.location = (x, y, .062 + row * .106); o.rotation_euler = (R.uniform(-.05, .05), R.uniform(-.05, .05), math.radians(90 + s_ * (18 - j * 16)) + R.uniform(-.08, .08)); o.scale = (.82, .98, 1.0); parts.append(("bag", o, row * 6 + j * 2 + (s_ > 0))); k += 1
    wd2 = m_wood("Post", "#7A5530", "#B08A5A", "Z")
    for i, (x, y) in enumerate(((-.66, -.46), (.66, -.46), (-.66, .46), (.66, .46))): e = emp((x, y, 0), 0, root); cyl((0, 0, 0), (0, 0, 1.70), .038, wd2, e); parts.append(("post", e, i))
    rf = emp((0, 0, 1.70), 0, root); [box((-.70 + i * .20, 0, .02), (.094, .62, .022), wd2 if i % 2 else M["olive"], par=rf, bev=.006) for i in range(8)]
    n = 26; vs = [(-.98 + 1.96 * i / n, -.80 + 1.60 * j / n, .075 + .018 * math.sin(i * 1.3) * math.sin(j * 1.1) - .30 * max(0, abs(-.98 + 1.96 * i / n) - .74) ** 1.0 - .55 * max(0, abs(-.80 + 1.60 * j / n) - .62) * (1 + .5 * math.sin(i * 1.9))) for i in range(n + 1) for j in range(n + 1)]
    me = bpy.data.meshes.new("Net"); me.from_pydata(vs, [], [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]); no = bpy.data.objects.new("Net", me); sc.collection.objects.link(no); no.parent = rf; me.materials.append(m_camo("NetC", ("#7C8250", "#4C5A30", "#A08F62", "#2E3322"), 3.2)); [setattr(p_, "use_smooth", True) for p_ in me.polygons]; so_ = no.modifiers.new("s", "SOLIDIFY"); so_.thickness = .012; parts.append(("roof", rf, 0))
    bx.parent = root; bx.location = (0, -.08, 1.80); bx.rotation_euler[2] = math.radians(-5); bx.scale = (.98,) * 3; parts.append(("box", bx, 0)); return root, parts
def tank():
    """original cartoon tank, faces -Y in its own space; about 1.9 m wide, 2.9 m long"""
    T_ = emp((0, 0, 0)); body = m_camo("TankC", ("#71804A", "#4A5A2E", "#8B8154", "#3A4526"), 1.9); dk = m_plain("TankD", "#3B4326", .6, var=.25, grime=.3, bs=.2, bscale=60); stl = m_plain("Track", "#3A3A3C", .5, .6, var=.3, grime=.5, bs=.4, bscale=80); rub = M["rubber"]
    def prism(pts, w, mat, par, name="Hull", bev=.03):      # pts = (y, z) outline, extruded in x
        n_ = len(pts); me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for x in (-w, w) for y, z in pts], [], [tuple(range(n_)), tuple(range(2 * n_ - 1, n_ - 1, -1))] + [(i, n_ + i, n_ + (i + 1) % n_, (i + 1) % n_) for i in range(n_)]); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = par; me.materials.append(mat); bpy.context.view_layer.objects.active = o
        b_ = o.modifiers.new("b", "BEVEL"); b_.width = bev; b_.segments = 3; b_.limit_method = "ANGLE"; b_.angle_limit = math.radians(20); o.modifiers.new("wn", "WEIGHTED_NORMAL"); [setattr(p_, "use_smooth", True) for p_ in me.polygons]; return o
    prism([(-1.40, .62), (-1.18, .34), (1.25, .34), (1.40, .60), (1.34, .92), (-.62, .92)], .62, body, T_)
    for s_ in (-1, 1):
        x = s_ * .77; pth = [(-1.38, .56, .20), (-1.02, .20, .20), (1.02, .20, .20), (1.36, .52, .20)]
        lp = []                                                          # track loop
        for i in range(12): an = math.radians(130 + i * 13); lp.append((-1.24 + .22 * math.cos(an), .52 + .22 * math.sin(an)))
        lp += [(-1.0 + i * .20, .045) for i in range(11)]
        for i in range(12): an = math.radians(-60 + i * 14); lp.append((1.22 + .22 * math.cos(an), .52 + .22 * math.sin(an)))
        lp += [(1.0 - i * .20, .735) for i in range(11)]; prism(lp, .155, stl, T_, "TrackL", .012).location.x = x
        per = [Vector((p[0], p[1])) for p in lp] + [Vector(lp[0])]; seg = [(per[i + 1] - per[i]).length for i in range(len(lp))]; tot = sum(seg); nl = 58
        for k in range(nl):
            d_ = tot * k / nl; i = 0
            while d_ > seg[i]: d_ -= seg[i]; i += 1
            q = per[i].lerp(per[i + 1], d_ / seg[i]); t_ = per[i + 1] - per[i]; box((x, q.x, q.y), (.165, .026, .016), stl, rx=math.degrees(math.atan2(t_.y, t_.x)), par=T_, bev=.004)
        for i in range(5): y = -.86 + i * .43; cyl((x + s_ * .13, y, .245), (x + s_ * .175, y, .245), .185, rub, T_, v=36); cyl((x + s_ * .17, y, .245), (x + s_ * .185, y, .245), .135, body, T_, v=36); cyl((x + s_ * .18, y, .245), (x + s_ * .205, y, .245), .045, dk, T_)
        for y in (-1.24, 1.22): cyl((x + s_ * .13, y, .52), (x + s_ * .18, y, .52), .165, dk, T_, v=10); cyl((x + s_ * .17, y, .52), (x + s_ * .20, y, .52), .06, body, T_)
        box((x, -.02, .80), (.185, 1.36, .018), body, par=T_, bev=.012); [box((x + s_ * .185, -.98 + i * .49, .70), (.012, .235, .10), body, par=T_, bev=.01) for i in range(5)]
        box((x, .60, .89), (.14, .34, .07), dk, par=T_, bev=.02); cyl((s_ * .47, -1.10, .78), (s_ * .47, -1.17, .78), .065, dk, T_); cyl((s_ * .47, -1.165, .78), (s_ * .47, -1.180, .78), .052, m_plain("HL", "#FFF3C8", .15), T_)
    TU = emp((0, .05, .92), 0, T_); cyl((0, 0, 0), (0, 0, .06), .50, dk, TU, v=40)
    n_ = 8; lo = [(-.52, -.38), (-.30, -.66), (.30, -.66), (.52, -.38), (.56, .30), (.40, .66), (-.40, .66), (-.56, .30)]; me = bpy.data.meshes.new("Turret"); me.from_pydata([(x, y, .05) for x, y in lo] + [(x * 1.06, y * 1.06, .22) for x, y in lo] + [(x * .74, y * .74 + .02, .46) for x, y in lo], [], [tuple(range(8))[::-1], tuple(range(16, 24))] + [(r_ * 8 + i, r_ * 8 + (i + 1) % 8, (r_ + 1) * 8 + (i + 1) % 8, (r_ + 1) * 8 + i) for r_ in (0, 1) for i in range(8)]); me.update(); to = bpy.data.objects.new("Turret", me); sc.collection.objects.link(to); to.parent = TU; me.materials.append(body); bpy.context.view_layer.objects.active = to; b_ = to.modifiers.new("b", "BEVEL"); b_.width = .035; b_.segments = 3; b_.limit_method = "ANGLE"; b_.angle_limit = math.radians(15); to.modifiers.new("wn", "WEIGHTED_NORMAL"); [setattr(p_, "use_smooth", True) for p_ in me.polygons]
    G_ = emp((0, -.62, .25), 0, TU); box((0, -.03, 0), (.17, .09, .13), dk, par=G_, bev=.03); cyl((0, -.05, 0), (0, -.55, 0), .080, body, G_, r2=.070, v=32); cyl((0, -.5, 0), (0, -1.28, 0), .056, body, G_, v=32); cyl((0, -1.26, 0), (0, -1.50, 0), .088, dk, G_, v=32); cyl((0, -1.495, 0), (0, -1.505, 0), .055, M["black"], G_, v=32)
    H_ = emp((.0, .16, .47), 0, TU); cyl((0, 0, -.01), (0, 0, .05), .27, dk, H_, v=36); cyl((0, 0, .045), (0, 0, .056), .225, M["black"], H_, v=36); LID = emp((0, .25, .06), 0, H_); cyl((0, -.25, 0), (0, -.25, .035), .25, body, LID, v=36); box((0, -.42, .05), (.05, .012, .014), dk, par=LID, bev=.004)
    cyl((-.34, .46, .44), (-.38, .52, 1.25), .006, M["black"], TU); [cyl((s_ * .50, -.30 + i * .11, .30), (s_ * .60, -.38 + i * .11, .36), .034, dk, TU) for s_ in (-1, 1) for i in range(3)]
    label("BIG", (-.24, -.700, .125), .17, "#F2EFE6", par=TU, rx=90, ex=.002) if False else None
    for s_ in (-1, 1): t_ = label("07", (s_ * .606, .02, .150), .20, "#F4F1E8", par=TU, rz=s_ * 90, rx=90, ex=.003)
    bx_ = box((0, .82, .22), (.40, .14, .12), dk, par=TU, bev=.02); return T_, TU, G_, H_, LID
# ---------------------------------------------------------------- light (shot 4 goes to sunset, like the finales)
if SHOT == 4: sky_real("#FFC2A0", "#6E8BE0", (-3.6, -4.2, 3.1), "#FFEBDD", "#C79BB8", .54, ("#F2D3C4", "#B9B4D6"), .88, 1.08); SUN = (5.2, (1., .76, .53), (-3.6, -4.2, 3.1))
else: sky_real("#D3E9FB", "#3C93EE", (-2.9, -3.9, 5.2)); SUN = (3.75, (1., .93, .81), (-2.9, -3.9, 5.2))
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy, sd.color = SUN[:2]; sd.angle = math.radians(.9); so = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(so); so.rotation_euler = Vector(SUN[2]).to_track_quat("Z", "Y").to_euler()
if hasattr(sd, "use_shadow_jitter"): sd.use_shadow_jitter = False
ee = sc.eevee; ee.use_raytracing = True
for k_, v_ in (("ray_tracing_method", "SCREEN"), ("use_fast_gi", True), ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_distance", 0.), ("fast_gi_ray_count", 2), ("fast_gi_step_count", 8), ("fast_gi_resolution", "2")):
    try: setattr(ee, k_, v_)
    except Exception as ex: print("KIT note:", k_, ex)
# ---------------------------------------------------------------- the shots
CUT = {}; TR = {}; CAM = []; WH = []            # CAM: (first frame, pos0, target0, pos1, target1) ; TR: name -> function(frame) giving a world point
khead = lambda f: KH.matrix_world @ Vector((0, 0, .19)); ghead = lambda f: SH.matrix_world @ Vector((0, 0, .21)); SHAKE = []
k0 = s0 = 0.
if SHOT == 2:
    hide(sgt); root, parts = bunker(); LAND = []
    kid.location = (BC[0], BC[1] + .10, .13); cr2 = box((BC[0], BC[1] + .10, .065), (.26, .20, .065), cw, bev=.01); kid.rotation_euler[2] = math.radians(-14); KH.rotation_euler[2] = math.radians(2)
    idea = PO(hR=(.16, .34, .62), eR=(.8, .2, -.8), fR=(0, .05, 1), mR=(-.4, .9, 0), gR="point", hL=(.24, .10, -.86), spine=(-6, 0, -4), head=(-8, -5, -4), eye=(0, 4), face=FC["grin"]); cheer = PO(**UPA(), spine=(-10, 0, 0), head=(-14, 0, 0), hip=(0, 0, .015), face=FC["laugh"])
    dirL = PO(cheer, hL=(.86, .34, .22), fL=(1, .3, .15), mL=(0, .2, -1), gL="point", hR=(.34, .30, .50), spine=(-4, 6, 16), head=(-4, 6, 26), eye=(12, 0), face=FC["grin"]); dirR = PO(cheer, hR=(.86, .34, .22), fR=(1, .3, .15), mR=(0, .2, -1), gR="point", hL=(.34, .30, .50), spine=(-4, -6, -16), head=(-4, -6, -26), eye=(-12, 0), face=FC["grin"])
    up = PO(cheer, hR=(.42, .34, .74), hL=(.42, .34, .74), head=(-26, 0, 4), eye=(0, 14), face=FC["awe"]); duck = PO(**HEAD, spine=(16, 0, 0), head=(16, 0, 0), hip=(0, -.03, -.17), kn=(.3, .3), shrug=(1, 1), face=FC["flinch"]); boss = PO(**SAL, hL=(.30, -.02, -.62), eL=(1, -.6, 0), fL=(-.7, .3, -.5), mL=(-.6, -.3, -.7), gL="fist", spine=(-10, 0, -4), head=(-6, 4, -2), hip=(0, 0, .008), face=FC["grin"])
    PLAY.append((KID, [(1, 0, idea), (6, 4, cheer), (13, 5, dirR), (20, 5, dirL), (26, 5, up), (34, 3, duck), (40, 5, boss), (50, 4, PO(boss, head=(4, -5, -6), spine=(-6, 0, -8), face=FA("smirk", eyeBlinkRight=1.))), (57, 4, boss)], dict(blinks=(24,), seed=2.2, fixed=FIXK)))
    kz_ = -10; lk(kid, 2, [(1, .13), (7, .13), (10, .19), (13, .13), (F_, .13)]); rk(kid, 2, [(1, kz_), (F_, kz_)])
    for kind, o, i in parts:
        z = o.location[2]
        if kind == "bar": f1 = 11; drop(o, 3, f1, z, 3.4, (0, 200), .06)
        elif kind == "bag": f1 = 12 + int(i * .45); drop(o, f1 - 7, f1, z, 2.6 + R.uniform(0, .6), (R.uniform(-90, 90), R.uniform(-140, 140)), .015)
        elif kind == "post": f1 = 29 + i; drop(o, f1 - 7, f1, z, 2.8, (30 * (-1) ** i, 0), .03)
        elif kind == "roof": f1 = 37; drop(o, 29, f1, z, 2.8, (26, -34), .06)
        else: f1 = 43; drop(o, 35, f1, z, 2.6, (-20, 60), .07)
        if kind != "bag" or i % 3 == 0: LAND.append((f1, kind, o))
    TR = dict(kid=khead, bar=lambda f: root.matrix_world @ Vector((0, -.75, .03)), bl=lambda f: root.matrix_world @ Vector((-.85, -.35, .03)), br=lambda f: root.matrix_world @ Vector((.85, -.35, .03)), roof=lambda f: root.matrix_world @ Vector((0, -.6, 1.78)), top=lambda f: root.matrix_world @ Vector((0, -.2, 2.55)))
    CAM = [(1, (.30, -3.75, 1.35), (.40, 0, 1.06), (.36, -4.15, 1.42), (.42, 0, 1.30))]; SHAKE = [(11, .35), (37, .35), (43, .45)]; WH = [(1, 1), (F_ + 1, -1)]
if SHOT == 3:
    root, parts = bunker(); kid.rotation_euler[2] = math.radians(-14); KH.rotation_euler[2] = math.radians(2); cr2 = box((BC[0], BC[1] + .10, .065), (.26, .20, .065), cw, bev=.01)
    T_, TU, G_, H_, LID = tank(); CUTG = 13; HIT = 27; TP = (BC[0] + .30, BC[1] + .15)
    # guard first: finger-wag smirk, then he is out of frame
    wagc = lambda s_, fc: PO(**HOLD, hL=(.10 + .05 * s_, .44, .30), eL=(.65, -.1, -1), fL=(.45 * s_, .10, 1), mL=(-.1, 1, 0), gL="point", spine=(5, 0, -8), head=(10, -6 * s_, 6 + 8 * s_), eye=(4, -4), hip=(0, .03, 0), face=FC[fc])
    PLAY.append((SGT, [(1, 0, wagc(1, "smirk")), (2, 3, wagc(-1, "smirk")), (5, 3, wagc(1, "smirk")), (8, 3, wagc(-1, "smirk"))], dict(seed=5.5, fixed=FIXS, fix=board)))
    for o in tree_of(sgt):
        if o.type not in ("EMPTY", "ARMATURE"): vis(o, [(1, True), (CUTG, False)])
    # the kid looks up, then dives clear to the left before the hit
    boss = PO(**SAL, hL=(.30, -.02, -.62), eL=(1, -.6, 0), fL=(-.7, .3, -.5), mL=(-.6, -.3, -.7), gL="fist", spine=(-8, 0, -4), head=(-4, 0, -2), face=FC["smile"]); see = PO(hR=(.50, .40, .10), hL=(.50, .40, .10), eR=(.6, -.3, -1), eL=(.6, -.3, -1), fR=(.2, .3, 1), fL=(.2, .3, 1), mR=(0, 1, .2), mL=(0, 1, .2), gR="splay", gL="splay", spine=(-12, 0, 4), head=(-30, 0, 6), eye=(0, 14), shrug=(.6, .6), face=FC["shock"])
    crouch = PO(hR=(.30, -.45, -.62), hL=(.30, -.45, -.62), spine=(22, 0, 10), head=(-14, 0, -20), hip=(0, 0, -.20), kn=(.2, .2), face=FC["flinch"]); leap = PO(hR=(.72, .25, .58), hL=(.60, .30, .66), eR=(1, -.3, -.2), eL=(1, -.3, -.2), fR=(.6, .3, .7), fL=(.6, .3, .7), mR=(0, 1, -.3), mL=(0, 1, -.3), gR="splay", gL="splay", spine=(10, -14, 0), head=(-6, 6, 6), tR=(.30, .16, .22), tL=(.26, -.30, .16), yR=(10, 24), yL=(10, -34), kn=(.4, .3), face=FA("shock", eyeWideLR=1.))
    land = PO(hR=(.62, .48, -.20), hL=(.62, .42, -.10), eR=(.8, -.6, -.4), eL=(.8, -.6, -.4), fR=(.4, .8, -.1), fL=(.4, .8, -.1), mR=(0, 0, -1), mL=(0, 0, -1), gR="splay", gL="splay", spine=(26, 0, 0), head=(-10, 0, 16), hip=(0, .02, -.27), tR=(.05, .05, 0), tL=(.05, -.05, 0), kn=(.3, .3), face=FC["flinch"]); turn = PO(land, spine=(12, 4, 22), head=(-4, 0, 30), eye=(12, 6), hip=(0, 0, -.12), face=FC["shock"])
    grief = PO(**HEAD, spine=(4, 0, 6), head=(2, 0, 12), eye=(10, 4), hip=(0, 0, -.05), tR=(.04, 0, 0), tL=(.04, 0, 0), kn=(.25, .25), face=FC["shock"]); grief2 = PO(grief, spine=(10, 5, 0), head=(8, 6, 4), eye=(0, 0), hip=(0, 0, -.07), face=FC["sad"])
    PLAY.append((KID, [(1, 0, boss), (CUTG - 1, 1, boss), (CUTG, 3, see), (16, 3, crouch), (18, 3, leap), (24, 3, land), (31, 4, turn), (35, 5, grief), (44, 6, grief2)], dict(blinks=(42,), seed=3.3, fixed=FIXK)))
    kx, ky = BC[0], BC[1] + .10; lk(kid, 0, [(1, 50), (CUTG - 1, 50), (CUTG, kx), (18, kx), (26, -.50), (F_, -.50)]); lk(kid, 1, [(1, ky), (18, ky), (26, -1.15), (F_, -1.15)]); lk(kid, 2, [(1, .13), (18, .13), (22, .72), (26, 0), (F_, 0)]); rk(kid, 2, [(1, -10), (18, -10), (26, 6), (F_, 6)])
    T_.location = (TP[0], TP[1], 0); T_.rotation_euler[2] = math.radians(-24); drop(T_, 15, HIT, .13, 6.6, (-16, 22), .13); sk(T_, [(1, (1, 1, 1)), (HIT - 1, (1, 1, 1)), (HIT, (1.05, 1.05, .86)), (HIT + 2, (.98, .98, 1.05)), (HIT + 5, (1, 1, 1)), (F_, (1, 1, 1))]); rk(LID, 0, [(1, 0), (HIT, 0), (HIT + 3, 24), (HIT + 6, 0), (F_, 0)]); rk(G_, 0, [(1, 0), (HIT, 0), (HIT + 2, 9), (HIT + 6, -2), (HIT + 9, 0), (F_, 0)])
    for kind, o, i in parts:                                              # the bunker is flattened and sprayed outwards
        x, y, z = o.location; ob = o
        if kind == "bag":
            sg_ = 1 if x > 0 else -1; o.location = (x, y, z); tx, ty = x + sg_ * R.uniform(.25, .75), y - R.uniform(-.1, .45); [(setattr(o, "location", p_), o.keyframe_insert("location", frame=f_)) for f_, p_ in ((HIT - 1, (x, y, z)), (HIT + 4, ((x + tx) / 2, (y + ty) / 2, z + R.uniform(.15, .5))), (HIT + 9 + i % 4, (tx, ty, .062 + .10 * (i % 2))))]; rk(o, 1, [(HIT - 1, 0), (HIT + 9, R.choice((-1, 1)) * 180)])
        elif kind in ("post", "roof"): sk(o, [(HIT - 2, tuple(o.scale)), (HIT, (1.25, 1.25, .04)), (F_, (1.25, 1.25, .04))]); lk(o, 2, [(HIT - 2, z), (HIT, .05), (F_, .05)])
        elif kind == "box": [(setattr(o, "location", p_), o.keyframe_insert("location", frame=f_)) for f_, p_ in ((HIT - 3, (x, y, z)), (HIT + 3, (.85, -.85, 1.5)), (HIT + 10, (1.02, -1.20, .02)))]; rk(o, 1, [(HIT - 3, 0), (HIT + 10, 380)]); rk(o, 2, [(HIT - 3, -5), (HIT + 10, 14)])
        else: lk(o, 1, [(HIT - 1, y), (HIT + 5, y - .62), (F_, y - .62)]); rk(o, 0, [(HIT - 1, 0), (HIT + 4, 84), (HIT + 6, 78), (HIT + 8, 84), (F_, 84)])
    vis(cr2, [(1, False), (CUTG, True), (HIT, False)]); vis_tree(root, [(1, False), (CUTG, True)])
    TR = dict(kid=khead, sgt=ghead, tank=lambda f: T_.matrix_world @ Vector((0, 0, .5)), ttop=lambda f: T_.matrix_world @ Vector((0, 0, 1.5)), gl=lambda f: Vector((TP[0] - 1.0, TP[1] - .9, .05)), gr=lambda f: Vector((TP[0] + 1.0, TP[1] - .9, .05)), gm=lambda f: Vector((TP[0], TP[1] - 1.2, .05)))
    CAM = [(1, (-.22, -1.66, 1.56), (-.50, .16, 1.50), (-.24, -1.54, 1.56), (-.50, .16, 1.51)), (CUTG, (.30, -4.45, 1.45), (.32, 0, 1.30), (.28, -4.70, 1.40), (.28, 0, 1.12))]; SHAKE = [(HIT, 2.6)]; WH = [(1, -1), (CUTG, 1), (F_ + 1, 1)]; CUT = {"cuts": [CUTG], "hit": HIT}
if SHOT == 4:
    hide(bx); T_, TU, G_, H_, LID = tank(); TP = (.62, .10); T_.location = (TP[0], TP[1], 0); T_.rotation_euler[2] = math.radians(-30); CUTG = 42; SIGN = 74; hide(sg)
    kid.parent = H_; KZ = -.80; kid.location = (0, 0, KZ - .85); kid.rotation_euler = (0, 0, math.radians(6)); KH.rotation_euler[2] = math.radians(0); kid.scale = (.92,) * 3
    HK = emp((0, 0, 0), 0, kid, s=1.21); KGEAR = [load("sgt_" + n_, m_, HK) for n_, m_ in (("helmet", "camoh"), ("strap", "web"))]; webstrap(KGEAR[1], KID, KTOP - .150, 1.21, -.052); [setattr(o, "hide_render", True) for k_, o in KID.ob.items() if k_.startswith("hair")]
    peek = PO(**UPA(.12, .90, .02), spine=(0, 0, 0), head=(-10, 0, 0), face=FC["grin"]); yes = PO(**UPA(.34, .90), spine=(-10, 0, 0), head=(-14, 0, 0), face=FC["laugh"]); pump = PO(yes, hR=(.30, .16, .52), gR="fist", gL="fist", fR=(0, .1, 1), spine=(-2, 8, 8), head=(-4, 6, 4)); pump2 = PO(yes, hL=(.30, .16, .52), gR="fist", gL="fist", spine=(-2, -8, -8), head=(-4, -6, -4)); boss = PO(**SAL, hL=(.55, .30, -.40), eL=(1, -.4, 0), fL=(-.2, .8, -.5), mL=(0, 0, -1), spine=(-8, 0, -4), head=(-4, 0, -10), eye=(-8, -2), face=FC["grin"]); lol = PO(boss, hR=(.80, .52, .02), eR=(.2, -.6, -1), fR=(.80, .60, 0), mR=(0, 0, -1), gR="point", hL=(-.12, .30, -.42), eL=(1, -.3, -.2), fL=(-.9, .1, -.1), mL=(-.1, -1, 0), gL="relax", spine=(12, 0, -14), head=(6, 0, -20), eye=(-10, 0), face=FC["laugh"]); lol2 = PO(lol, spine=(4, 5, -10), head=(-10, 4, -18))
    PLAY.append((KID, [(1, 0, peek), (8, 5, yes), (16, 4, pump), (20, 4, pump2), (24, 4, pump), (29, 5, boss), (CUTG + 12, 4, lol), (CUTG + 18, 4, lol2), (CUTG + 23, 4, lol), (SIGN + 2, 4, lol2), (SIGN + 8, 4, lol), (SIGN + 14, 4, lol2)], dict(blinks=(14, 34, 60), seed=6.1, fixed=FIXK + [(HK, "head", (0, -.052, KTOP - .150), None)])))
    rk(LID, 0, [(1, 0), (5, 0), (9, 118), (11, 108), (13, 112), (F_, 112)]); lk(kid, 2, [(1, KZ - .85), (7, KZ - .85), (12, KZ + .10), (15, KZ), (18, KZ + .03), (21, KZ), (F_, KZ)]); rk(KH, 0, [(1, k0), (12, k0 - 10), (20, k0), (F_, k0)]); rk(KH, 2, [(1, 0), (22, 10), (36, 0), (CUTG, -26), (F_, -30)])
    rk(TU, 2, [(1, 0), (24, 0), (38, 6), (CUTG - 1, 6), (CUTG, -26), (CUTG + 14, -32), (F_, -32)]); lk(G_, 1, [(1, -.62), (25, -.62), (26, -.40), (33, -.62), (F_, -.62)]); rk(G_, 0, [(1, 0), (10, 0), (13, 5), (17, 0), (CUTG, 4), (CUTG + 10, -2), (F_, -2)])
    sgt.location = (-1.02, -.05, 0); r1 = 52; sgt.rotation_euler[2] = math.radians(r1); hide(cb); no_ = PO(**SHLD, spine=(-6, 0, 0), head=(-6, 0, 6), eye=(8, 0), hip=(0, -.03, 0), face=FC["awe"]); surr = PO(**UPA(.46, .66, .16), spine=(-9, 0, 4), head=(-6, 0, 10), eye=(8, 4), hip=(0, -.04, -.01), kn=(.2, .2), shrug=(.6, .6), face=FC["shock"]); surr2 = PO(surr, spine=(-5, 5, 0), head=(-2, 5, 4), hip=(.02, -.03, -.02)); what = PO(surr, hR=(.40, .34, .12), hL=(.40, .34, .12), eR=(.8, -.2, -1), eL=(.8, -.2, -1), spine=(10, 0, -2), head=(20, 0, -10), eye=(-4, -14), face=FC["awe"])
    G_H = PO(**HEAD, spine=(12, 0, 0), head=(10, 0, -4), eye=(-4, -10), hip=(0, -.02, -.05), kn=(.25, .25), face=FC["sad"]); G_H = PO(G_H, hR=(-.075, .20, .565), hL=(-.075, .20, .565)); G_N = PO(G_H, spine=(6, 5, 8), head=(2, 6, 12), face=FA("sad", jawOpen=.75)); G_M = PO(G_H, spine=(6, -5, -8), head=(4, -6, -14), face=FA("sad", jawOpen=.6))
    PLAY.append((SGT, [(1, 0, no_), (CUTG + 3, 4, surr), (CUTG + 14, 6, surr2), (CUTG + 24, 5, surr), (SIGN + 1, 5, what), (SIGN + 9, 5, G_H), (SIGN + 15, 5, G_N), (SIGN + 21, 5, G_M)], dict(blinks=(CUTG + 10, CUTG + 27, SIGN + 7), seed=7.7, fixed=FIXS[:3])))
    SGN = emp((-.24, -1.62, 0), 8, s=.86); cyl((0, .02, 0), (0, .02, 1.05), .022, m_wood("Stk", "#7A5530", "#B08A5A", "Z"), SGN); box((0, 0, .86), (.34, .008, .235), card, par=SGN, bev=.003, ry=-3); label("NO", (0, -.012, .955), .215, "#C41E1E", CF, par=SGN, ry=-3); label("GARDZ", (0, -.012, .760), .180, "#1E2A6B", CF, par=SGN, ry=-3); [box((s_ * .29, -.009, .86 + q * .19), (.035, .0015, .016), tape, par=SGN, ry=40 * s_ * q, bev=0) for s_ in (-1, 1) for q in (-1, 1)]
    drop(SGN, SIGN - 8, SIGN, 0, 3.0, (30, 80), .07)
    TR = dict(kid=khead, sgt=ghead, hatch=lambda f: H_.matrix_world @ Vector((0, 0, .1)), sign=lambda f: Vector((-.24, -1.64, .03)), stop=lambda f: SGN.matrix_world @ Vector((0, 0, .9)), muz=lambda f: G_.matrix_world @ Vector((0, -1.5, 0)))
    CAM = [(1, (-.26, -4.35, 1.14), (.28, 0, 1.28), (.02, -3.62, 1.34), (.40, 0, 1.50)), (CUTG, (-.24, -3.80, 1.36), (-.21, 0, 1.22), (-.22, -3.48, 1.38), (-.21, 0, 1.26))]; SHAKE = [(12, .5), (SIGN, .9)]; WH = [(1, 1), (CUTG, -1)]
# ---------------------------------------------------------------- camera
cam = kit.camera(CAM[0][1], look_at=CAM[0][2], lens=30); cam.rotation_mode = "XYZ"; cam.constraints.clear()
YAW = {}
def lerpv(a_, b_, t): return Vector([x + (y - x) * t for x, y in zip(a_, b_)])
for f in range(1, F_ + 1):
    seg = [c for c in CAM if c[0] <= f][-1]; nx = [c[0] for c in CAM if c[0] > f]; end = (nx[0] if nx else F_ + 1); u = (f - seg[0]) / max(1, end - 1 - seg[0]); u = 1 - (1 - u) ** 1.6; p, t = lerpv(seg[1], seg[3], u), lerpv(seg[2], seg[4], u); e = (t - p).to_track_quat("-Z", "Y").to_euler("XYZ")
    for h_, k in SHAKE:
        if f >= h_ and (seg[0] <= h_): q = f - h_; g = k * math.exp(-q * .32); e.x += math.radians(g * math.cos(q * 2.3)); e.y += math.radians(.6 * g * math.sin(q * 2. + .6))
    yw = 0.
    for c_, dr in WH:                      # camera swings away before c_, and arrives still moving after it
        if c_ - 4 <= f < c_ and c_ > 1: yw = -dr * 3.2 * (f - (c_ - 5)) ** 2
        if c_ <= f < c_ + 5: yw = dr * 2.2 * (c_ + 5 - f) ** 1.85
    YAW[f] = yw; e.z += math.radians(yw); cam.location, cam.rotation_euler = p, e; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
for c in curves(cam):
    for k_ in c.keyframe_points: k_.interpolation = "CONSTANT"
if OFF:                                  # part 5 starts at frame OFF + 1 of the shot
    for ac_o in list(bpy.data.objects):
        if ac_o.animation_data and ac_o.animation_data.action:
            for c in curves(ac_o):
                for k_ in c.keyframe_points: k_.co.x -= OFF; k_.handle_left.x -= OFF; k_.handle_right.x -= OFF
for H_u, mv_, kw_ in PLAY: act.play(H_u, mv_, F_, off=OFF, nout=NOUT, **kw_)          # keyed last, straight into this part's own frame numbers
finish_people(NOUT, .55, 1.5) if SHOT != 4 else ([setattr(o_, "hide_render", False) for o_ in LOW], GEAR.extend(KGEAR), finish_people(NOUT, .50, 1.6, fillc=(1., .86, .80), rimc=(1., .80, .62)))
if not a.get("allplants"): off_camera(SCENERY, range(1, NOUT + 1), cam, SUN[2])
exec(compile(open(os.path.join(HERE, "zoom.py")).read(), "zoom.py", "exec"))
sb.finish(bloom=.10, vignette=0, grain=0, haze=.20, haze_color="#F3CFC4" if SHOT == 4 else "#CDE4F8", haze_start=9, haze_depth=60)
if a.get("tracks"):
    T = []; last = {}
    for f in range(1, NOUT + 1):
        sc.frame_set(f); bpy.context.view_layer.update(); s = lambda q: [round(x, 4) for x in ((lambda c: (c.x, 1 - c.y, c.z))(world_to_camera_view(sc, cam, Vector(q))))]; mv = []
        for o, f0, f1 in MOV:
            if not f0 <= f + OFF <= f1: last.pop(o.name, None); continue
            bb = screen_box(o, s)
            if bb is None: continue
            c = ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2); pv = last.get(o.name); last[o.name] = c
            if pv and f + OFF < f1: mv.append([round(v, 4) for v in (*bb, c[0] - pv[0], c[1] - pv[1])])
        T.append(dict(f=f, yaw=YAW[f + OFF], mv=mv, **{n: s(fn(f)) for n, fn in TR.items()}))
    json.dump(dict(fx=cam.data.lens / cam.data.sensor_width, starts=[c_ - OFF for c_, _ in WH], frames=T, **CUT), open(os.path.join(HERE, f"tracks3_{PART}.json"), "w")); print("tracks written")
