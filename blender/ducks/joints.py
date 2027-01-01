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
def over(a): return [max(0, lo - x, x - hi) for x, (lo, hi) in zip(a, (LIM["bend"], LIM["side"], LIM["twist"]))]
def turn(A, B): return math.degrees(math.acos(np.clip((np.trace(A.T @ B) - 1) / 2, -1, 1)))
def measure(H, Q, starts=None):
    F = sorted(Q); starts = starts or {F[0]}; out = {sd: [] for sd in "LR"}; last = {}
    for f in F:
        D, X = H.solve(Q[f][0]); ch = D["spine01"]
        for sd in "LR":
            a = wrist(H, D, sd); h = ch.T @ D["wrist." + sd]; e = ch.T @ (X["lowerarm01." + sd] - X["spine01"]) / H.reach; p = last.get(sd) if f not in starts else None; out[sd].append((f, *a, turn(p[0], h) if p else 0., float(np.linalg.norm(e - p[1])) * 100 if p else 0.)); last[sd] = (h, e)
    return {k: np.array(v) for k, v in out.items()}
if __name__ == "__main__":
    SET = "--settle" in sys.argv
    for path in [q for q in sys.argv[1:] if q[0] != "-"]:
        P = pickle.load(open(path, "rb")); E = P.pop("extra", {})
        for name, d in P.items():
            H = Body(d); Q = d["Q"]
            if SET: Q = {f: (q, None) for s, e in E.get("beats", {}).get(name, [(min(Q), max(Q))]) for f, q in zip(range(s, e + 1), H.settle([Q[f][0] for f in range(s, e + 1)]))}
            M = measure(H, Q, {s for s, _ in E.get("beats", {}).get(name, [])})
            for sd in "LR":
                m = M[sd]; o = np.array([over(r[1:4]) for r in m]); bad = o.max(1) > 8; fast = m[:, 4] > 45; runs = []
                for i in np.nonzero(bad | fast)[0]:
                    if runs and i - runs[-1][1] <= 3: runs[-1][1] = i
                    else: runs.append([i, i])
                print(f"{os.path.basename(path)[:-4]:4s} {name} {'left ' if sd == 'L' else 'right'}: {int(bad.sum())} of {len(m)} pictures beyond a real wrist, {int(fast.sum())} too fast")
                for i, j in runs:
                    k = i + int(o[i:j + 1].max(1).argmax()); r = m[k]; print(f"      {int(m[i,0])}-{int(m[j,0])}: worst at {int(r[0])}: bend {r[1]:.0f} side {r[2]:.0f} twist {r[3]:.0f}, fastest turn {m[i:j+1,4].max():.0f} deg, elbow {m[i:j+1,5].max():.0f} %")
