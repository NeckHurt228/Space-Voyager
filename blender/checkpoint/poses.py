"""In-between body poses for checkpoint2.py (mesh swap animation). Needs sculpt.py.  python poses.py [name ...]
kid A0..A2 = arm going up into the salute (A2 = salute), B1..B5 = hands fly to the head;  sgt G0..G3 = stop hand pushes out, W1 W2 = wag"""
import sys, time, os
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import sculpt as S
A = np.array; R0 = S.mesh
def nrm(v): return v / np.linalg.norm(v)
def ik(s, w, pole, l1, l2):
    s, w = A(s, float), A(w, float); d = w - s; D = min(np.linalg.norm(d), (l1 + l2) * .995); u = nrm(d); w = s + u * D; x = (D * D + l1 * l1 - l2 * l2) / (2 * D); h = np.sqrt(max(l1 * l1 - x * x, 1e-6)); p = A(pole, float); p = nrm(p - u * (p @ u)); return s + u * x + p * h, w
lerp = lambda a, b, t: A(a, float) * (1 - t) + A(b, float) * t
SHR, SHL = (-.150, .005, 1.085), (.150, .005, 1.085)
# (wrist, elbow pole, finger direction, back of hand, curl, thumb, spread)
R_LOW = ((-.262, -.205, 1.035), (-1, .1, -.5), (.25, -.45, .86), (-.75, .60, .20), 14, (24, 12), 3)
R_SAL = ((-.203, -.135, 1.275), (-1, -.05, -.45), (.125, .037, .073), (-.10, .35, .95), 4, (14, 12), 1)
R_HEAD = ((-.166, -.060, 1.335), (-1, -.15, -.05), (.30, .03, .95), (-.95, -.10, .30), 16, (40, 10), 6)
L_ROPE = ((.232, -.030, .700), (.35, 1, .1), (.03, -.10, -1), (.95, .1, -.05), 62, (30, 62), 1)
L_HEAD = ((.166, -.060, 1.335), (1, -.15, -.05), (-.30, .03, .95), (.95, -.10, .30), 16, (40, 10), 6)
def blend(p, q, t, arc=(0, 0, 0)):
    b = [lerp(x, y, t) for x, y in zip(p, q)]; b[0] = b[0] + A(arc) * np.sin(np.pi * t); return b
L_MID = ((.330, -.160, 1.000), (1, .3, -.4), (.25, -.65, .55), (.80, .55, .10), 30, (36, 30), 5)
def leftpath(t): return blend(L_ROPE, L_MID, t / .5) if t < .5 else blend(L_MID, L_HEAD, (t - .5) / .5)
KP = {"A0": (R_LOW, L_ROPE), "A1": (blend(R_LOW, R_SAL, .6, (-.02, -.02, 0)), L_ROPE), "A2": (R_SAL, L_ROPE)}
for i, t in enumerate((.25, .5, .75, .95, 1.0)): KP[f"B{i+1}"] = (blend(R_SAL, R_HEAD, t, (-.06, -.03, .02)), leftpath(t))
SP = {"G0": (.165, -.345, 1.290), "G1": (.205, -.420, 1.385), "G2": (.262, -.505, 1.478), "G3": (.250, -.470, 1.465), "W1": (.205, -.465, 1.470), "W2": (.300, -.455, 1.455)}
TILT = {"W1": -.28, "W2": .26}
def kid_pose(n):
    r, l = KP[n]; l1, l2 = .199, .200; eR, wR = ik(SHR, r[0], r[1], l1, l2); eL, wL = ik(SHL, l[0], l[1], .206, .206)
    S.kp = dict(shR=SHR, elR=tuple(eR), wrR=tuple(wR), shL=SHL, elL=tuple(eL), wrL=tuple(wL))
    S.mesh = lambda fn, lo, hi, h, name, color=None: R0(fn, (-.40, -.26, .64), (.40, .16, 1.30), .0033, f"{name}_{n}", color)
    S.kid("shirt"); S.mesh = R0
    for side, sh, el, w, q, nm in ((1, SHR, eR, wR, r, "armR"), (-1, SHL, eL, wL, l, "armL")):
        M = S.frame(q[2], q[3]); h = lambda Q: S.hand_sdf(Q, float(q[4]), float(q[6]), tuple(q[5]), .80, side); mid = A(w) * .55 + A(el) * .45
        arm = lambda P: S.chain(P, (sh, el, mid, w), (.042, .033, .034, .0215), .02); tip = A(w) + M[:, 2] * .17; pts = np.stack([A(sh), A(el), A(w), tip]); lo, hi = pts.min(0) - .075, pts.max(0) + .075
        R0(S.limb(h, w, M, arm), lo, hi, .0026, f"kid_{nm}_{n}", S.skincol(S.KID, lambda V: ((V - A(w)) @ M)[:, 2]))
def sgt_pose(n):
    w0 = SP[n]; b = S.sp; l1 = np.linalg.norm(A(b["elL"]) - A(b["shL"])); l2 = np.linalg.norm(A(b["wrL"]) - A(b["elL"])); E, W = ik(b["shL"], w0, (.6, .25, -1), l1, l2); S.sp = dict(b, elL=tuple(E), wrL=tuple(W))
    S.mesh = lambda fn, lo, hi, h, name, color=None: R0(fn, (-.43, -.55, .83), (.42, .18, 1.62), .0048, f"{name}_{n}", color)
    S.sgt("jacket"); S.mesh = R0; k = TILT.get(n, 0.); M = S.frame((.02 + k, -.06, 1), (0, 1, .0)); fn = S.limb(lambda Q: S.hand_sdf(Q, (5, 3, 4, 7), 6.5, (46, 8), 1.02, -1), W, M, lambda P: S.cap(P, E, W, .040, .029)); tip = W + M[:, 2] * .21; pts = np.stack([E, W, tip])
    R0(fn, pts.min(0) - .085, pts.max(0) + .085, .0025, f"sgt_armL_{n}", S.skincol(dict(S.SGT, skin="#C48A63"), lambda V: ((V - W) @ M)[:, 2]))
def shock(_):
    c = dict(S.KID, open=.0230, eu=.0128, el=.0092, mw=.0190, bi=.0150, bo=.0075, mz=-.0635); S.KID = c
    R0(lambda P: S.head_sdf(P, c), (-.1, -.135, -.2), (.1, .13, .15), .0019, "kid_head_X", lambda V: S.head_col(V, c)); S.brows("kid_brow_X", c, "#5E2F16"); S.eyes("kid_eyes_X", c, (.22, -1, -.42))
def go(n): (kid_pose if n in KP else sgt_pose if n in SP else shock)(n)
if __name__ == "__main__":
    t = time.time(); names = sys.argv[1:] or [*KP, *SP, "shock"]
    with ProcessPoolExecutor(int(os.environ.get("NP", 3))) as ex: list(ex.map(go, names))
    print("total %.1fs" % (time.time() - t))
