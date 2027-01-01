"""joints.py poses/*.pkl : checks every arm in every picture against what a real arm can do. No Blender needed (the poses come from human.dump).
bend = wrist towards the palm (+) or the back of the hand (-), side = towards the thumb (+) or the little finger (-), twist = forearm turned from 'thumb up' (+ palm down, - palm up), all in degrees.
Real limits (comfortable): bend -60..65, side -35..20, twist -85..85. Speed: a hand that turns more than about 45 degrees within one picture looks broken."""
import os, sys, math, pickle, numpy as np
from unittest.mock import MagicMock
HERE = os.path.dirname(os.path.abspath(__file__))
def load_human():
    """human.py without Blender: only the solver is used"""
    for m in ("bpy", "mathutils"): sys.modules.setdefault(m, MagicMock())
    if "mh" not in sys.modules: m = MagicMock(); m.A = "/"; m.FU = HERE; sys.modules["mh"] = m
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "checkpoint")); import human; return human
human = load_human(); nrm = human.nrm
class Body(human.Human):
    """a person from a pose file: can solve and grab like the real one"""
    def __init__(s, d): s.__dict__.update(d); s.names_ = d["names"]
LIM = human.WRIST
def wrist(H, D, sd):
    """(bend, side, twist) of one wrist, measured against the real forearm"""
    return human.wrist_angles(H.L[sd], D["_low." + sd], D["wrist." + sd])
LEG = {"thigh": ("upperleg01", "lowerleg01"), "shin": ("lowerleg01", "foot")}
def thick(H, a, b, u0=.15, u1=.9):
    """(radius at the start, radius at the end) of a limb, measured on his own skin"""
    V = np.asarray(H.Vb if hasattr(H, "Vb") else H.V, float)[:13380]; p, q = H.h[a], H.h[b]; d = q - p; l = np.linalg.norm(d); d = d / l; t = (V - p) @ d / l; r = np.linalg.norm(V - p - np.outer(t * l, d), axis=1); out = []
    for c in (u0 + .12, u1 - .12): m = (abs(t - c) < .12) & (r < .13 * H.height / 1.5); out.append(float(np.median(r[m])) if m.sum() > 5 else .04)
    return out
def seg(p0, p1, q0, q1, n=9):
    """closest pair of two straight pieces: (distance, place on the first 0..1, place on the second 0..1)"""
    u = np.linspace(0, 1, n); A = p0 + np.outer(u, p1 - p0); d = q1 - q0; t = np.clip((A - q0) @ d / max(d @ d, 1e-9), 0, 1); r = np.linalg.norm(A - q0 - np.outer(t, d), axis=1); i = int(r.argmin()); return float(r[i]), float(u[i]), float(t[i])
def cross(H, Q, tol=.012):
    """where a forearm or hand goes through a leg, or through the other arm: {(arm, what): {picture: depth in mm}}. 12 mm are free, that is soft flesh and cloth"""
    R = {}; h = H.h
    for sd in "LR":
        R["leg" + sd] = {n: thick(H, f"{a}.{sd}", f"{b}.{sd}") for n, (a, b) in LEG.items()}; R["arm" + sd] = thick(H, "lowerarm01." + sd, "wrist." + sd)
    out = {}
    for f in sorted(Q):
        D, X = H.solve(Q[f][0]); tip = {sd: X["wrist." + sd] + D["wrist." + sd] @ H.L[sd]["f"] * .11 * H.height / 1.5 for sd in "LR"}; arm = {sd: [(X["lowerarm01." + sd], X["wrist." + sd], R["arm" + sd]), (X["wrist." + sd], tip[sd], (.022, .018))] for sd in "LR"}
        for sd in "LR":
            T = [(f"{n} {s2}", X[f"{a}.{s2}"], X[f"{b}.{s2}"], R["leg" + s2][n]) for s2 in "LR" for n, (a, b) in LEG.items()] + ([("other arm", *arm["R"][0]), ("other hand", *arm["R"][1])] if sd == "L" else [])
            for what, (p0, p1, r) in zip(("forearm", "hand"), arm[sd]):
                for name, q0, q1, rq in T:
                    d, u, v = seg(p0, p1, q0, q1); deep = r[0] + (r[1] - r[0]) * u + rq[0] + (rq[1] - rq[0]) * v - d - tol
                    if name == "other hand" and what == "hand": deep -= .03          # hands may hold each other
                    if deep > 0: k = (f"{what} {sd}", name); out.setdefault(k, {})[f] = round(deep * 1000)
    return out
def over(a): return [max(0, lo - x, x - hi) for x, (lo, hi) in zip(a, (LIM["bend"], LIM["side"], LIM["twist"]))]
def turn(A, B): return math.degrees(math.acos(np.clip((np.trace(A.T @ B) - 1) / 2, -1, 1)))
def measure(H, Q, starts=None):
    F = sorted(Q); starts = starts or {F[0]}; out = {sd: [] for sd in "LR"}; last = {}
    for f in F:
        D, X = H.solve(Q[f][0]); ch = D["spine01"]
        for sd in "LR":
            a = wrist(H, D, sd); h = ch.T @ D["wrist." + sd]; e = ch.T @ (X["lowerarm01." + sd] - X["spine01"]) / H.reach; p = last.get(sd) if f not in starts else None; out[sd].append((f, *a, turn(p[0], h) if p else 0., float(np.linalg.norm(e - p[1])) * 100 if p else 0.)); last[sd] = (h, e)
    return {k: np.array(v) for k, v in out.items()}
def torso(H):
    """his chest and belly as a stack of ellipses in the space of the upper back: (height, middle front-back, half width, half depth)"""
    V = np.asarray(H.Vb if hasattr(H, "Vb") else H.V, float)[:13380]; c = H.h["spine01"]; P = V - c; k = H.scale if hasattr(H, "scale") else 1.; out = []
    for z in np.arange(-.34, .13, .04) * k:
        b = P[(abs(P[:, 2] - z) < .02 * k) & (abs(P[:, 0]) < .135 * k)]; m = b[abs(b[:, 0]) < .05 * k]
        if len(m) > 4: out.append((z, (m[:, 1].min() + m[:, 1].max()) / 2, min(.135 * k, abs(b[:, 0]).max()), (m[:, 1].max() - m[:, 1].min()) / 2))
    return np.array(out)
def inside(H, D, X, sd, T):
    """how deep the arm is in his own body, in mm (elbow, forearm, wrist; the first third of the upper arm belongs to the shoulder)"""
    c = D["spine01"]; q = [c.T @ (X[n + "." + sd] - X["spine01"]) for n in ("upperarm01", "lowerarm01", "wrist")]; pts = [q[0] + (q[1] - q[0]) * u for u in (.55, .7, .85, 1.)] + [q[1] + (q[2] - q[1]) * u for u in (.2, .4, .6, .8, 1.)]; w = 0.
    for p in pts:
        if not T[0, 0] <= p[2] <= T[-1, 0]: continue
        y, a, b = (np.interp(p[2], T[:, 0], T[:, j]) for j in (1, 2, 3)); r = math.hypot(p[0] / a, (p[1] - y) / b); w = max(w, (1 - r) * b * 1000)
    return w
if __name__ == "__main__":
    SET = "--settle" in sys.argv
    for path in [q for q in sys.argv[1:] if q[0] != "-"]:
        P = pickle.load(open(path, "rb")); E = P.pop("extra", {})
        for name, d in P.items():
            H = Body(d); Q = d["Q"]
            if SET: Q = {f: (q, None) for s, e in E.get("beats", {}).get(name, [(min(Q), max(Q))]) for f, q in zip(range(s, e + 1), H.settle([Q[f][0] for f in range(s, e + 1)]))}
            M = measure(H, Q, {s for s, _ in E.get("beats", {}).get(name, [])}); TO = torso(H)
            for sd in "LR":
                R = [f for f in sorted(Q) if inside(H, *H.solve(Q[f][0]), sd, TO) > 15]; runs = []
                for f in R:
                    if runs and f - runs[-1][1] <= 3: runs[-1][1] = f
                    else: runs.append([f, f])
                if runs: print(f"{os.path.basename(path)[:-4]:4s} {name} {'left ' if sd == 'L' else 'right'}: arm inside his own body in", [f"{i}-{j} ({max(inside(H, *H.solve(Q[f][0]), sd, TO) for f in range(i, j + 1)):.0f} mm)" for i, j in runs])
            for (arm_, what), v in cross(H, Q).items():
                f_ = np.array(sorted(v)); g = [q for q in np.split(f_, np.nonzero(np.diff(f_) > 1)[0] + 1) if max(v[i] for i in q) > 6]
                if g: print(f"{os.path.basename(path)[:-4]:4s} {name} {arm_} goes through {what}:", [f"{q[0]}-{q[-1]} ({max(v[i] for i in q)} mm)" for q in g])
            for sd in "LR":
                m = M[sd]; o = np.array([over(r[1:4]) for r in m]); bad = o.max(1) > 8; fast = m[:, 4] > 45; runs = []
                for i in np.nonzero(bad | fast)[0]:
                    if runs and i - runs[-1][1] <= 3: runs[-1][1] = i
                    else: runs.append([i, i])
                print(f"{os.path.basename(path)[:-4]:4s} {name} {'left ' if sd == 'L' else 'right'}: {int(bad.sum())} of {len(m)} pictures beyond a real wrist, {int(fast.sum())} too fast")
                for i, j in runs:
                    k = i + int(o[i:j + 1].max(1).argmax()); r = m[k]; print(f"      {int(m[i,0])}-{int(m[j,0])}: worst at {int(r[0])}: bend {r[1]:.0f} side {r[2]:.0f} twist {r[3]:.0f}, fastest turn {m[i:j+1,4].max():.0f} deg, elbow {m[i:j+1,5].max():.0f} %")
