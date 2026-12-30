"""s1.py, 0:00 to 0:02.9: "You fall asleep in a shipping container while playing hide and seek" - harbor, morning, 88 pictures"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md, room
C = room.Room(z=.2, wrap=True); md.freight((8.6, .1, 0), "#D9A12B"); room.quay(-2.5); SE = Sea(.45); SE.sheet(c=(0, -7), level=-1.7, cut=lambda x, y: y > -2.4)
md.crane((-13.5, 17, 0)); md.crane((13, 24, 0), "#D9722B"); r_ = random.Random(5)
for i, x in enumerate((-13.4, -6.7, 0, 6.7, 13.4)):
    for j in range(2):
        for z in range((3, 2, 2, 3, 2)[i]): md.freight((x + r_.uniform(-.1, .1), 7.6 + 2.75 * j, 2.68 * z), md.COLS[(i * 3 + z * 5 + j * 2) % 8])
md.trashcan((-5.35, .55, 0)); md.bollard((-7.4, -2.2, 0))
# ---- he sleeps in the cargo net
B = boy(0.); snore = lambda f: math.sin(f * .16)
SL = PO(**room.SLEEP, face=FC["sleep"]); SN = PO(SL, spine=(20, 0, 2), head=(-14, 6, 20), face=FC["snore"])
perform(B, [(1, NF, [(1, 0, SL), (4, 12, SN), (22, 12, SL), (40, 12, SN), (60, 12, SL)], lambda f: C.swing(f, 3.) @ room.LIE)], seed=1.3, life=.6, folder="cloth_s1"); C.hammock(lambda f: C.swing(f, 3.))
for i in range(3):                                                # snoring: three letters drift up
    z = kit.text("Z", font="Anton-Regular", size=.17 + .05 * i, extrude=.02, bevel=.004, loc=(0, 0, 0), material=plain("Zz", "#FFFFFF", .5, .3)); q = lambda f, i=i: ((f + i * 13) % 39) / 39.
    move(z, lambda f, i=i: ((-.62 + .20 * q(f, i) + .05 * math.sin(f * .2 + i), -.42 - .10 * q(f, i), 1.58 + .85 * q(f, i)), (90, 12 * math.sin(f * .15 + i), 0), .25 + .9 * math.sin(math.pi * min(1, q(f, i) * 1.02)) ** .6), scale=True)
# ---- the friend counts against the outside of the same wall
P = friend(); LEAN = dict(hR=(.02, .50, .30), hL=(.02, .50, .30), eR=(1, .2, -.35), eL=(1, .2, -.35), fR=(-.85, .1, .45), fL=(-.85, .1, .45), mR=(-.1, -1, .1), mL=(-.1, -1, .1), gR="flat", gL="flat")
cnt = PO(**LEAN, spine=(16, 0, 0), head=(20, 0, 0), hip=(0, .02, -.02), tL=(.02, -.10, 0), tR=(.02, .06, 0), face=F(eyeBlinkLR=1., mouthSmileLR=.4, jawOpen=.15)); nod = PO(cnt, head=(12, 0, 0), face=F(eyeBlinkLR=1., mouthSmileLR=.5, jawOpen=.4, mouthFunnel=.3))
CUP = dict(hR=(-.10, .36, .27), hL=(-.10, .36, .27), eR=(1, .1, -.3), eL=(1, .1, -.3), fR=(-.25, .35, .9), fL=(-.25, .35, .9), mR=(-.9, -.4, 0), mL=(-.9, -.4, 0), gR=(.3, .35, .35, .35, .35, .2), gL=(.3, .35, .35, .35, .35, .2))
call = PO(**CUP, spine=(-4, 0, 0), head=(-10, 4, 0), hip=(0, 0, -.02), tL=(.05, .04, 0), tR=(.05, -.02, 0), face=FC["laugh"]); call2 = PO(call, spine=(6, 0, 0), head=(-14, -4, 0), face=FA("laugh", jawOpen=1., mouthSmileLR=.6))
perform(P, [(1, NF, [(1, 0, cnt)] + [(4 + 11 * i, 5, nod if i % 2 == 0 else cnt) for i in range(5)] + [(57, 7, call), (70, 5, call2), (79, 5, call)], lambda f: (lerp(np.array((-3.66, -.42, .09 * math.sin(math.pi * sm(57, 66, f)))), np.array((-3.98, -.60, 0)), sm(57, 66, f)), (0, 0, lerp(78, -14, sm(57, 66, f)))))], seed=4, blinks=(68,), folder="cloth_s1p")
fit_light(B, P)
# ---- camera: his face, the whole box, then left to the friend
CK_ = [(1, (-.62, -1.62, 1.62, -1.00, .05, 1.30)), (18, (-.66, -1.85, 1.62, -1.02, .05, 1.30)), (44, (-.35, -8.7, 2.6, -.30, .2, 1.15)), (52, (-1.1, -8.0, 2.4, -1.3, .1, 1.15)), (70, (-4.35, -2.95, 1.45, -3.98, -.55, 1.12)), (88, (-4.30, -2.60, 1.45, -3.98, -.55, 1.16))]
fly(lambda f: (lambda q: (q[:3], q[3:]))(spline(CK_, f)))
sky("#D9ECFB", "#4C9DF0"); sun(3.7); C.lamp(45.); wrap_up(haze=.45, start=20.)
