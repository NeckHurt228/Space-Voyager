"""s3.py, 0:08.2 to 0:12.9: "But a giant wave tips the ship, and your container slides off and crashes into the water." - 142 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md, room
import storm                                                     # how ship and container move: the same numbers the water simulation uses
WL, HIT, S0, EDGE, FI, XI, roll = storm.WL, storm.HIT, storm.S0, storm.EDGE, storm.FI, storm.XI, storm.roll; M4 = lambda m: Matrix(m.tolist())
Ry = lambda d: Matrix.Rotation(rad(d), 4, "Y"); Rz = lambda d: Matrix.Rotation(rad(d), 4, "Z"); Tr = lambda *p: Matrix.Translation(p)
SHIPM = lambda f: M4(storm.SHIPM(f)); boxm = lambda f: M4(storm.boxm(f))
if a.get("dump"):                                               # the stacked containers and the bridge as boxes for the simulation, in the ship's own coordinates
    import json; SH = md.ship(); bpy.context.view_layer.update(); O = []
    for o in tree(*[q for q in SH.children_recursive if q.name.startswith("Cargo")]):
        if o.type == "MESH" and len(o.data.vertices): P = np.array([o.matrix_world @ v.co for v in o.data.vertices]); O.append((P.min(0), P.max(0)))
    O = [((l + h) / 2, (h - l) / 2) for l, h in O if (h - l).min() > 1.5]; yb = 62. - 16; O += [(np.array((0, yb, 4.9)), np.array((6.9, 2.6, 4.9))), (np.array((0, yb - .3, 11.)), np.array((5.3, 2.4, 1.2)))]; open(a.get("dump"), "w").write(json.dumps([(c.round(3).tolist(), h.round(3).tolist()) for c, h in O])); sys.exit()
# ---- camera: the way lies in storm.py, because the simulation is checked from the same view
def cam(f): q = np.array(storm.spline(storm.CK, f), float); return q[:3], q[3:6], q[6]
# ---- the sea: a real water simulation (water/wave.cpp): 30 million water particles hit the moving ship
import stormsea
SIMDIR = a.get("sim", "") or os.environ.get("DUCKSIM", ""); SE = stormsea.StormSea(SIMDIR, cam, 30.) if a.get("cam") != "hook" else None
SH = md.ship(); RO = pr.empty(name="Roll"); SH.parent = RO; SH.location = (-2.6, .6, -.2); move(RO, SHIPM); C = room.Room(wrap=True); BO = pr.empty(name="Box"); C.root.parent = BO; move(BO, boxm)
# ---- the boy is thrown through the box
MID = .72
KP = [(1, (2.05, -.38, MID, 0, 40)), (16, (1.2, -.40, MID, 0, -60)), (30, (.1, -.42, MID, 0, -30)), (40, (-.5, -.42, MID + .05, -16, -10)), (54, (1.7, -.42, 1.0, 74, -4)), (62, (2.45, -.42, .80, 58, 0)), (86, (2.42, -.42, .86, 52, 0)), (98, (1.2, -.42, 1.42, 150, 0)), (108, (.35, -.42, 1.50, 235, 0)), (116, (1.5, -.42, .55, 300, 0)), (124, (1.3, -.42, .60, 330, 0)), (142, (1.2, -.42, MID, 352, 0))]
def where(f):
    x, y, z, r, yaw = spline(KP, f); stand = 1 - sm(34, 42, f); return boxm(f) @ Tr(x, y, z) @ Ry(r - stand * roll(f)) @ Rz(yaw) @ Tr(0, 0, -MID)
B = boy(0.); OUT_ = dict(hR=(.80, .15, .25), hL=(.80, .15, .25), eR=(.2, -.3, -.9), eL=(.2, -.3, -.9), fR=(.8, .1, .5), fL=(.8, .1, .5), mR=(0, 1, -.3), mL=(0, 1, -.3), gR="splay", gL="splay"); UPA_ = {**OUT_, "hR": (.45, .20, .80), "hL": (.60, .10, .62)}
brace = PO(**OUT_, tL=(.14, .05, 0), tR=(.14, -.05, 0), kn=(.4, .4), hip=(0, 0, -.06), spine=(6, 0, 0), face=FC["shock"]); st1 = PO(brace, tL=(.16, .28, .10), tR=(.10, -.22, 0), spine=(8, -10, 0), face=FC["scream"]); st2 = PO(brace, tL=(.10, -.22, 0), tR=(.16, .28, .10), spine=(8, 10, 0), face=FC["scream"])
fl1 = PO(**UPA_, tL=(.22, .30, .34), tR=(.10, -.12, .12), kn=(.4, .3), spine=(-10, 6, 6), head=(-12, 0, 6), face=FC["scream"]); fl2 = PO(fl1, hR=(.75, .1, .30), hL=(.35, .2, .85), tL=(.06, -.14, .12), tR=(.24, .32, .36), spine=(12, -8, -6), head=(6, 0, -8)); sq = PO(hR=(.30, .40, .10), hL=(.55, .25, .45), tL=(.10, .30, .40), tR=(.04, .10, .18), gR="splay", gL="splay", mR=(0, 1, 0), mL=(0, 1, 0), fR=(.4, .3, .8), fL=(.4, .3, .8), spine=(14, 0, 0), head=(-6, 0, 10), face=FC["flinch"])
perform(B, [(1, NF, [(1, 0, brace), (8, 6, st1), (16, 6, st2), (24, 6, st1), (33, 7, fl1), (44, 7, fl2), (55, 5, sq), (70, 6, PO(sq, face=FC["scream"])), (86, 7, fl1), (96, 7, fl2), (105, 7, fl1), (112, 4, PO(sq, face=FC["flinch"])), (128, 8, brace)], where)], seed=3.4, blinks=(), folder="cloth_s3"); fit_light(B, fill=.75); C.hammock(y=.55, full=lambda f: 0.)
# ---- camera
if a.get("cam") == "hook":                                      # the first second of the film: the same fall from close by, pictures 74 to 108 only (--stills)
    HX = [(60, (2.15, 0)), (86, (2.05, 0)), (98, (.9, 0)), (110, (.5, 0))]; HO_ = [(60, (.1, -2.9, .45, 8)), (78, (.0, -3.3, .55, 5)), (90, (-.3, -5.0, 1.1, -3)), (99, (-.4, -6.8, 1.8, -5)), (112, (-.4, -8.0, 2.3, -2))]
    def cam(f): t_ = np.array(boxm(min(f, FI + 3)) @ Vector((float(path(HX, f)[0]), -.3, 1.15))); q = spline(HO_, f); return t_ + q[:3], t_, q[3]
# ---- everything the wave touches gets wet: darker, shining, with water running down
def soak(objs, f0=HIT - 1, f1=HIT + 12):
    """darkens and polishes every material once the water has been over it"""
    done = set()
    for o in objs:
        for m in (o.data.materials if o.type == "MESH" else ()):
            if m is None or m.name in done or not m.use_nodes: continue
            done.add(m.name); nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b is None: continue
            L = nt.links.new; w = pr.val(nt, 0., "wet"); [(setattr(w, "default_value", v), w.keyframe_insert("default_value", frame=f)) for f, v in ((f0, 0.), (f1, 1.))]; g = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); L(g.outputs["Position"], s.inputs[0]); sh = nt.nodes.new("ShaderNodeCombineXYZ"); L(pr.mth(nt, "ADD", s.outputs[0], s.outputs[1]), sh.inputs[0]); t_ = pr.val(nt, 0., "run"); [(setattr(t_, "default_value", v), t_.keyframe_insert("default_value", frame=f)) for f, v in ((1, 0.), (NF, 9.))]; L(pr.mth(nt, "ADD", pr.mth(nt, "MULTIPLY", s.outputs[2], .16), t_), sh.inputs[1]); film = noise(nt, sh.outputs[0], 2.3, 4, .6); k = pr.mth(nt, "MULTIPLY", w, rng(nt, film, .30, .60, .55, 1.))
            c0 = b.inputs["Base Color"]; src = c0.links[0].from_socket if c0.links else None
            if src is None: q = nt.nodes.new("ShaderNodeRGB"); q.outputs[0].default_value = c0.default_value; src = q.outputs[0]
            d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "SCALE"; L(src, d.inputs[0]); L(pr.mth(nt, "SUBTRACT", 1., pr.mth(nt, "MULTIPLY", k, .42)), d.inputs[3]); L(d.outputs[0], c0); r0 = b.inputs["Roughness"]; rs = r0.links[0].from_socket if r0.links else r0.default_value; L(pr.mth(nt, "MULTIPLY", rs, pr.mth(nt, "SUBTRACT", 1., pr.mth(nt, "MULTIPLY", k, .72))), r0)
    lin_mats = [bpy.data.materials[n].node_tree for n in done]; [lin(nt) for nt in lin_mats]
soak([o for o in tree(SH) + [q for q in tree(C.box.root) if "Floor" not in q.name]])
fly(cam, 30, [(HIT, .22), (FI, .16)]); sky("#A9BCC9", "#4A6B86", k=.75); sun(2.1, (.80, .88, 1.)); C.lamp(75., "#FFB765"); stormsea.air(.75, "#9FB3C1", 24., 190.); wrap_up(haze=0.); SE and SE.show(sc)
