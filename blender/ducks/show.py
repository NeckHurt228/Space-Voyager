"""show.py: look at the models one by one. --arg what=shark|box|ship|harbor|pal|can"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import models as md
w = a.get("what", "shark"); f0 = kit.floor if False else None; G = pr.mesh("G", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], md.concrete())
V = dict(shark=((3.6, -3.4, 1.3), (.6, 0, .75), 30), sharkf=((4.4, -1.6, .8), (1.0, 0, .8), 34), box=((-.9, -6.2, 1.7), (0, 0, 1.3), 24), ship=((-9, -34, 9), (0, 6, 2), 30), harbor=((-6, -22, 5), (0, 8, 7), 26), pal=((.35, -1.25, 1.45), (0, 0, 1.25), 30), palb=((.6, -3.2, 1.2), (0, 0, .8), 30), can=((.9, -2.2, 1.2), (0, 0, .45), 35), hand=((0, -2, 1), (0, 0, 1), 60), hip=((0, -2.6, 1.1), (0, 0, .95), 40), shoe=((.55, -.75, .45), (0, -.05, .05), 40))[w]
fly(lambda f: V[:2], V[2])
if w.startswith("shark"):
    S = md.shark(); S["root"].location = (0, 0, .75); S["jaw"].rotation_euler = (0, rad(float(a.get("open", 28))), 0)
elif w == "box":
    C = md.CutBox(hole=(-.25, 1.45, .085)); P1 = md.pallet(C.root); P1.location = (1.0, .55, 0); CARD = [pr.card_mat("Card", "#B98650", "#8A5E34"), pr.plain("Tape", "#D8B67C", .35, .5)]
    for i in range(16): c = pr.Carton((.205, .155, .165), CARD, C.root, md.stamp); c.root.location = (.78 + .42 * (i % 2), .38 + .32 * (i // 2 % 2), .14 + .335 * (i // 4)); c.key(1, (0, 0, 0, 1 if i == 5 else 0), [0 if i < 12 else 100] * 4)
    md.ropes("Hammock", lambda u, v, f: np.stack([-2.6 + 2.2 * u, .2 + (v - .5) * 1.1 * np.sin(np.pi * np.clip(u, .05, .95)) ** .5, 1.75 - .95 * np.sin(np.pi * u) ** .8 + 1.1 * (v - .5) ** 2 * np.sin(np.pi * u)], -1), 14, 8, 1, CACHE, sea, md.rope_mat())
elif w == "ship": G.hide_render = True; md.ship(); C = md.CutBox(); C.root.location = (2.6, -.6, .2); q = Sea(2.); q.sheet(level=-6.6, r0=.6, r1=60, cut=lambda x, y: (abs(x) < 7.4) & (y > -2.6) & (y < 45))
elif w == "harbor": md.crane((-9, 14, 0)); md.crane((14, 17, 0), "#D9722B"); [md.freight((x, 9 + 2.7 * j, 2.65 * z), md.COLS[(i * 3 + z * 5 + j) % 8]) for i, x in enumerate((-6.6, 0, 6.6)) for j in range(2) for z in range(3 if i != 1 else 2)]; [md.bollard((x, -3, 0)) for x in (-6, 0, 6)]
elif w.startswith("pal"): FR = friend(); perform(FR, [(1, NF, [(1, 0, PO(face=FC["grin"] if w == "palb" else FC["calm"]))], lambda f: ((0, 0, 0), (0, 0, 10)))]); fit_light(FR)
elif w == "can": md.trashcan((0, 0, 0)); md.junk((0, 0, 0))
elif w == "hip":                                                    # fists on the hips, from four sides
    B_ = boy(0.); perform(B_, [(1, NF, [(1, 0, PO(hR=HIP, hL=HIP, tL=(.09, .04, 0), tR=(.09, -.04, 0), spine=(-5, 0, 0), head=(-6, 0, 0), face=FC["proud"]))], lambda f: ((0, 0, 0), (0, 0, 0)))], cloth_on=a.get("cloth", "1") != "0"); fit_light(B_); fly(lambda f: (((0, -2.6, 1.1), (1.9, -1.8, 1.2), (0, 2.6, 1.2), (-2.6, -.3, 1.1))[(int(f) - 1) % 4], (0, 0, .95)), 40)
elif w == "shoe": B_ = boy(0.) if a.get("who", "boy") == "boy" else friend(); perform(B_, [(1, NF, [(1, 0, PO(tL=(.04, .04, 0), tR=(.04, -.04, 0)))], lambda f: ((0, 0, 0), (0, 0, 0)))], cloth_on=False); fit_light(B_)
elif w == "hand":                                                   # the right hand from four sides, one picture each: --arg grip=fist|point|relax|flat
    B_ = boy(0.); perform(B_, [(1, NF, [(1, 0, PO(hR=(.15, .62, .02), eR=(1, 0, -.5), fR=(0, 1, 0), mR=(0, 0, -1), gR=a.get("grip", "fist")))], lambda f: ((0, 0, 0), (0, 0, 0)))], cloth_on=False); D, X_ = B_.solve(B_.Q[1]); W_ = np.array(B_.M @ Vector(X_["finger3-1.R"].tolist())); fit_light(B_)
    at = ((.36, -.10, .06), (.05, -.38, .10), (-.36, -.12, .05), (.12, -.14, -.36)); fly(lambda f: ((W_ + at[(int(f) - 1) % 4]).tolist(), (W_ + (0, .01, -.01)).tolist()), 50)
sky(); sun(); wrap_up()
