"""s1.py, 0:00 to 0:02.9: "You fall asleep in a shipping container while playing hide and seek" - harbor, morning, 88 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md, room
C = room.Room(z=.2, wrap=True); md.freight((8.6, .1, 0), "#D9A12B"); room.quay(-2.5); SE = Sea(.45); SE.sheet(c=(0, -7), level=-1.7, cut=lambda x, y: y > -2.4)
md.crane((-13.5, 17, 0)); md.crane((13, 24, 0), "#D9722B"); r_ = random.Random(5)
for i, x in enumerate((-13.4, -6.7, 0, 6.7, 13.4)):
    for j in range(2):
        for z in range((3, 2, 2, 3, 2)[i]): md.freight((x + r_.uniform(-.1, .1), 7.6 + 2.75 * j, 2.68 * z), md.COLS[(i * 3 + z * 5 + j * 2) % 8])
md.trashcan((-3.72, 2.25, 0)); WX = -4.60; md.freight((WX - 2.99, .40, 0), "#C2452D", 180);          # WX = the end wall of a second container, 1.5 m to the left of yours
md.bollard((-7.4, -2.2, 0))
# ---- he sleeps in the cargo net
B = boy(0.); snore = lambda f: math.sin(f * .16)
SL = PO(**room.SLEEP, face=FC["sleep"]); SN = PO(SL, spine=(20, 0, 2), head=(-14, 6, 20), face=FC["snore"])
perform(B, [(1, NF, [(1, 0, SL), (4, 12, SN), (22, 12, SL), (40, 12, SN), (60, 12, SL)], lambda f: C.swing(f, 3.) @ room.LIE)], seed=1.3, life=.6, folder="cloth_s1"); C.hammock(lambda f: C.swing(f, 3.))
for i in range(3):                                                # snoring: three letters drift up
    z = kit.text("Z", font="Anton-Regular", size=.17 + .05 * i, extrude=.02, bevel=.004, loc=(0, 0, 0), material=plain("Zz", "#FFFFFF", .5, .3)); q = lambda f, i=i: ((f + i * 13) % 39) / 39.
    move(z, lambda f, i=i: ((-.62 + .20 * q(f, i) + .05 * math.sin(f * .2 + i), -.42 - .10 * q(f, i), 1.58 + .85 * q(f, i)), (90, 12 * math.sin(f * .15 + i), 0), .25 + .9 * math.sin(math.pi * min(1, q(f, i) * 1.02)) ** .6), scale=True)
# ---- the friend counts against ANOTHER container with his back to yours, so he cannot know where you are: palms flat on the steel, his forehead on the backs of his hands. 8, 9, 10 pop up over him, then he turns round and shouts
P = friend(); COUNT, TURN = (28, 40, 52), (60, 73); WALL = (WX + .330, -.45)                    # the pictures of the three numbers, of his turn, and where he stands
LEAN = dict(hR=(.10, .55, .55), hL=(.10, .55, .55), eR=(1, .0, -.55), eL=(1, .0, -.55), fR=(-1, .05, .05), fL=(-1, .05, .05), mR=(0, .6, -.8), mL=(0, .6, -.8), gR="flat", gL="flat")
cnt = PO(**LEAN, spine=(12, 0, 0), head=(18, 0, 0), hip=(0, .02, -.02), tL=(.03, -.16, 0), tR=(.03, -.04, 0), face=F(eyeBlinkLR=1., mouthSmileLR=.4, jawOpen=.10)); nod = PO(cnt, head=(11, 0, 0), face=F(eyeBlinkLR=1., mouthSmileLR=.5, jawOpen=.5, mouthFunnel=.3))
UP_ = dict(hR=(.06, .46, .46), hL=(.06, .46, .46), eR=(.5, .1, -1), eL=(.5, .1, -1), fR=(-.2, .5, .8), fL=(-.2, .5, .8), mR=(-.9, -.2, .2), mL=(-.9, -.2, .2), gR="flat", gL="flat"); call = PO(**UP_, spine=(-4, 0, 0), head=(-10, 4, 0), hip=(0, 0, -.02), tL=(.05, .04, 0), tR=(.05, -.02, 0), face=FC["laugh"]); call2 = PO(call, spine=(6, 0, 0), head=(-14, -4, 0), face=FA("laugh", jawOpen=1., mouthSmileLR=.6))
def onwall(q, k):
    """both hands lie flat on the wall in front of his forehead, the right one a little lower"""
    inv = np.array(P.M.inverted())
    for sd, sg, z in (("R", 1, 1.375), ("L", -1, 1.445)):                # he looks to -X, so his right hand is the far one
        g = P.L[sd]; fi = inv[:3, :3] @ human.nrm(np.array((0, -sg * .84, .54))); T = human.frame(fi, inv[:3, :3] @ np.array((-1., 0, 0))) @ human.frame(g["f"], g["m"]).T; c = inv[:3, :3] @ np.array((WX + .022, WALL[1] + sg * .030, z)) + inv[:3, 3]
        q = handmix(P, q, sd, c - fi * .080 * P.scale, T, (-.7, -.14, -.12, -.10, -.04, .2), k)
    return q
perform(P, [(1, NF, [(1, 0, cnt)] + [x for c in COUNT for x in ((c - 1, 3, nod), (c + 5, 4, cnt))] + [(TURN[0], 12, call), (TURN[1] + 3, 5, call2), (TURN[1] + 12, 5, call)], lambda f: (lerp(np.array((*WALL, .09 * math.sin(math.pi * sm(*TURN, f)))), np.array((WX + .80, -.62, 0)), sm(*TURN, f)), (0, 0, lerp(-86, 8, sm(*TURN, f)))))], fix=lambda q, f: callout(P, onwall(q, 1 - sm(TURN[0], TURN[0] + 7, f)), sm(TURN[0] + 6, TURN[1] + 2, f)), seed=4, blinks=(TURN[1] + 8,), folder="cloth_s1p")
for n, c, sz, nx, nz in (("8", COUNT[0], 1.25, WX + .62, 2.24), ("9", COUNT[1], 1.10, WX + .64, 2.16), ("10", COUNT[2], .56, WX + .70, 1.84)):       # the further the camera, the bigger the number.                        # pops up at the word, hangs in the air for a moment, shrinks away upwards when the next one comes
    o = kit.text(n, font="Anton-Regular", size=sz, extrude=.06 * sz, bevel=.008, loc=(0, 0, 0), material=plain("Num" + n, "#FFC72E", .45, .3)); e = c + 12
    grow = lambda f, c=c, e=e: 0. if f < c else (1.25 * sm(c, c + 3, f) if f < c + 3 else lerp(1.25, 1., sm(c + 3, c + 6, f))) * (1 - sm(e - 3, e + 1, f))
    move(o, lambda f, c=c, e=e, g=grow, nx=nx, nz=nz: ((nx, -.62, nz + .06 * sm(c, c + 5, f) + .22 * sm(e - 4, e + 1, f)), (90, -7 + 5 * math.sin((f - c) * .5) * math.exp(-max(0, f - c) / 5.), -14), max(.001, g(f))), scale=True)
fit_light(B, P)
# ---- camera: his face, then back until both are in the picture (you inside, he outside, the wall between you), then in to the friend
CK_ = [(1, (-.62, -1.62, 1.62, -1.00, .05, 1.30)), (14, (-.66, -1.80, 1.62, -1.02, .05, 1.30)), (30, (-2.90, -7.15, 2.30, -2.68, .0, 1.66)), (41, (-3.10, -6.60, 2.15, -2.88, -.05, 1.60)), (57, (-4.02, -3.40, 1.60, -4.10, -.45, 1.36)), (72, (-3.86, -2.90, 1.45, -3.78, -.55, 1.14)), (88, (-3.82, -2.62, 1.45, -3.78, -.55, 1.16))]
fly(lambda f: (lambda q: (q[:3], q[3:]))(spline(CK_, f)))
sky("#D9ECFB", "#4C9DF0"); sun(3.7); C.lamp(45.); wrap_up(haze=.45, start=20.)
