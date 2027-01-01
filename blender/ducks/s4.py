"""s4.py, 0:12.9 to 0:31.1: hole in the wall, water in the face, boxes full of ducks, the plug, "But the water pushes so hard that the doors burst open and the container goes down with you inside." - 546 pictures
The sea is cut open like a cake right in front of the container, so everybody sees that the water stands higher than the hole."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md, room, holds
L, W, H = md.L, md.W, md.H; LV = 1.82; HO = (-.28, 1.30, .038); HP = np.array([-L, HO[0], HO[1]])          # sea level and hole, seen from the floor
SPR, FACE, RIP, FULL, POPS, JAM, FIT, POP, BURST, SINK = 60, 66, 122, 196, (250, 258, 266, 274, 282), 336, 350, 420, 446, 484
Rx = lambda d: Matrix.Rotation(rad(d), 4, "X"); Ry = lambda d: Matrix.Rotation(rad(d), 4, "Y"); Rz = lambda d: Matrix.Rotation(rad(d), 4, "Z"); Tr = lambda *p: Matrix.Translation(p)
def boxm(f):
    q = max(0, f - SINK) / 30; k = 1 - math.exp(-q * 1.1); b = 1 - sm(SINK, SINK + 30, f)
    return Tr(0, 0, b * .05 * math.sin(f * .07) - 1.9 * q * q - .9 * max(0, f - BURST - 8) / 30 * (1 if q == 0 else 0) - (.9 * (SINK - BURST - 8) / 30 if q > 0 else 0)) @ Ry(b * 1.3 * math.sin(f * .055 + 1) + 4 * sm(BURST, SINK, f) + 27 * k) @ Tr(0, 0, 0)
BO = pr.empty(name="Box"); move(BO, boxm); C = room.Room(wrap=True, hole=HO, open_=("A02", "A11", "B01", "A00", "B12", "B10")); C.root.parent = BO
li = lambda f: float(np.interp(f, (SPR, 110, 200, FIT, POP, BURST, BURST + 12, BURST + 30, BURST + 58), (-.05, .05, .15, .33, .33, .44, .75, 1.5, H + .1)))          # water inside
md.pr.slab((-L - .10, HO[0], HO[1]), (.005, .10, .10), md.glow('Outside', '#1B7C9E', .55), C.root, 0)     # through the hole one sees the water outside
# ---- the sea, cut open
SE = Sea(1.5, seed=10.); sm_ = pr.sea_mat(LV, .40, (-.25, .6), 2.4, 2., ("#0D4A74", "#2397B8", "#08345A")); SE.sheet(c=(0, 1.), r0=.5, r1=60, n1=84, S=144, level=LV, mat=sm_); clockwork([sm_])
def hollow(m):
    """nothing of this water is drawn inside the container, or in front of the cut"""
    nt = m.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = BO; s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], s.inputs[0]); ab = pr.mth; ins = ab(nt, "MULTIPLY", ab(nt, "LESS_THAN", ab(nt, "ABSOLUTE", s.outputs[0]), L + .035), ab(nt, "LESS_THAN", ab(nt, "ABSOLUTE", ab(nt, "SUBTRACT", s.outputs[2], H / 2)), H / 2 + .02)); ins = ab(nt, "MULTIPLY", ins, ab(nt, "LESS_THAN", s.outputs[1], W + .02)); g = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"], g.inputs[0]); fr = ab(nt, "LESS_THAN", g.outputs[1], -W - .005 - .002); return ab(nt, "MULTIPLY", ab(nt, "SUBTRACT", 1., ins), ab(nt, "SUBTRACT", 1., fr))
def veil(m, k):
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); old = out.inputs["Surface"].links[0].from_socket; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(k, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(old, mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"]); m.surface_render_method = "DITHERED"
q_ = next(n for n in sm_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha']; [sm_.node_tree.links.remove(l) for l in list(q_.links)]; q_.default_value = 1.; veil(sm_, hollow(sm_))
dp = np.array([0, .035, .10, .3, .7, 1.4, 2.6, 4.5, 8, 14, 30.]); xs = np.concatenate([-np.geomspace(60, 7, 24)[:-1], np.linspace(-7, 7, 140), np.geomspace(7, 60, 24)[1:]]); nx = len(xs); X = np.zeros((NF, nx * len(dp), 3), "f4")
for f in range(1, NF + 1): z = SE.z(xs, np.full(nx, -W - .01), f) * np.clip(1.25 - abs(xs) / 90, 0, 1) + LV; X[f - 1] = np.stack([np.tile(xs, len(dp)), np.full(nx * len(dp), -W - .004), np.concatenate([z * math.exp(-d * .4) + LV * (1 - math.exp(-d * .4)) - d for d in dp])], 1)
cm, nt, _ = nodes("Cut"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "dep"; d = at.outputs["Fac"]; po = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]; ti = pr.val(nt, 0., "time"); cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(pr.mth(nt, "MULTIPLY", ti, .5), cb.inputs[1]); ad = nt.nodes.new("ShaderNodeVectorMath"); nt.links.new(po, ad.inputs[0]); nt.links.new(cb.outputs[0], ad.inputs[1]); p3 = ad.outputs[0]
c = mix(nt, rng(nt, d, .0, .9), "#2FA9CC", "#0F6FA3"); c = mix(nt, rng(nt, d, .8, 5.), c, "#0A4070"); c = mix(nt, rng(nt, d, 4., 14.), c, "#061C3A"); n_ = noise(nt, p3, .55, 4, .6, (1, 1, .35)); c = mix(nt, pr.mth(nt, "MULTIPLY", rng(nt, n_, .5, .8, 0, .30), rng(nt, d, 0., 6., 1., .2)), c, "#58C4DC"); web = pr.mth(nt, "POWER", rng(nt, pr.mth(nt, "ABSOLUTE", pr.mth(nt, "SUBTRACT", noise(nt, p3, 1.3, 2, .5), .5)), 0, .17, 1, 0), 1.6); c = mix(nt, pr.mth(nt, "MULTIPLY", web, rng(nt, d, .1, 3., .12, 0.)), c, "#BFF1FA"); c = mix(nt, rng(nt, d, .02, .075, 1., 0.), c, "#EAFBFF"); em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(c, em.inputs[0]); em.inputs[1].default_value = .92; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(em.outputs[0], out.inputs["Surface"]); veil(cm, hollow(cm))
CU = pr.mesh("Cut", X[0], [(r * nx + i, r * nx + i + 1, (r + 1) * nx + i + 1, (r + 1) * nx + i) for r in range(len(dp) - 1) for i in range(nx - 1)], cm); CU.data.attributes.new("dep", "FLOAT", "POINT").data.foreach_set("value", np.repeat(dp, nx).astype("f4")); CU.visible_shadow = False; p = os.path.join(CACHE, f"Cut_{a.get('name', 's4')}.pc2"); sea.pc2(p, X); pr.cache_mod(CU, p); clockwork([cm]); del X
# ---- the water inside: a surface and a clear front
nu, nv = 90, 34; U, V = np.meshgrid(np.linspace(-L + .02, L - .03, nu), np.linspace(-W + .02, W - .06, nv), indexing="ij"); X = np.zeros((NF, nu * nv + nu * 2, 3), "f4")
def ripple(x, y, f):
    k = 1 + 2.5 * bell(BURST + 22, 24, f); hit = np.hypot(x + 1.3, y + .28); fl = sm(SPR, SPR + 20, f) * (1 - sm(FIT - 6, FIT + 10, f)); return .016 * k * (np.sin(3.1 * x + .21 * f) + np.sin(4.3 * y - 2 * x + .17 * f + 1)) + .02 * fl * np.sin(hit * 14 - f * .8) * np.exp(-hit * 1.1) + (.42 * sm(BURST, BURST + 6, f) * (1 - sm(BURST + 14, BURST + 34, f)) * np.exp(-((x - (L - (f - BURST) * .20)) / .8) ** 2))
PUD = .0095 * np.hypot(U + 1.25, V + .28) + .0035 * (1 + np.sin(4.1 * U + 2.3 * V) * np.sin(2.2 * V - 1.3 * U + 1))     # it starts as a puddle under the splash and spreads over the floor
for f in range(1, NF + 1): z = np.minimum(li(f) + ripple(U, V, f) * min(1, max(0, li(f)) / .08) - PUD * (1 - sm(86, 114, f)), H - .015); X[f - 1, :nu * nv] = np.stack([U, V, z], -1).reshape(-1, 3); X[f - 1, nu * nv:] = np.concatenate([np.stack([U[:, 0], V[:, 0], z[:, 0]], -1), np.stack([U[:, 0], V[:, 0], np.minimum(z[:, 0], .004)], -1)])
im, nt, b_ = nodes("Inside"); b_.inputs["Base Color"].default_value = kit.rgb("#2CA5C4"); setp(b_, Roughness=.08, Specular_IOR_Level=.7); po = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]; bn = bump(nt, b_, noise(nt, po, 5, 3), .4, .05); b_.inputs["Alpha"].default_value = .50; pr.blend(im); fm, nt, b_ = nodes("InsideFront"); b_.inputs["Base Color"].default_value = kit.rgb("#1F8FB4"); setp(b_, Roughness=.3, Specular_IOR_Level=.2); b_.inputs["Emission Color"].default_value = kit.rgb("#1F8FB4"); b_.inputs["Emission Strength"].default_value = .25; b_.inputs["Alpha"].default_value = .20; pr.blend(fm)
IW = pr.mesh("Inside", X[0], [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)] + [(nu * nv + nu + i, nu * nv + nu + i + 1, nu * nv + i + 1, nu * nv + i) for i in range(nu - 1)], [im, fm], BO, True, [0] * ((nu - 1) * (nv - 1)) + [1] * (nu - 1)); IW.visible_shadow = False; p = os.path.join(CACHE, f"Inside_{a.get('name', 's4')}.pc2"); sea.pc2(p, X); pr.cache_mod(IW, p); show([IW], (SPR + 6, NF)); del X
# ---- boxes: one lid ripped open, then five fronts
LID = ((RIP - 1, room.SHUT), (RIP + 1, (-91.2, -91.2, -60, -60)), (RIP + 7, (40, 60, 96, 118)), (RIP + 12, (118, 138, 104, 128)), (RIP + 16, (104, 171, 99, 114)), (RIP + 20, (110, 168, 100, 117)))
for f, fl in LID: C.cart["A02"].key(f, (0,) * 4, fl)
who = ("A11", "B01", "A00", "B12", "B10")
for n, t in zip(who, POPS): C.cart[n].key(t, (0,) * 4, room.SHUT); C.cart[n].key(t + 3, (0, 0, 0, .55), room.SHUT[:3] + (30,)); C.cart[n].key(t + 7, (0, 0, 0, 1.12), room.SHUT[:3] + (12,)); C.cart[n].key(t + 11, (0, 0, 0, 1.0), room.SHUT[:3] + (4,))
show([C.film], (1, POPS[0] - 1))
# ---- ducks
r = np.random.default_rng(11); SZ = .150; P0, T0_, V0, TB = [], [], [], []
org = lambda n: np.array(C.cart[n].root.location)
for k in range(30): i = k % 15; P0.append(org("A02") + (-.145 + .145 * (i % 3) + r.normal(0, .012), (-.105 + .0525 * (i // 3)) * (.60 if k < 15 else .86) + r.normal(0, .008), .235 + .085 * (k // 15) + .02 * r.random())); T0_.append(9999); TB.append(0); V0.append((0, 0, 0))
PER = 24
for n, t in zip(who, POPS):
    for k in range(PER): P0.append(org(n) + (-.135 + .135 * (k % 3) + r.normal(0, .01), -.10 + .10 * (k // 3 % 3), .05 + .10 * (k // 9))); TB.append(t); T0_.append(t + 2 + r.uniform(0, 7) + 3 * (k // 9)); V0.append((r.normal(0, .55), -r.uniform(.7, 2.1), r.uniform(.1, 1.1)))
P0, T0_, V0, TB = np.array(P0), np.array(T0_), np.array(V0), np.array(TB); n = len(P0); slots = np.array([(x + .085 * (j % 2), y) for j, y in enumerate(np.arange(-1.10, .16, .150)) for x in np.arange(-.85, 2.85, .172)]); slots = slots[~((abs(slots[:, 0] - .10) < .30) & (abs(slots[:, 1] - .24) < .32))]; free = list(range(len(slots))); tgt = P0[:, :2].copy(); FR = 90 / 30
for i in np.argsort(T0_):
    if T0_[i] > 9000: continue
    want = P0[i, :2] + V0[i, :2] * .62; j = min(free, key=lambda q: np.hypot(*(slots[q] - want))); free.remove(j); tgt[i] = slots[j]
# number 21 is the duck he takes out
ph = r.uniform(0, 6.28, (n, 4)); yaw0 = np.where(T0_ > 9000, r.uniform(-.5, .5, n) - 1.4, r.uniform(0, 6.28, n)); yaw0[21] = rad(2); P0[21] = org("A02") + (-.135, 0, .325); tgt[21] = P0[21, :2]; X = np.zeros((NF, n * 3, 3), "f4"); flo = np.zeros(n); BU = BURST + 2 + (L - tgt[:, 0]) / .20 * .8
for f in range(1, NF + 1):
    q = np.maximum(0, (f - T0_) / 30); lv = max(li(f), 0) + .004; sink = .30 * SZ; fly_ = P0 + V0 * q[:, None] * 1.; fly_[:, 2] -= 4.9 * q * q; u = np.clip(q / .55, 0, 1); u = u * u * (3 - 2 * u); w = T0_ < 9000
    x = np.where(w, P0[:, 0] + (tgt[:, 0] - P0[:, 0]) * u, P0[:, 0]); y = np.where(w, P0[:, 1] + (tgt[:, 1] - P0[:, 1]) * u, P0[:, 1]); surf = lv - sink * .55 + .018 * np.sin(f * .16 + ph[:, 0]) * min(1, lv / .12); z = np.where(w, np.maximum(fly_[:, 2], surf), P0[:, 2]); down = w & (fly_[:, 2] <= surf)
    x = x + np.where(down, .035 * np.sin(f * .05 + ph[:, 1]), 0); y = y + np.where(down, .03 * np.sin(f * .06 + ph[:, 2]), 0)
    g = np.maximum(0, f - BU) / 30; hit = g > 0; push = 1 - np.exp(-g * 2.2)                       # the flood throws them to the left, then they rise with the water
    x = np.where(hit & w, x - push * (x + L - .25) * .62 + .30 * np.sin(g * 5 + ph[:, 1]) * push, x); y = np.where(hit & w, y + .22 * np.sin(g * 6 + ph[:, 2]) * push, y); top = max(0, li(f) - .1); hz = z + np.abs(np.sin(g * 6.5 + ph[:, 3])) * .55 * np.exp(-g * 1.3) * (g > 0); z = np.where(hit & w, np.minimum(hz, H - .12), z)
    late = (~w) & (li(f) > 1.1); z = np.where(late, np.clip(np.maximum(P0[:, 2], li(f) - .06), 0, H - .10), z); x = np.where(late, x - 1.6 * max(0, li(f) - 1.1) * (.4 + .5 * np.sin(ph[:, 1]) ** 2), x); y = np.where(late, y - .5 * max(0, li(f) - 1.1) * np.sin(ph[:, 2]) ** 2, y)
    spin = np.where(down, 0, 1) * np.where(w, 1, 0) * q * 9; tilt = np.where(w & ~down & (q > 0), 1., 0) + hit * w * np.exp(-g * .8) * 1.2; up = np.stack([.10 * np.sin(f * .13 + ph[:, 0]) + tilt * np.sin(spin + ph[:, 1] + g * 8), .10 * np.cos(f * .11 + ph[:, 1]) + tilt * np.cos(spin * 1.3 + ph[:, 2]), np.ones(n) * (1 - .8 * np.minimum(tilt, 1)) + .05], 1); a_ = yaw0 + .25 * np.sin(f * .03 + ph[:, 3]) + spin * .6 + hit * w * 2.4 * push; fw, up = frame3(np.stack([np.cos(a_), np.sin(a_), np.zeros(n)], 1), up)
    x = np.clip(x, -L + .14, L - .12); y = np.clip(y, -W + .12, W - .2); X[f - 1] = sea.triads(np.stack([x, y, z], 1), fw, up, np.full(n, SZ) * np.where(np.where(T0_ > 9000, (f < RIP + 3) | ((np.arange(n) == 21) & (f >= RIP + 42)), f < TB + 2), 0, 1), np.where(np.arange(n) < 30, 0, 1))
FL = flock("Ducks4", X); FL.parent = BO; del X
# ---- the boy
B = boy(1.); B.Fr = 0; BZ = B.height; print("KIT boy height", round(BZ, 3)); ONE = oneduck(BO, .176)
STAND = dict(tL=(.05, .05, 0), tR=(.05, -.10, 0)); OUTA = dict(hR=(.80, .15, .25), hL=(.80, .15, .25), eR=(.2, -.3, -.9), eL=(.2, -.3, -.9), fR=(.8, .1, .5), fL=(.8, .1, .5), mR=(0, 1, -.3), mL=(0, 1, -.3), gR="splay", gL="splay")
dizzy = PO(**STAND, hR=(-.12, .30, .55), eR=(1, .2, -.1), fR=(-.6, -.2, .8), mR=(-.6, -.3, -.6), gR="claw", spine=(12, 0, 6), head=(8, 8, 0), face=FA("flinch", eyeBlinkLR=.55, jawOpen=.35)); look = PO(**STAND, spine=(14, 0, 0), head=(-10, 0, 0), hL=(.22, .30, -.55), hR=(.22, .20, -.62), face=FC["huh"]); near = PO(look, spine=(20, 0, 0), head=(-14, 4, 0), hip=(0, .10, -.03), face=FC["huh"])
SH_ = dict(hR=(.02, .62, .38), hL=(.10, .56, .30), eR=(1, 0, -.5), eL=(1, 0, -.5), fR=(-.1, .2, 1), fL=(-.1, .2, 1), mR=(0, 1, 0), mL=(0, 1, 0), gR="splay", gL="splay"); wash = PO(**SH_, tL=(.10, .10, 0), tR=(.10, -.28, 0), kn=(.4, .4), hip=(0, -.10, -.08), spine=(-14, 0, 0), head=(-14, 0, 16), face=FC["flinch"]); wash2 = PO(wash, hR=(.30, .55, .60), hL=(.42, .48, .10), spine=(-8, 0, 8), head=(-6, 0, -20), face=FA("flinch", jawOpen=.7)); spit = PO(**STAND, spine=(18, 0, -10), head=(4, 0, -20), hR=(-.12, .34, .42), eR=(1, 0, -.4), fR=(-.8, 0, .6), mR=(-.2, -.9, 0), gR="flat", face=FA("flinch", mouthFunnel=.5))
GR = dict(hR=(.02, .62, .06), hL=(.02, .62, .06), eR=(1, -.2, -.5), eL=(1, -.2, -.5), fR=(-.2, .9, -.3), fL=(-.2, .9, -.3), mR=(-.6, 0, -.8), mL=(-.6, 0, -.8), gR="claw", gL="claw"); grab = PO(**STAND, **{**GR, "gR": (.6, .75, .8, .85, .9, .1), "gL": (.6, .75, .8, .85, .9, .1), "mR": (-.5, 0, -.8), "mL": (-.5, 0, -.8), "fR": (.1, .9, -.2), "fL": (.1, .9, -.2)}, spine=(16, 0, 0), head=(6, 0, 0), face=FC["effort"]); ripp = PO(**STAND, spine=(6, 0, 0), head=(8, 0, 0), eye=(0, -10), hR=(.40, .50, .15), hL=(.40, .50, .15), eR=(1, -.3, .1), eL=(1, -.3, .1), fR=(.1, .9, .1), fL=(.1, .9, .1), mR=(-.5, 0, -.8), mL=(-.5, 0, -.8), gR=(.6, .75, .8, .85, .9, .1), gL=(.6, .75, .8, .85, .9, .1), face=FC["shout"]); dig = PO(grab, fR=(0, .88, -.46), fL=(0, .88, -.46), mR=(-.90, -.1, -.35), mL=(-.90, -.1, -.35), gR="claw", gL="claw", eR=(1, .0, -.4), eL=(1, .0, -.4), spine=(7, 0, 0), head=(22, 0, 0), eye=(0, -16), face=FC["effort"]); seen = PO(**STAND, eR=(.5, -.5, -1.), eL=(.5, -.5, -1.), spine=(10, 0, -6), head=(24, 0, -10), eye=(0, -18), hR=(.20, .45, .12), hL=(.35, .35, .30), gL="splay", gR="relax", face=FC["huh"])
HOLD = dict(hR=(.40, .44, -.20), eR=(.4, -.5, -1.), eL=(.4, -.5, -1.), fR=(.15, .85, .45), mR=(-.35, -.35, .85), gR=(.35, .45, .45, .45, .45, .3)); dead = PO(**STAND, **HOLD, hL=(.20, .48, -.42), fL=(-.2, .9, .2), mL=(-.5, -.1, .85), gL=(.3, .25, .27, .30, .34, .2), spine=(0, 0, -30), head=(2, 0, -34), eye=(0, 0), face=FC["deadpan"]); dead2 = PO(dead, head=(10, 0, -4), eye=(-6, -12)); hands = PO(**STAND, hR=(.42, .42, .05), hL=(.42, .42, .05), eR=(.3, -.6, -1.), eL=(.6, -.2, -.8), fR=(.7, .5, .2), fL=(.7, .5, .2), mR=(0, 0, 1), mL=(0, 0, 1), gR="splay", gL="splay", spine=(-4, 0, -20), head=(-8, 0, -34), shrug=(.8, .8), face=FC["shock"])
LEAP = PO(tL=(.05, .30, .10), tR=(.05, -.34, .12), spine=(14, 0, 0), hR=(.05, .70, .30), hL=(.20, .20, -.35), eR=(1, 0, -.5), eL=(1, 0, -.5), fR=(0, 1, .2), mR=(-.8, 0, -.6), gR=(.35, .45, .45, .45, .45, .3), face=FC["shout"]); PUSH = PO(tL=(.05, .20, 0), tR=(.05, -.30, 0), hip=(0, .06, -.05), spine=(18, 0, 0), head=(-10, 0, 8), hR=(.0, .8, .1), hL=(.0, .8, .1), eR=(1, 0, -.6), eL=(1, 0, -.6), fR=(-.2, .35, .9), fL=(-.2, .35, .9), mR=(0, 1, .1), mL=(0, 1, .1), gR="flat", gL="flat", face=FC["effort"]); PROUD = PO(**STAND, spine=(-6, 0, 0), head=(-8, 6, 0), hR=(.30, -.05, -.42), hL=(.30, -.05, -.42), eR=(1, -.5, 0), eL=(1, -.5, 0), fR=(-.8, .4, -.3), fL=(-.8, .4, -.3), mR=(-.8, -.3, 0), mL=(-.8, -.3, 0), gR="fist", gL="fist", face=FC["proud"]); THUMB = PO(PROUD, hR=(.22, .58, .02), eR=(.8, -.2, -.7), fR=(-.7, .7, .1), mR=(-.6, -.7, 0), gR=(0, 1, 1, 1, 1, 0), face=FC["grin"])
side = PO(PROUD, head=(-2, 0, -50), eye=(-16, 0), face=FA("huh", mouthSmileLR=.2)); duckk = PO(**OUTA, tL=(.14, .10, 0), tR=(.14, -.1, 0), kn=(.4, .4), hip=(0, 0, -.12), spine=(16, 0, -16), head=(4, 0, -20), face=FC["shock"]); turnr = PO(**OUTA, **STAND, spine=(0, 0, -20), head=(-4, 0, -40), face=FC["shock"])
SW1 = PO(hR=(.75, .10, .45), hL=(.45, .30, .80), eR=(.2, -.3, -.9), eL=(.2, -.3, -.9), fR=(.8, .1, .5), fL=(.4, .1, .9), mR=(0, 1, -.3), mL=(0, 1, -.3), gR="splay", gL="splay", tL=(.18, .30, .30), tR=(.12, -.20, .16), kn=(.5, .4), spine=(-6, 8, 8), head=(-14, 0, 8), face=FC["scream"]); PUFF = F(cheekPuff=1.4, mouthPucker=.35, mouthPressLR=.7, eyeWideLR=.8, browInnerUp=1.05); FL1 = PO(SW1, tL=(.10, .24, .20), tR=(.10, -.24, .24), hR=(.62, .30, .10), hL=(.62, .30, .30), spine=(6, 0, 0), head=(-4, 0, 6), face=PUFF); FL2 = PO(FL1, tL=(.10, -.24, .24), tR=(.10, .24, .20), hR=(.62, .30, .40), hL=(.62, .30, 0.), spine=(6, 0, 6), head=(-10, 0, -6), face=PUFF)
def lp(*k): return lambda f: path(k, f)
SP = spline; W1 = [(1, (-.75, -.30, 0, 0, -50)), (14, (-.75, -.30, 0, 0, -84)), (34, (-1.25, -.28, 0, 0, -90)), (FACE, (-1.55, -.28, 0, 0, -90)), (FACE + 12, (-1.30, -.30, 0, 0, -88)), (100, (-1.15, -.32, 0, 0, -80)), (108, (-.90, -.25, .04, 0, 10)), (118, (.13, .43, 0, 0, 90)), (163, (.11, .43, 0, 0, 90)), (178, (.04, .37, 0, 0, 84)), (190, (.03, .31, 0, 0, 78)), (240, (.03, .31, 0, 0, 78)), (300, (.02, .27, 0, 0, 40)), (308, (-.06, .15, 0, 0, -20)), (322, (-1.30, -.27, .10, 0, -88)), (JAM, (-2.28, -.27, 0, 0, -90)), (FIT + 6, (-2.24, -.27, 0, 0, -90)), (FIT + 18, (-2.12, -.66, 0, 0, -30)), (BURST - 20, (-2.06, -.70, 0, 0, -8)), (BURST, (-2.02, -.70, 0, 0, -6)), (BURST + 10, (-2.02, -.66, .02, 0, 10)), (BURST + 20, (-2.15, -.45, .35, -40, 10)), (BURST + 40, (-1.7, -.35, 1.05, -16, 0)), (BURST + 58, (-1.2, -.40, 1.05, 14, -8)), (NF, (-1.0, -.45, .95, 6, 8))]
def where(f): x, y, z, ry, yaw = SP(W1, f); hop = .16 * math.sin(math.pi * sm(312, 326, f)); return boxm(f) @ Tr(x, y, z + hop + .7) @ Ry(ry) @ Rz(yaw) @ Tr(0, 0, -.7)
mvs = [(1, 0, dizzy), (12, 8, look), (36, 10, near), (FACE - 3, 7, wash), (FACE + 10, 6, wash2), (FACE + 21, 6, wash), (FACE + 32, 6, spit), (104, 6, look), (RIP - 13, 11, grab), (RIP + 2, 5, ripp), (RIP + 17, 8, dig), (RIP + 26, 6, PO(dig, spine=(5, 0, 6), head=(20, 0, 8))), (RIP + 36, 6, PO(dig, spine=(3, 0, -2), head=(24, 0, -4))), (RIP + 48, 7, seen), (FULL - 6, 7, dead), (FULL + 26, 7, dead2), (FULL + 38, 6, dead), (POPS[0] + 3, 5, hands), (POPS[2], 5, PO(hands, head=(-2, 0, -60), spine=(0, 0, -34))), (POPS[4] + 6, 7, dead), (302, 7, dead2), (311, 7, LEAP), (JAM - 9, 7, PUSH), (JAM, 3, PO(PUSH, spine=(24, 0, 0), hip=(0, .12, -.06))), (JAM + 8, 3, PO(PUSH, spine=(22, 0, 4), hip=(0, .10, -.07), face=FC["shout"])), (FIT + 4, 8, PROUD), (FIT + 14, 6, THUMB), (386, 7, PROUD), (400, 6, side), (POP - 1, 4, duckk), (POP + 14, 5, turnr), (BURST + 6, 5, SW1), (BURST + 20, 7, PO(SW1, spine=(8, -8, -8), tL=(.10, -.2, .2), tR=(.2, .3, .3))), (BURST + 34, 7, FL1)] + [(BURST + 44 + 11 * i, 8, FL2 if i % 2 == 0 else FL1) for i in range(5)]
DS = .176; OUT_ = np.array([-L + .043, HO[0], HO[1] - .30 * DS])                     # tail first in the hole: his body is as wide as the hole
def duckway(f):
    """his own duck, in container places: in the box, in his hand, in the hole, flying"""
    if f < POP: return None
    q = (f - POP) / 30; return OUT_ + (13.5 * q, -.55 * q, 1.3 * q - 4.2 * q * q)
PICK = RIP + 42                                                     # from here on a duck is in his hands
CELL = org("A02") + (-.135, 0, .325)
# the duck in front of his chest: metres from the middle between the shoulders (to his left, forward, up), turned (yaw, 0 = looks the way he does), nose up
CARRY = [(PICK, (0, .30, .06, 2, 0)), (PICK + 8, (.0, .30, .05, 0, 10)), (PICK + 20, (.0, .29, -.04, -4, 14)), (FULL - 8, (.0, .28, -.07, 0, 14)), (FULL + 2, (-.01, .27, -.19, 0, 8)), (FULL + 24, (-.01, .27, -.19, 0, 8)), (FULL + 34, (-.01, .26, -.13, 0, 22)), (FULL + 44, (-.01, .27, -.18, 0, 8)), (POPS[0] - 2, (-.01, .27, -.18, 0, 8)), (POPS[0] + 7, (-.10, .28, -.19, -4, 6)), (POPS[4] + 2, (-.10, .28, -.19, -4, 6)), (POPS[4] + 11, (-.02, .27, -.17, 0, 8)), (301, (-.02, .27, -.16, 0, 14)), (310, (0, .36, -.04, 180, 0)), (320, (0, .40, .07, 180, 0)), (JAM, (0, .42, .04, 180, 0))]
# which grip each hand has from when to when: (first picture, pictures it takes, grip or None = the hand of the pose)
HANDS = dict(R=[(PICK - 10, 9, "side"), (PICK + 5, 10, "low"), (POPS[0] - 4, 7, "palm"), (POPS[4] + 2, 8, "low"), (301, 9, "face"), (JAM + 1, 7, "push"), (FIT, 7, None)], L=[(PICK - 10, 9, "side_L"), (PICK + 5, 10, "low_L"), (POPS[0], 6, None), (POPS[4] + 2, 9, "low_L"), (301, 9, "face_L"), (JAM + 1, 7, "push_L"), (FIT, 7, None)])
gap = lambda f: .10 * (1 - sm(JAM - 2, JAM + 9, f))                  # how far the duck still is from the hole
def inhole(f): return Tr(*(OUT_ + (.004 * math.sin(f * 2.2) * sm(392, POP - 4, f) + .022 * sm(404, POP - 1, f), 0, .003 * math.sin(f * 2.9) * sm(388, POP - 4, f)))) @ Rz(5 * math.sin(f * 1.9) * sm(388, POP - 4, f)) @ Ry(4 * math.sin(f * 1.3) * sm(388, POP - 4, f))
def chest(D, X): m = np.eye(4); m[:3, :3] = D["spine01"]; m[:3, 3] = X["spine01"] + D["spine01"] @ ((B.h["upperarm01.L"] + B.h["upperarm01.R"]) / 2 - B.h["spine01"]); return Matrix(m.tolist())
def duckin(q, f):
    """his duck as a matrix in character space: out of the box, in front of the chest, into the hole. The hands are put on it, never the other way round"""
    D, X = B.solve(q); v = path(CARRY, f); m = chest(D, X) @ Tr(v[0], -v[1], v[2]) @ Rz(v[3] - 90) @ Ry(-v[4]) @ Rx(2.2 * math.sin(f * .23) * sm(PICK + 20, PICK + 30, f) * (1 - sm(JAM - 20, JAM - 10, f))) @ Tr(0, 0, -.045); back = B.M.inverted() @ boxm(f)
    k = 1 - sm(PICK, PICK + 9, f)
    if k > 0: m = back @ Tr(0, 0, .06 * math.sin(math.pi * k)) @ (back.inverted() @ m).lerp(Tr(*CELL) @ Rz(2), k)          # up first, then over the edge of the box
    u = sm(JAM - 9, JAM - 2, f)
    return m.lerp(back @ inhole(f) @ Tr(gap(f), 0, 0), u) if u > 0 else m
def handon(q, f, sd):
    """(place, turn, fingers, how much of it) for one hand. Between two grips it slides over the duck in the middle of the way"""
    L = [h for h in HANDS[sd] if f >= h[0]]
    if not L: return None
    m = np.array(duckin(q, max(f, PICK))); t0, n, g = L[-1]; old = L[-2][2] if len(L) > 1 else None; u = sm(t0, t0 + n, f)
    if old is None or g is None:
        k = u if g else 1 - u
        return (*holds.hand(g or old, m), k) if k > .001 else None
    if u >= 1: return (*holds.hand(g, m), 1.)
    turned = lambda e: m @ np.array(Rz(path(CARRY, e)[3] - path(CARRY, f)[3]))             # he turns the duck round in his hands: each hand keeps its own direction
    a_, b_ = holds.hand(old, turned(t0)), holds.hand(g, turned(t0 + n)); r = a_[1]; away = lerp(a_[0], b_[0], u) - m[:3, 3]; return lerp(a_[0], b_[0], u) + human.nrm(away) * .018 * math.sin(math.pi * u), r @ human.partrot(r.T @ b_[1], u), lerp(a_[2], b_[2], u), 1.
def fix(q, f):
    g = None; B.Fr = f
    if RIP - 10 <= f <= RIP + 13:                                 # each hand holds the free edge of one lid and tears it outwards
        fl = path(LID, f); at = lambda i, sg: boxm(f) @ Vector(org("A02") + (-.075, sg * (.155 + .140 * math.sin(rad(fl[i]))), .330 + .140 * math.cos(rad(fl[i])) + .012)); g = B.grab(B.grab(q, "R", local(B, at(3, -1)), .10), "L", local(B, at(2, 1)), .10); k = sm(RIP - 10, RIP - 5, f) * (1 - sm(RIP + 7, RIP + 13, f))
    if RIP + 13 < f <= PICK:                                      # he digs in the ducks: both hands go in from above, never through the cardboard
        at = lambda sg: boxm(f) @ Vector(org("A02") + (-.105 + .040 * math.sin(f * .55 + sg), sg * (.066 + .016 * math.sin(f * .4)), .425 + .035 * math.sin(f * .7 + 1.4 * sg))); g = B.grab(B.grab(q, "R", local(B, at(-1)), .085), "L", local(B, at(1)), .085); k = sm(RIP + 13, RIP + 19, f)
    if g is not None: q = {**q, **{n: tuple(lerp(np.array(q[n], float), np.array(g[n], float), k)) for n in ("hL", "hR")}}
    hs = {sd: handon(q, f, sd) for sd in "RL"}
    for sd, h in hs.items():
        if h: q = handmix(B, q, sd, *h)
    if PICK <= f <= JAM + 9: DUCKM[f] = boxm(f).inverted() @ B.M @ duckin(q, f)
    return q
DUCKM = {}; B.holds = {sd: [f for f in range(1, NF + 1) if any(t0 + n <= f and (i + 1 == len(HANDS[sd]) or f <= HANDS[sd][i + 1][0]) and g for i, (t0, n, g) in enumerate(HANDS[sd]))] for sd in "LR"}
perform(B, [(1, NF, mvs, where)], fix, seed=5.1, blinks=(26, FULL + 14, FULL + 32, POPS[4] + 14, 384, 410), folder="cloth_s4")
def onem(f):
    if f < PICK: return Tr(0, 0, -50)
    if f >= POP: p = duckway(f); return Tr(*p) @ Ry(-(f - POP) * 26)
    return DUCKM[f] if f <= JAM + 9 else inhole(f)
human.EXTRA["duck"] = {f: np.array(boxm(f) @ onem(f)) for f in range(PICK, NF + 1)}; human.EXTRA["cards"] = [org(n).tolist() for n in ("A00", "A01", "A02", "A10", "A11", "A12")]; human.EXTRA["box"] = {f: np.array(boxm(f)) for f in range(1, NF + 1)}
def sq(f): u = f - JAM; return 1. - .16 * sum(math.exp(-((f - q) / 2.2) ** 2) for q in (JAM + 3, JAM + 10)) + .07 * math.sin(f * 1.7) * sm(388, POP - 2, f) * (f < POP)
move(ONE, onem)
for f in range(1, NF + 1): k = sq(f) - .05 * (JAM + 9 <= f < POP); ONE.scale = (DS * k, DS / math.sqrt(k), DS / math.sqrt(k)); ONE.keyframe_insert("scale", frame=f)
lin(ONE); fit_light(B, fill=.8); C.hammock()
# ---- flying water: into his face, along the floor, after the plug, through the doors
sp = lambda q: float(np.interp(q, (SPR, FACE + 2, 96, 108, JAM - 4, JAM + 9), (7.6, 7.6, 7.0, 4.0, 3.8, 3.4))); hp = HP + (.02, 0, 0); J, Js = [], []
lift_ = lambda q: float(np.interp(q, (FACE + 34, FACE + 44), (.75, .30)))
# what stands in the way of the hard jet: his body as capsules and the duck he holds into it, picture by picture, in container places
NAMES = ("root", "spine02", "spine01", "neck02", "face", "top", "upperleg01.L", "lowerleg01.L", "foot.L", "upperleg01.R", "lowerleg01.R", "foot.R"); BONES = ((0, 1, .12), (1, 2, .125), (2, 3, .11), (3, 4, .07), (4, 5, .10), (6, 7, .115), (7, 8, .095), (9, 10, .115), (10, 11, .095)); JT = np.full((NF + 2, len(NAMES), 3), -90.); DK = np.full((NF + 2, 3), -90.); LI = np.array([li(f) for f in range(NF + 2)])
WIN = [*range(FACE - 6, 126), *range(298, JAM + 12)]
for f in WIN:
    D, X_ = B.solve(B.Q[f]); h_ = B.h; e = (h_["eye.L"] + h_["eye.R"]) / 2; Q_ = dict(X_); Q_["face"] = X_["head"] + D["head"] @ (e + np.array([0, .055, -.035]) - h_["head"]); Q_["top"] = X_["head"] + D["head"] @ (e + np.array([0, .075, .055]) - h_["head"]); m = boxm(f).inverted() @ where(f); JT[f] = [np.array(m @ Vector(np.asarray(Q_[n], float).tolist())) for n in NAMES]
for f in range(JAM - 26, NF + 1): DK[f] = np.array(onem(f).translation) if f < JAM + 30 else OUT_
AG = np.arange(0, .801, .008)
def flight(e, s): e, s = np.broadcast_arrays(np.asarray(e, float), np.asarray(s, float)); V = np.array([(sp(q), 0, lift_(q)) for q in e.ravel()]).reshape(*e.shape, 3); return hp + V * s[..., None] - np.array([0, 0, 4.905]) * (s ** 2)[..., None]
def ends(e):
    """water that leaves the hole at picture e: how old it gets before something stops it (9 = nothing does), and what: 1 his body, 2 the duck"""
    e = np.atleast_1d(np.asarray(e, float)); V = np.array([(sp(q), 0, lift_(q)) for q in e]); P = hp + V[:, None] * AG[None, :, None] - np.array([0, 0, 4.905]) * (AG ** 2)[None, :, None]; T = np.clip(np.round(e[:, None] + 30 * AG[None]).astype(int), 0, NF + 1); w = np.zeros(P.shape[:2], int)
    for i, j, r in BONES: a_, b_ = JT[T, i], JT[T, j]; d = b_ - a_; k = np.clip(((P - a_) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-9), 0, 1); w[np.linalg.norm(P - a_ - d * k[..., None], axis=-1) < r] = 1
    d = P - DK[T]; w[(d[..., 0] > -.06) & (d[..., 0] < .35) & (np.hypot(d[..., 1], d[..., 2]) < .15)] = 2; w[P[..., 2] < np.maximum(LI[T], 0)] = 3; k = (w > 0).argmax(1); any_ = (w > 0).any(1); what = np.where(any_, w[np.arange(len(e)), k], 0); return np.where(any_ & (what < 3), AG[k], 9.), what
def dead(e, s): return np.asarray(s) >= ends(e)[0] + .010
HIT, WHAT = {}, {}
for f in WIN:                                                   # where the jet breaks at this moment
    e = f - 30 * AG; k, wh = ends(e); i = np.nonzero((AG >= k) & (e >= SPR - 2) & (e <= JAM + 7))[0]
    if len(i) and AG[i[0]] - k[i[0]] < .04: HIT[f] = flight(f - 30 * AG[i[0]], AG[i[0]]); WHAT[f] = int(wh[i[0]])
at_hit = lambda t: HIT.get(int(t), np.array([0, 0, -60.])); print("KIT jet breaks on his body at", [f for f in HIT if WHAT[f] == 1][::4], "on the duck at", [f for f in HIT if WHAT[f] == 2][::4]); print("KIT places", {f: HIT[f].round(2).tolist() for f in (68, 80, 90, 100, 108, 112, 318, 324, 330) if f in HIT})
r = np.random.default_rng(30)
n = 5600; t = r.uniform(FACE - 1, FACE + 33, n); th = r.uniform(0, 6.28, n); v = r.uniform(.6, 3.2, n); fcs = np.array([at_hit(q) for q in t]); Js.append(np.c_[t, fcs + r.normal(0, .045, (n, 3)) - (.05, 0, 0), -r.uniform(-.4, 1.7, n), v * np.cos(th), v * np.sin(th) + .8, r.uniform(.003, .010, n)]); J.append(np.c_[t[:1500], fcs[:1500] + r.normal(0, .035, (1500, 3)) - (.05, 0, 0), -r.uniform(-.2, 1.2, 1500), v[:1500] * np.cos(th[:1500]), v[:1500] * np.sin(th[:1500]) + .6, r.uniform(.009, .017, 1500)])
def onbody(n, f0, f1, k, seed):
    """the weaker jet on his chest or his leg"""
    q = np.random.default_rng(seed); t = q.uniform(f0, f1, n); t = t[[int(x) in HIT and WHAT[int(x)] == 1 for x in t]]; n = len(t); th = q.uniform(0, 6.28, n); v = q.uniform(.4, 2.1, n); return np.c_[t, np.array([at_hit(x) for x in t]).reshape(-1, 3) + q.normal(0, .035, (n, 3)) - (.05, 0, 0), -q.uniform(-.3, 1.2, n), v * np.cos(th), v * np.sin(th) + .5, q.uniform(.003, .010, n)]
fall_x = lambda q: HP[0] + sp(q) * (lift_(q) + math.sqrt(lift_(q) ** 2 + 19.62 * HO[1])) / 9.81
r = np.random.default_rng(31); n = 5200; t = r.uniform(FACE + 40, JAM + 6, n); q_ = r.uniform(0, 6.28, n); v = r.uniform(.2, 1.5, n); JF = np.c_[t, np.array([fall_x(q) for q in t]) + r.normal(0, .07, n), HP[1] + r.normal(0, .05, n), np.array([max(li(q), 0) for q in t]) + .02, v * np.cos(q_) + .5, v * np.sin(q_), r.uniform(.4, 2.2, n) * (.5 + .5 * r.random(n)), r.uniform(.004, .013, n)]; tf = np.array([(lift_(q) + math.sqrt(lift_(q) ** 2 + 19.62 * HO[1])) / 9.81 for q in JF[:, 0]]); JF[(ends(JF[:, 0] - 30 * tf)[0] < tf) | (JF[:, 0] - 30 * tf < SPR - 2), 3] = -60.; Js.append(JF); J.append(JF[::4] * np.array([1, 1, 1, 1, .8, .8, .7, 1.3]))      # where the jet hits the floor, and only while it gets there
def squirt(n, f0, f1, k0, k1, seed, size=(.004, .011), rays=7):
    """water pressed out around the duck: thin fans along the wall, from a few gaps in the torn edge"""
    q = np.random.default_rng(seed); a0 = q.uniform(0, 6.28, rays); w = q.integers(0, rays, n); t = f0 + (f1 - f0) * q.random(n); an = a0[w] + q.normal(0, .07, n); k = (k0 + (k1 - k0) * (t - f0) / max(1, f1 - f0)) * q.uniform(.55, 1.1, n) * (.6 + .4 * np.sin(t * .9 + w * 2.)); return np.c_[t, np.full(n, -L + .02) + q.uniform(0, .015, n), HP[1] + (HO[2] + .006) * np.cos(an), HP[2] + (HO[2] + .006) * np.sin(an), k * q.uniform(.15, .5, n), k * np.cos(an), k * np.sin(an), q.uniform(*size, n)]
back = np.random.default_rng(33); n = 3400; t = back.uniform(JAM - 13, JAM + 8, n); an = back.uniform(0, 6.28, n); k = back.uniform(1., 3.6, n); at_ = np.array([np.array(onem(int(q)).translation) if WHAT.get(int(q)) == 2 or q > JAM else (0, 0, -60.) for q in t]); Js.append(np.c_[t, at_ + (-.06, 0, .06) + back.normal(0, .02, (n, 3)), -back.uniform(-.2, .9, n), k * np.cos(an), k * np.sin(an) + .5, back.uniform(.003, .010, n)]); J.append(Js[-1][::4] * np.array([1, 1, 1, 1, 1, .8, .8, 1.5]))      # the jet breaks on the duck he holds into it
Js += [squirt(2600, JAM + 6, FIT + 5, 3.4, .5, 34), squirt(260, 384, 400, .4, 1.4, 35, rays=3), squirt(1500, 400, POP, 1.2, 4.2, 36, rays=6)]; J += [squirt(500, JAM + 6, FIT, 3.2, .8, 37, (.010, .018)), squirt(420, 404, POP, 1.4, 4., 38, (.009, .016), 6)]
dr = np.random.default_rng(39); t = np.sort(dr.uniform(FIT + 6, 400, 16)); Js.append(np.repeat(np.c_[t, np.full(16, -L + .035), HP[1] + dr.normal(0, .010, 16), np.full(16, HP[2] - HO[2] - .02), np.full(16, .03), np.zeros(16), np.zeros(16), np.full(16, .008)], 3, 0))      # then it only drips
Js.append(jet(1800, POP - 1, POP + 30, hp, (6.5, 0, .8), (.004, .013), 1.3, 8, .03)); J.append(jet(700, POP - 1, POP + 12, hp, (8., 0, .9), (.010, .022), .8, 7, .03))
def door(n, k0, k1, size, seed): q = np.random.default_rng(seed); t = q.uniform(BURST, BURST + 30, n) ; return np.c_[t, np.full(n, L) + q.uniform(-.1, .1, n), q.uniform(-W + .1, W - .1, n), q.uniform(0, 1., n) ** .8 * 1.95 + .05, -q.uniform(k0, k1, n), q.normal(0, .7, n), q.uniform(-.2, 2.6, n), q.uniform(*size, n)]
DJ, DS_ = [door(9000, 4., 9., (.016, .040), 9)], [door(12000, 3., 10., (.004, .013), 10), jet(420, BURST - 16, BURST, lambda q: (L - .02, 0., 1.0), (-2.5, 0, .5), (.004, .012), .9, 12, .30)]
def block(P, f): return P[:, 2] < max(li(f), 0) + .01                # the floor ends every jet
def stop(P, f): return P[:, 2] < .012
w_ = [stream("Trickle", -40, SPR - 1, hp, lambda q: (.95 + .03 * math.sin(q * .23), 0, .05), .012, .021, .60, block, wild=.8, seed=3, rings_=34, seg=12, speed=2.5), stream("Jet", SPR - 2, JAM + 7, hp, lambda q: (sp(q), 0, lift_(q)), .031, .058, .80, block, wild=.40, seed=4, dead=dead), stream("Jet2", POP, BURST + 24, hp, lambda q: (8.2, 0, .8), .032, .064, .85, block, wild=.45, seed=6)]
BD = [onbody(4200, FACE + 33, 124, 1, 41), onbody(6000, 300, JAM, 1, 42)]; w_ += water("Body", [q[::4] * np.array([1, 1, 1, 1, .9, .8, .8, 1.5]) for q in BD], BD, floor=lambda x, y, f: np.full(len(x), max(li(f), 0.)), life=(.5, .8), stop=stop, fat=1.25)
w_ += water("Spray", J, Js, floor=lambda x, y, f: np.full(len(x), max(li(f), 0.)), life=(.55, .9), stop=stop, fat=1.25) + water("Doors", DJ, DS_, floor=lambda x, y, f: np.full(len(x), max(li(f), 0.)), life=(.7, .9), mist=(500, (.25, .7), .22, .10), streak=1.2, fat=1.4)
for o in w_: o.parent = BO
# ---- doors
for d_, s in zip(C.box.doors, (-1, 1)): move(d_, lambda f, s=s: ((L, s * W, 0), (0, 0, s * (118 * ease(BURST - 1, BURST + 9, f, 1.6) - 14 * bell(BURST + 14, 5, f) if f >= BURST else 1.5 * abs(math.sin(f * 1.9)) * sm(POP + 10, BURST - 2, f)))))
# ---- bubbles around the sinking box
BN = 900; q = np.random.default_rng(13); tb = q.uniform(SINK - 14, NF, BN); src = np.array([np.array(boxm(t) @ Vector((q.uniform(-L, L + .4), -W - q.uniform(.1, 1.2), q.uniform(0, H + .2)))) for t in tb]); sz = .02 + .10 * q.beta(1.1, 4, BN); vz = .9 + 7 * sz; X = np.zeros((NF, BN * 3, 3), "f4"); fw, up = np.tile([1., 0, 0], (BN, 1)), np.tile([0, 0, 1.], (BN, 1))
for f in range(1, NF + 1): g = (f - tb) / 30; P = src.copy(); P[:, 2] += vz * np.maximum(g, 0); P[:, 0] += .05 * np.sin(g * 6 + sz * 300); X[f - 1] = sea.triads(P, fw, up, np.where((g > 0) & (P[:, 2] < LV - .1), sz * np.clip(g * 8, 0, 1), 0), np.zeros(BN))
pr.scatter(pr.cached(f"Bub_{a.get('name', 's4')}", X, CACHE, sea), pr.bubble_col(), BN); del X
# ---- camera
bz = lambda f: float(boxm(f).translation.z)
CK_ = [(1, (-.2, -11.6, 2.5, -.2, 0, 1.35, 3)), (16, (-.35, -11.2, 2.4, -.35, 0, 1.35, -1)), (38, (-1.95, -3.5, 1.50, -2.02, -.2, 1.24, 2)), (60, (-1.98, -3.2, 1.45, -2.05, -.2, 1.24, -1)), (76, (-1.62, -2.75, 1.42, -1.72, -.2, 1.20, 2)), (100, (-1.40, -2.75, 1.42, -1.45, -.2, 1.18, -1)), (120, (.45, -3.6, 1.95, .50, .2, 1.02, 1)), (150, (.55, -3.1, 2.25, .60, .3, 1.00, -1)), (FULL - 14, (.60, -2.2, 2.45, .70, .35, 1.02, 0)), (FULL + 6, (.36, -2.35, 1.72, .30, .1, 1.18, 1)), (240, (.40, -2.2, 1.66, .32, .1, 1.18, -1)), (256, (.95, -6.4, 1.95, .95, .2, .95, 1)), (292, (.80, -6.0, 1.85, .80, .2, .95, -1)), (308, (.10, -3.2, 1.62, .0, 0, 1.15, 1)), (326, (-1.6, -3.4, 1.50, -1.9, -.2, 1.18, 3)), (350, (-2.25, -2.75, 1.45, -2.42, -.25, 1.20, -1)), (384, (-2.05, -2.65, 1.42, -2.28, -.25, 1.20, 1)), (412, (-2.05, -2.45, 1.40, -2.34, -.25, 1.24, -1)), (424, (-1.2, -3.8, 1.55, -1.3, -.2, 1.2, 2)), (440, (1.15, -6.6, 1.80, 1.15, 0, 1.15, -2)), (462, (.80, -10.3, 2.0, .72, 0, 1.05, 2)), (SINK, (.2, -10.8, 1.3, .1, 0, .3, -2))]
def cam(f): q = spline(CK_, f); k = sm(SINK - 14, SINK + 30, f); d = np.array([0, 0, k * (bz(f) + .9)]); push = sm(SINK + 22, NF, f); e = q[:3] + d; e[1] = lerp(e[1], -5.6, push); return e, q[3:6] + d, q[6]
fly(cam, 30, [(FACE, .018), (JAM + 2, .012), (POP, .03), (BURST, .06)])
sky("#B4C6D2", "#557A96", k=.80); sun(2.7, (.92, .95, 1.)); C.lamp(60., "#FFB765", sw=lambda f: (0, 5 * math.sin(f * .08) + 26 * sm(SINK, SINK + 40, f), 0)); wrap_up(haze=.6, haze_color="#A9BFCC", start=20., depth=200.)
