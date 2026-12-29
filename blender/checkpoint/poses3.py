"""Extra poses for the 10 s preview: kid C1 C2 (cheer), kid head H (grin); guard U1 U2 (hands up), guard head X (shock)"""
import sys, os, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import sculpt as S, poses as Q
A = np.array; R0 = Q.R0
R_UP = ((-.262, -.060, 1.445), (-1, -.1, -.35), (-.16, -.05, 1.), (0, 1, .05), 8, (34, 10), 7); L_UP = ((.262, -.060, 1.445), (1, -.1, -.35), (.16, -.05, 1.), (0, 1, .05), 8, (34, 10), 7)
Q.KP.update({"C1": (Q.blend(Q.R_LOW, R_UP, .55, (-.04, -.03, 0)), Q.blend(Q.L_MID, L_UP, .45, (.04, 0, 0))), "C2": (R_UP, L_UP)})
def kid(n):
    R1 = Q.R0; Q.R0 = lambda fn, lo, hi, h, name, color=None: R1(fn, A(lo) + (A((0, 0, 0)) if "shirt" not in name else A((-.02, 0, 0))), A(hi) + A((0, 0, .22 if "shirt" in name else 0)), h, name, color); Q.kid_pose(n); Q.R0 = R1
def grin(_):
    c = dict(S.KID, open=.0120, eu=.0084, el=.0042, mw=.0300, mc=.0135, cheek=.0315, bi=.0025, bo=.0085, mz=-.0635); S.KID = c
    R0(lambda P: S.head_sdf(P, c), (-.1, -.135, -.2), (.1, .13, .15), .0019, "kid_head_H", lambda V: S.head_col(V, c)); S.brows("kid_brow_H", c, "#5E2F16"); S.eyes("kid_eyes_H", c, (-.05, -1, -.10))
    R0(lambda P: np.maximum(S.ell(P, (0, -.066, c["mz"] + .0010), (.0240, .020, .0066)), 0 * P[..., 0] - 1), (-.03, -.1, -.08), (.03, -.04, -.04), .001, "kid_teeth_H", lambda V: np.repeat(S.hexc("#F4EFE6")[None], len(V), 0))
def gshock(_):
    c = dict(S.SGT, open=.0200, eu=.0108, el=.0085, mw=.0205, bi=.0120, bo=.0060, mz=-.0680, mc=-.004, slant=.0); S.SGT = c
    R0(lambda P: S.head_sdf(P, c), (-.1, -.145, -.21), (.1, .13, .15), .0019, "sgt_head_X", lambda V: S.head_col(V, c)); S.brows("sgt_brow_X", c, "#1E120C", 60, .0024, 1.25); S.eyes("sgt_eyes_X", c, (.40, -1, -.02))
    try: S.stache("sgt_stache_X", c, "#22140D")
    except Exception as e: print("stache", e)
def guard(n):
    b = S.sp; t = {"U1": .55, "U2": 1.}[n]; l1 = np.linalg.norm(A(b["elL"]) - A(b["shL"])); l2 = np.linalg.norm(A(b["wrL"]) - A(b["elL"])); up = A((.330, -.130, 1.800)); lo = A((.300, -.330, 1.330))
    wL = lo * (1 - t) + up * t; wR = wL * A((-1, 1, 1)); EL, WL = Q.ik(b["shL"], wL, (1, .1, -.45), l1, l2); ER, WR = Q.ik(b["shR"], wR, (-1, .1, -.45), l1, l2); S.sp = dict(b, elL=tuple(EL), wrL=tuple(WL), elR=tuple(ER), wrR=tuple(WR))
    S.mesh = lambda fn, lo_, hi, h, name, color=None: R0(fn, (-.50, -.44, .83), (.50, .18, 1.86), .0050, f"{name}_{n}", color); S.sgt("jacket"); S.mesh = R0
    for nm, E, W, side in (("armL", EL, WL, -1), ("armR", ER, WR, 1)):
        M = S.frame((-.14 * side, -.06, 1), (0, 1, .0)); fn = S.limb(lambda q: S.hand_sdf(q, (6, 4, 5, 9), 8., (44, 8), 1.02, side), W, M, lambda P: S.cap(P, E, W, .040, .029)); tip = W + M[:, 2] * .21; pts = np.stack([E, W, tip])
        R0(fn, pts.min(0) - .085, pts.max(0) + .085, .0025, f"sgt_{nm}_{n}", S.skincol(dict(S.SGT, skin="#C48A63"), lambda V: ((V - W) @ M)[:, 2]))
F = {"C1": kid, "C2": kid, "H": grin, "GX": gshock, "U1": guard, "U2": guard}
def go(n): F[n](n)
def clean():
    """drop the bit of cloth the collar maths leaves floating above the neck when the box is tall"""
    for n, zt in (("kid_shirt_C1", 1.292), ("kid_shirt_C2", 1.292), ("sgt_jacket_U1", 1.612), ("sgt_jacket_U2", 1.612)):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mesh", n + ".npz"); z = np.load(p); v, f, c = z["v"], z["f"], z["c"]; bad = (v[:, 2] > zt) & (np.abs(v[:, 0]) < .135); f = f[~bad[f].any(1)]; np.savez(p, v=v, f=f, c=c); print(n, "removed", int(bad.sum()))
if __name__ == "__main__":
    t = time.time(); names = sys.argv[1:] or list(F)
    with ProcessPoolExecutor(int(os.environ.get("NP", 2))) as ex: list(ex.map(go, names))
    clean(); print("total %.1fs" % (time.time() - t))
