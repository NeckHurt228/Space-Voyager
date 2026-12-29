# ---------------------------------------------------------------- characters (real rigged people, see human.py / cast.py / act.py)
import sys
sys.path.insert(0, HERE); os.environ.setdefault("MHDATA", "/tmp/claude-0/s/300322846217/scratchpad/chars")
import human, cast, act
from human import P as PO, REST
kid = emp((.25, .02, 0), a.get("kr", -14., float)); KH = emp((0, 0, 1.3), 0, kid, s=1.13); KID = cast.kid(kid)
sgt = emp((-.60, .16, 0), a.get("sr", 44., float)); SH = emp((0, 0, 1.7), 0, sgt, s=1.04); SGT = cast.sgt(sgt)
KTOP, STOP = KID.height, SGT.height
HS = emp((0, 0, 0), 0, sgt, s=1.0); VS = emp((0, 0, 0), 0, sgt); VS.scale = (1.10, 1.20, 1.0)                                    # helmet and plate carrier follow the skull and the chest
for n_, m_ in (("helmet", "camoh"), ("strap", "web")): load("sgt_" + n_, m_, HS)
for n_, m_ in (("vest", "coyote"), ("radio", "black"), ("patch", "patch")): load("sgt_" + n_, m_, VS)
cb = emp((0, 0, 0), 0, sgt); box((0, 0, .02), (.115, .004, .155), m_wood("Clip", "#8A5A30", "#B98350", "Z"), par=cb, bev=.003); box((0, -.006, .012), (.100, .0015, .132), M["white"], par=cb, bev=0); box((0, -.010, .163), (.035, .006, .014), m_plain("Chrome", "#C9CDD2", .2, 1.), par=cb, bev=.004)
for i in range(6): box((-.02 + .01 * (i % 2), -.009, .095 - i * .036), (.060, .0008, .0035), M["black"], par=cb, bev=0)
CBP = np.array((-.17, -.345, 1.13)); CBR = human.rot((0, 0, 1), -26) @ human.rot((1, 0, 0), -24)
FIXK = [(KH, "head", (0, -.045, KTOP - .155), None)]
FIXS = [(SH, "head", (0, -.045, STOP - .150), None), (HS, "head", (0, -.050, STOP - .126), None), (VS, "spine02", (0, -.032, .030), None), (cb, "spine02", CBP, Matrix(CBR.tolist()))]
def board(q, f):
    """his right hand keeps hold of the clipboard"""
    D, X = SGT.solve(q); at = X["spine02"] + D["spine02"] @ (CBP + CBR @ np.array((-.085, .012, -.105)) - SGT.h["spine02"]); return SGT.grab(q, "R", at)
HOLD = dict(eR=(.75, -.5, -.6), fR=(-.62, .62, .48), mR=(-.45, -.35, .82), gR=(.45, .55, .55, .55, .55, .1))
def F(**k):
    d = {}
    for n, v in k.items(): d.update({n[:-2] + "Left": v, n[:-2] + "Right": v} if n.endswith("LR") else {n: v})
    return d
FC = dict(calm=F(mouthSmileLR=.12, browInnerUp=.05), smile=F(mouthSmileLR=.75, cheekSquintLR=.45, eyeSquintLR=.15, browOuterUpLR=.25, browInnerUp=.15, mouthDimpleLR=.3), grin=F(mouthSmileLR=.95, jawOpen=.30, mouthUpperUpLR=.35, cheekSquintLR=.6, eyeSquintLR=.2, browOuterUpLR=.45, browInnerUp=.3),
          laugh=F(mouthSmileLR=.9, jawOpen=.75, mouthUpperUpLR=.45, mouthLowerDownLR=.3, cheekSquintLR=.8, eyeSquintLR=.45, browOuterUpLR=.5, browInnerUp=.4), shock=F(jawOpen=.95, eyeWideLR=1., browInnerUp=1., browOuterUpLR=.8, mouthStretchLR=.25, mouthFunnel=.25), awe=F(jawOpen=.45, eyeWideLR=.8, browInnerUp=.9, browOuterUpLR=.7),
          flinch=F(eyeBlinkLR=1., eyeSquintLR=.8, browDownLR=.8, noseSneerLR=.6, mouthStretchLR=.9, jawOpen=.18, cheekSquintLR=.7, mouthUpperUpLR=.4), sad=F(browInnerUp=1., mouthFrownLR=.9, jawOpen=.35, mouthLowerDownLR=.4, eyeSquintLR=.3, mouthShrugLower=.4), stern=F(browDownLR=.7, eyeSquintLR=.3, mouthFrownLR=.4, mouthPressLR=.3),
          angry=F(browDownLR=1., eyeSquintLR=.35, noseSneerLR=.55, mouthFrownLR=.55, mouthPressLR=.35, jawForward=.3), shout=F(browDownLR=.95, jawOpen=.62, mouthUpperUpLR=.55, mouthLowerDownLR=.55, noseSneerLR=.7, mouthStretchLR=.35, eyeWideLR=.25), oo=F(browDownLR=.9, jawOpen=.28, mouthFunnel=.9, mouthPucker=.4, noseSneerLR=.4),
          smirk=F(mouthSmileLeft=1.25, mouthSmileRight=.45, mouthDimpleLeft=.6, cheekSquintLeft=.6, browOuterUpLeft=1.1, browInnerUp=.15, browDownRight=.6, eyeSquintLR=.3, mouthUpperUpLeft=.3))
FA = lambda n, **k: {**FC[n], **F(**k)}
SAL = dict(hR=(.10, .36, .50), eR=(1, .05, -.10), fR=(-.80, -.12, .50), mR=(-.35, -.35, -.80), gR="flat")
UPA = lambda x=.30, z=.92, y=.08: dict(hR=(x, y, z), hL=(x, y, z), eR=(1, -.3, 0), eL=(1, -.3, 0), fR=(.15, 0, 1), fL=(.15, 0, 1), mR=(0, 1, 0), mL=(0, 1, 0), gR="splay", gL="splay")
HEAD = dict(hR=(-.10, .22, .52), hL=(-.10, .22, .52), eR=(1, .25, -.1), eL=(1, .25, -.1), fR=(-.55, -.25, .75), fL=(-.55, -.25, .75), mR=(-.8, -.2, -.5), mL=(-.8, -.2, -.5), gR="claw", gL="claw")
SHLD = dict(hR=(-.02, .42, .36), hL=(-.02, .42, .36), eR=(.9, .1, -.6), eL=(.9, .1, -.6), fR=(-.45, -.05, .9), fL=(-.45, -.05, .9), mR=(-.1, 1, .1), mL=(-.1, 1, .1), gR="splay", gL="splay")
