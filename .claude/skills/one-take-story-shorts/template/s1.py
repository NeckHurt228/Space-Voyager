"""s1.py, 0:00 to 0:03: "the words the voice says here" - 90 pictures. A small example that renders: change everything.
Every number f is a picture of this scene, counted from 1. Places are metres: x to the right, y away from the camera, z up. People look to -Y, towards the camera."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md, room
# ---- the set. All building blocks: story3d.py parts
room.quay(-2.5); SE = Sea(.45); SE.sheet(c=(0, -7), level=-1.7, cut=lambda x, y: y > -2.4); md.freight((2.6, 3.2, 0), "#2F78C4", 8); md.freight((-4.2, 4.4, 0), "#D9A12B", -5); md.trashcan((1.25, .55, 0)); md.crane((-13, 17, 0))
# ---- the boy: beats = [(first picture, last picture, [(picture, how many pictures the move takes, pose), ...], where he stands and how he is turned)]
B = boy(0.); idle = PO(spine=(2, 0, 0), head=(0, 0, -8), tL=(.03, 0, 0), tR=(.03, 0, 0), face=FC["calm"])
wait = PO(idle, hR=HIP, hL=HIP, head=(4, 0, 14), spine=(-3, 0, 0), face=FC["deadpan"]); scream = PO(idle, hR=(.45, .35, .75), hL=(.45, .35, .75), eR=(1, -.3, -.4), eL=(1, -.3, -.4), fR=(.1, .1, 1), fL=(.1, .1, 1), mR=(0, 1, 0), mL=(0, 1, 0), gR="splay", gL="splay", spine=(-6, 0, 0), head=(-8, 0, 0), face=FC["scream"])
perform(B, [(1, NF, [(1, 0, idle), (12, 9, wait), (52, 6, scream)], lambda f: ((0, 0, .05 * bell(56, 4, f)), (0, 0, 0)))], blinks=(8, 34, 80), seed=1., folder="cloth_s1"); fit_light(B)
# ---- one camera: place (x, y, z) and the point it looks at
KEYS = [(1, (.55, -4.6, 1.15, 0, 0, .95)), (45, (.30, -3.0, 1.25, 0, 0, 1.02)), (90, (.10, -2.2, 1.35, 0, 0, 1.18))]
fly(lambda f: (lambda q: (q[:3], q[3:]))(spline(KEYS, f)), jolt=[(53, .02)])
sky("#D9ECFB", "#4C9DF0"); sun(3.7); wrap_up(haze=.45, start=20.)
